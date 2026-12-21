"""Stage 12 runner (PROTOCOL.md). From stage12/:
   python run.py main  --datasets cora ...   (resumable; results/main.jsonl)
   python run.py noise --datasets cora ...   (20% label / edge noise; results/noise.jsonl)
   python run.py dsens --datasets cora ...   (d in {32, 64, 128}; results/dsens.jsonl)
   python run.py cost  --datasets cora ...   (fresh process per measurement; results/cost.jsonl)"""
import argparse, json, os, subprocess, sys, time, traceback, importlib.util
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__))


def _mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


R10 = _mod("s10run", os.path.join(H, "..", "stage10", "run.py"))   # Stage 8 builders + float32 K0 embedding switch
C, R8, S2b = R10.C, R10.R8, R10.S2b
M12 = _mod("s12method", os.path.join(H, "method.py"))
LG = _mod("lagc", os.path.join(H, "lagc_adapter.py"))
EXTRA = os.environ.get("EXTRA_DATA", os.path.join(H, "..", "..", "data_extra"))   # Platonov et al. npz files

# frozen method (PROTOCOL.md); SPEED is set by the speed-variant rule and recorded in LOG.md
LAMC = dict(anchor_cap="full", embed="op_svd", reweight=False, hp_block=True, rsvd_iter=4)
SPEED = json.load(open(os.path.join(H, "speed_choice.json"))) if os.path.exists(os.path.join(H, "speed_choice.json")) else {}
LAMC.update(SPEED)
DATASETS = ["cora", "citeseer", "pubmed", "cs", "physics", "photo", "computers", "wikics", "roman_empire", "amazon_ratings", "squirrel_filtered", "actor"]
SIZES = [0.02, 0.005]
KS = [1, 5, 20]
SEEDS = list(range(110, 120))
LAGC_SETS = ("cora", "citeseer")


def load(ds):
    if ds in ("squirrel_filtered", "actor"):
        from torch_geometric.data import Data
        from torch_geometric.utils import to_undirected, remove_self_loops
        z = np.load(os.path.join(EXTRA, f"{ds}.npz"))
        ei = torch.tensor(z["edges"].T, dtype=torch.long)
        ei = remove_self_loops(to_undirected(ei, num_nodes=len(z["node_labels"])))[0]
        return Data(x=torch.tensor(z["node_features"], dtype=torch.float32), edge_index=ei, y=torch.tensor(z["node_labels"], dtype=torch.long))
    return S2b.load(ds)


def budget(r, data):
    return max(int(r * data.num_nodes), int(data.y.max()) + 1)


def build(m, data, few, size, seed, ds, k, dim=None):
    if m == "LAMC":
        return M12.coarsen(data, few, size, seed, **(dict(LAMC, dim=dim) if dim else LAMC))
    if m == "LAGC":
        return LG.coarsen(data, few, size, seed, ds)
    if m in ("K0", "K2"):                      # float32 embedding everywhere (PROTOCOL.md)
        R10.VARIANT[0] = "f32"
        return R8.build(m, data, few, size, seed, ds, k)
    if m == "K0-f32":
        R10.VARIANT[0] = "f32"
        return R8.build("K0", data, few, size, seed, ds, k)
    if m == "K0-f64":
        R10.VARIANT[0] = "orig"
        return R8.build("K0", data, few, size, seed, ds, k)
    return R8.build(m, data, few, size, seed, ds, k)   # full, sgbgc, loukas, LAC, CGC


def jobs_for(ds):
    js = []
    for k in KS:
        js.append((k, None, "full", "gcn"))
        if f"{ds}|{k}" in R8.CGC_HP: js.append((k, None, "CGC", "gcn"))
        for r in SIZES:
            js += [(k, r, m, g) for m in ("LAMC", "K0") for g in ("gcn", "sage")]
            js += [(k, r, m, "gcn") for m in ("K2", "sgbgc", "loukas", "LAC")]
            if ds in LAGC_SETS: js.append((k, r, "LAGC", "gcn"))
    return js


def run_jobs(a, out, jobs_fn, noise=None, dims=None):
    done = set()
    if os.path.exists(out):
        for l in open(out):
            try: r = json.loads(l)
            except json.JSONDecodeError: continue
            done.add((r["dataset"], r["seed"], r["k"], r["size"], r["method"], r["gnn"], r.get("noise"), r.get("dim")))
    for ds in a.datasets:
        base = load(ds)
        for seed in a.seeds:
            data = C.random_split(base, seed)
            for nz in (noise or [None]):
                for job in jobs_fn(ds):
                    k, r, m, gnn = job[:4]; dim = job[4] if len(job) > 4 else None
                    key = (ds, seed, k, r, m, gnn, nz, dim)
                    if key in done: continue
                    few = C.sample_train(data, k, seed)
                    d = R8.noisy(data, few, nz, seed) if nz else data
                    rec = dict(dataset=ds, seed=seed, k=k, size=r, method=m, gnn=gnn, noise=nz, dim=dim)
                    try:
                        t0 = time.perf_counter()
                        x, ei, ew, y, info = build(m, d, few, budget(r, data) if r else None, seed, ds, k, dim)
                        secs = time.perf_counter() - t0
                        tr = info.pop("trainer", "S") if gnn == "gcn" else "S"
                        best = C.fit(gnn, tr, x, ei, ew, y, d, seed)
                        rec.update(test=best["test"], val=best["val"], nodes=int(x.shape[0]), edges=int(ei.shape[1]), labelled=int((y >= 0).sum()),
                                   coarsen_seconds=round(secs, 3), info={kk: v for kk, v in info.items() if kk != "block_weights"})
                    except Exception as e:
                        traceback.print_exc(); rec["error"] = f"{type(e).__name__}: {e}"[:300]
                    with open(out, "a") as f: f.write(json.dumps(rec) + "\n")
                    done.add(key)
                    print(ds, seed, nz, k, r, m, gnn, dim, rec.get("test", rec.get("error")), rec.get("coarsen_seconds"), flush=True)


def _status(field):
    for l in open("/proc/self/status"):
        if l.startswith(field): return int(l.split()[1]) / 1024.0
    return float("nan")


def cost_one(a):
    base = load(a.ds); data = C.random_split(base, a.seed); few = C.sample_train(data, 5, a.seed)
    size = budget(a.size, data)
    import gc; gc.collect()
    open("/proc/self/clear_refs", "w").write("5"); rss0 = _status("VmRSS")
    t0 = time.perf_counter(); x, ei, ew, y, info = build(a.method, data, few, size, a.seed, a.ds, 5); secs = time.perf_counter() - t0
    print(json.dumps(dict(dataset=a.ds, seed=a.seed, size=a.size, method=a.method, seconds=round(secs, 3),
                          peak_extra_mb=round(_status("VmHWM") - rss0, 1), base_rss_mb=round(rss0, 1), nodes=int(x.shape[0]))))


def cost_mode(a):
    out = os.path.join(H, "results", "cost.jsonl"); done = set()
    if os.path.exists(out):
        for l in open(out):
            r = json.loads(l); done.add((r["dataset"], r["seed"], r["size"], r["method"]))
    plan = []
    for ds in a.datasets:
        for seed in (110, 111, 112):
            for size in SIZES:
                for m in ["K0-f32", "LAMC", "LAC", "sgbgc", "loukas"] + (["LAGC"] if ds in LAGC_SETS else []):
                    plan.append((ds, seed, size, m))
    if "pubmed" in a.datasets: plan.append(("pubmed", 110, 0.02, "LAGC"))      # one feasibility measurement (PROTOCOL.md)
    for ds, seed, size, m in plan:
        if (ds, seed, size, m) in done: continue
        tmo = 1800 if m == "LAGC" else 3600
        try:
            p = subprocess.run([sys.executable, __file__, "cost_one", "--ds", ds, "--seed", str(seed), "--size", str(size), "--method", m],
                               capture_output=True, text=True, env=dict(os.environ), timeout=tmo)
            line = [l for l in p.stdout.splitlines() if l.startswith("{")]
            rec = json.loads(line[-1]) if line else dict(dataset=ds, seed=seed, size=size, method=m, error=(p.stderr.strip().splitlines() or ["?"])[-1][:300], returncode=p.returncode)
        except subprocess.TimeoutExpired:
            rec = dict(dataset=ds, seed=seed, size=size, method=m, error=f"timeout after {tmo} s")
        with open(out, "a") as f: f.write(json.dumps(rec) + "\n")
        print(rec, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("mode"); ap.add_argument("--datasets", nargs="+", default=DATASETS)
    ap.add_argument("--seeds", nargs="+", type=int, default=SEEDS)
    ap.add_argument("--ds"); ap.add_argument("--seed", type=int); ap.add_argument("--size", type=float); ap.add_argument("--method")
    a = ap.parse_args(); torch.set_num_threads(int(os.environ.get("THREADS", "1")))
    os.makedirs(os.path.join(H, "results"), exist_ok=True)
    if a.mode == "main":
        run_jobs(a, os.path.join(H, "results", "main.jsonl"), jobs_for)
    elif a.mode == "noise":
        run_jobs(a, os.path.join(H, "results", "noise.jsonl"),
                 lambda ds: [(20, 0.02, m, g) for m in ("LAMC", "K0", "LAC") for g in ("gcn", "sage")], noise=["label", "edge"])
    elif a.mode == "dsens":
        run_jobs(a, os.path.join(H, "results", "dsens.jsonl"),
                 lambda ds: [(5, r, "LAMC", "gcn", dm) for r in SIZES for dm in (32, 64, 128)])
    elif a.mode == "cost":
        cost_mode(a)
    elif a.mode == "cost_one":
        cost_one(a)
