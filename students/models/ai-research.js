/* Double descent, computed live: least squares with more and more random waves. The error falls, explodes where there are as many waves as points, and falls again. */
Lab.models["ai-research"] = (box, L) => {
  "use strict";
  const P = 1000, MANY = 60, NMAX = 40, PI = Math.PI, R2 = Math.SQRT2, lg = Math.log10;
  let p = 1, n = 20, noise = .2, pen = 0, z = 0, turn = 0, fit = null, own = [], mid = [], grid = [], small = [1, 1];
  // The truth: a sum of two waves that fit nowhere exactly. f[k] is its share of the k-th building block: 1, then √2 cos(kπx)
  const truth = x => .8 * Math.sin(6.4 * x - 3.2) + .35 * Math.cos(14 * x - 7), size = Float64Array.from({ length: P }, (_, k) => k ? 1 / k : 1);
  const share = (w, a, k) => { const b = v => (Math.cos(a) - Math.cos(v + a)) / v; return (b(w + k * PI) + b(w - k * PI)) / 2; }, f = Float64Array.from({ length: P }, (_, k) => (k ? R2 : 1) * (.8 * share(6.4, -3.2, k) + .35 * share(14, PI / 2 - 7, k))), whole = f.reduce((s, v) => s + v * v, 0);
  // One deal: the order in which the waves join, drawn by lot with slow waves likelier, and where the points fall and how far off they are
  const dice = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }, start = Math.random() * 1e9 | 0, deals = [];
  const deal = i => { if (deals[i]) return deals[i]; const r = dice(start + 7919 * i), key = Float64Array.from({ length: P }, (_, k) => -Math.log(-Math.log(r() + 1e-12)) - 1.5 * Math.log(k + 1)); return deals[i] = { o: Int16Array.from(key.keys()).sort((a, b) => key[b] - key[a]), u: Array.from({ length: NMAX }, r), e: Array.from({ length: NMAX }, () => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * PI * r())) }; };
  // Solves M a = b for a symmetric positive matrix (Cholesky's method); M is overwritten
  function solve(M, b, m) {
    for (let i = 0; i < m; i++) for (let j = 0; j <= i; j++) { let s = M[i * m + j]; for (let k = 0; k < j; k++) s -= M[i * m + k] * M[j * m + k]; M[i * m + j] = i === j ? Math.sqrt(Math.max(s, 1e-14)) : s / M[j * m + j]; }
    const a = b.slice(0, m); for (let i = 0; i < m; i++) { for (let k = 0; k < i; k++) a[i] -= M[i * m + k] * a[k]; a[i] /= M[i * m + i]; } for (let i = m - 1; i >= 0; i--) { for (let k = i + 1; k < m; k++) a[i] -= M[k * m + i] * a[k]; a[i] /= M[i * m + i]; } return a;
  }
  /* The fits of one deal for every size in the list. Fewer waves than points: ordinary least squares. More: of all sums that hit every point, the one with the smallest weights. A penalty joins the two. */
  function learn(D, sizes, keep) {
    const X = D.u.slice(0, n), y = X.map((x, i) => truth(x) + noise * D.e[i]), C = new Float64Array(n * P), K = new Float64Array(n * n), res = []; let known = 0, j = 0;
    for (let i = 0; i < n; i++) { const c = Math.cos(PI * X[i]); let a = 1, b = c; for (let k = 0; k < P; k++) { C[k * n + i] = k ? R2 * a : 1; const t = 2 * c * b - a; a = b; b = t; } }
    for (const q of sizes) {
      for (; j < q; j++) { const k = D.o[j], s2 = size[k] ** 2, c = k * n; known += f[k] ** 2; for (let a = 0; a < n; a++) { const v = s2 * C[c + a]; for (let b = 0; b <= a; b++) K[a * n + b] += v * C[c + b]; } }
      const w = new Float64Array(q); let miss = whole - known, off = 0;
      if (pen || q >= n) { const M = K.slice(); for (let i = 0; i < n; i++) M[i * n + i] += pen + 1e-13; const a = solve(M, y, n); for (let i = 0; i < q; i++) { const c = D.o[i] * n; let s = 0; for (let b = 0; b < n; b++) s += C[c + b] * a[b]; w[i] = s * size[D.o[i]] ** 2; } }
      else { const M = new Float64Array(q * q), b = new Float64Array(q); for (let i = 0; i < q; i++) { const c = D.o[i] * n; for (let t = 0; t < n; t++) b[i] += C[c + t] * y[t]; for (let k = 0; k <= i; k++) { const d = D.o[k] * n; let s = 0; for (let t = 0; t < n; t++) s += C[c + t] * C[d + t]; M[i * q + k] = s; } } w.set(solve(M, b, q)); }
      for (let i = 0; i < q; i++) miss += (w[i] - f[D.o[i]]) ** 2; // the blocks are orthogonal, so the distance between two curves is a sum over them
      for (let t = 0; t < n; t++) { let s = -y[t]; for (let i = 0; i < q; i++) s += w[i] * C[D.o[i] * n + t]; off += s * s; }
      miss = Math.sqrt(Math.max(miss, 0)); off = Math.sqrt(off / n); res.push(keep ? { X, y, w, o: D.o, miss, off } : [miss, off]);
    }
    return res;
  }
  const middle = a => a.sort((x, y) => x - y)[a.length >> 1];
  function survey(times) { // the typical miss for every size: the middle one of many deals
    grid = [...new Set([1, 2, 3, 4, 5, 6, 8, 10, 13, 17, 22, 29, 38, 50, 66, 87, 115, 170, 260, 400, 630, 1000, n - 3, n - 2, n - 1, n, n + 1, n + 2, n + 4])].filter(q => q > 0).sort((a, b) => a - b);
    own = learn(deal(turn), grid); const all = Array.from({ length: times }, (_, i) => learn(deal(turn + 1 + i), grid)); mid = grid.map((_, g) => [0, 1].map(k => middle(all.map(r => r[g][k])))); small = grid.reduce((s, q, g) => q < n && mid[g][0] < s[1] ? [q, mid[g][0]] : s, [1, 9]);
  }
  const refit = () => { fit = learn(deal(turn), [p], true)[0]; };

  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side"), M = 360, table = new Float32Array((M + 1) * P); for (let i = 0; i <= M; i++) for (let k = 0; k < P; k++) table[i * P + k] = k ? R2 * Math.cos(k * PI * i / M) : 1;
  const S = L.canvas(stage, w => w < 460 ? 430 : 560, "Points measured with errors, the true curve and the curve that the model draws, above a picture of the waves it uses", (g, w, h) => {
    const ink = L.css("--ink"), net = L.css("--link"), grey = L.css("--ink-3"), slim = w < 460, H = slim ? 118 : 150, B = [34, 24, w - 8, h - H - 44], { X, Y } = L.axes(g, B, { x: [0, 1], y: [-2.2, 2.2], yt: [-2, -1, 0, 1, 2].map(v => [v, v < 0 ? "−" + -v : v]), xl: "question →", yl: "answer ↑" });
    g.save(); g.beginPath(); g.rect(B[0], B[1], B[2] - B[0], B[3] - B[1]); g.clip(); const a = [], b = [], m = fit.w.length;
    for (let i = 0; i <= M; i++) { a.push([X(i / M), Y(truth(i / M))]); let s = 0; const t = i * P; for (let j = 0; j < m; j++) s += fit.w[j] * table[t + fit.o[j]]; b.push([X(i / M), Y(L.clamp(s, -60, 60))]); }
    L.line(g, a, grey, 2, [5, 5]); L.line(g, b, net, 2.8); fit.X.forEach((x, i) => Paint.dot(g, 3, X(x), Y(fit.y[i]), 5, L.css("--gold"), { w: 1.5 })); g.restore();
    // the waves in use: one line each, from slow to fast, as long as the wave is high
    const T = [34, h - H, w - 8, h - 38], A = L.axes(g, T, { x: [-.12, 3], y: [-4, 2.3], xt: [[0, "slow"], [2.99, "fast"]], yt: [[-2, "0.01"], [0, "1"], [2, "100"]], yl: slim ? "size of each wave ↑" : "how large each wave is ↑", xl: `${L.nf(p)} ${p === 1 ? "wave" : "waves"} in use` });
    g.strokeStyle = net; g.lineWidth = p < 60 ? 2 : 1; g.beginPath(); for (let j = 0; j < m; j++) { const v = lg(Math.abs(fit.w[j]) + 1e-9), x = A.X(lg(Math.max(fit.o[j], .85))); if (v > -4) { g.moveTo(x, T[3]); g.lineTo(x, A.Y(Math.min(v, 2.3))); } } g.stroke();
  });
  const num = L.add(stage, "div", "nums3", "<div><b></b>typical miss at its points</div><div><b></b>typical miss everywhere</div>").querySelectorAll("b");
  L.add(stage, "p", "fine", "Points: the measurements. Dashed: the truth, which the model never sees. Solid: what the model says. Below: every wave it uses, on a logarithmic scale.");
  L.add(side, "p", "say", "This model answers with a sum of waves. More waves make a bigger model. <b>Find the worst size. Then find one that does better than every small size.</b>");
  const all = () => { refit(); tell(); S.draw(); C.draw(); }, slow = s => { s.el.addEventListener("change", () => { survey(MANY); all(); }); return s; }, set = f => v => { f(v); survey(12); all(); };
  const knob = L.slider(side, { label: "Size of the model", min: 0, max: 3, step: .01, value: 0, fmt: v => `${L.nf(Math.round(10 ** v))} ${v < .15 ? "wave" : "waves"}` }, v => { z = v; p = Math.round(10 ** v); if (time.on) time.set(false); all(); });
  slow(L.slider(side, { label: "Points to learn from", min: 6, max: NMAX, step: 1, value: n }, set(v => { n = v; })));
  slow(L.slider(side, { label: "Error of each point", min: 0, max: .5, step: .02, value: noise, fmt: v => v ? `about ${v.toFixed(2)}` : "none" }, set(v => { noise = v; })));
  slow(L.slider(side, { label: "Penalty on large waves", min: -5.2, max: 0, step: .2, value: -5.2, fmt: v => v < -5.1 ? "none" : String(+(10 ** v).toPrecision(1)) }, set(v => { pen = v < -5.1 ? 0 : 10 ** v; })));
  const say = L.voice(side), row = L.add(side, "div", "acts"), two = v => v < .995 ? v.toFixed(2) : v < 9.95 ? v.toFixed(1) : L.nf(+v.toPrecision(2));
  function tell() {
    const t = fit.miss, r = p / n, bump = mid[grid.indexOf(n)][0], each = Math.round(r), much = two(t), old = two(small[1]); num[0].textContent = fit.off < .005 ? "0" : two(fit.off); num[1].textContent = much;
    say(pen && bump < 1.25 * small[1] ? `<b>No explosion.</b> With this penalty the model no longer insists on hitting every point, so there is no worst size in the middle. ${r > 4 ? `At ${L.nf(p)} waves it is off by ${much}.` : "Now make it as big as you like."}`
      : r < .7 ? `<b>Small and modest.</b> ${p === 1 ? "One wave" : `${p} waves`} cannot pass through ${n} points${noise ? ", so the errors partly average out" : ""}. It is off by ${much}. ${p >= small[0] * .8 ? "The old advice was to stop about here." : "A few more would help."}`
      : r < 1.5 ? `<b>${t > 2.5 * small[1] ? "About the worst size there is." : noise ? "Close to the worst size, though these points are kind." : "Close to the worst size, but without errors that does little harm."}</b> ${p < n ? `Almost as many waves as points: it can nearly hit them all` : p === n ? `As many waves as points: there is exactly one way to hit them all` : `Hardly more waves than points: there are few ways to hit them all`}, and it takes large waves that cancel out there and nowhere else. It is off by ${much}.${pen ? " The penalty is still too small." : ""}`
      : r < 6 && t > small[1] * .8 ? `<b>Past the peak.</b> Now many different sums hit every point, and the rule takes the one with the smallest waves. The more there are to choose from, the calmer it gets. Off by ${much}.`
      : t < small[1] ? `<b>${each} waves for every point, and calm.</b> It ${noise ? "has learned every error by heart, which" : "is far too big for the job, which"} was supposed to be fatal. Yet it is off by only ${much}. The best small size typically manages ${old}.`
      : `<b>${each} waves for every point, and it has calmed down.</b> Off by ${much}, where the best small size typically manages ${old}. ${noise > .3 ? "With errors this large, learning them by heart does cost something." : "Try “Deal again”: some sets of points are unlucky."}`);
  }
  const mini = L.add(side, "div", "small"), C = L.canvas(mini, w => Math.min(260, w * .66), "The typical miss against the size of the model, both on logarithmic scales: it falls, rises to a peak where there are as many waves as points, and falls again", (g, w, h) => {
    const top = Math.max(1, ...mid.map(v => lg(v[0]) + .15)), hi = Math.min(3, top), B = [40, 20, w - 10, h - 38], { X, Y } = L.axes(g, B, { x: [0, 3], y: [-1.3, hi], xt: [0, 1, 2, 3].map(v => [v, L.nf(10 ** v)]), yt: [[-1, "0.1"], [0, "1"], [1, "10"], [2, "100"], [3, "1,000"]].filter(v => v[0] <= hi), xl: "size: number of waves →", yl: "typical miss ↑" }), at = (q, v) => [X(lg(q)), Y(lg(Math.max(v, 1e-6)))], ink = L.css("--ink-2"), nx = X(lg(n)), left = n > 14;
    g.save(); g.beginPath(); g.rect(B[0], B[1], B[2] - B[0], B[3] - B[1]); g.clip();
    L.line(g, [[nx, B[1]], [nx, B[3]]], ink, 1, [2, 3]); L.line(g, [at(1, small[1]), at(P, small[1])], L.css("--gold"), 1.5); g.globalAlpha = .55; L.line(g, grid.map((q, i) => at(q, own[i][0])), L.css("--link"), 1.1); g.globalAlpha = 1;
    L.line(g, grid.map((q, i) => at(q, mid[i][1])), ink, 1.8, [5, 4]); L.line(g, grid.map((q, i) => at(q, mid[i][0])), L.css("--link"), 2.8); g.restore();
    L.text(g, `${n} points`, nx + (left ? -6 : 6), B[1] + 15, { a: left ? "right" : "left", s: 11.5, w: 650, halo: L.css("--card") });
    Paint.dot(g, 1, X(lg(p)), L.clamp(Y(lg(Math.max(fit.miss, 1e-6))), B[1], B[3]), 5.5, L.css("--link"), { w: 2, ring: L.css("--ink") });
  });
  L.add(side, "p", "fine", `Thick: the middle one of ${MANY} deals. Thin, with the marker: the points on the left. Dashed: the miss at the points themselves. The level line is the best that a model with fewer waves than points typically does.`);
  const time = L.clock(box, s => { if (z >= 3) return time.set(false); z = Math.min(3, z + .24 * s); knob.set(z, false); const q = Math.round(10 ** knob.v); if (q !== p) { p = q; all(); } });
  time.heard.push(on => { if (on && z >= 3) { z = 0; p = 1; } }); L.play(row, time); L.button(row, "Deal again", () => { turn += MANY + 1; if (turn > 900) deals.length = turn = 0; survey(MANY); all(); });
  survey(MANY); if (L.still.matches) { p = n; z = lg(n); knob.set(z, false); } all();
};
