import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

type Method = "uniform" | "dats" | "uniform_refresh";
interface Cell { method: Method; seed: number; iters: number; source: string; source_sha256: string; train_l2: Record<string, number>; test_l2: Record<string, number>; mean_l2: number; distinct_points_drawn: number[] }

const PREFS_KEY = "dats-convection-prefs";
const NAMES: Record<Method, string> = { uniform: "Fixed uniform", dats: "DATS", uniform_refresh: "Uniform with refresh" };
const METHODS: Method[] = ["uniform", "dats", "uniform_refresh"];
const TRAIN_BETAS = ["1.0", "3.0", "5.0", "7.0", "9.0"];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const footer = document.querySelector<HTMLElement>("footer")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const fmt = (v: number) => v.toFixed(3);

// Slope glyph: horizontal is space, vertical is time, so a characteristic x = x0 + beta t leans further right as beta grows.
function glyph(beta: number): string {
  const x = 2 + (beta / 9) * 12;
  return `<svg class="glyph" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" focusable="false"><line x1="2" y1="14" x2="${x.toFixed(2)}" y2="2"/></svg>`;
}

function claimText(data: StudyData, id: string): string {
  const c = data.claims.find((k) => k.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return `<p class="claim" data-claim="${id}">${esc(c.text)} <span class="claim-id">${id}</span></p>`;
}

function hero(data: StudyData): string {
  return `
  <section class="hero" aria-labelledby="question">
    <div class="hero-text">
      <h1 id="question">Can refreshing training points help a model learn convection tasks?</h1>
      <p><strong>Refreshing points cut mean error on all four completed seeds. Two other checks failed, so the study’s result is inconclusive.</strong></p>
      <p class="lede">DATS treats each value of a PDE parameter as a task. It sets each task's sampling probability in closed form from how that task's training gradient lines up with the validation gradients, and its DATS-rp variant uses those probabilities to split a fixed residual-point budget across tasks.</p>
      <div class="paper-card">
        <h2>What the paper reported: convection, 100 residual points per task</h2>
        ${claimText(data, "C5")}
        <p class="muted">ICLR 2024, Table D.4, HyperPINN on u<sub>t</sub> + &beta; u<sub>x</sub> = 0 with five training betas.</p>
      </div>
      <p class="actions"><a class="button primary" href="#explorer" id="to-explorer">Open the case explorer</a></p>
      <p class="saved-example muted">Saved case ready to open: seed 0, fixed uniform against uniform with refresh, per-beta error from the stored run files.</p>
    </div>
    <figure class="diagram">
      <svg id="spacetime" viewBox="0 0 320 240" role="img" aria-labelledby="diagram-title diagram-desc">
        <title id="diagram-title">Characteristic lines of the convection equation</title>
        <desc id="diagram-desc">Space runs left to right over one period, time runs bottom to top. Each training beta carries the initial wave along a straight line whose slope is beta; larger beta leans further and wraps around the period more often.</desc>
      </svg>
      <figcaption>
        <span>Characteristics for the five training betas. The wave leaves the bottom edge and travels along each line.</span>
        <span class="play-row"><button type="button" id="play">Play time sweep</button> <button type="button" id="pause">Pause</button> <span id="playstate" class="muted">paused</span></span>
      </figcaption>
    </figure>
  </section>`;
}

function study(data: StudyData): string {
  return `
  <section aria-labelledby="ours">
    <h2 id="ours">Our setting: separate reimplementation, CPU, seeds 0 to 3</h2>
    <p>The question we added: in the released code the uniform arm trains on one fixed set of residual points per task for the whole run, while DATS-rp draws fresh points whenever a task's share grows. A third arm, uniform with refresh, keeps uniform task sampling but redraws its points on the same schedule, with no difficulty signal. If it closes at least half of the gap, point refresh accounts for much of the gain at this budget.</p>
    ${claimText(data, "C10")}
    <h3>Error by arm in our setting</h3>
    ${claimText(data, "C2")}
    ${claimText(data, "C3")}
    <h3>Gap closed by the refresh arm in our setting</h3>
    ${claimText(data, "C1")}
    ${claimText(data, "C4")}
    <h3>Distinct points each arm saw in our setting</h3>
    ${claimText(data, "C7")}
    <h3>Missing seed in our setting</h3>
    ${claimText(data, "C6")}
  </section>`;
}

function explorer(): string {
  const seeds = [0, 1, 2, 3].map((s) => `<label class="chip"><input type="radio" name="seed" value="${s}" data-seed="${s}"> Seed ${s}</label>`).join("");
  const opts = (sel: string) => METHODS.map((m) => `<option value="${m}"${m === sel ? " selected" : ""}>${NAMES[m]}</option>`).join("");
  return `
  <section id="explorer" aria-labelledby="explorer-title">
    <h2 id="explorer-title">Case explorer: one seed of our runs, three arms</h2>
    <p>Pick a seed, then two arms to compare. Every value comes from the stored run file for that cell, after the projection check tied it back to the results.</p>
    <div class="controls">
      <fieldset><legend>Seed</legend><div class="chips">${seeds}</div></fieldset>
      <label class="field">Arm A <select id="arm-a">${opts("uniform")}</select></label>
      <label class="field">Arm B <select id="arm-b">${opts("uniform_refresh")}</select></label>
    </div>
    <h3 id="case-title" aria-live="polite"></h3>
    <figure class="chart-figure">
      <svg id="chart" viewBox="0 0 640 340" role="img" aria-labelledby="chart-title"><title id="chart-title">Relative L2 error by beta</title></svg>
      <figcaption>
        <ul class="legend">
          <li><svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><circle cx="6" cy="6" r="4" class="m-uniform"/></svg> Fixed uniform</li>
          <li><svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><rect x="2" y="2" width="8" height="8" class="m-dats"/></svg> DATS</li>
          <li><svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><circle cx="6" cy="6" r="4.5" class="m-uniform_refresh"/></svg> Uniform with refresh</li>
        </ul>
        <span class="muted">Relative L2 error against the closed-form solution, lower is better. Shaded columns are test betas held out from training.</span>
      </figcaption>
    </figure>
    <div class="scroll-region" role="region" aria-label="Per-beta comparison table" tabindex="0">
      <table id="case-table"></table>
    </div>
    <dl class="pair-list" id="case-facts"></dl>
    <p class="actions"><button type="button" class="button primary" id="export">Export this case as JSON</button></p>
    <p class="muted">The export carries the data hash, the claim ids it relates to and every value shown above. <code>tools/check_export.py</code> recomputes it from the data file and rejects any change.</p>
  </section>`;
}

function checks(data: StudyData): string {
  return `
  <section aria-labelledby="checks">
    <h2 id="checks">Checks on our numbers</h2>
    <h3>Independent validator, our runs</h3>
    ${claimText(data, "C8")}
    <h3>Clean rerun, our runs</h3>
    ${claimText(data, "C9")}
  </section>`;
}

function disclosures(): string {
  return `
  <section aria-labelledby="more">
    <h2 id="more">Methods, limits and sources</h2>
    <details><summary>The paper's method in plain terms</summary>
      <p>A hypernetwork takes the PDE parameter beta and outputs the weights of a small PINN, so one model covers every task. DATS computes, in closed form, a sampling probability for each training task from how its training gradient lines up with the validation gradients. DATS-w uses the probabilities to weight task losses; DATS-rp uses them to split a fixed residual-point budget across tasks.</p>
    </details>
    <details><summary>What we replicated, what we extended, what the explorer does</summary>
      <p>Replicated: the fixed uniform and DATS-rp arms on the convection HyperPINN at 100 residual points per task, in our own code, because the authors' repository carries no license. Extended and measured: a uniform arm that redraws its points on the DATS schedule. The explorer: shows each stored cell of our evaluation by seed and arm, compares two arms per beta and exports the comparison with its provenance.</p>
    </details>
    <details><summary>Limits</summary>
      <p>Four seeds of a planned five, one PDE, one budget, one architecture. The task weight follows the released code rather than the equation in the paper. Fewer iterations than the authors used, on CPU. The sealed protocol's verdict is inconclusive, so no direction is called.</p>
    </details>
    <details><summary>Evidence</summary>
      <p>Each statement on this page carries a claim id. The ids map to the study's claims file, which points to the result files and the validator record behind each number.</p>
    </details>
    <details><summary>Sources and licenses</summary>
      <p>Toloubidokhti M, Ye Y, Missel R, Jiang X, Kumar N, Shrestha R, Wang L. DATS: Difficulty-Aware Task Sampler for Meta-Learning Physics-Informed Neural Networks. ICLR 2024. <a href="https://openreview.net/forum?id=EvyYFSxdgB">OpenReview page</a>.</p>
      <p>The authors' code has no license, so none of it is copied here; the study code is a fresh implementation. The convection ground truth is a closed form, so no dataset was downloaded.</p>
    </details>
  </section>`;
}

function drawDiagram(svg: SVGSVGElement): (step: number, steps: number) => void {
  const W = 320, H = 240, L = 36, R = 12, T = 12, B = 32;
  const pw = W - L - R, ph = H - T - B;
  const x0 = 0.12; // fraction of the period where the drawn wave starts
  const parts: string[] = [];
  parts.push(`<rect class="plot-bg" x="${L}" y="${T}" width="${pw}" height="${ph}"/>`);
  for (let i = 1; i < 8; i++) parts.push(`<line class="grid" x1="${L + (pw * i) / 8}" y1="${T}" x2="${L + (pw * i) / 8}" y2="${T + ph}"/>`);
  for (let i = 1; i < 4; i++) parts.push(`<line class="grid" x1="${L}" y1="${T + (ph * i) / 4}" x2="${L + pw}" y2="${T + (ph * i) / 4}"/>`);
  TRAIN_BETAS.forEach((b) => {
    const beta = parseFloat(b);
    const turns = beta / (2 * Math.PI); // periods crossed by t = 1
    // The domain is periodic, so each line is cut where it leaves the right edge and continues from the left edge.
    for (let k = 0; k <= Math.ceil(turns + x0); k++) {
      const ta = Math.max(0, (k - x0) / turns), tb = Math.min(1, (k + 1 - x0) / turns);
      if (tb <= ta) continue;
      const xa = L + (x0 - k + turns * ta) * pw, xb = L + (x0 - k + turns * tb) * pw;
      parts.push(`<line class="char b${beta}" x1="${xa.toFixed(1)}" y1="${(T + ph - ta * ph).toFixed(1)}" x2="${xb.toFixed(1)}" y2="${(T + ph - tb * ph).toFixed(1)}"/>`);
    }
  });
  parts.push(`<line id="cursor" class="cursor" x1="${L}" x2="${L + pw}" y1="${T + ph}" y2="${T + ph}"/>`);
  parts.push(`<g id="dots"></g>`);
  parts.push(`<text class="axis" x="${L + pw / 2}" y="${H - 8}" text-anchor="middle">space x over one period</text>`);
  parts.push(`<text class="axis" x="14" y="${T + ph / 2}" text-anchor="middle" transform="rotate(-90 14 ${T + ph / 2})">time t</text>`);
  svg.insertAdjacentHTML("beforeend", parts.join(""));
  const cursor = svg.querySelector<SVGLineElement>("#cursor")!;
  const dots = svg.querySelector<SVGGElement>("#dots")!;
  return (step, steps) => {
    const t = step / (steps - 1);
    const y = T + ph - t * ph;
    cursor.setAttribute("y1", String(y));
    cursor.setAttribute("y2", String(y));
    dots.innerHTML = TRAIN_BETAS.map((b) => {
      const frac = (((x0 + (parseFloat(b) * t) / (2 * Math.PI)) % 1) + 1) % 1;
      return `<circle class="wave-dot" cx="${(L + frac * pw).toFixed(1)}" cy="${y.toFixed(1)}" r="3.5"/>`;
    }).join("");
  };
}

function drawChart(svg: SVGSVGElement, cells: Cell[]): void {
  const W = 640, H = 340, L = 92, R = 22, T = 32, B = 74;
  const pw = W - L - R, ph = H - T - B;
  const betas = [1, 2, 3, 4, 5, 6, 7, 8, 9];
  const all = cells.flatMap((c) => [...Object.values(c.train_l2), ...Object.values(c.test_l2)]);
  const ymax = Math.max(1, Math.ceil(Math.max(...all) * 4) / 4);
  const xOf = (b: number) => L + ((b - 0.5) / 9) * pw;
  const yOf = (v: number) => T + ph - (v / ymax) * ph;
  const p: string[] = [];
  const title = svg.querySelector("title")!.outerHTML;
  [2, 4, 6].forEach((b) => p.push(`<rect class="test-band" x="${xOf(b) - pw / 18}" y="${T}" width="${pw / 9}" height="${ph}"/>`));
  for (let v = 0; v <= ymax + 1e-9; v += 0.25) {
    p.push(`<line class="grid" x1="${L}" x2="${L + pw}" y1="${yOf(v)}" y2="${yOf(v)}"/>`);
    p.push(`<text class="axis num" x="${L - 8}" y="${yOf(v) + 4}" text-anchor="end">${v.toFixed(2)}</text>`);
  }
  betas.forEach((b) => {
    p.push(`<text class="axis num" x="${xOf(b)}" y="${T + ph + 24}" text-anchor="middle">${b}</text>`);
    p.push(`<line class="glyph-line" x1="${xOf(b) - 5}" y1="${T + ph + 45}" x2="${xOf(b) - 5 + (b / 9) * 10}" y2="${T + ph + 33}"/>`);
  });
  p.push(`<text class="axis" x="${L + pw}" y="${H - 10}" text-anchor="end">beta</text>`);
  const offsets: Record<Method, number> = { uniform: -9, dats: 0, uniform_refresh: 9 };
  for (const c of cells) {
    const vals = { ...c.train_l2, ...c.test_l2 };
    for (const [k, v] of Object.entries(vals)) {
      const x = xOf(parseFloat(k)) + offsets[c.method], y = yOf(v);
      const label = `${NAMES[c.method]}, beta ${parseFloat(k)}: ${fmt(v)}`;
      p.push(c.method === "dats"
        ? `<rect class="m-dats" x="${x - 4}" y="${y - 4}" width="8" height="8"><title>${label}</title></rect>`
        : `<circle class="m-${c.method}" cx="${x}" cy="${y}" r="${c.method === "uniform" ? 4 : 4.5}"><title>${label}</title></circle>`);
    }
  }
  svg.innerHTML = title + p.join("");
}

function render(data: StudyData): void {
  const cells = data.cells as Cell[];
  app.innerHTML = hero(data) + study(data) + explorer() + checks(data) + disclosures();

  const setDiagram = drawDiagram(document.querySelector<SVGSVGElement>("#spacetime")!);
  const STEPS = 25;
  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const playback = new Playback(STEPS, 160, (i) => setDiagram(i, STEPS), (s) => { playState.textContent = s; });
  const applyMotion = () => {
    const reduce = reducedMotion.matches;
    playBtn.hidden = reduce;
    pauseBtn.hidden = reduce;
    playState.textContent = reduce ? "static: final time shown" : "paused";
    setDiagram(reduce ? STEPS - 1 : 0, STEPS);
  };
  applyMotion();
  reducedMotion.addEventListener("change", applyMotion);
  playBtn.addEventListener("click", () => playback.play());
  pauseBtn.addEventListener("click", () => playback.pause());

  const seeds = [...new Set(cells.map((c) => c.seed))];
  const prefs = readPrefs(PREFS_KEY, { seed: 0, a: "uniform" as Method, b: "uniform_refresh" as Method });
  const state = {
    seed: seeds.includes(prefs.seed) ? prefs.seed : 0,
    a: METHODS.includes(prefs.a) ? prefs.a : "uniform",
    b: METHODS.includes(prefs.b) ? prefs.b : "uniform_refresh",
  };
  const armA = document.querySelector<HTMLSelectElement>("#arm-a")!;
  const armB = document.querySelector<HTMLSelectElement>("#arm-b")!;
  armA.value = state.a;
  armB.value = state.b;
  document.querySelector<HTMLInputElement>(`input[name=seed][value="${state.seed}"]`)!.checked = true;

  const cellFor = (m: Method) => cells.find((c) => c.seed === state.seed && c.method === m)!;
  const rows = () => {
    const a = cellFor(state.a), b = cellFor(state.b);
    const keys = [...Object.keys(a.train_l2).map((k) => [k, "train"]), ...Object.keys(a.test_l2).map((k) => [k, "test"])].sort((x, y) => parseFloat(x[0]) - parseFloat(y[0]));
    return keys.map(([k, split]) => {
      const av = split === "train" ? a.train_l2[k] : a.test_l2[k];
      const bv = split === "train" ? b.train_l2[k] : b.test_l2[k];
      return { beta: k, split, a: av, b: bv, difference: bv - av };
    });
  };

  const update = () => {
    writePrefs(PREFS_KEY, state);
    const seedCells = cells.filter((c) => c.seed === state.seed);
    drawChart(document.querySelector<SVGSVGElement>("#chart")!, seedCells);
    document.querySelector("#case-title")!.textContent = `Seed ${state.seed}: ${NAMES[state.a]} against ${NAMES[state.b]}`;
    const r = rows();
    document.querySelector("#case-table")!.innerHTML = `<caption>Relative L2 error per beta, seed ${state.seed}</caption>
      <thead><tr><th scope="col">Beta</th><th scope="col">Split</th><th scope="col">${NAMES[state.a]}</th><th scope="col">${NAMES[state.b]}</th><th scope="col">B minus A</th></tr></thead>
      <tbody>${r.map((x) => `<tr><th scope="row">${glyph(parseFloat(x.beta))} ${parseFloat(x.beta)}</th><td>${x.split}</td><td class="num">${fmt(x.a)}</td><td class="num">${fmt(x.b)}</td><td class="num">${x.difference > 0 ? "+" : ""}${fmt(x.difference)}</td></tr>`).join("")}</tbody>`;
    const a = cellFor(state.a), b = cellFor(state.b);
    const mean = (xs: number[]) => xs.reduce((s, v) => s + v, 0) / xs.length;
    document.querySelector("#case-facts")!.innerHTML = `
      <dt>Mean over training betas, ${NAMES[state.a]}</dt><dd class="num">${fmt(a.mean_l2)}</dd>
      <dt>Mean over training betas, ${NAMES[state.b]}</dt><dd class="num">${fmt(b.mean_l2)}</dd>
      <dt>Distinct points per task, ${NAMES[state.a]}</dt><dd class="num">${mean(a.distinct_points_drawn).toFixed(1)}</dd>
      <dt>Distinct points per task, ${NAMES[state.b]}</dt><dd class="num">${mean(b.distinct_points_drawn).toFixed(1)}</dd>
      <dt>Run files</dt><dd><code class="file">${a.source}</code><code class="file">${b.source}</code></dd>`;
  };
  update();

  document.querySelectorAll<HTMLInputElement>("input[name=seed]").forEach((el) => el.addEventListener("change", () => { state.seed = Number(el.value); update(); }));
  armA.addEventListener("change", () => { state.a = armA.value as Method; update(); });
  armB.addEventListener("change", () => { state.b = armB.value as Method; update(); });
  document.querySelector("#export")!.addEventListener("click", () => {
    const a = cellFor(state.a), b = cellFor(state.b);
    downloadJson(`dats-convection-case-seed${state.seed}-${state.a}-vs-${state.b}.json`, {
      case: { seed: state.seed, arm_a: state.a, arm_b: state.b },
      rows: rows(),
      mean_l2: { arm_a: a.mean_l2, arm_b: b.mean_l2 },
      sources: [{ file: a.source, sha256: a.source_sha256 }, { file: b.source, sha256: b.source_sha256 }],
    }, data, ["C2", "C3", "C10"]);
  });
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cells) || data.cells.length === 0) throw new Error("no cells in data");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
    footer.hidden = false;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
    footer.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
