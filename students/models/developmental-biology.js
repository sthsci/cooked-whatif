/* One chemical made at one end of a row of cells, spreading and being destroyed as it goes. Each cell reads how much it
   can see and takes one of three fates. Double what is made and watch the stripes move, or hardly move. */
Lab.models["developmental-biology"] = (box, L) => {
  "use strict";
  const M = 150, CELLS = 30, WIDE = M / CELLS, T1 = .3, T2 = .08, R = Math.random;
  const gauss = () => Math.sqrt(-2 * Math.log(1 - R())) * Math.cos(2 * Math.PI * R());
  let src = 1, reach = 22, noise = 0, rule = "steady", twice = false, c = new Float64Array(M), luck = [], mark = null, clock = 0;
  const D = 1, scratch = new Float64Array(M);
  const kOf = () => D / (reach * reach), made = () => (twice ? 2 : 1) * src * Math.sqrt(D * kOf());
  const loss = v => rule === "steady" ? kOf() * v : kOf() / .3 * v * v; // the second rule: the signal speeds up its own destruction
  function march(steps) { const dt = .2 / D, k = made(), d = scratch;
    for (let n = 0; n < steps; n++) {
      for (let i = 0; i < M; i++) { const l = c[i === 0 ? 1 : i - 1], r = c[i === M - 1 ? M - 2 : i + 1]; d[i] = D * (l + r - 2 * c[i]) - loss(c[i]); }
      for (let i = 0; i < M; i++) c[i] = Math.max(0, c[i] + dt * d[i]); c[0] += 2 * dt * k; } clock += steps * dt; }
  /* where a threshold sits once the row has settled, worked out from the same two equations on a row with no end:
     a steady rate gives C0 e^(-x/reach); the other gives 1.8 reach^2 / (x + x0)^2, with x0 = reach (3.6 / source)^(1/3) */
  const rest = (T, f, self) => self ? reach * Math.sqrt(1.8 / T) - reach * Math.cbrt(3.6 / f) : reach * Math.log(f / T);
  const read = (a, i) => a[Math.min(M - 1, Math.round((i + .5) * WIDE))] * (1 + noise * (luck[i] || 0));
  const fate = (a, i) => { const v = read(a, i); return v > T1 ? 0 : v > T2 ? 1 : 2; };
  const edge = (a, T) => { for (let i = 1; i < M; i++) if (a[i] < T) return (i - 1 + (a[i - 1] - T) / Math.max(1e-9, a[i - 1] - a[i])) / WIDE; return CELLS; };
  const deal = () => { luck = Array.from({ length: CELLS }, gauss); };
  const again = (keep) => { if (!keep) mark = null; c = new Float64Array(M); clock = 0; if (!time.on) march(9000); S.draw(); M2.draw(); tell(); };

  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
  const S = L.canvas(stage, w => w < 460 ? 330 : 360, "A falling curve of one chemical along a row of thirty cells, with two thresholds, and the row below coloured by what each cell reads.", (g, w, h) => {
    const slim = w < 460, blue = L.css("--link"), gold = L.css("--gold"), grey = L.css("--ink-3"), top = Math.max(1.25, 1.1 * c[0]);
    const B = [40, 18, w - 12, h - 112], { X, Y } = L.axes(g, B, { x: [0, CELLS], y: [0, top],
      xt: (slim ? [0, 10, 20, 30] : [0, 5, 10, 15, 20, 25, 30]).map(v => [v, String(v)]), yt: [[T2, "low"], [T1, "high"]], xl: "cell number →", yl: "how much of the signal ↑" });
    g.save(); g.beginPath(); g.rect(B[0], B[1], B[2] - B[0], B[3] - B[1]); g.clip();
    const pts = []; for (let i = 0; i < M; i++) pts.push([X(i / WIDE), Y(c[i])]);
    L.line(g, pts, blue, 2.6);
    if (mark) mark.forEach(v => L.line(g, [[X(v), B[1]], [X(v), B[3]]], grey, 1.5, [4, 4]));
    g.restore();
    const y0 = h - 86, bh = 34, bw = (B[2] - B[0]) / CELLS, cols = [blue, gold, grey];
    for (let i = 0; i < CELLS; i++) { const f = fate(c, i), x = B[0] + i * bw;
      g.fillStyle = cols[f]; g.globalAlpha = f === 1 ? .55 : f === 2 ? .3 : .85; g.beginPath(); g.roundRect(x + 1, y0, bw - 2, bh, 3); g.fill(); g.globalAlpha = 1;
      if (Paint.on) Paint.dot(g, f, x + bw / 2, y0 + bh / 2, 4, L.css("--ink"), {}); }
    if (mark) mark.forEach(v => L.line(g, [[B[0] + v * bw, y0 - 4], [B[0] + v * bw, y0 + bh + 4]], L.css("--ink"), 1.5, [4, 4]));
    L.text(g, "front", B[0] + 4, y0 + bh + 16, { s: 11.5, c: L.css("--ink-2") });
    L.text(g, "back", B[2] - 4, y0 + bh + 16, { s: 11.5, a: "right", c: L.css("--ink-2") });
    L.text(g, mark ? "dashed: where the stripes were before" : "the row of cells, each with the fate it reads", (B[0] + B[2]) / 2, y0 + bh + 16, { s: 11.5, a: "center", c: L.css("--ink-3") });
  });
  L.add(stage, "p", "fine", "Three fates: a cell that sees a lot, a cell that sees a little, and a cell that sees almost none. The thresholds never move. Everything else can.");

  L.add(side, "p", "say", "A cell can only know where it is from what it can see. <b>Put the end of the second stripe past cell 10, then double what is made and keep both stripes within a cell and a half of where they were.</b>");
  L.slider(side, { label: "How much is made at the left", min: .4, max: 3, step: .1, value: src, fmt: v => "×" + v.toFixed(1) }, v => { src = v; again(true); });
  L.slider(side, { label: "How far the signal reaches", min: 8, max: 45, step: 1, value: reach, fmt: v => (v / WIDE).toFixed(1) + " cells" }, v => { reach = v; again(true); });
  L.slider(side, { label: "Noise in each cell's reading", min: 0, max: .3, step: .02, value: noise, fmt: v => v ? "about " + Math.round(100 * v) + "%" : "none" }, v => { noise = v; S.draw(); tell(); });
  L.choice(side, "How the signal is destroyed", [["steady", "At a steady rate"], ["self", "Faster where there is more"]], "steady", v => { rule = v; again(true); });
  const say = L.voice(side), row = L.add(side, "div", "acts");
  const time = L.clock(box, dt => { march(Math.min(60, Math.round(900 * dt))); S.draw(); tell(); });
  L.play(row, time);
  const dbl = L.button(row, "Double what is made", () => { if (!twice) mark = [edge(c, T1), edge(c, T2)]; twice = !twice; dbl.textContent = twice ? "Halve it again" : "Double what is made"; again(true); });
  L.button(row, "New embryo", () => { deal(); again(false); dbl.textContent = "Double what is made"; twice = false; });
  const cell = v => v >= CELLS ? "past the end of the row" : "cell " + v.toFixed(1);
  function tell() {
    const e1 = edge(c, T1), e2 = edge(c, T2);
    if (!mark) return say(`The first stripe ends at ${cell(e1)}, the second at ${cell(e2)}.${clock < 800 ? " Still settling." : ""}`);
    const d1 = Math.abs(e1 - mark[0]), d2 = Math.abs(e2 - mark[1]), worst = Math.max(d1, d2);
    const far = e2 >= 10, verdict = worst < 1.5 && far ? "<b>The stripes stayed where they were.</b> A signal that speeds up its own destruction eats the extra, so the far part of the gradient hardly notices how much was made."
      : worst < 1.5 ? "<b>They stayed put, but they are crowded at the front.</b> The second stripe has to end past cell 10 to count."
      : worst < 2.5 ? "<b>Nearly.</b> The boundaries moved by about two cells."
      : rule === "steady" ? `<b>Everything shifted.</b> At a steady rate of destruction, doubling the source moves every boundary the same distance, ${(reach * Math.LN2 / WIDE).toFixed(1)} cells here, whatever the threshold.`
      : "<b>It still moved.</b> This rule helps most when the stripes sit far out, where the shape of the curve no longer remembers the source.";
    say(`${verdict} The first stripe now ends at ${cell(e1)}, ${d1 < .05 ? "where it was" : `${d1.toFixed(1)} cells from where it was`}; the second at ${cell(e2)}, ${d2.toFixed(1)} away.`);
  }
  const mini = L.add(side, "div", "small"), M2 = L.canvas(mini, w => Math.min(190, w * .55), "Where the first boundary would sit for sources from a quarter to four times the usual, under each of the two rules", (g, w, h) => {
    const xs = [.25, .4, .6, .8, 1, 1.4, 2, 2.8, 4], { X, Y } = L.axes(g, [34, 18, w - 10, h - 36], { x: [Math.log2(.25), 2], y: [0, CELLS],
      xt: [[-2, "¼"], [0, "usual"], [2, "×4"]], yt: [0, 10, 20, 30].map(v => [v, String(v)]), xl: "how much is made →", yl: "where the second stripe ends ↑" });
    [[false, L.css("--ink-3"), [5, 5]], [true, L.css("--link"), []]].forEach(([self, col, dash]) => {
      const pts = xs.map(f => [X(Math.log2(f)), Y(Math.max(0, Math.min(CELLS, rest(T2, src * f, self) / WIDE)))]);
      L.line(g, pts, col, self === (rule === "self") ? 2.6 : 1.8, dash); });
    L.text(g, "steady", X(1.1), Y(CELLS * .93), { s: 11, c: L.css("--ink-3"), halo: L.css("--card") });
    L.text(g, "faster where there is more", X(-1.9), Y(CELLS * .06), { s: 11, c: L.css("--link"), halo: L.css("--card") });
  });
  L.add(side, "p", "fine", "Where the second stripe would end on a row with no end, under each rule. The flatter the line, the less the pattern cares how much is made.");
  deal(); again(false);
};
