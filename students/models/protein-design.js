/* The HP model (Lau and Dill 1989): sixteen beads on a square grid. Those that fear water (H) stick when they touch, one unit of energy a pair.
   Every shape is counted, so what the chain should do at each temperature is known exactly; the moving chain (Metropolis) has to find it by itself. */
Lab.models["protein-design"] = (box, L) => {
  "use strict";
  const N = 16, R = Math.random, MOVES = 10000, BEAT = .55, STEP = [[1, 0], [0, 1], [-1, 0], [0, -1]], SET = { start: "HHPHPPHPPHHPPHHH", oily: "HHHHHHHHHHHHHHHH", good: "HHPHPHPPPPHPHPHH" };
  let q = [], T = .3, sum, own = false, best = 0, mark = -1;
  const code = () => q.map(b => b ? "H" : "P").join("");
  // a shape as its turns, the first of them always to the left: the same for a shape turned round or seen in a mirror
  const key = (x, y) => { let s = "", m = 0; for (let i = 2; i < N; i++) { const c = Math.sign((x[i - 1] - x[i - 2]) * (y[i] - y[i - 1]) - (y[i - 1] - y[i - 2]) * (x[i] - x[i - 1])); m = m || c; s += c * m + 1; } return s; };

  /* All 802,075 shapes of the chain, one after another: how many have each number of contacts, and which have the most. */
  const W = 2 * N + 1, area = new Uint8Array(W * W), way = [1, W, -1, -W], P = new Int32Array(N), known = new Map();
  function count() {
    const c = code(); if (known.has(c)) return known.get(c); const n = new Float64Array(12); let top = 0, list = [];
    const put = (i, bent, e) => { for (let d = 0; d < (bent ? 4 : 2); d++) {
      const p = P[i - 1] + way[d]; if (area[p]) continue; let s = e; if (q[i]) for (let k = 0; k < 4; k++) { const j = area[p + way[k]]; if (j && j < i && q[j - 1]) s++; }
      P[i] = p; if (i === N - 1) { n[s]++; if (s > top) { top = s; list = []; } if (s === top && list.length < 12) list.push([...P]); continue; }
      area[p] = i + 1; put(i + 1, bent || d === 1, s); area[p] = 0; } };
    P[0] = N * W + N; P[1] = P[0] + 1; area[P[0]] = 1; area[P[1]] = 2; put(2, false, 0); area[P[0]] = area[P[1]] = 0;
    const r = { n, top, ways: n[top], list: list.map(p => { const x = p.map(v => v % W), y = p.map(v => Math.floor(v / W)); return { x, y, key: key(x, y) }; }) };
    r.melt = r.ways > 1 ? 0 : (() => { let a = .02, b = 2; for (let i = 0; i < 30; i++) { const m = (a + b) / 2; held(m, r) > .5 ? a = m : b = m; } return a; })(); known.set(c, r); return r;
  }
  const held = (t, s = sum) => { let z = 0; for (let e = 0; e <= s.top; e++) z += s.n[e] * Math.exp((e - s.top) / t); return 1 / z; }; // Boltzmann: the share of time in any one of the best shapes

  /* The moving chain. Ends turn, corners flip, cranks swing over, and sometimes a whole arm turns; each move is as likely as its reverse. */
  const G = new Uint8Array(4096), X = new Int32Array(N), Y = new Int32Array(N), U = new Int32Array(N), V = new Int32Array(N), cell = (x, y) => (y & 63) << 6 | x & 63;
  let E = 0, all = 0, inBest = 0, loose = true, folds = 0, seen = new Set(), film = [];
  const touch = () => { let e = 0; for (let i = 0; i < N; i++) if (q[i]) for (const [a, b] of STEP) { const j = G[cell(X[i] + a, Y[i] + b)] - 1; if (j > i + 1 && q[j]) e++; } return e; };
  function move(t) {
    const i = R() * N | 0, z = R(); let a = i, b = i;
    if (z < .2) { const k = R() * 5 | 0; if (!i || i === N - 1) return; if (i < N / 2) { a = 0; b = i - 1; } else { a = i + 1; b = N - 1; }
      for (let j = a; j <= b; j++) { const x = X[j] - X[i], y = Y[j] - Y[i]; U[j] = X[i] + (k === 0 ? -y : k === 1 ? y : k === 3 ? x : -x); V[j] = Y[i] + (k === 0 ? x : k === 1 ? -x : k === 4 ? y : -y); } }
    else if (!i || i === N - 1) { const j = i ? N - 2 : 1, d = STEP[R() * 4 | 0]; U[i] = X[j] + d[0]; V[i] = Y[j] + d[1]; }
    else if (z < .7) { if (X[i - 1] === X[i + 1] || Y[i - 1] === Y[i + 1]) return; U[i] = X[i - 1] + X[i + 1] - X[i]; V[i] = Y[i - 1] + Y[i + 1] - Y[i]; }
    else { if (i > N - 3 || Math.abs(X[i - 1] - X[i + 2]) + Math.abs(Y[i - 1] - Y[i + 2]) !== 1) return; b = i + 1; U[i] = 2 * X[i - 1] - X[i]; V[i] = 2 * Y[i - 1] - Y[i]; U[b] = 2 * X[i + 2] - X[b]; V[b] = 2 * Y[i + 2] - Y[b]; }
    for (let j = a; j <= b; j++) { const o = G[cell(U[j], V[j])] - 1; if (o >= 0 && (o < a || o > b)) return; }
    const swap = () => { for (let j = a; j <= b; j++) G[cell(X[j], Y[j])] = 0; for (let j = a; j <= b; j++) { let v = X[j]; X[j] = U[j]; U[j] = v; v = Y[j]; Y[j] = V[j]; V[j] = v; G[cell(X[j], Y[j])] = j + 1; } };
    swap(); const e = touch(); if (e >= E || R() < Math.exp((e - E) / t)) E = e; else swap();
  }
  function run(n) { for (let k = 0; k < n; k++) { move(T); all++; if (E * 2 <= sum.top) loose = true; if (sum.top && E === sum.top) { inBest++; if (loose) { loose = false; folds++; seen.add(key(X, Y)); } } if (k % 2000 === 1999) { film.push(E); if (film.length > 300) film.shift(); } } }
  const unfold = () => { for (let k = 0; k < 3000; k++) move(1e6); E = touch(); loose = true; };

  // The film: one picture for every ten thousand moves. A picture may be turned or mirrored to follow on from the last one
  let was = null, now = null, beat = 0;
  function snap() {
    let least = 1e9, pick; const from = now && now.p, cols = S.w ? S.w / size(S.w, S.h) / 2 - .7 : 9, rows = S.w ? S.h / size(S.w, S.h) / 2 - .7 : 4;
    for (let s = 0; s < 8; s++) { const p = [...X].map((x, i) => { const a = s & 1 ? -x : x, b = s & 2 ? -Y[i] : Y[i]; return s & 4 ? [b, a] : [a, b]; }), mid = [0, 1].map(d => { const v = p.map(c => c[d]); return Math.round((Math.min(...v) + Math.max(...v)) / 2); });
      let cost = 0; p.forEach((c, i) => { c[0] -= mid[0]; c[1] -= mid[1]; if (from) cost += (c[0] - from[i][0]) ** 2 + (c[1] - from[i][1]) ** 2; cost += 1e4 * (Math.max(0, Math.abs(c[0]) - cols) + Math.max(0, Math.abs(c[1]) - rows)); }); if (cost < least) { least = cost; pick = p; } }
    was = now; now = { p: pick, e: E, best: sum.top > 0 && E === sum.top, key: key(X, Y) }; was = was || now; beat = 0;
  }
  const size = (w, h) => Math.min(w / (w < 460 ? 12.5 : 16.5), h / 9);
  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
  const bead = (g, x, y, r, h) => { Paint.trace(g, h ? 1 : 0, x, y, r); g.fillStyle = L.css(h ? "--navy" : "--card"); g.fill(); g.strokeStyle = L.css(h ? "--navy" : "--ink-3"); g.lineWidth = Math.max(1.2, r / 6); g.stroke(); };
  const near = (s, i, j) => Math.abs(s.p[i][0] - s.p[j][0]) + Math.abs(s.p[i][1] - s.p[j][1]) === 1; let at = [];
  const S = L.canvas(stage, w => w < 460 ? w * .74 : Math.min(330, w * .56), "A chain of sixteen beads on a square grid that keeps changing its shape. The buttons below change the beads.", (g, w, h) => {
    const t = L.clamp(beat / BEAT / .7, 0, 1), f = t * t * (3 - 2 * t), p = now.p.map((c, i) => [0, 1].map(d => was.p[i][d] + (c[d] - was.p[i][d]) * f));
    const far = d => Math.max(...p.map(c => Math.abs(c[d]))) + .55, k = Math.min(size(w, h), w / 2 / far(0), h / 2 / far(1)), r = k * .34, still = f > .98;
    g.fillStyle = L.css("--bg"); g.fillRect(0, 0, w, h); g.strokeStyle = L.css("--grid"); g.lineWidth = 1; g.beginPath(); for (let i = -Math.ceil(w / k); i <= w / k; i++) { g.moveTo(w / 2 + i * k, 0); g.lineTo(w / 2 + i * k, h); g.moveTo(0, h / 2 + i * k); g.lineTo(w, h / 2 + i * k); } g.stroke();
    at = p.map(([x, y]) => [w / 2 + x * k, h / 2 + y * k]); g.lineCap = "round";
    if (now.best && (still || was.best)) { L.line(g, at, L.css("--gold"), k * .98); L.line(g, at, L.css("--gold-soft"), k * .98 - 5); }
    for (let i = 0; i < N; i++) for (let j = i + 3; j < N; j++) if (q[i] && q[j] && near(now, i, j) && (still || near(was, i, j))) L.line(g, [at[i], at[j]], L.css(Paint.on ? "--ink" : "--gold"), Math.max(3, k * .12), [1, k * .19]);
    L.line(g, at, L.css("--ink-3"), Math.max(2.5, k * .13)); g.lineCap = "butt";
    at.forEach(([x, y], i) => { bead(g, x, y, r, q[i]); if (i === mark) { g.strokeStyle = L.css("--gold"); g.lineWidth = 3; g.beginPath(); g.arc(x, y, r + 5, 0, 7); g.stroke(); } if (r > 10) L.text(g, i + 1, x, y + .5, { a: "center", b: "middle", s: 11.5, w: 650, c: L.css(q[i] ? "--on-navy" : "--ink-2") }); });
    const halo = L.css("--bg"); L.text(g, `${now.e} of ${sum.top} contacts`, 10, 19, { w: 650, c: L.css("--ink"), halo }); if (now.best && (still || was.best)) L.text(g, "best shape", w - 10, 19, { a: "right", w: 650, c: L.css("--kicker"), halo });
  });
  S.c.style.cursor = "pointer"; S.c.addEventListener("click", e => { const b = S.c.getBoundingClientRect(), d = at.map(([x, y]) => Math.hypot(x - e.clientX + b.left, y - e.clientY + b.top)), i = d.indexOf(Math.min(...d)); if (d[i] < Math.max(24, size(S.w, S.h) * .7)) turn(i); });
  const rowOf = L.add(stage, "div"), keys = []; rowOf.style.cssText = "display:flex;flex-wrap:wrap;gap:4px;margin-top:10px"; rowOf.setAttribute("role", "group"); rowOf.setAttribute("aria-label", "The sixteen beads, pressed when they fear water");
  for (let half = 0; half < 2; half++) { const d = L.add(rowOf, "div", "pick"); d.style.cssText = "display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:4px;flex:1 1 250px";
    for (let j = 0; j < 8; j++) { const i = half * 8 + j, b = L.button(d, i + 1, () => turn(i), ""); b.style.padding = "6px 0"; b.setAttribute("aria-label", `Bead ${i + 1} fears water`); keys.push(b);
      const show = v => () => { mark = v; if (!time.on) S.draw(); }; b.addEventListener("pointerenter", e => { if (e.pointerType === "mouse") show(i)(); }); b.addEventListener("pointerleave", show(-1)); b.addEventListener("focus", () => { if (b.matches(":focus-visible")) show(i)(); }); b.addEventListener("blur", show(-1)); } }
  const legend = L.add(stage, "p", "fine"), names = () => { legend.innerHTML = `${Paint.icon(1, "var(--navy)")} fears water, and sticks to its kind &ensp; <span style="white-space:nowrap"><svg class="mk" width="12" height="12" viewBox="-7 -7 14 14" aria-hidden="true"><circle r="5" fill="var(--card)" stroke="var(--ink-3)" stroke-width="2"/></svg> does not mind water</span><br>Click a bead, or its number, to change it. There are ${L.nf(MOVES)} small moves between two pictures.`; }; names(); Paint.redraw(names);
  const nums = L.add(stage, "div", "nums3", "<div><b></b><span></span></div><div><b></b>of the time in a best shape</div>"), [bF, bS] = nums.querySelectorAll("b"), many = nums.querySelector("span");
  const film1 = L.add(stage, "div", "small"), C = L.canvas(film1, w => Math.min(170, w * .42), "The energy of the chain over time, with the lowest energy it can reach", (g, w, h) => {
    const low = Math.max(4, sum.top), { X: x, Y: y } = L.axes(g, [34, 20, w - 8, h - 22], { x: [0, 300], y: [-low - .4, .3], yt: [0, 2, 4, 6, 8].filter(v => v <= low).map(v => [-v, v ? "−" + v : "0"]), yl: "energy ↑" });
    L.line(g, [[x(0), y(-sum.top)], [x(300), y(-sum.top)]], L.css("--ink-2"), 1.4, [5, 4]); L.line(g, film.map((e, i) => [x(i + 300 - film.length), y(-e)]), L.css("--link"), 1.7);
    L.text(g, `the last ${L.nf(film.length * 2000)} moves →`, w - 8, h - 6, { a: "right", w: 600 }); L.text(g, "lowest possible", w - 8, 13, { a: "right", w: 600 }); g.font = `600 12px ${L.css("--font")}`; const z = w - 14 - g.measureText("lowest possible").width; L.line(g, [[z - 22, 9], [z, 9]], L.css("--ink-2"), 1.4, [5, 4]);
  });

  L.add(side, "p", "say", "A protein is a chain that folds itself into one shape, over and over. Beads that fear water huddle together. <b>Choose the beads so that the chain has a single best shape, then turn up the heat: how hot can it get before it lets go?</b>");
  const heat = v => { T = v; all = inBest = 0; if (!time.on) burst(); tell(); show(); };
  const sets = L.choice(side, "Sequence", [["start", "A first draft"], ["random", "Random"], ["oily", "All fear water"], ["good", "One that folds"]], "start", k => { own = false; load(k === "random" ? Array.from({ length: N }, () => R() < .5 ? "H" : "P").join("") : SET[k]); });
  L.slider(side, { label: "Temperature", min: .15, max: .8, step: .01, value: T, fmt: v => v.toFixed(2) }, heat);
  const say = L.voice(side), shapes = L.add(side, "div", "small"), M = L.canvas(shapes, () => 84, "The best shapes of this chain, drawn small", (g, w, h) => {
    const room = Math.floor(w / 74), n = Math.min(room, sum.list.length), more = sum.ways - n, one = sum.ways === 1; L.text(g, sum.top ? one ? "Its one best shape" : `Its best shapes, ${L.nf(sum.ways)} in all` : "No best shape", 0, 12, { w: 650, c: L.css("--ink") }); if (!sum.top) return;
    sum.list.slice(0, more && n === room ? n - 1 : n).forEach((s, k) => { const x0 = Math.min(...s.x), y0 = Math.min(...s.y), a = Math.max(...s.x) - x0, b = Math.max(...s.y) - y0, u = Math.min(12, 56 / (b + 1), 66 / (a + 1)), pt = s.x.map((x, i) => [k * 74 + 6 + (x - x0) * u, 27 + (s.y[i] - y0) * u]);
      if (now && now.key === s.key) { g.lineCap = "round"; L.line(g, pt, L.css("--gold"), u + 1); L.line(g, pt, L.css("--gold-soft"), u - 2); g.lineCap = "butt"; } L.line(g, pt, L.css("--ink-3"), 2); pt.forEach(([x, y], i) => bead(g, x, y, Math.min(3.6, u * .34), q[i])); });
    if (more && n === room) L.text(g, `+ ${L.nf(sum.ways - n + 1)}`, (n - 1) * 74 + 6, 56, { w: 600 });
  });
  const mini = L.add(side, "div", "small"), D = L.canvas(mini, w => Math.min(210, w * .56), "The share of time the chain spends in one best shape, at each temperature", (g, w, h) => {
    const { X: x, Y: y } = L.axes(g, [42, 20, w - 8, h - 38], { x: [.15, .8], y: [0, 1.04], xt: [.2, .4, .6, .8].map(v => [v, v.toFixed(1)]), yt: [0, .5, 1].map(v => [v, `${100 * v}%`]), xl: "temperature →", yl: "time in one best shape ↑" });
    const e = []; for (let t = .15; t < .801; t += .01) e.push([x(t), y(sum.top ? held(t) : 0)]); L.line(g, e, L.css("--ink-2"), 2); if (sum.melt > .15) L.line(g, [[x(sum.melt), y(0)], [x(sum.melt), y(.5)]], L.css("--ink-2"), 1.2, [3, 3]);
    Paint.dot(g, 3, x(T), y(all && sum.top ? inBest / all / sum.ways : 0), 6.5, L.css("--gold"), { w: 2 });
  });
  L.add(side, "p", "fine", "Line: worked out from all 802,075 shapes this chain can take. Large point: what the moving chain has managed so far. Too cold, and it gets stuck in a wrong shape without the warmth to let go.");
  function tell() {
    const h = held(T), pc = v => v < .01 ? "less than 1%" : `${Math.round(100 * v)}%`, m = sum.melt; if (own && m > best) best = m;
    const mine = best ? m === best && own ? " That is your best so far." : ` Your best so far lasts to ${best.toFixed(2)}.` : "";
    say(!sum.top ? "<b>Nothing sticks.</b> No shape is better than any other, so the chain just wriggles." : sum.ways > 1 ? `<b>It cannot decide.</b> ${L.nf(sum.ways)} shapes are equally good. It ${sum.ways > 60 && q.every(b => b) ? "huddles, but fear of water alone does not say how" : "folds, but not always into the same one"}. Change some beads.${mine}` :
      m < T ? `<b>One best shape, but it is too hot.</b> The chain holds it ${pc(h)} of the time. Half the time or more would take ${m.toFixed(2)} or cooler.${mine}` :
        `<b>It folds, and stays folded.</b> One best shape, held ${pc(h)} of the time. At ${m.toFixed(2)} it is down to half. ${m > .386 ? "No chain of sixteen does better." : "The best chain of sixteen gets to 0.39."}${mine}`);
  }
  const show = () => { bF.textContent = folds; many.textContent = `${folds === 1 ? "time" : "times"} folded${folds && sum.ways > 1 ? `, into ${seen.size} ${seen.size === 1 ? "shape" : "different shapes"}` : folds > 1 ? ", always into the same shape" : ""}`; bS.textContent = `${all && sum.top ? Math.round(100 * inBest / all) : 0}%`; [S, C, D, M].forEach(c => c.draw()); };
  const burst = () => { run(60 * MOVES); now = null; snap(); beat = BEAT; };
  function load(s) { q = [...s].map(c => c === "H"); sum = count(); E = touch(); folds = all = inBest = 0; loose = true; seen = new Set(); film = []; keys.forEach((b, i) => b.setAttribute("aria-pressed", q[i])); if (time.on) snap(); else burst(); tell(); show(); }
  function turn(i) { own = true; sets.set(""); const s = [...code()]; s[i] = s[i] === "H" ? "P" : "H"; load(s.join("")); }
  const time = L.clock(box, s => { beat += s; if (beat >= BEAT) { run(MOVES); snap(); show(); } else S.draw(); });
  const row = L.add(side, "div", "acts"); L.play(row, time); L.button(row, "Unfold it", () => { unfold(); snap(); if (!time.on) beat = BEAT; show(); });
  for (let i = 0; i < N; i++) { X[i] = i; G[cell(i, 0)] = i + 1; } for (let k = 0; k < 3000; k++) move(1e6);
  load(SET.start);
};
