import json,collections,numpy as np,sys
R=[json.loads(l) for l in open("dev/dev.jsonl")]
a=collections.defaultdict(dict); t=collections.defaultdict(list)
for r in R: a[(r["dataset"],r["k"],r["size"],r["method"])][r["seed"]]=100*r["test"]; t[(r["dataset"],r["method"])].append(r["secs"])
ms=sys.argv[1:] or ["M11","F1","F2","S1","S2"]
for d in ["cora","citeseer","photo","roman_empire","cs"]:
    out=[]
    for m in ms:
        diffs=[]
        for k in (1,5):
            for s in (0.02,0.005):
                b=a.get((d,k,s,"K0-f32"),{}); v=a.get((d,k,s,m),{}); sd=set(b)&set(v); diffs+=[v[x]-b[x] for x in sd]
        out.append(f"{m} {np.mean(diffs) if diffs else float('nan'):+.1f}(n={len(diffs)},{np.median(t[(d,m)]) if t[(d,m)] else float('nan'):.2f}s)")
    print(d.ljust(13), " ".join(out))
