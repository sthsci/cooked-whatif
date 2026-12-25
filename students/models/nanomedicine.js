/* A dose of particles injected into a vein, and the five places it can end up: blood, liver and spleen, urine,
   the space between tumour cells, and inside them. Five first-order rates, set by size, coat, vessels and ligand. */
Lab.models["nanomedicine"] = (box, L) => {
  "use strict";
  const END = 48, N = 120, R = Math.random, KEYS = ["B", "M", "U", "T", "C"];
  let size = 100, coat = 45, leak = 1, lig = 0, t = 0, half = null, hist = [], s = null, K = null;
  const dots = Array.from({ length: N }, () => ({ x: 0, y: 0, tx: -1, ty: 0, c: "B", n: true }));
  /* per hour: kR urine, kM liver and spleen, kE into the tumour, kB back out of it, kU into a cell.
     A coat slows the scavengers; a ligand speeds them up a little and speeds up uptake a lot. */
  const rate = () => ({ kR: 5 / (1 + (size / 5.5) ** 8), kM: .42 * (.35 + (size / 100) ** 1.3) * (1 - .009 * coat) * (1 + .5 * lig),
    kE: .006 * leak / (1 + (size / 150) ** 3), kB: .03 + .08 / (1 + (size / 60) ** 2), kU: .05 * (1 + 7 * lig) });
  function step(dt) {
    const { kR, kM, kE, kB, kU } = K, B = s.B, T = s.T;
    s.B += (kB * T - (kR + kM + kE) * B) * dt; s.T += (kE * B - (kB + kU) * T) * dt;
    s.C += kU * T * dt; s.M += kM * B * dt; s.U += kR * B * dt; t += dt;
    if (half === null && s.B < .5) half = t;
    if (t - hist[hist.length - 1][0] > .15) hist.push([t, s.B, s.M + s.U, s.T + s.C]);
  }
  const march = hours => { for (let i = 0, n = Math.ceil(hours / .004); i < n && t < END; i++) step(Math.min(.004, END - t)); };
  function again() { s = { B: 1, M: 0, U: 0, T: 0, C: 0 }; t = 0; half = null; hist = [[0, 1, 0, 0]]; K = rate();
    dots.forEach(d => { d.c = "B"; d.n = true; }); }
  const pc = v => v >= 9.95 ? Math.round(v) + "%" : v >= .95 ? v.toFixed(1) + "%" : v >= .01 ? v.toFixed(2) + "%" : "under 0.01%";
  /* how many of the 120 dots belong in each place, largest remainder first, then move as few dots as possible */
  function share() {
    const f = KEYS.map(k => Math.max(0, s[k])), tot = f.reduce((a, b) => a + b, 0) || 1, want = f.map(v => Math.floor(v / tot * N));
    let left = N - want.reduce((a, b) => a + b, 0);
    f.map((v, i) => [v / tot * N - want[i], i]).sort((a, b) => b[0] - a[0]).forEach(([, i]) => { if (left-- > 0) want[i]++; });
    const pool = [], count = {}; KEYS.forEach(k => count[k] = 0);
    dots.forEach(d => { const i = KEYS.indexOf(d.c); if (count[d.c] < want[i]) count[d.c]++; else pool.push(d); });
    KEYS.forEach((k, i) => { while (count[k] < want[i] && pool.length) { const d = pool.pop(); d.c = k; d.n = true; count[k]++; } });
  }

  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
  const S = L.canvas(stage, w => w < 460 ? 470 : 540, "Particles moving from the blood into the liver and spleen, the urine and a tumour, above a chart of where the dose is over two days.", (g, w, h) => {
    const slim = w < 460, TOP = slim ? 206 : 220, pad = 10, ink = L.css("--ink"), blue = L.css("--link"), gold = L.css("--gold"), grey = L.css("--ink-3");
    const band = [pad, 16, w - 2 * pad, 46], y0 = 80, bh = TOP - 10 - y0, free = w - 2 * pad;
    const liver = [pad, y0, free * .36, bh], urine = [liver[0] + liver[2] + 7, y0, free * .14, bh];
    const tum = [urine[0] + urine[2] + 7, y0, w - pad - urine[0] - urine[2] - 7, bh];
    const cell = [tum[0] + tum[2] * .46, y0 + 16, tum[2] * .54 - 7, bh - 22], out = [tum[0], y0, tum[2] * .46, bh];
    const where = { B: band, M: liver, U: urine, T: out, C: cell };
    const frame = (r, col, fill) => { g.beginPath(); g.roundRect(r[0], r[1], r[2], r[3], 8); if (fill) { g.fillStyle = fill; g.fill(); } g.strokeStyle = col; g.lineWidth = 1.5; g.stroke(); };
    frame(band, L.css("--line"), L.css("--chip")); frame(liver, L.css("--line")); frame(urine, L.css("--line")); frame(tum, gold); frame(cell, gold);
    [[band, "blood", s.B], [liver, slim ? "liver, spleen" : "liver and spleen", s.M], [urine, "urine", s.U], [tum, "tumour", s.T + s.C]].forEach(([r, name, v]) => {
      g.font = `650 11.5px ${L.css("--font")}`; const one = `${name} ${pc(100 * v)}`, fits = g.measureText(one).width + 14 < r[2];
      L.text(g, fits ? one : name, r[0] + 7, r[1] + 14, { w: 650, s: 11.5, c: ink });
      if (!fits) L.text(g, pc(100 * v), r[0] + 7, r[1] + 28, { w: 650, s: 11.5, c: ink }); });
    L.text(g, "inside cells", cell[0] + 6, cell[1] + 13, { s: 11, c: L.css("--ink-2") });
    share();
    dots.forEach((d, i) => { const r = where[d.c];
      if (d.n) { d.tx = r[0] + 7 + R() * (r[2] - 14); d.ty = r[1] + (d.c === "C" ? 18 : 20) + R() * (r[3] - (d.c === "C" ? 26 : 28)); d.n = false; if (d.x < 1) { d.x = d.tx; d.y = d.ty; } }
      d.x += (d.tx - d.x) * .12; d.y += (d.ty - d.y) * .12;
      Paint.dot(g, d.c === "C" ? 1 : 0, d.x, d.y, d.c === "C" ? 4.5 : 3.6, d.c === "C" || d.c === "T" ? gold : d.c === "B" ? blue : grey, d.c === "C" ? { w: 1.4 } : {}); });

    const B = [44, TOP + 34, w - 12, h - 38], lg = v => Math.log10(Math.max(1e-4, v));
    const { X, Y } = L.axes(g, B, { x: [0, END], y: [-2, 2], xt: (slim ? [0, 12, 24, 36, 48] : [0, 6, 12, 18, 24, 30, 36, 42, 48]).map(v => [v, v + " h"]),
      yt: [[-2, "0.01%"], [-1, "0.1%"], [0, "1%"], [1, "10%"], [2, "100%"]], xl: "hours after the injection →", yl: "share of the dose ↑" });
    g.save(); g.beginPath(); g.rect(B[0], B[1], B[2] - B[0], B[3] - B[1]); g.clip();
    [[2, grey, [5, 5], 2, "taken out"], [1, blue, [], 2.6, "blood"], [3, gold, [], 2.6, "tumour"]].forEach(([i, col, dash, lw]) =>
      L.line(g, hist.map(v => [X(v[0]), Y(lg(100 * v[i]))]), col, lw, dash));
    L.line(g, [[X(t), B[1]], [X(t), B[3]]], grey, 1);
    [[s.B, blue, "blood"], [s.M + s.U, grey, "taken out"], [s.T + s.C, gold, "tumour"]].forEach(([v, col, name]) => {
      if (v < 1e-4) return; Paint.dot(g, 0, X(t), Y(lg(100 * v)), 4, col, { w: 1.5 });
      L.text(g, name, Math.min(X(t) + 8, B[2] - 4), Y(lg(100 * v)) - 7, { a: X(t) > B[2] - 70 ? "right" : "left", w: 650, c: col, halo: L.css("--card") }); });
    g.restore();
  });
  L.add(stage, "p", "fine", "Each dot is about one part in 120 of the dose. “Taken out” is the liver, the spleen and the urine together. The chart counts by hundredths of a per cent, so a line that looks low is still thousands of particles.");

  L.add(side, "p", "say", "Almost all of an injected dose is taken out by the liver and the spleen before it reaches anything. <b>Get more than 2 per cent of the dose inside the tumour's cells.</b>");
  const redo = () => { again(); if (!time.on) { march(END); S.draw(); } M.draw(); tell(); };
  L.slider(side, { label: "Size of the particle", min: 4, max: 300, step: 2, value: size, fmt: v => v + " nm" }, v => { size = v; redo(); });
  L.slider(side, { label: "Coat of polyethylene glycol", min: 0, max: 100, step: 5, value: coat, fmt: v => v ? v + "% of the surface" : "none" }, v => { coat = v; redo(); });
  L.slider(side, { label: "Gaps in the tumour's vessels", min: .3, max: 1.6, step: .1, value: leak, fmt: v => v < .6 ? "tight" : v < 1.1 ? "usual" : v < 1.45 ? "leaky" : "very leaky" }, v => { leak = v; redo(); });
  L.choice(side, "Targeting ligand", [["0", "No ligand"], ["1", "Targeting ligand"]], "0", v => { lig = +v; redo(); });
  const say = L.voice(side), row = L.add(side, "div", "acts");
  const time = L.clock(box, dt => { if (t < END) { march(8 * dt); tell(); M.draw(); } S.draw(); });
  L.play(row, time); L.button(row, "Inject again", redo);
  function tell() {
    const tum = 100 * (s.T + s.C), inside = 100 * s.C, gone = 100 * (s.M + s.U), urine = 100 * s.U;
    const when = half === null ? "" : half < 1 ? `Half the dose left the blood in ${Math.round(60 * half)} minutes. ` : `Half the dose left the blood in ${half.toFixed(1)} hours. `;
    if (t < END) return say(`${when}So far ${pc(tum)} of the dose has reached the tumour, ${pc(inside)} of it inside a cell.`);
    const verdict = urine > 50 ? "<b>Straight through the kidneys.</b> Under about 5.5 nm a particle is filtered out in minutes and never gets the chance to arrive."
      : inside > 2 ? "<b>That is a delivery.</b> A coat buys time in the blood, and time in the blood is what the tumour feeds on."
      : tum > 2 ? "<b>It arrived, but stayed outside.</b> Most of what reached the tumour is sitting between the cells. A ligand would carry it in."
      : coat < 25 ? "<b>Eaten before it arrived.</b> Without a coat the liver and spleen clear the dose in an hour or two."
      : size > 220 ? "<b>Too big for the gaps.</b> Large particles are cleared quickly and cannot cross into the tumour."
      : "<b>About what the field manages.</b> The median paper leaves 0.7 per cent of the dose in the tumour.";
    say(`${verdict} After two days: ${pc(gone)} in the liver, spleen and urine, ${pc(tum)} in the tumour, ${pc(inside)} of that inside a cell.`);
  }
  const mini = L.add(side, "div", "small"), M = L.canvas(mini, w => Math.min(132, w * .4), "A bar for each place the dose can be, as a share of the dose", (g, w, h) => {
    const names = [["M", "liver and spleen"], ["U", "urine"], ["B", "still in the blood"], ["T", "around the tumour"], ["C", "inside its cells"]];
    const x0 = 6, x1 = w - 6, row = (h - 8) / names.length, cols = { M: L.css("--ink-3"), U: L.css("--ink-3"), B: L.css("--link"), T: L.css("--gold"), C: L.css("--gold") };
    names.forEach(([k, name], i) => { const y = 6 + i * row, v = Math.max(0, Math.min(1, s[k]));
      g.fillStyle = L.css("--chip"); g.beginPath(); g.roundRect(x0, y, x1 - x0, row - 7, 3); g.fill();
      g.fillStyle = cols[k]; g.beginPath(); g.roundRect(x0, y, Math.max(1.5, v * (x1 - x0)), row - 7, 3); g.fill();
      if (k === "C") { g.strokeStyle = L.css("--card"); g.lineWidth = 1.2; g.stroke(); }
      L.text(g, `${name} ${pc(100 * v)}`, x0 + 6, y + (row - 7) / 2, { s: 11, b: "middle", c: L.css("--ink") }); });
  });
  L.add(side, "p", "fine", "The five bars always add up to the whole dose. Inside the cells is drawn on top of around the tumour because a particle must cross one to reach the other.");
  again(); if (time.on) tell(); else { march(END); tell(); }
};
