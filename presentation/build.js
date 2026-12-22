const pptxgen = require("pptxgenjs");
let applyTheme = async () => {}; // optional: writes the palette into the theme; the slides build without it

// Same palette as the team's earlier decks: navy dominant, teal = ours / good, coral = loss / warning
const H = { navy: "1F3A5F", slate: "51606F", grey: "9AA5B1", tint: "EEF2F6", teal: "2A7F7A", coral: "C0504D", ink: "1E2833", line: "D6DEE6", pale: "C9D3DD" };
const THEME = {
  name: "Team08 Journal",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: { dk1: H.ink, lt1: "FFFFFF", dk2: H.navy, lt2: H.tint, accent1: H.navy, accent2: H.teal, accent3: H.coral, accent4: H.slate, accent5: H.grey, accent6: "7A8794", hlink: H.navy, folHlink: H.slate },
};
const OUT = "Team08_Final_Presentation.pptx";

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title = "LAMC: Label-Anchored Multi-View Coarsening";
pres.author = "Shambhavi Srivastava, Emmanuel Siyauya";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

pres.defineSlideMaster({ title: "TITLE", background: { color: C.background1 }, objects: [], placeholders: [] });
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: [{ text: { text: "Team 08  ·  LAMC: graph coarsening with very few labels", options: { x: 0.5, y: 5.22, w: 6, h: 0.28, fontSize: 10, color: C.accent6, isTextBox: true } } }],
  slideNumber: { x: 9.0, y: 5.22, w: 0.5, h: 0.28, fontSize: 10, color: C.accent6, align: "right" },
  placeholders: [{ placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.55, fontSize: 24, bold: true, color: C.text2, valign: "middle", margin: 0 }, text: "" } }],
});

const sections = ["Introduction", "Method", "Results", "Conclusion"];
let curSec = null;
const newSlide = (sec, master = "CONTENT") => {
  if (sec !== curSec) { pres.addSection({ title: sec }); curSec = sec; }
  return pres.addSlide({ masterName: master, sectionTitle: sec });
};
const T = (s, title, sub) => {
  s.addText(title, { placeholder: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.55, fontSize: 24, bold: true, color: C.text2, fontFace: "Cambria", valign: "middle", margin: 0 });
  if (sub) s.addText(sub, { x: 0.5, y: 0.85, w: 9.0, h: 0.35, fontSize: 14, italic: true, color: C.accent4, margin: 0, isTextBox: true, valign: "middle" });
};
const card = (s, x, y, w, h, name, fill) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.06, fill: { color: fill || C.background2 }, line: { color: fill || C.background2 }, objectName: name });
const txt = (s, t, o) => s.addText(t, Object.assign({ fontSize: 13, color: C.text1, margin: 0, isTextBox: true, valign: "top" }, o));
const big = (s, t, x, y, w, color, size = 26, h = 0.5) => txt(s, t, { x, y, w, h, fontSize: size, bold: true, fontFace: "Cambria", color: color || C.text2, valign: "bottom" });
const badge = (s, n, x, y, color, name) => {
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.42, h: 0.42, fill: { color: color || C.accent1 }, line: { color: color || C.accent1 }, objectName: name + " badge" });
  txt(s, String(n), { x, y, w: 0.42, h: 0.42, fontSize: 15, bold: true, color: C.background1, align: "center", valign: "middle", objectName: name + " number" });
};
const line = (s, x1, y1, x2, y2, color, width, name) => s.addShape(pres.shapes.LINE, {
  x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1) || 0.001, h: Math.abs(y2 - y1) || 0.001,
  flipH: (x2 - x1) * (y2 - y1) < 0, line: { color, width }, objectName: name,
});

// ================= 1. Title
let s = newSlide(sections[0], "TITLE");
s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 5.625, fill: { color: C.text2 }, line: { color: C.text2 }, objectName: "title background" });
txt(s, "LAMC", { x: 0.6, y: 0.75, w: 5.6, h: 0.75, fontSize: 44, bold: true, fontFace: "Cambria", color: C.background1, valign: "bottom" });
txt(s, "Label-Anchored Multi-View Coarsening", { x: 0.6, y: 1.5, w: 5.8, h: 0.5, fontSize: 22, fontFace: "Cambria", color: C.background1, valign: "top" });
txt(s, "Scalable GNN training on every kind of graph with very few labels", { x: 0.6, y: 2.1, w: 5.6, h: 0.65, fontSize: 15, italic: true, color: "CFE3E6" });
txt(s, "Team 8  ·  Shambhavi Srivastava, Emmanuel Siyauya", { x: 0.6, y: 3.45, w: 5.8, h: 0.35, fontSize: 15, color: C.background1 });
txt(s, "Supervisor: Manoj Kumar  ·  IIT Madras Zanzibar  ·  24 December 2026", { x: 0.6, y: 3.85, w: 5.9, h: 0.35, fontSize: 12, color: "B8C4D0" });
// diagram: a large graph with three labelled nodes -> a small graph
const nodes = [[6.85, 1.45], [7.45, 1.2], [7.25, 1.95], [6.7, 2.35], [7.8, 2.5], [7.05, 2.95], [7.7, 3.25], [6.7, 3.45]];
const edges = [[0, 1], [0, 2], [1, 2], [2, 3], [2, 4], [3, 5], [4, 5], [4, 6], [5, 7], [5, 6], [3, 7]];
edges.forEach(([a, b], i) => line(s, nodes[a][0] + 0.09, nodes[a][1] + 0.09, nodes[b][0] + 0.09, nodes[b][1] + 0.09, "5E7590", 1.25, "edge " + i));
const lab = { 1: "8FB4D9", 4: "5FC1B8", 7: "E58A86" };
nodes.forEach(([x, y], i) => s.addShape(pres.shapes.OVAL, { x, y, w: 0.18, h: 0.18, fill: { color: lab[i] || H.navy }, line: { color: lab[i] || "B8C4D0", width: 1.25 }, objectName: "node " + i }));
s.addShape(pres.shapes.RIGHT_ARROW, { x: 8.1, y: 2.23, w: 0.45, h: 0.3, fill: { color: "B8C4D0" }, line: { color: "B8C4D0" }, objectName: "arrow" });
const sup = [[8.8, 1.65, "8FB4D9"], [9.1, 2.5, "5FC1B8"], [8.7, 3.15, "E58A86"]];
[[0, 1], [1, 2], [0, 2]].forEach(([a, b], i) => line(s, sup[a][0] + 0.17, sup[a][1] + 0.17, sup[b][0] + 0.17, sup[b][1] + 0.17, "5E7590", 2, "super edge " + i));
sup.forEach(([x, y, c], i) => s.addShape(pres.shapes.OVAL, { x, y, w: 0.34, h: 0.34, fill: { color: c }, line: { color: c, width: 1.5 }, objectName: "super node " + i }));
txt(s, "Large graph, few labels", { x: 6.4, y: 3.8, w: 1.8, h: 0.3, fontSize: 11, color: "B8C4D0", align: "center" });
txt(s, "Small graph", { x: 8.4, y: 3.8, w: 1.15, h: 0.3, fontSize: 11, color: "B8C4D0", align: "center" });
s.addNotes("Good afternoon. We are Team 8. Our project is about shrinking a large graph into a small one so that a graph neural network trains quickly, when only a few nodes have labels. Our final method is LAMC, Label-Anchored Multi-View Coarsening. In earlier presentations we called it M11; following your feedback, every method now has a descriptive name.");

// ================= 2. Problem
s = newSlide(sections[0]);
T(s, "The problem: supervised coarsening assumes many labels", "Graph coarsening: merge nodes into super-nodes, train the GNN on the small graph, apply it to the full graph");
const stats = [
  ["~80%", "of nodes labelled", "SGBGC (AAAI-25) coarsens with the labels of training and validation nodes", H.coral],
  ["~100%", "of nodes labelled", "LAGC (UAI-24): its released code, through an indexing error, uses almost every label", H.coral],
  ["1–20", "labels per class", "The realistic semi-supervised regime, and the one we study", H.teal],
];
stats.forEach(([n, u, d, col], i) => {
  const x = 0.5 + i * 3.05;
  card(s, x, 1.4, 2.85, 2.0, "stat card " + (i + 1));
  big(s, n, x + 0.2, 1.5, 2.5, col, 34, 0.65);
  txt(s, u, { x: x + 0.2, y: 2.18, w: 2.5, h: 0.3, fontSize: 13, bold: true, color: C.text2 });
  txt(s, d, { x: x + 0.2, y: 2.5, w: 2.5, h: 0.85, fontSize: 12 });
});
s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 3.65, w: 0.08, h: 1.3, fill: { color: C.accent2 }, line: { color: C.accent2 }, objectName: "question marker" });
txt(s, "Our question", { x: 0.75, y: 3.65, w: 8.5, h: 0.3, fontSize: 13, bold: true, color: C.accent2 });
txt(s, "Can a few labels make coarsening better than the best label-free method, on sparse, dense, homophilous and heterophilous graphs alike, at a cost no higher than coarsening without labels?", { x: 0.75, y: 3.97, w: 8.7, h: 0.95, fontSize: 16, fontFace: "Cambria", color: C.text2 });
s.addNotes("Coarsening merges nodes into super-nodes, trains the GNN on the small graph and applies it to the full graph. The recent supervised methods assume many labels: SGBGC uses about 80 percent of the nodes' labels, and LAGC's released code, because of an indexing error, uses almost all of them. Real graphs usually have one to twenty labels per class. So our question: can a few labels still make coarsening better than the best label-free method, on every type of graph, and cheaply?");

// ================= 3. Journey
s = newSlide(sections[0]);
T(s, "How we got here: twelve stages", "Every test stage had a written protocol before any result; design used development seeds only");
const steps = [
  ["Stage 1", "Reproduce SGBGC", "Holds only with ~80% labels"],
  ["Stages 2–7", "Simple label ideas", "Do not reliably beat label-free SmoothKM"],
  ["Stage 8", "AnchorKM", "+9 to +16 on dense graphs"],
  ["Stage 10", "Homophilous test", "AnchorKM fails: anchor collapse"],
  ["Stage 11", "LAMC", "Fixes the cause; all graph types"],
  ["Stage 12", "Confirmation", "Fresh seeds, 12 graphs, 7,200 runs"],
];
const tx0 = 0.5, tw = 9.0, ty = 1.95, gap = tw / steps.length;
line(s, tx0 + gap / 2, ty + 0.21, tx0 + tw - gap / 2, ty + 0.21, H.pale, 2, "timeline");
steps.forEach(([st, name, res], i) => {
  const cx = tx0 + gap * i + gap / 2;
  const col = i >= 4 ? C.accent2 : (i === 3 ? C.accent3 : C.accent1);
  badge(s, i + 1, cx - 0.21, ty, col, "milestone " + (i + 1));
  txt(s, st, { x: cx - gap / 2 + 0.03, y: 1.45, w: gap - 0.06, h: 0.3, fontSize: 11, color: C.accent4, align: "center" });
  txt(s, name, { x: cx - gap / 2 + 0.03, y: 2.55, w: gap - 0.06, h: 0.35, fontSize: 13, bold: true, color: C.text2, align: "center" });
  txt(s, res, { x: cx - gap / 2 + 0.06, y: 2.9, w: gap - 0.12, h: 0.7, fontSize: 11, align: "center" });
});
card(s, 0.5, 3.85, 9.0, 1.15, "names card");
txt(s, "Names, after your feedback that they should be meaningful", { x: 0.7, y: 3.93, w: 8.6, h: 0.3, fontSize: 12, bold: true, color: C.text2 });
txt(s, [
  { text: "LAMC", options: { bold: true, color: H.teal } }, { text: " = Label-Anchored Multi-View Coarsening (was M11)      " },
  { text: "AnchorKM", options: { bold: true } }, { text: " = label-anchored k-means, our first method (was LAC)", options: { breakLine: true } },
  { text: "SmoothKM", options: { bold: true } }, { text: " = k-means on smoothed features, best label-free method (was K0)      " },
  { text: "SmoothKM+LP", options: { bold: true } }, { text: " = with label propagation (was K2)" },
], { x: 0.7, y: 4.25, w: 8.7, h: 0.7, fontSize: 11.5 });
s.addNotes("The method came out of twelve stages. We reproduced SGBGC and found it needs about 80 percent of labels. Simple label ideas did not reliably beat SmoothKM, plain k-means on smoothed features, which we call the best label-free method. Our first method, AnchorKM, gained 9 to 16 points on dense graphs. You asked about homophilous graphs: there it failed, and we found why, anchor collapse. LAMC fixes that, and Stage 12 confirmed it on fresh seeds. The box shows the new names: LAMC was M11, AnchorKM was LAC, SmoothKM was K0.");

// ================= 4. Method
s = newSlide(sections[1]);
T(s, "LAMC in four steps", "Training-free and tuning-free: linear algebra plus k-means, the same settings on every graph");
const ms = [
  ["Four views", "Own features X, one- and two-hop averages SX, S²X, and high-pass (I−S)X", "Randomized SVD by sparse products only: the big smoothed matrix is never built"],
  ["Label-chosen weights", "Score each view: hide each labelled node, classify it by nearest class mean", "Roman-empire: own features get 0.55; Cora: two-hop view gets 0.5"],
  ["Anchored k-means", "Labelled nodes are fixed centres that may use the whole budget", "No super-node mixes two classes; every label stays a training example"],
  ["Coarse graph", "Super-edges PᵀAP, keep each node's 10 strongest; features = member mean", "GNN trains on labelled super-nodes, tested on the full graph"],
];
const cw = 2.1, cg = 0.2;
ms.forEach(([name, what, why], i) => {
  const x = 0.5 + i * (cw + cg);
  card(s, x, 1.45, cw, 3.05, "step card " + (i + 1));
  badge(s, i + 1, x + 0.15, 1.58, C.accent1, "step " + (i + 1));
  txt(s, name, { x: x + 0.65, y: 1.58, w: cw - 0.75, h: 0.42, fontSize: 13.5, bold: true, color: C.text2, valign: "middle" });
  txt(s, what, { x: x + 0.15, y: 2.15, w: cw - 0.3, h: 1.15, fontSize: 12 });
  s.addShape(pres.shapes.LINE, { x: x + 0.15, y: 3.35, w: cw - 0.3, h: 0, line: { color: H.line, width: 1 }, objectName: "divider " + (i + 1) });
  txt(s, why, { x: x + 0.15, y: 3.45, w: cw - 0.3, h: 1.0, fontSize: 11, italic: true, color: C.accent4 });
  if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + cw + 0.02, y: 2.85, w: 0.16, h: 0.22, fill: { color: H.grey }, line: { color: H.grey }, objectName: "arrow " + (i + 1) });
});
txt(s, [
  { text: "Why four views: ", options: { bold: true, color: H.navy } },
  { text: "smoothing helps when neighbours share a class (homophily) and blurs classes when they differ (heterophily). The labels pick the mix for each graph." },
], { x: 0.5, y: 4.62, w: 9.0, h: 0.5, fontSize: 12 });
s.addNotes("LAMC has four steps. First, four views of every node: its own features, the average over one and two hops, and a high-pass view, how the node differs from its neighbours. We compute them with a randomized SVD that only multiplies sparse matrices, so the big smoothed matrix is never built. Second, the few labels choose the weight of each view: we hide each labelled node and check whether its view classifies it correctly. On heterophilous Roman-empire the own-feature view wins; on Cora the two-hop view. Third, k-means with the labelled nodes as fixed centres that may use the whole budget, so no super-node mixes two classes and every label stays a training example. Fourth, we build the small graph and train the GNN on it.");

// ================= 5. Theory
s = newSlide(sections[1]);
T(s, "Theory: what we can prove", "n nodes, m edges, F features, d = 64 dimensions, q = 4 power iterations, k super-nodes, ℓ labels");
const props = [
  ["Exact without the big matrix", "The matrix-free randomized SVD returns exactly what the explicit one would, using memory O((n+F)·d) instead of the n×F smoothed matrix.", "Proposition 1"],
  ["Linear cost", "Time O(q·d·(nnz(X)+m)), memory O((n+F)·d + m + nnz(X)). SmoothKM needs Θ(n·F) memory, which is why it runs out on large wide-feature graphs.", "Proposition 2"],
  ["Every label is used", "Anchored super-nodes are class-pure, and the GNN gets min(ℓ, k) training examples. AnchorKM's half-budget rule provably collapses to one per class.", "Proposition 3"],
];
props.forEach(([h, b, tag], i) => {
  const x = 0.5 + i * 3.05;
  card(s, x, 1.45, 2.85, 2.2, "proposition card " + (i + 1));
  txt(s, tag, { x: x + 0.2, y: 1.55, w: 2.5, h: 0.28, fontSize: 11, color: C.accent2, bold: true });
  txt(s, h, { x: x + 0.2, y: 1.83, w: 2.5, h: 0.35, fontSize: 14, bold: true, color: C.text2 });
  txt(s, b, { x: x + 0.2, y: 2.22, w: 2.5, h: 1.4, fontSize: 11.5 });
});
// collapse example
card(s, 0.5, 3.85, 9.0, 1.15, "collapse example card");
txt(s, "Example: Cora at 0.5% of nodes (13 super-nodes, 7 classes, 35 labels)", { x: 0.7, y: 3.93, w: 8.6, h: 0.3, fontSize: 12, bold: true, color: C.text2 });
const ex = [["AnchorKM", "7", "training examples (one per class)", H.coral], ["SmoothKM", "9–12", "training examples (by chance)", H.slate], ["LAMC", "13", "training examples (every slot)", H.teal]];
ex.forEach(([m, n, d, col], i) => {
  const x = 0.7 + i * 2.95;
  big(s, n, x, 4.22, 0.8, col, 24, 0.55);
  txt(s, [{ text: m, options: { bold: true, breakLine: true } }, { text: d }], { x: x + 0.85, y: 4.27, w: 2.0, h: 0.6, fontSize: 11 });
});
s.addNotes("Three results we prove. One: computing the smoothed views without building the big matrix gives exactly the same answer as building it, with memory linear in the graph size. Two: total time and memory are linear in edges and non-zero features; SmoothKM needs n times F memory, which is why it runs out on large wide-feature graphs. Three: anchors make super-nodes class-pure and give the GNN as many training examples as the budget allows. AnchorKM's half-budget rule collapses: on Cora at 0.5 percent it keeps only 7 training examples, LAMC keeps 13. That is exactly the failure we measured in Stage 10.");

// ================= 6. Setup
s = newSlide(sections[2]);
T(s, "Confirmatory test, pre-registered", "Protocol, hypotheses and decision rule committed before any run; fresh seeds 110–119");
card(s, 0.5, 1.4, 4.35, 3.6, "setup card");
txt(s, "Setup", { x: 0.7, y: 1.5, w: 4.0, h: 0.32, fontSize: 14, bold: true, color: C.text2 });
txt(s, [
  { text: "12 datasets: ", options: { bold: true, bullet: true } }, { text: "3 citation, 2 co-author, 2 co-purchase, WikiCS, 4 heterophilous", options: { breakLine: true } },
  { text: "Small graph: ", options: { bold: true, bullet: true } }, { text: "2% and 0.5% of the nodes", options: { breakLine: true } },
  { text: "Labels: ", options: { bold: true, bullet: true } }, { text: "1, 5 and 20 per class", options: { breakLine: true } },
  { text: "GNNs: ", options: { bold: true, bullet: true } }, { text: "GCN and GraphSAGE, same trainer for all", options: { breakLine: true } },
  { text: "7,200 training runs, ", options: { bold: true, bullet: true } }, { text: "10 paired seeds, 95% confidence intervals", options: { breakLine: true } },
  { text: "Compared with: ", options: { bold: true, bullet: true } }, { text: "SmoothKM, SmoothKM+LP, Loukas, SGBGC, CGC, LAGC, AnchorKM, full graph" },
], { x: 0.7, y: 1.88, w: 4.0, h: 3.05, fontSize: 12, paraSpaceAfter: 5 });
card(s, 5.1, 1.4, 4.4, 3.6, "rule card");
txt(s, "Decision rule, fixed in advance", { x: 5.3, y: 1.5, w: 4.0, h: 0.32, fontSize: 14, bold: true, color: C.text2 });
txt(s, "Counted on the 9 informative datasets (where the full-graph GCN beats majority guessing by 10+ points)", { x: 5.3, y: 1.85, w: 4.0, h: 0.55, fontSize: 11, italic: true, color: C.accent4 });
badge(s, "1", 5.3, 2.5, C.accent1, "H1");
txt(s, [{ text: "Never meaningfully worse", options: { bold: true, breakLine: true } }, { text: "than SmoothKM: CI lower bound above −1 on every dataset" }], { x: 5.85, y: 2.47, w: 3.5, h: 0.75, fontSize: 12 });
badge(s, "2", 5.3, 3.35, C.accent1, "H2");
txt(s, [{ text: "Better on most", options: { bold: true, breakLine: true } }, { text: "CI above 0 on at least 70% (7 of 9)" }], { x: 5.85, y: 3.32, w: 3.5, h: 0.75, fontSize: 12 });
txt(s, "Supported only if both hold. Also tested: existing methods, noise, cost, embedding size.", { x: 5.3, y: 4.25, w: 4.0, h: 0.6, fontSize: 11.5, color: C.text2 });
s.addNotes("The final test was pre-registered: protocol, hypotheses and decision rule were committed before any run, on fresh seeds. Twelve datasets of every type, two sizes, one to twenty labels per class, two GNNs, 7,200 runs in total, against seven methods and the full graph. The rule: on the nine informative datasets, LAMC must never be meaningfully worse than SmoothKM, and must be significantly better on at least seven of the nine.");

// ================= 7. Main result
s = newSlide(sections[2]);
T(s, "Main result: ahead on every informative graph", "LAMC − SmoothKM, accuracy points; mean over sizes, labels and GNNs; 95% CI over 10 paired seeds");
const R = [["Amazon-Photo", 12.09, 2.58], ["Amazon-Computers", 10.38, 2.92], ["Roman-empire", 8.13, 0.76], ["WikiCS", 7.06, 1.87], ["Coauthor-CS", 4.83, 1.15], ["Citeseer", 1.90, 1.93], ["Cora", 1.06, 2.00], ["Coauthor-Physics", 0.48, 0.89], ["PubMed", 0.12, 1.27]];
const px0 = 2.3, pxw = 3.6, vmin = -2, vmax = 16, sc = pxw / (vmax - vmin), X = (v) => px0 + (v - vmin) * sc;
const ry0 = 1.42, rh = 0.38;
// axis and gridlines
[0, 5, 10, 15].forEach((v) => {
  line(s, X(v), ry0 - 0.05, X(v), ry0 + rh * R.length, v === 0 ? H.slate : "E4E9EE", v === 0 ? 1 : 0.5, "grid " + v);
  txt(s, (v > 0 ? "+" : "") + v, { x: X(v) - 0.25, y: ry0 + rh * R.length + 0.02, w: 0.5, h: 0.22, fontSize: 10, color: C.accent4, align: "center" });
});
s.addShape(pres.shapes.LINE, { x: X(-1), y: ry0 - 0.05, w: 0.001, h: rh * R.length + 0.05, line: { color: H.coral, width: 1.25, dashType: "dash" }, objectName: "margin -1" });
R.forEach(([n, m, h], i) => {
  const y = ry0 + i * rh, sig = m - h > 0, col = sig ? H.teal : H.grey;
  txt(s, n, { x: 0.5, y, w: 1.75, h: rh, fontSize: 11.5, align: "right", valign: "middle" });
  s.addShape(pres.shapes.RECTANGLE, { x: X(0), y: y + 0.09, w: (m) * sc, h: rh - 0.18, fill: { color: col }, line: { color: col }, objectName: "bar " + n });
  line(s, X(m - h), y + rh / 2, X(m + h), y + rh / 2, H.ink, 1, "ci " + n);
  txt(s, (m >= 0 ? "+" : "") + m.toFixed(1), { x: X(m + h) + 0.05, y, w: 0.55, h: rh, fontSize: 11, bold: sig, color: C.text1, valign: "middle" });
});
txt(s, "Teal: CI above 0.  Dashed red line: the −1 margin.", { x: 0.5, y: 5.0, w: 5.5, h: 0.22, fontSize: 10, italic: true, color: C.accent4 });
// right: numbers + verdict
const kp = [["9 / 9", "ahead of SmoothKM", H.teal], ["5 / 9", "significantly ahead", H.teal], ["0", "significantly worse", H.navy]];
kp.forEach(([n, d, col], i) => {
  big(s, n, 6.55 + i * 1.0, 1.3, 1.0, col, 22, 0.45);
  txt(s, d, { x: 6.55 + i * 1.0, y: 1.78, w: 0.95, h: 0.5, fontSize: 10.5 });
});
card(s, 6.5, 2.45, 3.0, 2.5, "verdict card");
txt(s, "Pre-registered verdict: not supported", { x: 6.65, y: 2.55, w: 2.75, h: 0.5, fontSize: 13, bold: true, color: H.coral });
txt(s, [
  { text: "PubMed's CI reaches −1.15 (rule: above −1)", options: { bullet: true, breakLine: true } },
  { text: "5 significant gains; 7 needed", options: { bullet: true, breakLine: true } },
  { text: "We kept the rule as registered. The evidence supports: a safe replacement everywhere, a big gain on dense and heterophilous graphs.", options: { bullet: true } },
], { x: 6.65, y: 3.05, w: 2.75, h: 1.85, fontSize: 11, paraSpaceAfter: 4 });
s.addNotes("This is the main result. LAMC is ahead of SmoothKM on all nine informative datasets, significantly on five, by up to 12 points on Amazon-Photo and 8 on heterophilous Roman-empire, and significantly worse on none. On the citation graphs the gains are small, because SmoothKM is already close to the full graph there. By our own strict rule the verdict is not supported: PubMed's interval dips to minus 1.15, just past our minus 1 margin, and we have five significant gains where seven were required. We report that honestly rather than changing the rule afterwards.");

// ================= 8. Existing methods + noise
s = newSlide(sections[2]);
T(s, "Against existing methods, and under noise", "GCN; informative datasets; significant = 95% CI excludes 0");
card(s, 0.5, 1.4, 4.65, 3.6, "baselines card");
txt(s, "LAMC vs each method", { x: 0.7, y: 1.5, w: 4.3, h: 0.32, fontSize: 14, bold: true, color: C.text2 });
const hdr = { bold: true, color: H.slate, fontSize: 10.5 };
const bt = [
  [{ text: "Method", options: hdr }, { text: "LAMC better", options: hdr }, { text: "LAMC worse", options: hdr }],
  ["LAGC (UAI-24)", "2 / 2  (+14 to +31)", "0"],
  ["Loukas", "9 / 9", "0"],
  ["SGBGC (AAAI-25)", "7 / 9", "1  (Roman −0.9)"],
  ["CGC (WWW-25)", "3 / 7", "1  (Cora −2.7)"],
  ["SmoothKM+LP", "4 / 9", "0"],
  ["AnchorKM (ours)", "2 / 9", "1  (WikiCS −2.4)"],
];
s.addTable(bt, { x: 0.7, y: 1.9, w: 4.25, colW: [1.45, 1.55, 1.25], fontSize: 11, color: H.ink, fontFace: "Calibri", border: { type: "solid", pt: 0.5, color: H.line }, rowH: 0.36, valign: "middle", objectName: "baselines table" });
txt(s, "LAGC's dense n×n matrices limit it to small graphs (4.3 GB on PubMed).", { x: 0.7, y: 4.55, w: 4.3, h: 0.4, fontSize: 10.5, italic: true, color: C.accent4 });
card(s, 5.35, 1.4, 4.15, 3.6, "noise card");
txt(s, "20% noise: LAMC − SmoothKM", { x: 5.55, y: 1.5, w: 3.8, h: 0.32, fontSize: 14, bold: true, color: C.text2 });
const nt = [
  [{ text: "Dataset", options: hdr }, { text: "Labels flipped", options: hdr }, { text: "Edges added", options: hdr }],
  ["Cora", "+0.5", "+3.8"], ["Amazon-Photo", "+15.5", "+13.8"], ["WikiCS", "+6.3", "+2.5"], ["Roman-empire", "+7.3", "+10.1"],
];
s.addTable(nt, { x: 5.55, y: 1.9, w: 3.75, colW: [1.45, 1.2, 1.1], fontSize: 11.5, color: H.ink, fontFace: "Calibri", border: { type: "solid", pt: 0.5, color: H.line }, rowH: 0.36, valign: "middle", objectName: "noise table" });
txt(s, "Ahead on average in all eight noisy settings; Cora's interval is wide (±3.4), so the noise rule did not pass.", { x: 5.55, y: 3.85, w: 3.75, h: 0.9, fontSize: 11.5 });
s.addNotes("Against existing methods: LAMC is better than LAGC by 14 to 31 points on the two graphs where LAGC fits in memory, better than Loukas on all nine, and better than SGBGC on seven, which beats us slightly on Roman-empire. CGC, a condensation method, is better on Cora. SmoothKM with label propagation wins on four and is never significantly better than us. Under twenty percent wrong labels or added edges, LAMC stays ahead on average in all eight settings, though Cora's interval is too wide to pass our noise rule.");

// ================= 9. Cost
s = newSlide(sections[2]);
T(s, "Cost: light on large graphs, slower on small dense ones", "Each run in a fresh process, one thread; median over 3 seeds × 2 sizes, 5 labels per class");
s.addChart(pres.charts.BAR, [
  { name: "SmoothKM", labels: ["Coauthor-CS", "Coauthor-Physics"], values: [985, 2279] },
  { name: "LAMC", labels: ["Coauthor-CS", "Coauthor-Physics"], values: [230, 423] },
], Object.assign({
  x: 0.5, y: 1.35, w: 4.6, h: 3.65, barDir: "col", barGapWidthPct: 60,
  chartColors: [H.grey, H.teal], showLegend: true, legendPos: "b", legendFontSize: 11, legendColor: H.ink, legendFontFace: "+mn-lt",
  title: "Peak extra memory (MB)", showTitle: true, titleFontSize: 12, titleColor: H.ink, titleFontFace: "+mn-lt",
  catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 11, valAxisLabelFontSize: 10, catAxisLabelColor: H.ink, valAxisLabelColor: H.slate,
  valGridLine: { color: "E4E9EE", size: 0.5 }, catGridLine: { style: "none" },
  showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 11, dataLabelColor: H.ink, dataLabelFormatCode: "#,##0",
  objectName: "memory chart",
}));
big(s, "4–5× less memory", 5.4, 1.35, 4.1, H.teal, 20, 0.45);
txt(s, "on the large wide-feature graphs, and faster too: CS 6.5 s vs 9.0 s, Physics 21.3 s vs 29.8 s. SmoothKM builds an n×F dense matrix; LAMC never does.", { x: 5.4, y: 1.85, w: 4.1, h: 0.95, fontSize: 12 });
big(s, "Up to 4.8× slower", 5.4, 2.85, 4.1, H.coral, 20, 0.45);
txt(s, "where features are few and dense (Amazon-Photo 3.2 s vs 0.66 s): four views cost more than one small matrix. Still seconds, and faster than Loukas on all 12 graphs.", { x: 5.4, y: 3.35, w: 4.1, h: 0.95, fontSize: 12 });
txt(s, "Speed fix since last time: Cholesky-QR inside the SVD, 15–22% faster with an identical result.", { x: 5.4, y: 4.4, w: 4.1, h: 0.6, fontSize: 11, italic: true, color: C.accent4 });
s.addNotes("Cost. On the large wide-feature co-author graphs LAMC needs four to five times less memory than SmoothKM, and it is faster too, because SmoothKM builds a dense n by F matrix and LAMC never does. The trade-off: on graphs with few, dense features, SmoothKM's matrix is already small, so LAMC's four views make it up to 4.8 times slower, still a few seconds, and faster than Loukas everywhere. Since last time we sped up the SVD by 15 to 22 percent with an identical result, but that does not close this gap.");

// ================= 10. Conclusion
s = newSlide(sections[3]);
T(s, "Conclusions", "What a few labels can and cannot do for graph coarsening");
const cols = [
  ["What we showed", H.teal, [
    "Few labels help when they keep super-nodes class-pure and choose the right feature view",
    "LAMC: ahead of the best label-free method on all 9 informative graphs, never significantly worse",
    "+5 to +12 points on dense and heterophilous graphs; 4–5× less memory on large ones",
  ]],
  ["Limitations", H.coral, [
    "Pre-registered verdict not supported: small gains on citation graphs, PubMed margin",
    "Slower on graphs with few dense features",
    "Largest graph 34,493 nodes; raw files of Stages 10–11 lost (Stage 12 regenerates every number)",
  ]],
  ["Next", H.navy, [
    "Million-node graphs (OGB)",
    "A cheaper path when features are few and dense (direct PCA)",
    "Skip views the labels give near-zero weight, to cut cost",
    "Code, protocols and all 7,200 runs are in the submission folder and on GitHub",
  ]],
];
cols.forEach(([h, col, items], i) => {
  const x = 0.5 + i * 3.05;
  card(s, x, 1.4, 2.85, 3.3, "conclusion card " + (i + 1));
  s.addShape(pres.shapes.RECTANGLE, { x, y: 1.4, w: 2.85, h: 0.07, fill: { color: col }, line: { color: col }, objectName: "card top " + (i + 1) });
  txt(s, h, { x: x + 0.2, y: 1.6, w: 2.5, h: 0.35, fontSize: 15, bold: true, color: C.text2 });
  txt(s, items.map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < items.length - 1 } })), { x: x + 0.2, y: 2.05, w: 2.5, h: 2.55, fontSize: 12, paraSpaceAfter: 6 });
});
txt(s, "Thank you. Questions?", { x: 0.5, y: 4.8, w: 9.0, h: 0.35, fontSize: 16, bold: true, fontFace: "Cambria", color: C.text2, align: "center" });
s.addNotes("To conclude. A few labels do help coarsening, but only when they keep super-nodes class-pure and pick the right view of the features. LAMC is ahead of the best label-free method on every informative graph and never significantly worse, with gains of 5 to 12 points on dense and heterophilous graphs and four to five times less memory on large ones. The limitations: our strict rule was not met because of small gains on citation graphs, it is slower on graphs with few dense features, and we did not reach million-node graphs. Everything, including all 7,200 runs, is in our submission. Thank you.");

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("done");
})();
