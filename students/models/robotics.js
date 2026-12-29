/* A pole on a cart, seen too late: by hand first, then by a controller. A short pole forgives less delay than a long one. */
Lab.models["robotics"] = (box, L) => {
  "use strict";
  const G = 9.81, DT = .002, MAX = 20, N = 512, lg = Math.log10, SHORT = .15, LONG = 3, R = Math.random;
  let who = "slow", len = 2, late = 0, th = 0, om = 0, x = 0, v = 0, cam = 0, state = "wait", rest = 0, up = 0, best = 0, last = 0, pushed = false, jolt = 0, goal = 0, key = 0, grab = null, H = 0;
  const seen = Array.from({ length: N }, () => [0, 0, 0, 0]), got = [], robot = () => who === "robot", forgives = l => Math.sqrt(4 * l / (3 * G)); // the longest delay at which any setting can hold a uniform pole
  const old = () => robot() || late > 0 ? seen[(H - Math.round(late / DT) + N) % N] : [th, om, x, v];
  const noise = () => Math.sqrt(-2 * Math.log(1 - R())) * Math.cos(2 * Math.PI * R());
  /* The controller asks for an acceleration from the lean and how fast it changes, both late. Its two dials are set to the middle of
     the region in which the pole is stable. The region shrinks as the delay grows, and is gone when a·T² reaches 2. */
  let P, D, kx, kv; const tune = () => {
    const a = 1.5 * G / len, T = Math.max(late, .3 * forgives(len)), al = a * T * T; let top = al, w0 = 0;
    for (let w = 0; w < 1.6; w += .01) { const p = (w * w + al) * Math.cos(w); if (p > top) { top = p; w0 = w; } }
    P = (al + top) / 2 / T / T; D = (w0 * w0 + al) * (w0 ? Math.sin(w0) / w0 : 1) / T;
    const q = P / a - 1, s = .1 / T * Math.max(0, 1 - al / 2); kx = q * s * s; kv = 2 * q * s; // a gentle pull back to the middle
  };
  function step() {
    H = (H + 1) % N; const now = seen[H]; now[0] = th; now[1] = om; now[2] = x; now[3] = v;
    const a = 1.5 * G / len, b = 1.5 / len; let u;
    if (state === "down" || Math.abs(th) > 1.1 && robot()) u = -6 * v;
    else if (robot()) { const z = old(), c = Math.max(.2, Math.cos(z[0])); u = L.clamp((P * Math.sin(z[0]) + D * z[1]) / c / b + kx * z[2] + kv * z[3], -MAX, MAX); }
    else { goal = L.clamp(goal + key * 170 / scale() * DT, -room(), room()); u = L.clamp(1225 * (goal - x) - 70 * v, -60, 60); } // the hand: the cart follows the finger
    v += DT * u; x += DT * v; if (state !== "up") return;
    om += DT * b * (G * Math.sin(th) - u * Math.cos(th)) + .003 * a * forgives(len) * Math.sqrt(DT) * noise() + jolt / len; th += DT * om; jolt = 0; up += DT;
    if (Math.abs(th) > 1.1 && !last) { last = up; if (robot()) mark("fell"); else best = Math.max(best, up); tell(); }
    if (Math.abs(th) > 1.62) { th = 1.62 * Math.sign(th); om = 0; state = "down"; rest = 1.5; }
    if (robot() && !last && !pushed && up > 12 && up < 12 + DT * 1.5) mark("held");
  }
  const mark = s => { got.push([len, late, s]); if (got.length > 40) got.shift(); C.draw(); };
  const stand = () => { th = robot() ? .01 * (R() < .5 ? -1 : 1) : 0; om = v = x = goal = cam = up = last = jolt = 0; pushed = false; seen.forEach(z => z.fill(0)); state = robot() ? "up" : "wait"; tell(); };
  const go = () => { if (state === "wait") { state = "up"; th = .02 * (R() < .5 ? -1 : 1); } if (!time.on) time.set(true); };

  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
  const tall = () => { const m = Math.min(S.h - 118, S.w * .62), s = Math.min(90, m * .5); return s + (m - s) * lg(len / SHORT) / lg(LONG / SHORT); }, scale = () => tall() / len, room = () => (S.w / 2 - 34) / scale(); // the camera moves in for short poles
  const S = L.canvas(stage, w => w < 460 ? 340 : 430, "", (g, w, h) => {
    const F = h - 40, sc = scale(), ink = L.css("--ink"), cx = w / 2 + (x - cam) * sc, py = F - 30, z = old(), px = tall(), mode = robot();
    const gap = [.05, .1, .2, .5, 1].find(d => d * sc >= 30) || 1; g.strokeStyle = L.css("--ink-3"); g.lineWidth = 1.5; g.beginPath(); g.moveTo(0, F); g.lineTo(w, F); g.stroke();
    g.globalAlpha = 1 / (1 + Math.abs(v) * sc / 300); g.beginPath(); for (let k = Math.ceil((cam - w / 2 / sc) / gap); k * gap < cam + w / 2 / sc; k++) { const q = w / 2 + (k * gap - cam) * sc; g.moveTo(q, F); g.lineTo(q, F + 7); } g.stroke(); g.globalAlpha = 1;
    L.text(g, `one mark = ${gap < 1 ? gap * 100 + " cm" : "1 m"}`, 2, h - 8, { s: 11.5, c: L.css("--ink-3") });
    const rod = (t, late) => { const a = px * Math.sin(t), b = px * Math.cos(t); if (late) return L.line(g, [[cx, py], [cx + a, py - b]], L.css("--link"), 2.5, [7, 6]); g.lineCap = "round"; if (Paint.on) L.line(g, [[cx, py], [cx + a, py - b]], ink, 10); L.line(g, [[cx, py], [cx + a, py - b]], L.css("--gold"), 7); g.lineCap = "butt"; };
    rod(mode ? th : z[0]); if (mode && late > 0) rod(z[0], true);
    g.fillStyle = L.css("--navy"); g.beginPath(); g.roundRect(cx - 30, F - 30, 60, 19, 5); g.fill(); L.dot(g, cx, py, 5, L.css("--card"), ink);
    [-17, 17].forEach(d => { const q = x * sc / 8; L.dot(g, cx + d, F - 8, 7, L.css("--card"), ink); L.line(g, [[cx + d, F - 8], [cx + d + 6 * Math.cos(q), F - 8 + 6 * Math.sin(q)]], ink, 1.5); });
    L.text(g, state === "wait" ? "Ready when you are" : `${last ? "Stood" : "Standing"} for ${(last || up).toFixed(1)} s`, 2, 17, { w: 650, s: 14, c: ink }); if (!mode && best) L.text(g, `best ${best.toFixed(1)} s`, w - 2, 17, { a: "right", s: 13 });
    if (mode && late > 0) { L.line(g, [[2, 34], [28, 34]], L.css("--link"), 2.5, [7, 6]); L.text(g, `the pole as the controller sees it, ${late.toFixed(2)} s late`, 34, 38); }
    else if (!mode && late > 0) L.text(g, `you see the pole ${late.toFixed(2)} s late`, 2, 38);
    if (state === "wait") [-1, 1].forEach(d => { const q = cx + d * 44; L.line(g, [[q, F - 20], [q + d * 24, F - 20]], ink, 2); L.line(g, [[q + d * 17, F - 26], [q + d * 24, F - 20], [q + d * 17, F - 14]], ink, 2); });
  });
  const c = S.c, label = () => { c.setAttribute("role", robot() ? "img" : "application"); c.tabIndex = robot() ? -1 : 0; c.style.cursor = robot() ? "" : "grab"; c.style.touchAction = robot() ? "" : "pan-y"; c.setAttribute("aria-label", robot() ? "A cart that moves left and right to keep a pole upright, with a dashed pole that shows what the controller sees" : "A pole on a cart. Hold the left or right arrow key to move the cart and keep the pole upright."); };
  c.addEventListener("pointerdown", e => { if (robot()) return; c.setPointerCapture(e.pointerId); grab = e.clientX - goal * scale(); go(); });
  c.addEventListener("pointermove", e => { if (grab == null || robot()) return; if (state === "wait") go(); goal = L.clamp((e.clientX - grab) / scale(), -room(), room()); });
  ["pointerup", "pointercancel"].forEach(t => c.addEventListener(t, () => { grab = null; }));
  c.addEventListener("keydown", e => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (!d || robot()) return; e.preventDefault(); key = d; if (!e.repeat) go(); });
  c.addEventListener("keyup", () => { key = 0; }); c.addEventListener("blur", () => { key = 0; });

  L.add(side, "p", "say", "<b>Keep the pole up.</b> Drag the cart, or click on it and hold ← or →. Then hand over to the controller, and find the delay at which it has to fail.");
  L.choice(side, "Who moves the cart", [["slow", "You, at half speed"], ["hand", "You"], ["robot", "The controller"]], who, k => { who = k; if (robot() && !late) delay.set(.1, false); if (!robot()) delay.set(0, false); late = delay.v; label(); fresh(); });
  const thing = l => l < .23 ? "a pencil" : l < .5 ? "a ruler" : l < .8 ? "an umbrella" : l < 1.1 ? "a walking stick" : l < 1.7 ? "a broom" : "a curtain rail";
  L.slider(side, { label: "Length of the pole", min: lg(SHORT), max: lg(LONG), step: .005, value: lg(len), fmt: t => `${10 ** t < 1 ? Math.round(100 * 10 ** t) + " cm" : (10 ** t).toFixed(1) + " m"}, ${thing(10 ** t)}` }, t => { len = 10 ** t; fresh(); });
  const delay = L.slider(side, { label: "The pole is seen late by", min: 0, max: .6, step: .01, value: late, fmt: t => `${t.toFixed(2)} s` }, t => { late = t; fresh(); });
  const row = L.add(side, "div", "acts"), time = L.clock(box, s => {
    if (who === "slow") s /= 2; for (let i = Math.round(s / DT); i > 0; i--) step();
    if (state === "down" && (rest -= s) <= 0) stand(); const far = (x - cam) * scale(), lim = robot() ? S.w * .22 : 1e9; if (Math.abs(far) > lim) cam = x - Math.sign(far) * lim / scale(); S.draw();
  });
  L.play(row, time); L.button(row, "Push the pole", () => { go(); pushed = true; jolt = .3 * (R() < .5 ? -1 : 1); }); L.button(row, "Stand it up", () => { stand(); S.draw(); });
  const say = L.voice(side);
  function tell() {
    const f = forgives(len), r = late / f, it = `${thing(len)[0].toUpperCase()}${thing(len).slice(1)} this long forgives ${f.toFixed(2)} s`;
    if (robot()) return say(r >= 1 ? `<b>Too late.</b> ${it}, and the controller sees it after ${late.toFixed(2)} s. No setting of its two dials can help: every move answers an old question.` : r > .92 ? `<b>On the edge.</b> ${it}, and the controller needs ${late.toFixed(2)} s of that. In theory it can hold. In practice the smallest jolt is too much.` : r > .72 ? `<b>It holds, for now.</b> ${it}. The controller needs ${late.toFixed(2)} s of that. Push the pole, and see how little is left.` : `<b>It holds.</b> ${it}, and the controller sees it after only ${late.toFixed(2)} s. Push the pole: it will catch it.`);
    if (last) say(`You kept it up for <b>${last.toFixed(1)} s</b>. ${last < 5 ? "It falls faster than you see it fall. A longer pole gives you more time." : last < 20 ? "That is a real skill, and your eyes are still a fifth of a second or so behind." : "The controller would like a word about your technique. Now try a shorter pole."}`);
  }
  const fresh = () => { tune(); stand(); C.draw(); S.draw(); };
  const mini = L.add(side, "div", "small"), C = L.canvas(mini, w => L.clamp(w * .62, 200, 230), "The longest delay that can be survived, against the length of the pole: 0.16 seconds for a pencil, 0.42 for a broom", (g, w, h) => {
    const x0 = lg(SHORT), x1 = lg(LONG), { X, Y } = L.axes(g, [34, 20, w - 8, h - 38], { x: [x0, x1], y: [0, .6], xt: [.2, .5, 1, 2].map(l => [lg(l), l < 1 ? 100 * l + " cm" : l + " m"]), yt: [0, .2, .4, .6].map(t => [t, t.toFixed(1)]), xl: "length of the pole →", yl: "seen late by, in seconds ↑" });
    const e = []; for (let l = x0; l <= x1 + .001; l += .01) { const t = forgives(10 ** l); if (t <= .6) e.push([X(l), Y(t)]); }
    g.fillStyle = L.css("--chip"); g.beginPath(); g.moveTo(X(x0), Y(.6)); e.forEach(p => g.lineTo(...p)); g.lineTo(e[e.length - 1][0], Y(.6)); g.fill(); L.line(g, e, L.css("--ink-2"), 2);
    L.line(g, [[X(x0), Y(.23)], [X(x1), Y(.23)]], L.css("--ink-3"), 1.5, [2, 4]); const halo = L.css("--card");
    L.text(g, "it must fall", X(lg(.19)), Y(.47), { w: 650 }); L.text(g, "it can be held", X(lg(1.4)), Y(.05), { a: "right", w: 650 }); L.text(g, "a practised person", X(x1) - 6, Y(.23) - 5, { a: "right", s: 11.5, halo });
    got.forEach(([l, t, s]) => { const q = X(lg(l)), y = Y(t), i = L.css("--ink-2"); if (s === "held") L.dot(g, q, y, 3, i); else { L.line(g, [[q - 3.5, y - 3.5], [q + 3.5, y + 3.5]], i, 1.6); L.line(g, [[q - 3.5, y + 3.5], [q + 3.5, y - 3.5]], i, 1.6); } });
    Paint.dot(g, 3, X(lg(len)), Y(Math.min(.6, late + (robot() ? 0 : who === "slow" ? .115 : .23))), 6.5, L.css("--gold"), { w: 2 });
  });
  L.add(side, "p", "fine", "The curve is the limit from theory, and the large point is your pole. With you at the cart it includes 0.23 s for your eyes and hands, or half of that at half speed. The controller leaves a cross where it fell and a dot where it stood for 12 seconds.");
  label(); tune(); stand(); S.draw();
};
