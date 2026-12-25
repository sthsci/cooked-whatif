/* Bacteria against neutrophils: why it is the number of neutrophils per millilitre that decides, not how many there are for each microbe. */
Lab.models["cell-immunology"] = (box, L) => {
  "use strict";
  const K = 2e-8, EACH = 2e5, DISH = 60, MOST = 520, FAST = 5;                 // K: ml per neutrophil per minute (Li and others, 2002); a drawn cell stands for EACH per ml; 1 s on screen = FAST minutes
  let N = 4e6, g0 = Math.LN2 / 87, t = 0, bugs = [], cells = [], path = [], pops = [], due = 0, end = "";
  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side"), R = Math.random, short = v => v >= 1e6 ? (v / 1e6).toFixed(v < 1e7 ? 1 : 0).replace(/\.0$/, "") + " million" : L.nf(Math.round(v / 1e3) * 1e3);
  const S = L.canvas(stage, w => Math.max(300, w * .62), "A drop of blood: bacteria as small round pairs, neutrophils as large cells that chase and eat them", (g, w, h) => {
    const bug = L.css("--link"), cell = L.css("--gold"), on = Paint.on, line = on ? L.css("--ink") : cell, z = Paint.size(1);
    pops.forEach(p => { g.globalAlpha = p.l; g.strokeStyle = line; g.lineWidth = 2; g.beginPath(); g.arc(p.x * w, p.y * h, 5 + 12 * (1 - p.l), 0, 7); g.stroke(); }); g.globalAlpha = 1;
    bugs.forEach(b => { g.save(); g.translate(b.x * w, b.y * h); g.rotate(b.a); g.scale(z, z); g.fillStyle = bug; g.beginPath(); g.arc(-2, 0, 2.4, 0, 7); g.moveTo(4.4, 0); g.arc(2, 0, 2.4, 0, 7); g.fill(); g.restore(); });
    cells.forEach(c => { const x = c.x * w, y = c.y * h; g.globalAlpha = on ? .4 : .2; L.dot(g, x, y, 13, cell); g.globalAlpha = 1; g.strokeStyle = line; g.lineWidth = 1.6; g.beginPath(); g.arc(x, y, 13, 0, 7); g.stroke(); [[-4, -2], [3, -4], [2, 4]].forEach(([i, j]) => { L.dot(g, x + i, y + j, 3.6, cell); if (on) { g.lineWidth = 1; g.strokeStyle = line; g.stroke(); } }); });
    if (end) { g.fillStyle = L.css("--card"); g.globalAlpha = .82; g.fillRect(0, h / 2 - 26, w, 52); g.globalAlpha = 1; L.text(g, end, w / 2, h / 2 + 7, { a: "center", s: 21, w: 700, c: L.css("--ink") }); }
  });
  const fresh = () => { bugs = Array.from({ length: DISH }, () => ({ x: R(), y: R(), a: R() * 6.3 })); path = [[0, DISH]]; t = due = 0; end = ""; pops = []; people(); };
  const people = () => { const m = Math.round(N / EACH); while (cells.length > m) cells.pop(); while (cells.length < m) cells.push({ x: R(), y: R() }); };
  function tick(s) {
    if (end) return; const dt = s * FAST; t += dt; const B = bugs.length;
    due += K * N * B * dt; // how many should be eaten now
    for (let i = 0; i < B && bugs.length < MOST; i++) if (R() < g0 * dt) { const b = bugs[i]; bugs.push({ x: L.clamp(b.x + (R() - .5) * .03, .01, .99), y: L.clamp(b.y + (R() - .5) * .04, .01, .99), a: b.a + R() }); }
    bugs.forEach(b => { b.x = L.clamp(b.x + (R() - .5) * .0035, .01, .99); b.y = L.clamp(b.y + (R() - .5) * .0045, .01, .99); b.a += (R() - .5) * .3; });
    while (due >= 1 && bugs.length && cells.length) { due--; let c = cells[R() * cells.length | 0], best = 0, d = 9; bugs.forEach((b, i) => { const q = Math.hypot(b.x - c.x, (b.y - c.y) * .7); if (q < d) { d = q; best = i; } }); const b = bugs[best]; c.tx = b.x; c.ty = b.y; pops.push({ x: b.x, y: b.y, l: 1 }); bugs.splice(best, 1); }
    cells.forEach(c => { if (c.tx == null || R() < .01) { c.tx = R(); c.ty = R(); } c.x += (c.tx - c.x) * Math.min(1, s * 5); c.y += (c.ty - c.y) * Math.min(1, s * 5); });
    pops.forEach(p => { p.l -= s * 2.2; }); pops = pops.filter(p => p.l > 0);
    path.push([t, bugs.length]); if (path.length > 900) path = path.filter((_, i) => i % 2 === 0);
    if (!bugs.length) end = `Cleared in ${Math.round(t)} minutes`; else if (bugs.length >= MOST) end = `Overrun after ${t < 90 ? Math.round(t) + " minutes" : (t / 60).toFixed(1) + " hours"}`; else if (t > 600) end = "Ten hours on, still a draw"; if (end) tell();
    S.draw(); C.draw();
  }
  L.add(side, "p", "say", "Bacteria double. Neutrophils eat them. Who wins depends on one number.");
  const sets = L.choice(side, "Example", [["ok", "Healthy blood"], ["low", "After chemotherapy"], ["edge", "On the edge"]], "ok", k => { neu.set(Math.log10(k === "ok" ? 4e6 : k === "low" ? 1e5 : 4e5)); grow.set(87); sets.set(k); fresh(); S.draw(); });
  const again = () => { sets.set(""); people(); if (end) fresh(); tell(); C.draw(); if (!time.on) S.draw(); };
  const neu = L.slider(side, { label: "Neutrophils per millilitre", min: 4.7, max: 7, step: .01, value: Math.log10(N), fmt: v => short(10 ** v) }, v => { N = 10 ** v; again(); });
  const grow = L.slider(side, { label: "Bacteria double every", min: 25, max: 180, step: 1, value: 87, fmt: v => `${v} min` }, v => { g0 = Math.LN2 / v; again(); });
  const say = L.voice(side), tell = () => { const c = g0 / K, r = N / c; say((end ? `<b>${end}.</b> ` : "") + `The line is at <b>${short(+c.toPrecision(2))}</b> neutrophils per ml: growth rate ÷ killing rate. ` + (r > 1.12 ? "You are above it, so in this model the bacteria lose, however many there are." : r < .89 ? "You are below it, so in this model the bacteria win, however few there are." : "You are on it: neither side gets ahead.")); };
  const mini = L.add(side, "div", "small"), C = L.canvas(mini, w => Math.min(210, w * .56), "Number of bacteria over time, on a logarithmic scale", (g, w, h) => {
    const T = Math.max(120, Math.ceil(t / 60) * 60), top = Math.log10(700), { X, Y } = L.axes(g, [38, 20, w - 8, h - 38], { x: [0, T], y: [0, top], xt: [0, .5, 1].map(q => [q * T, `${Math.round(q * T / 6) / 10} h`]), yt: [1, 10, 100].map(v => [Math.log10(v), v]), xl: "time →", yl: "bacteria in the drop ↑" });
    const e = []; for (let q = 0; q <= T; q += T / 80) { const v = Math.log10(DISH) + (g0 - K * N) * q / Math.LN10; if (v >= 0 && v <= top) e.push([X(q), Y(v)]); } L.line(g, e, L.css("--ink-3"), 1.5, [4, 4]);
    L.line(g, path.filter(p => p[1]).map(p => [X(p[0]), Y(Math.log10(p[1]))]), L.css("--link"), 2.2);
  });
  L.add(side, "p", "fine", `Dashed: the equation. Solid: this drop. Each cell drawn stands for ${L.nf(EACH)} per ml, and one second here is ${FAST} minutes.`);
  const row = L.add(side, "div", "acts"), time = L.clock(box, tick); L.play(row, time); L.button(row, "New drop", () => { fresh(); tell(); S.draw(); C.draw(); });
  fresh(); tell(); setTimeout(() => { S.draw(); C.draw(); }, 50);
};
