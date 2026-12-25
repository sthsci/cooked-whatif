/* A germinal centre: B cells copy themselves with mistakes, and only the best copies get help. Evolution in two weeks. */
Lab.models["b-cells"] = (box, L) => {
  "use strict";
  const R = Math.random, FOUND = 24, CAP = 240, TOP = 3, END = 28, // TOP: about a thousand times the starting fit. Beyond it B cells cannot tell which antibody is better (Foote and Eisen, 1995), so mutations gain less and less on the way there. END: two weeks, if a round takes half a day
     COL = [1, 2, 3, 4, 5, 6, 7, 8].map(i => "--fam" + i); let mut = .5, strict = .7, cells = [], round = 0, log = [], wait = 0, dead = [];
  const gauss = () => { let a = 0; for (let i = 0; i < 6; i++) a += R(); return (a - 3) / .7071; };
  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side"), LO = -1.5, HI = 3.6;
  const start = () => { cells = Array.from({ length: CAP }, (_, i) => ({ k: i % FOUND, a: 0, y: R(), x: 0, j: gauss() * .035 })); const base = Array.from({ length: FOUND }, () => gauss() * .22); cells.forEach(c => { c.a = base[c.k]; c.x = c.a; }); round = 0; dead = []; log = [[0, 0, FOUND]]; log[0][1] = mean(); };
  const mean = () => cells.reduce((t, c) => t + c.a, 0) / cells.length, clones = () => new Set(cells.map(c => c.k)).size;
  // half of the mutations change nothing, three in ten kill the cell, and of those that change the fit most make it worse (after Kepler and Perelson, 1993)
  function child(p) { const c = { k: p.k, a: p.a, x: p.x, j: gauss() * .035, y: L.clamp(p.y + (R() - .5) * .12, 0, 1) }; if (R() < mut) { const r = R(); if (r < .3) return null; if (r > .8) c.a += R() < .06 ? (.25 + R() * .45) * L.clamp((TOP - c.a) / .8, 0, 1) : -(.1 + R() * .7); } return c; }
  function turn() {
    const next = []; cells.forEach(p => { for (let i = 0; i < 2; i++) { const a = child(p); if (a) { const b = child(a), c = child(a); if (b) next.push(b); if (c) next.push(c); } } });
    const noise = .06 + 1.6 * (1 - strict) ** 1.5; next.forEach(c => { c.s = (strict > 0 ? c.a : 0) + gauss() * noise; }); next.sort((a, b) => b.s - a.s);
    dead = next.slice(CAP).filter(() => R() < .18).map(c => ({ ...c, l: 1 })); cells = next.slice(0, CAP); round++; log.push([round, mean(), clones()]);
  }
  const S = L.canvas(stage, w => Math.max(320, w * .66), "B cells as small marks: further right means a better fit to the virus, and cells that look alike are one founding cell's family", (g, w, h) => {
    const X = v => 16 + (L.clamp(v, LO, HI) - LO) / (HI - LO) * (w - 32), top = 40, bot = h - 44; g.font = `12px ${L.css("--font")}`;
    [-1, 0, 1, 2, 3].forEach(v => { g.strokeStyle = L.css("--grid"); g.lineWidth = 1; g.beginPath(); g.moveTo(X(v), top - 12); g.lineTo(X(v), bot + 8); g.stroke(); L.text(g, v < 0 ? (w < 460 ? "÷10" : "10× worse") : v ? `${L.nf(10 ** v)}×` : w < 460 ? "start" : "as at the start", X(v), h - 22, { a: "center", c: L.css("--ink-3"), s: 11.5 }); });
    L.line(g, [[X(TOP), top - 12], [X(TOP), bot + 8]], L.css("--ink-3"), 1.5, [4, 4]); L.text(g, "ceiling", X(TOP) + 6, top - 4, { c: L.css("--ink-3") });
    L.text(g, "how tightly its antibody holds the virus →", w - 14, h - 5, { a: "right", w: 600 }); L.text(g, round ? `Round ${round}` : "Day 0", 14, 24, { s: 17, w: 700, c: L.css("--ink") });
    dead.forEach(c => { g.globalAlpha = c.l * .3; L.dot(g, X(c.x), top + c.y * (bot - top) + 24 * (1 - c.l), 3, L.css("--ink-3")); }); g.globalAlpha = .88;
    // 24 families: eight colours, each plain, with a dot or with a bar. In accessible mode every colour has its own shape too
    const col = COL.map(L.css), sign = col.map(Paint.ink), z = Paint.size(1), ink = L.css("--ink"); g.lineWidth = .9; g.strokeStyle = ink;
    cells.forEach(c => { const x = X(c.x + c.j), y = top + c.y * (bot - top), q = c.k % 8; Paint.trace(g, q, x, y, 4.2 * z); g.fillStyle = col[q]; g.fill(); if (Paint.on) g.stroke(); if (c.k >= 16) { g.fillStyle = sign[q]; g.fillRect(x - 4 * z, y - .8 * z, 8 * z, 1.6 * z); } else if (c.k >= 8) L.dot(g, x, y, 1.7 * z, sign[q]); });
    g.globalAlpha = 1; const m = X(mean()); g.strokeStyle = L.css("--ink"); g.lineWidth = 2; g.beginPath(); g.moveTo(m, top - 14); g.lineTo(m, bot + 10); g.stroke(); const left = m > X(TOP) - 60; L.text(g, "average", m + (left ? -6 : 6), top - 4, { a: left ? "right" : "left", halo: L.css("--card"), w: 600 });
  });
  function tick(s) { cells.forEach(c => { c.x += (c.a - c.x) * Math.min(1, s * 6); }); dead.forEach(c => { c.l -= s * 1.6; }); dead = dead.filter(c => c.l > 0); wait += s; if (wait > .75 && round < END) { wait = 0; turn(); tell(); C.draw(); } S.draw(); }
  const again = () => { start(); wait = 0; tell(); S.draw(); C.draw(); if (L.still.matches) { for (let i = 0; i < 16; i++) turn(); cells.forEach(c => { c.x = c.a; }); tell(); S.draw(); C.draw(); } };
  L.add(side, "p", "say", "Every round, the cells copy themselves with mistakes. Then they compete for help from T cells, and most of them die.");
  const sets = L.choice(side, "Example", [["ok", "Healthy"], ["aid", "No mutation"], ["help", "Help at random"], ["fast", "Too many mistakes"]], "ok", k => { m.set(k === "aid" ? 0 : k === "fast" ? .95 : .5); q.set(k === "help" ? 0 : .7); sets.set(k); again(); });
  const m = L.slider(side, { label: "Chance of a mutation at each division", min: 0, max: 1, step: .01, value: mut, fmt: v => Math.round(100 * v) + "%" }, v => { mut = v; sets.set(""); });
  const q = L.slider(side, { label: "How strictly the fit decides who gets help", min: 0, max: 1, step: .01, value: strict, fmt: v => v === 0 ? "not at all" : v < .4 ? "loosely" : v < .8 ? "strictly" : "very strictly" }, v => { strict = v; sets.set(""); });
  const nums = L.add(side, "div", "nums3", `<div><b></b>as tight as at the start</div><div><b></b>of ${FOUND} families left</div>`), [fit, fam] = nums.querySelectorAll("b"), say = L.voice(side);
  function tell() { const f = 10 ** (mean() - log[0][1]), c = clones(); fit.textContent = f < .095 ? `1/${L.nf(+(1 / f).toPrecision(2))}` : `${f >= 10 ? L.nf(+f.toPrecision(2)) : f.toFixed(1)}×`; fam.textContent = c;
    say(round < 6 ? "Cells that look alike are one family. Watch some of them take over." : mut === 0 ? "Without mutation the best founder wins, and after that nothing improves. People who lack the enzyme AID have this. They cannot switch class either, so they have plenty of IgM, mostly of a poor fit, and little else." : strict === 0 ? "If anyone gets help, the mistakes pile up and the fit gets worse." : mut > .85 ? "Most changes do harm, so the fit climbs much more slowly: many good antibodies are spoiled again." : mean() > 2.4 ? "Near the ceiling. Beyond it a B cell cannot tell which antibody is better, so nothing pushes it further." : c <= 2 ? "One family has taken over: a clonal burst. Good against this virus, less good if it changes." : "Mistakes plus selection: an antibody that fits better every round."); }
  const mini = L.add(side, "div", "small"), C = L.canvas(mini, w => Math.min(190, w * .5), "Average fit by round, on a logarithmic scale", (g, w, h) => { const { X, Y } = L.axes(g, [44, 20, w - 8, h - 38], { x: [0, END], y: [-1, 3], xt: [0, 7, 14, 21, 28].map(v => [v, v]), yt: [-1, 0, 1, 2, 3].map(v => [v, v < 0 ? "÷10" : `${L.nf(10 ** v)}×`]), xl: "round →", yl: "average fit ↑" }); L.line(g, log.map(([r, a]) => [X(r), Y(L.clamp(a - log[0][1], -1, 3))]), L.css("--link"), 2.4); });
  const row = L.add(side, "div", "acts"), time = L.clock(box, tick); L.play(row, time); L.button(row, "Start again", again);
  again();
};
