import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Arm {
  found: boolean; moves_used: number; passes_used: number; at_cap: boolean; seconds: number; sigma: number[];
  level_a: number; profile: number[]; i3_inverse: number; i3_sigma: number; bound3: number; receipt: string; receipt_sha256: string;
}
interface Pair { n: number; seed: number; log10_ratio: number; arms: { nearpp: Arm; imbalance: Arm } }
interface Data extends StudyData {
  endpoint: { mean_log10_ratio: number; ci95: [number, number]; half_width: number; verdict: string };
  per_order_mean: Record<string, number>;
  cap: number; threshold_log10: number; saved: { n: number; seed: number; arm: "nearpp" | "imbalance" }; pairs: Pair[];
}
type Build = "inverse" | "sigma";
interface Prefs { n: number; seed: number; build: Build }

const PREFS_KEY = "study-012-prefs";
const EXPORT_CLAIMS = ["C1", "C4", "C6", "C9", "C14"];
const SVG = "http://www.w3.org/2000/svg";
const $ = <T extends Element>(sel: string, root: ParentNode = document) => root.querySelector<T>(sel)!;
const status = $<HTMLElement>("#status");
const errorBox = $<HTMLElement>("#error");
const app = $<HTMLElement>("#app");
const fmt = (v: number) => v.toLocaleString("en-US");
const ratio = (v: number) => v.toFixed(3);

function el<K extends keyof SVGElementTagNameMap>(name: K, attrs: Record<string, string | number>, parent?: Element): SVGElementTagNameMap[K] {
  const node = document.createElementNS(SVG, name);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  parent?.appendChild(node);
  return node;
}

function drawSquare(target: HTMLElement, sigma: number[]): void {
  const n = sigma.length;
  const inv = new Array<number>(n);
  sigma.forEach((v, j) => { inv[v] = j; });
  const svg = el("svg", { viewBox: `0 0 ${n} ${n}`, "aria-hidden": "true", class: "square" });
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < n; j++) {
      const s = (i + inv[j]) % n;
      el("rect", s === 0
        ? { x: j, y: i, width: 1, height: 1, class: "cell zero" }
        : { x: j, y: i, width: 1, height: 1, class: "cell", "fill-opacity": (0.06 + 0.5 * (s / (n - 1))).toFixed(3) }, svg);
    }
  }
  target.replaceChildren(svg);
}

function barcodeSummary(arm: Arm): { high: number; low: number; off: number } {
  let high = 0, low = 0, off = 0;
  for (const f of arm.profile) {
    if (f === arm.level_a + 2) high++;
    else if (f === arm.level_a) low++;
    else off++;
  }
  return { high, low, off };
}

function drawBarcode(target: Element, arm: Arm): void {
  const shifts = arm.profile.length;
  const w = 12;
  const svg = el("svg", { viewBox: `0 0 ${shifts * w} 64`, preserveAspectRatio: "none", role: "img", class: "barcode" });
  const s = barcodeSummary(arm);
  const title = el("title", {}, svg);
  title.textContent = `Shift barcode: ${s.high} of ${shifts} shifts at level a + 2, ${s.low} at level a, ${s.off} at neither level`;
  el("line", { x1: 0, x2: shifts * w, y1: 62, y2: 62, class: "base" }, svg);
  arm.profile.forEach((f, k) => {
    const x = k * w + 3;
    if (f === arm.level_a + 2) el("rect", { x, y: 8, width: 6, height: 54, class: "tick high" }, svg);
    else if (f === arm.level_a) el("rect", { x, y: 40, width: 6, height: 22, class: "tick low" }, svg);
    else el("rect", { x, y: 26, width: 6, height: 36, class: "tick off" }, svg);
  });
  target.replaceChildren(svg);
}

function drawChart(target: HTMLElement, data: Data, onPick: (p: Pair) => void): void {
  const W = 760, H = 372, left = 112, right = 16, top = 36;
  const lo = -2.25, hi = 2.75;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  const orders = [...new Set(data.pairs.map((p) => p.n))];
  const rowY = (i: number) => top + 28 + i * 60;
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", class: "ratio-chart" });
  const title = el("title", {}, svg);
  title.textContent = `Dot chart of ${data.pairs.length} paired log10 move ratios by order, with the per-order means and the 95% interval of the endpoint`;
  for (const t of [-2, -1, 0, 1, 2]) {
    el("line", { x1: x(t), x2: x(t), y1: top, y2: H - 44, class: t === 0 ? "zero" : "grid" }, svg);
    const lab = el("text", { x: x(t), y: H - 24, class: "axis", "text-anchor": "middle" }, svg);
    lab.textContent = String(t);
  }
  el("line", { x1: x(data.threshold_log10), x2: x(data.threshold_log10), y1: top, y2: H - 44, class: "threshold" }, svg);
  const tl = el("text", { x: x(data.threshold_log10) + 6, y: top - 8, class: "note" }, svg);
  tl.textContent = "log10 2: imbalance needs twice the moves";
  const axisLabel = el("text", { x: left, y: H - 4, class: "axis" }, svg);
  axisLabel.textContent = "log10 (imbalance moves / near-PP moves)";
  orders.forEach((n, i) => {
    const y = rowY(i);
    const lab = el("text", { x: left - 16, y: y + 5, class: "row", "text-anchor": "end" }, svg);
    lab.textContent = `Order ${n}`;
    const m = data.per_order_mean[String(n)];
    el("line", { x1: x(m), x2: x(m), y1: y - 16, y2: y + 16, class: "mean" }, svg);
    data.pairs.filter((p) => p.n === n).forEach((p, k) => {
      const g = el("g", { class: "dot", "data-n": p.n, "data-seed": p.seed }, svg);
      const cap = p.arms.nearpp.at_cap || p.arms.imbalance.at_cap;
      const c = el("circle", { cx: x(p.log10_ratio), cy: y + (k - 2.5) * 7, r: 6, class: cap ? "ring" : "fill" }, g);
      const t = el("title", {}, c);
      t.textContent = `Order ${p.n}, seed ${p.seed}: log10 ratio ${ratio(p.log10_ratio)}${cap ? ", at least one arm at the move cap" : ""}`;
      g.addEventListener("click", () => onPick(p));
    });
  });
  const y = rowY(orders.length);
  const lab = el("text", { x: left - 16, y: y + 5, class: "row", "text-anchor": "end" }, svg);
  lab.textContent = "Endpoint";
  const [a, b] = data.endpoint.ci95;
  el("line", { x1: x(a), x2: x(b), y1: y, y2: y, class: "ci" }, svg);
  el("circle", { cx: x(data.endpoint.mean_log10_ratio), cy: y, r: 7, class: "endpoint" }, svg);
  const val = el("text", { x: x(b) + 10, y: y - 2, class: "note" }, svg);
  val.textContent = `mean ${ratio(data.endpoint.mean_log10_ratio)}`;
  const val2 = el("text", { x: x(b) + 10, y: y + 15, class: "note" }, svg);
  val2.textContent = `95% interval ${ratio(a)} to ${ratio(b)}`;
  target.replaceChildren(svg);
}

function render(data: Data): void {
  const saved = data.pairs.find((p) => p.n === data.saved.n && p.seed === data.saved.seed)!;
  drawSquare($("#saved-square"), saved.arms[data.saved.arm].sigma);
  drawBarcode($("#saved-barcode"), saved.arms[data.saved.arm]);

  const orders = [...new Set(data.pairs.map((p) => p.n))];
  const seeds = [...new Set(data.pairs.map((p) => p.seed))];
  const orderSel = $<HTMLSelectElement>("#order");
  const seedSel = $<HTMLSelectElement>("#seed");
  orderSel.replaceChildren(...orders.map((n) => new Option(String(n), String(n))));
  seedSel.replaceChildren(...seeds.map((s) => new Option(String(s), String(s))));

  const stored = readPrefs<Prefs>(PREFS_KEY, { n: saved.n, seed: saved.seed, build: "inverse" });
  const valid = data.pairs.some((p) => p.n === stored.n && p.seed === stored.seed);
  const state: Prefs = { n: valid ? stored.n : saved.n, seed: valid ? stored.seed : saved.seed, build: stored.build === "sigma" ? "sigma" : "inverse" };
  const current = () => data.pairs.find((p) => p.n === state.n && p.seed === state.seed)!;

  const showArm = (id: string, arm: Arm) => {
    const box = $<HTMLElement>(id);
    const rows: [string, string][] = [
      ["Result", arm.found ? "Certificate found" : `Reached the ${fmt(data.cap)}-move cap, no certificate`],
      ["Moves used", fmt(arm.moves_used)],
      ["Passes used", String(arm.passes_used)],
      ["Seconds (recorded only)", arm.seconds.toFixed(1)],
      ["Final permutation sigma", arm.sigma.join(" ")],
      ["Receipt", arm.receipt],
    ];
    const dl = $<HTMLElement>("dl", box);
    dl.replaceChildren(...rows.flatMap(([k, v]) => {
      const dt = document.createElement("dt"); dt.textContent = k;
      const dd = document.createElement("dd"); dd.textContent = v; if (k === "Result") dd.className = "words";
      return [dt, dd];
    }));
    drawBarcode($(".barcode-frame", box), arm);
    const i3 = state.build === "inverse" ? arm.i3_inverse : arm.i3_sigma;
    const meets = i3 === arm.bound3;
    const out = $<HTMLElement>(".build-result", box);
    out.className = `build-result ${meets ? "ok" : "miss"}`;
    out.textContent = `Built with ${state.build === "inverse" ? "sigma inverse" : "sigma"}: 3 times the imbalance is ${fmt(i3)} on the full square, against ${fmt(arm.bound3)} at the bound, so it ${meets ? "meets the bound" : "is above the bound"}`;
  };

  const show = () => {
    const p = current();
    orderSel.value = String(p.n);
    seedSel.value = String(p.seed);
    $("#pair-title").textContent = `Order ${p.n}, seed ${p.seed}`;
    const r = p.log10_ratio;
    $("#pair-ratio").textContent = `log10 ratio, imbalance moves over near-PP moves: ${ratio(r)} (${r > 0 ? "the near-PP target used fewer moves" : r < 0 ? "the imbalance target used fewer moves" : "equal, both at the cap or the same count"})`;
    showArm("#arm-nearpp", p.arms.nearpp);
    showArm("#arm-imbalance", p.arms.imbalance);
    document.querySelectorAll<HTMLButtonElement>("[data-build]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.build === state.build)));
    document.querySelectorAll(".ratio-chart .dot").forEach((g) => g.classList.toggle("selected", g.getAttribute("data-n") === String(p.n) && g.getAttribute("data-seed") === String(p.seed)));
    writePrefs(PREFS_KEY, state);
  };

  drawChart($("#chart"), data, (p) => { state.n = p.n; state.seed = p.seed; show(); $<HTMLElement>("#bench").scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth" }); });
  orderSel.onchange = () => { state.n = Number(orderSel.value); show(); };
  seedSel.onchange = () => { state.seed = Number(seedSel.value); show(); };
  document.querySelectorAll<HTMLButtonElement>("[data-build]").forEach((b) => { b.onclick = () => { state.build = b.dataset.build === "sigma" ? "sigma" : "inverse"; show(); }; });

  $<HTMLButtonElement>("#export").onclick = () => {
    const p = current();
    const strip = (a: Arm) => ({ found: a.found, moves_used: a.moves_used, passes_used: a.passes_used, at_cap: a.at_cap, sigma: a.sigma,
      i3_inverse: a.i3_inverse, i3_sigma: a.i3_sigma, bound3: a.bound3, receipt: a.receipt, receipt_sha256: a.receipt_sha256 });
    downloadJson(`study-012-order${p.n}-seed${p.seed}.json`, { pair: { n: p.n, seed: p.seed, log10_ratio: p.log10_ratio, build_shown: state.build,
      arms: { nearpp: strip(p.arms.nearpp), imbalance: strip(p.arms.imbalance) } } }, data, EXPORT_CLAIMS);
  };

  const playBtn = $<HTMLButtonElement>("#play");
  const pauseBtn = $<HTMLButtonElement>("#pause");
  const playstate = $<HTMLElement>("#playstate");
  const hideMotion = () => { const r = reducedMotion.matches; playBtn.hidden = r; pauseBtn.hidden = r; playstate.hidden = r; };
  hideMotion();
  reducedMotion.addEventListener("change", hideMotion);
  const playback = new Playback(data.pairs.length, 1200, (i) => { state.n = data.pairs[i].n; state.seed = data.pairs[i].seed; show(); },
    (s) => { playstate.textContent = s; pauseBtn.disabled = s !== "playing"; playBtn.textContent = s === "done" ? "Step through again" : "Step through the pairs"; });
  playBtn.onclick = () => { if (playstate.textContent === "done") playback.reset(); playback.play(); };
  pauseBtn.onclick = () => playback.pause();

  show();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.pairs) || data.pairs.length === 0) throw new Error("no pairs in the data");
    render(data);
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = `Saved results loaded: ${data.pairs.length} seed pairs`;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

$("#retry").addEventListener("click", () => void start());
void start();
