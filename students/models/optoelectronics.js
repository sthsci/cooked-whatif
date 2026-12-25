/* Quantum dots of cadmium selenide: one material, and the size of the piece chooses the colour. Can you hit the green of a television standard? */
Lab.models["optoelectronics"] = (box, L) => {
  "use strict";
  const HC = 1239.84, SHIFT = .04, GOAL = { g: ["green", 532, .17, .797], r: ["red", 630, .708, .292], b: ["blue", 467, .131, .046] }; // photon energy × wavelength (eV nm); the glow is redder by this much (eV); the primaries of Rec. 2020
  // measured: the diameter of a dot (nm) whose first absorption peak lies at l (nm), and that relation turned round
  const size = l => ((1.6122e-9 * l - 2.6575e-6) * l + 1.6242e-3) * l * l - .4277 * l + 41.57;
  const absorbs = d => { let a = 380, b = 720; for (let i = 0; i < 30; i++) { const m = (a + b) / 2; if (size(m) < d) a = m; else b = m; } return a; };
  const redder = l => HC / (HC / l - SHIFT), glows = d => redder(absorbs(d));
  // the simple formula (Brus): the gap of the bulk, plus the squeeze, minus the pull between electron and hole
  const brus = d => redder(HC / (HC / 709 + .376 * (1 / .13 + 1 / .45) / (d / 2) ** 2 - 1.8 * 1.44 / (10.6 * d / 2)));
  // how the eye's three signals answer to a wavelength (CIE 1931, analytic fit), and those three as a colour for the screen
  const bell = (l, m, a, b) => Math.exp(-(((l - m) * (l < m ? a : b)) ** 2) / 2), W = Array.from({ length: 161 }, (_, i) => 380 + 2.5 * i);
  const eye = l => { const y = .821 * bell(l, 568.8, .0213, .0247) + .286 * bell(l, 530.9, .0613, .0322); // beyond 610 nm the fit is up to 3% off, too much for a red; there red and green keep the ratio of the CIE's own table
    const u = (640 - l) / 15; return [l > 610 ? y * (2.76 - .2 * Math.exp(u * (.831 - .08 * u))) : 1.056 * bell(l, 599.8, .0264, .0323) + .362 * bell(l, 442, .0624, .0374) - .065 * bell(l, 501.1, .049, .0382), y, 1.217 * bell(l, 437, .0845, .0278) + .681 * bell(l, 459, .0385, .0725)]; }, EYE = W.map(eye);
  const see = f => EYE.reduce((t, e, i) => t.map((v, k) => v + e[k] * f[i]), [0, 0, 0]);
  const tint = ([X, Y, Z]) => { const c = [3.2406 * X - 1.5372 * Y - .4986 * Z, 1.8758 * Y - .9689 * X + .0415 * Z, .0557 * X - .204 * Y + 1.057 * Z].map(v => Math.max(0, v)), m = Math.max(...c); return c.map(v => { v /= m; return Math.round(255 * (v <= .0031308 ? 12.92 * v : 1.055 * v ** (1 / 2.4) - .055)); }); };
  const rgb = (c, a = 1) => `rgba(${c.join(",")},${a})`, uv = (x, y) => { const n = 12 * y - 2 * x + 3; return [4 * x / n, 9 * y / n]; };
  // the light of a flask: many sizes around the middle one, each with the width that a single dot already has
  function shine(d, s) {
    const f = W.map(() => 0); for (let k = s ? -3 : 0; k <= (s ? 3 : 0); k += .25) { const q = d * (1 + k * s); if (q < 1.4) continue; const E = HC / glows(q), w = (.06 + .095 * (E + SHIFT - 2.07)) / 2.355, p = Math.exp(-k * k / 2) / w; W.forEach((l, i) => { const e = HC / l; f[i] += p * Math.exp(-(((e - E) / w) ** 2) / 2) * e * e; }); }
    const m = Math.max(...f); return f.map(v => v / m);
  }
  const judge = f => { const [X, Y, Z] = see(f), t = X + Y + Z, a = uv(X / t, Y / t), b = uv(...GOAL[aim].slice(2)); return { off: Math.hypot(a[0] - b[0], a[1] - b[1]), deep: a[0] > b[0], bright: Y / f.reduce((p, v) => p + v, 0) / eye(GOAL[aim][1])[1] }; };
  let d = 4.2, s = .14, aim = "g", F, mine, dots = [], P = { w: 280, h: 240, k: 9 };
  // the dots seen close up, drawn to scale. Their sizes follow the bell curve evenly
  for (let i = 0; i < 46; i++) { const p = L.clamp((i * .618034 + .5) % 1, .02, .98); dots.push({ x: Math.random(), y: Math.random(), vx: 0, vy: 0, k: Math.log(p / (1 - p)) / 1.7 }); }
  const few = () => dots.slice(0, L.clamp(Math.round(.3 * P.w * P.h / (Math.PI * (d * P.k / 2) ** 2)), 5, dots.length));
  function move(t) {
    const q = few(); q.forEach(o => { o.vx += (Math.random() - .5) * 420 * t - o.vx * t; o.vy += (Math.random() - .5) * 420 * t - o.vy * t; o.x += o.vx * t / P.w; o.y += o.vy * t / P.h; });
    q.forEach((a, i) => { for (let j = 0; j < i; j++) { const b = q[j], dx = (a.x - b.x) * P.w, dy = (a.y - b.y) * P.h, r = Math.hypot(dx, dy) || 1, gap = a.r + b.r + 3 - r; if (gap > 0) { const u = gap * .5 / r; a.x += dx * u / P.w; b.x -= dx * u / P.w; a.y += dy * u / P.h; b.y -= dy * u / P.h; } }
      const mx = (a.r + 3) / P.w, my = (a.r + 3) / P.h; if (a.x < mx || a.x > 1 - mx) a.vx *= -.5; if (a.y < my || a.y > 1 - my) a.vy *= -.5; a.x = L.clamp(a.x, mx, 1 - mx); a.y = L.clamp(a.y, my, 1 - my); });
  }
  const grow = () => { dots.forEach(o => { const q = Math.max(1.4, d * (1 + o.k * s)); o.r = q * P.k / 2; o.c = tint(see(shine(q, 0))); }); for (let i = 0; i < 60; i++) move(0); }; // give the dots their size and colour, then shake them apart
  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
  function flask(g, x, y, w, h, c, name, note, ink) {
    const c0 = y + h * .72, l = g.createRadialGradient(x, c0, 4, x, c0, w * .95); l.addColorStop(0, rgb(c, .55)); l.addColorStop(1, rgb(c, 0)); g.fillStyle = l; g.fillRect(x - w, c0 - w, 2 * w, 2 * w);
    g.save(); g.lineJoin = g.lineCap = "round"; g.beginPath(); [[.15, 0], [.15, .34], [.5, 1], [-.5, 1], [-.15, .34], [-.15, 0]].forEach(([a, b]) => g.lineTo(x + a * w, y + b * h)); g.strokeStyle = ink; g.lineWidth = 3; g.stroke(); g.clip(); g.fillStyle = rgb(c); g.fillRect(x - w, y + h * .5, 2 * w, h); g.restore();
    g.strokeStyle = ink; g.lineWidth = 3; g.beginPath(); g.moveTo(x - w * .2, y); g.lineTo(x + w * .2, y); g.stroke();
    L.text(g, name, x, y + h + 21, { a: "center", w: 700, s: 13.5, c: ink }); L.text(g, note, x, y + h + 38, { a: "center", c: ink });
  }
  const S = L.canvas(stage, w => w < 460 ? 400 : 300, "Two flasks that glow under an ultraviolet lamp, the wanted colour and yours, and your quantum dots seen close up", (g, w, h) => {
    const slim = w < 460, dark = Paint.dark(), ink = L.css(dark ? "--ink" : "--card"), want = tint(eye(GOAL[aim][1])); g.fillStyle = L.css(dark ? "--bg" : "--ink"); g.fillRect(0, 0, w, h); // a dark room in both modes
    const fw = slim ? 84 : Math.min(112, w * .17), fh = slim ? 104 : 150, fy = slim ? 20 : 54, x1 = w * (slim ? .27 : .13), x2 = w * (slim ? .73 : .35), px = slim ? 10 : w * .48, py = slim ? 184 : 12;
    flask(g, x1, fy, fw, fh, want, "Wanted", `${GOAL[aim][0]}, ${GOAL[aim][1]} nm`, ink); flask(g, x2, fy, fw, fh, mine, "Yours", `${Math.round(glows(d))} nm`, ink);
    const was = P.w; P = { w: w - px - 12, h: h - py - 34, k: slim ? 7.5 : 9 }; if (P.w !== was) grow();
    g.strokeStyle = ink; g.lineWidth = 1; g.globalAlpha = .55; g.beginPath(); [-1, 1].forEach(k => { if (slim) { g.moveTo(x2 + 9 * k, py - 17); g.lineTo(k < 0 ? px : px + P.w, py); } else { g.moveTo(x2 + fw * .3, fy + fh * .74 + 7 * k); g.lineTo(px, k < 0 ? py : py + P.h); } }); g.stroke(); g.globalAlpha = 1; g.strokeRect(px, py, P.w, P.h);
    few().forEach(o => { const x = px + o.x * P.w, y = py + o.y * P.h; L.dot(g, x, y, o.r + 2.5, rgb(o.c, .3)); L.dot(g, x, y, o.r, rgb(o.c), Paint.on ? ink : ""); });
    const by = py + P.h + 17; g.strokeStyle = ink; g.lineWidth = 3; g.beginPath(); g.moveTo(px, by); g.lineTo(px + 5 * P.k, by); g.stroke(); L.text(g, "5 nm", px + 5 * P.k + 7, by + 4, { w: 650, c: ink }); L.text(g, "seen close up", px + P.w, by + 4, { a: "right", c: ink });
  });
  const mini = L.add(stage, "div", "small"), C = L.canvas(mini, w => L.clamp(w * .56, 176, 210), "The spectrum of your flask: how much light it gives at each wavelength, with the wanted wavelength and the one it absorbs", (g, w, h) => {
    const { X, Y } = L.axes(g, [30, 20, w - 8, h - 38], { x: [400, 725], y: [0, 1.5], xt: [400, 500, 600, 700].map(v => [v, v]), yt: [[0, "0"], [.5, "½"], [1, "1"]], xl: "wavelength, nm →", yl: "light, highest point = 1 ↑" });
    const at = W.map((l, i) => [X(l), Y(F[i])]).filter((_, i) => W[i] >= 400 && W[i] <= 725), hue = g.createLinearGradient(X(400), 0, X(725), 0); for (let l = 400; l <= 725; l += 13) hue.addColorStop((l - 400) / 325, rgb(tint(eye(l))));
    g.beginPath(); g.moveTo(X(400), Y(0)); at.forEach(p => g.lineTo(...p)); g.lineTo(X(725), Y(0)); g.fillStyle = hue; g.globalAlpha = .8; g.fill(); g.globalAlpha = 1; L.line(g, at, L.css("--ink"), 1.8);
    // two upright lines; the one further left is taller, so that its name never crosses the other
    [[GOAL[aim][1], "wanted", [6, 4]], [absorbs(d), "absorbs", [2, 3]]].sort((a, b) => a[0] - b[0]).forEach(([l, name, dash], i) => { const top = i ? 1.26 : 1.5, left = !i && X(l) > 90; L.line(g, [[X(l), Y(0)], [X(l), Y(top)]], L.css("--ink"), 1.6, dash); L.text(g, name, X(l) + (left ? -6 : 6), Y(top) + 13, { a: left ? "right" : "left", w: 650, c: L.css("--ink"), halo: L.css("--card") }); });
  });
  L.add(stage, "p", "fine", "Dots absorb slightly bluer light than they give back. Even dots of one size glow with a spread of colours, so the hill never becomes a line.");
  const change = () => { F = shine(d, s); mine = tint(see(F)); grow(); tell(); C.draw(); M.draw(); if (!time.on) S.draw(); };
  L.add(side, "p", "say", "A display standard wants its green, red and blue as pure as a laser. All you have is one material and two dials: how big the dots are, and how unequal. <b>Hit the green. Then try the red.</b>");
  L.choice(side, "Wanted colour", [["g", "Green"], ["r", "Red"], ["b", "Blue (hard)"]], aim, k => { aim = k; change(); });
  L.slider(side, { label: "Diameter of the dots", min: 1.8, max: 7, step: .05, value: d, fmt: v => `${v.toFixed(2)} nm` }, v => { d = v; change(); });
  L.slider(side, { label: "How unequal the sizes are", min: 3, max: 20, step: 1, value: 100 * s, fmt: v => `± ${v}%` }, v => { s = v / 100; change(); });
  const say = L.voice(side);
  function tell() {
    const j = judge(F), l = glows(d), t = GOAL[aim][1], hit = j.off < .012, on = F.map((v, i) => v >= .5 ? W[i] : 0).filter(Boolean), wide = on[on.length - 1] - on[0], b = brus(d);
    const head = hit ? { g: "A hit. A television would take this green.", r: "A hit. A television would take this red.", b: "A hit, and a hard one: one step of the slider either way, and it is off again." }[aim] : judge(shine(d, .03)).off < .012 ? "Right size, muddy colour. The dots are too unequal, and each size adds its own." : aim === "r" && l > t ? j.deep ? `Too deep a red. For the same power, the eye finds it only ${Math.round(100 * j.bright)}% as bright as the wanted one.` : "Too much orange in it: the dots are too unequal." : l < t ? "Too far towards blue: the dots are too small." : "Too far towards red: the dots are too big.";
    say(`<b>${head}</b> Dots of ${d.toFixed(2)} nm glow at ${Math.round(l)} nm, and the hill is ${Math.round(wide)} nm wide at half its height. The simple formula says ${Math.round(b)} nm${b < 380 ? ", which is invisible ultraviolet" : ""}.`);
  }
  const plane = L.add(side, "div", "small"), M = L.canvas(plane, w => Math.min(215, w * .62), "The colour of the glow against the size of the dot, as measured and by the simple formula, which is far too blue for small dots", (g, w, h) => {
    const { X, Y } = L.axes(g, [34, 20, w - 8, h - 38], { x: [1.5, 7.2], y: [300, 700], xt: [2, 3, 4, 5, 6, 7].map(v => [v, v]), yt: [300, 400, 500, 600, 700].map(v => [v, v]), xl: "diameter, nm →", yl: "glow, nm ↑" });
    [[glows, []], [brus, [6, 4]]].forEach(([f, dash]) => { const e = []; for (let q = 1.8; q <= 7; q += .05) if (f(q) >= 300) e.push([X(q), Y(f(q))]); L.line(g, e, L.css(dash.length ? "--ink-3" : "--ink-2"), 2, dash); });
    L.text(g, "measured", X(1.7), Y(640), { w: 650, c: L.css("--ink"), halo: L.css("--card") }); L.text(g, "simple formula", X(7), Y(395), { a: "right", w: 650, c: L.css("--ink"), halo: L.css("--card") });
    if (brus(d) >= 300) Paint.dot(g, 0, X(d), Y(brus(d)), 4.5, L.css("--link"), { w: 1.5 }); Paint.dot(g, 3, X(d), Y(glows(d)), 6.5, L.css("--gold"), { w: 2 });
  });
  L.add(side, "p", "fine", "The formula treats a dot as a box with walls nothing can cross. The smaller the dot, the further it misses. The model uses the measured line.");
  const row = L.add(side, "div", "acts"), time = L.clock(box, t => { move(t); S.draw(); }); L.play(row, time);
  change(); S.draw();
};
