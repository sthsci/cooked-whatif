/* A physics-informed network: 32 small units learn how a swing moves from a few measurements, with or without the law of motion. */
Lab.models["scientific-ml"] = (box, L) => {
  "use strict";
  const H = 32, C = 60, END = 12, SEEN = 4, STEPS = 6000, ROPE = 2.4, G = 9.81, RUB = .24, A = .7, K0 = G / ROPE, c = 2 / END, DEG = 180 / Math.PI, R = Math.random;
  const gauss = () => Math.sqrt(-2 * Math.log(1 - R())) * Math.cos(2 * Math.PI * R());
  let n = 10, noise = 3, weight = 0, law = "right", now = 0, k = 0, near = 0, far = 0, seen = [], hist = [], luck;
  // the real swing: angle'' = -rub angle' - g/rope sin(angle), let go at 40 degrees, solved in small steps (Runge and Kutta's method)
  const real = [], h = END / 1200, acc = (y, v) => -RUB * v - K0 * Math.sin(y);
  for (let i = 0, y = 40 / DEG, v = 0; i <= 1200; i++) { real.push(y); const a = acc(y, v), v2 = v + h / 2 * a, b = acc(y + h / 2 * v, v2), v3 = v + h / 2 * b, d = acc(y + h / 2 * v2, v3), v4 = v + h * d, e = acc(y + h * v3, v4); y += h / 6 * (v + 2 * v2 + 2 * v3 + v4); v += h / 6 * (a + 2 * b + 2 * d + e); }
  const truth = t => real[Math.round(L.clamp(t, 0, END) / h)];
  // the network: angle(t) = A (sum of a tanh(w s + b) + bias), with s = time scaled to -1 … 1. p holds w, b, a, the bias and the logarithm of the rope it believes in
  const P = 3 * H + 2, p = new Float64Array(P), g = new Float64Array(P), m = new Float64Array(P), q = new Float64Array(P), z = new Float64Array(H);
  const out = t => { let u = p[3 * H]; for (let j = 0; j < H; j++) u += p[2 * H + j] * Math.tanh(p[j] * (c * t - 1) + p[H + j]); return A * u; }, rope = () => Math.exp(p[P - 1]);
  function step() {
    g.fill(0);
    for (const [t, y] of seen) { // first part of the loss: miss no point
      const s = c * t - 1; let u = p[3 * H]; for (let j = 0; j < H; j++) u += p[2 * H + j] * (z[j] = Math.tanh(p[j] * s + p[H + j]));
      const e = 2 * (u - y / A) / seen.length; g[3 * H] += e; for (let j = 0; j < H; j++) { const d = e * p[2 * H + j] * (1 - z[j] * z[j]); g[j] += d * s; g[H + j] += d; g[2 * H + j] += e * z[j]; }
    }
    if (weight) { const K = law === "rope" ? G / rope() : K0, r = law === "free" ? 0 : RUB; // second part: at 60 moments, break the law as little as possible
      for (let i = 0; i < C; i++) { const s = -1 + (2 * i + 1) / C; let u = p[3 * H], u1 = 0, u2 = 0;
        for (let j = 0; j < H; j++) { const w = c * p[j], a = p[2 * H + j], y = z[j] = Math.tanh(p[j] * s + p[H + j]), y1 = 1 - y * y; u += a * y; u1 += a * y1 * w; u2 -= 2 * a * y * y1 * w * w; }
        const pull = K * Math.sin(A * u) / A, e = 2 * weight * (u2 + r * u1 + pull) / (K0 * K0 * C), e0 = e * K * Math.cos(A * u), e1 = e * r; g[3 * H] += e0; if (law === "rope") g[P - 1] -= e * pull;
        for (let j = 0; j < H; j++) { const w = c * p[j], a = p[2 * H + j], y = z[j], y1 = 1 - y * y, y2 = -2 * y * y1, y3 = y1 * (6 * y * y - 2), d = a * (e0 * y1 + e1 * y2 * w + e * y3 * w * w);
          g[2 * H + j] += e0 * y + e1 * y1 * w + e * y2 * w * w; g[H + j] += d; g[j] += d * s + a * c * (e1 * y1 + 2 * e * y2 * w); } } }
    k++; const f = k / STEPS, rate = .01 * (f < .5 ? 1 : .05 ** (2 * f - 1)), m1 = 1 - .9 ** k, q1 = 1 - .999 ** k; // Adam: big steps first, small ones at the end
    for (let i = 0; i < P; i++) { m[i] += .1 * (g[i] - m[i]); q[i] += .001 * (g[i] * g[i] - q[i]); p[i] -= rate * m[i] / m1 / (Math.sqrt(q[i] / q1) + 1e-8); }
  }
  const off = (a, b) => { let e = 0, i = 0; for (let t = a + .05; t < b; t += .1, i++) e += (out(t) - truth(t)) ** 2; return DEG * Math.sqrt(e / i); }; // typical miss in degrees
  const mark = () => { near = off(0, SEEN); far = off(SEEN, END); hist.push([k, near, far]); };
  function learn(steps) { while (steps-- > 0 && k < STEPS) { step(); if (k % 100 === 0) { mark(); if (k % 400 === 0) M.draw(); } } if (k >= STEPS) { M.draw(); tell(); } }
  const deal = () => { luck = Array.from({ length: 20 }, () => [R(), gauss()]); }, measure = () => { seen = luck.slice(0, n).map(([a, b], i) => { const t = SEEN * (i + .15 + .7 * a) / n; return [t, truth(t) + noise * b / DEG]; }); };
  function fresh() { // the bends of the 32 units start evenly spread over the twelve seconds
    for (let j = 0; j < H; j++) { p[j] = 10 * (.5 + R()) * (R() < .5 ? -1 : 1); p[H + j] = -p[j] * (-1.1 + 2.2 * (j + R()) / H); p[2 * H + j] = .3 * gauss() / Math.sqrt(H); }
    p[3 * H] = p[P - 1] = 0; m.fill(0); q.fill(0); k = 0; hist = []; mark(); measure();
  }
  const again = () => { fresh(); if (time.on) { tell(); M.draw(); } else learn(STEPS); S.draw(); };

  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
  const S = L.canvas(stage, w => w < 460 ? 420 : 570, "A real swing and the swing a small network imagines, above a chart of the angle over twelve seconds. Only the first four seconds were measured.", (g, w, h) => {
    const ink = L.css("--ink"), grey = L.css("--ink-3"), net = L.css("--link"), slim = w < 460, TOP = slim ? 152 : 196, x0 = w / 2, y0 = 16, t = Math.min(now, END), own = law === "rope" && weight;
    g.strokeStyle = L.css("--line"); g.lineWidth = 4; g.lineCap = "round"; g.beginPath(); g.moveTo(x0 - TOP * .36, TOP - 4); g.lineTo(x0, y0 - 4); g.lineTo(x0 + TOP * .36, TOP - 4); g.stroke(); g.lineCap = "butt"; // the frame
    const hang = (a, len, col, shape, dash) => { a = L.clamp(a, -1.2, 1.2); const l = (slim ? 44 : 60) * L.clamp(len, .4, 2.9), x = x0 + l * Math.sin(a), y = y0 + l * Math.cos(a); L.line(g, [[x0, y0], [x, y]], col, 2, dash); if (Paint.on) return Paint.dot(g, shape, x, y, 7, col); g.save(); g.translate(x, y); g.rotate(-a); g.fillStyle = col; g.beginPath(); g.roundRect(-13, -3, 26, 6, 3); g.fill(); g.restore(); };
    hang(truth(t), ROPE, grey, 0, [4, 4]); hang(out(t), own ? rope() : ROPE, net, 1, []);
    L.line(g, [[8, 14], [26, 14]], grey, 2, [4, 4]); L.text(g, "real swing", 32, 18, { w: 650, c: ink }); const who = slim ? "the network's" : "network's swing"; L.text(g, who, w - 8, 18, { a: "right", w: 650, c: ink }); g.font = `650 12px ${L.css("--font")}`; const lw = g.measureText(who).width; L.line(g, [[w - 32 - lw, 14], [w - 14 - lw, 14]], net, 3);
    if (own) { L.text(g, `rope ${ROPE.toFixed(2)} m`, 32, 34); L.text(g, `rope ${rope().toFixed(2)} m`, w - 8, 34, { a: "right" }); }
    const B = [40, TOP + 30, w - 10, h - 40], px = v => B[0] + v / END * (B[2] - B[0]); g.fillStyle = L.css("--chip"); g.fillRect(B[0], B[1], px(SEEN) - B[0], B[3] - B[1]);
    const { X, Y } = L.axes(g, B, { x: [0, END], y: [-52, 62], xt: (slim ? [0, 4, 8, 12] : [0, 2, 4, 6, 8, 10, 12]).map(v => [v, `${v} s`]), yt: [-40, -20, 0, 20, 40].map(v => [v, `${v < 0 ? "−" + -v : v}°`]), xl: "time →", yl: "angle of the swing ↑" });
    g.save(); g.beginPath(); g.rect(B[0], B[1], B[2] - B[0], B[3] - B[1]); g.clip();
    const a = [], b = []; for (let v = 0; v <= END + .001; v += .06) { a.push([X(v), Y(DEG * truth(v))]); b.push([X(v), Y(DEG * out(v))]); }
    L.line(g, a, grey, 2, [5, 5]); L.line(g, b, net, 3); L.line(g, [[X(t), B[1]], [X(t), B[3]]], grey, 1); seen.forEach(([u, y]) => Paint.dot(g, 3, X(u), Y(DEG * y), 5, L.css("--gold"), { w: 1.5 }));
    Paint.dot(g, 0, X(t), Y(DEG * truth(t)), 4.5, grey, { w: 1.5 }); Paint.dot(g, 1, X(t), Y(DEG * out(t)), 5, net, { w: 1.5 }); g.restore();
    [[SEEN / 2, "measured"], [(SEEN + END) / 2, "never measured"]].forEach(([v, s]) => L.text(g, s, X(v), B[1] + 15, { a: "center", w: 650, halo: L.css(v < SEEN ? "--chip" : "--card") }));
  });
  L.add(stage, "p", "fine", "Points: the measurements. Dashed: what the swing really does, which the network is never shown. Solid: what the network believes. The drawn swing stops at 70°, whatever the network says.");

  L.add(side, "p", "say", "The network sees a few points from the first four seconds, and must say what happens in the next eight. <b>Get that forecast to within 3°, with as few points as you can.</b>");
  const wait = s => { s.el.addEventListener("change", () => { if (!time.on) again(); }); return s; }, soon = () => { if (time.on) again(); else { measure(); S.draw(); } }; // while paused it learns when the slider is let go
  const lever = wait(L.slider(side, { label: "Weight of the law", min: -2.1, max: 1, step: .1, value: -2.1, fmt: v => v < -2.05 ? "none" : String(+(10 ** v).toPrecision(1)) }, v => { weight = v < -2.05 ? 0 : +(10 ** v).toPrecision(1); laws.set(weight ? law : ""); soon(); }));
  const laws = L.choice(side, "Which law it is taught", [["right", "The right law"], ["free", "Friction forgotten"], ["rope", "Rope length unknown"]], "", v => { law = v; if (!weight) { weight = 1; lever.set(0, false); } again(); });
  wait(L.slider(side, { label: "Points measured", min: 1, max: 20, step: 1, value: n }, v => { n = v; soon(); }));
  wait(L.slider(side, { label: "Error of each measurement", min: 0, max: 10, step: .5, value: noise, fmt: v => v ? `about ${v}°` : "none" }, v => { noise = v; soon(); }));
  const say = L.voice(side), row = L.add(side, "div", "acts"), time = L.clock(box, s => { if (k < STEPS) learn(Math.round(1200 * s)); now = (now + s) % (END + .8); S.draw(); });
  L.play(row, time); L.button(row, "New network", again); L.button(row, "New points", () => { deal(); again(); });
  const d = v => v < .95 ? "less than 1°" : `${Math.round(v)}°`;
  function tell() {
    if (k < STEPS) return say(weight ? "<b>Learning</b> the points and the law together." : "<b>Learning</b> the points, and only the points.");
    const pts = n === 1 ? "one point" : `${n} points`, found = law === "rope" ? ` It puts the rope at ${rope().toFixed(2)} m. The real one is ${ROPE.toFixed(2)} m.` : "";
    say(!weight ? `<b>${near < 5 ? "A good memory, and no idea." : n < 6 ? "Too little to go on." : "It learned the errors by heart."}</b> It is off by ${d(near)} where it had points and by ${d(far)} afterwards. Press “New network” and it invents another future. Then give the law some weight.`
      : law === "free" && (far < 3 || weight > .05) ? far < 3 ? `<b>A wrong law, taken lightly.</b> Off by ${d(far)} afterwards. The law gave it the rhythm, and it did not believe the rest.` : `<b>Sure of itself, and wrong.</b> Off by ${d(near)} where it had points and by ${d(far)} afterwards: it was taught that swings never slow down.${weight > .1 ? " Try believing that a little less." : ""}`
      : far < 3 ? `<b>That is a forecast.</b> Off by ${d(far)} in eight seconds nobody measured, from ${pts}.${found || (n > 3 ? " Would fewer do?" : " The law did the rest.")}`
      : weight < .1 ? `<b>It has heard of the law.</b> Off by ${d(far)} afterwards. Give the law more weight.${found}`
      : law === "rope" && Math.abs(rope() - ROPE) > .03 ? `<b>${Math.abs(rope() - ROPE) < .3 ? "Close, but the rope is off." : "The law is right, the rope is not."}</b> It worked out ${rope().toFixed(2)} m. The real one is ${ROPE.toFixed(2)} m, so its swing slips out of step: ${d(far)} afterwards. More points or better ones would help.`
      : `<b>Lawful, but not this swing.</b> Off by ${d(far)} afterwards. The law allows many swings, and ${n < 4 ? pts + (n === 1 ? " does" : " do") + " not say which" : "these points mislead it"}.${found}`);
  }
  const mini = L.add(side, "div", "small"), M = L.canvas(mini, w => Math.min(210, w * .56), "How far off the network is while it learns, for the four measured seconds and for the eight after them, on a logarithmic scale", (g, w, h) => {
    const lg = v => Math.log10(L.clamp(v, .1, 100)), { X, Y } = L.axes(g, [42, 20, w - 10, h - 38], { x: [0, STEPS], y: [-1, 2], xt: [0, 2000, 4000, 6000].map(v => [v, L.nf(v)]), yt: [[-1, "0.1°"], [0, "1°"], [lg(3), "3°"], [1, "10°"], [2, "100°"]], xl: "steps of learning →", yl: "how far off ↑" });
    L.line(g, [[X(0), Y(lg(3))], [X(STEPS), Y(lg(3))]], L.css("--gold"), 1.5);
    [[1, "--ink-2", [2, 4], 2], [2, "--link", [], 2.6]].forEach(([i, col, dash, lw]) => L.line(g, hist.map(v => [X(v[0]), Y(lg(v[i]))]), L.css(col), lw, dash));
  });
  L.add(side, "p", "fine", "Solid: the eight seconds nobody measured. Dotted: the four with points. Both are typical distances (root mean square). The line at 3° is the goal.");
  deal(); fresh(); if (time.on) tell(); else { now = 6.2; learn(STEPS); } M.draw();
};
