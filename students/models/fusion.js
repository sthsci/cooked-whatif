/* The power balance of a deuterium-tritium plasma: how hot, how dense and how well held it must be before it keeps itself hot. */
Lab.models["fusion"] = (box, L) => {
  "use strict";
  const R = Math.random, lg = Math.log10, KEV = 1.602176634e-16, MK = 11.6045, FUS = 17589 * KEV, GLOW = 5.34e-37, KEEP = { p: "Keep the pressure", n: "Keep the density" };
  // how readily D and T fuse at a temperature in keV, in m³/s (Bosch and Hale 1992, good from 0.2 to 100 keV)
  const react = T => { const th = T / (1 - T * (.0151361 + T * (.00460643 - T * 1.0675e-4)) / (1 + T * (.0751886 + T * (.0135 + T * 1.366e-5)))), xi = (34.3827 ** 2 / 4 / th) ** (1 / 3); return 1.17302e-15 * th * Math.sqrt(xi / 1124656 / T ** 3) * Math.exp(-3 * xi); };
  // MW per m³ at M million degrees, density n in 10²⁰ per m³, heat held for tau seconds: a fifth of the fusion power stays inside with the helium; heat leaks out, and X-rays carry some away
  const flows = (M, n, tau) => { const T = M / MK, d = n * 1e20, fus = d * d / 4 * react(T) * FUS / 1e6, leak = 3 * d * T * KEV / tau / 1e6, glow = GLOW * d * d * Math.sqrt(T) / 1e6, he = fus / 5, need = leak + glow - he; return { fus, leak, glow, he, need, Q: need <= 0 ? Infinity : fus / need }; };
  const press = (M, n) => 2 * n * 1e20 * M / MK * KEV / 1e5; // in bar: nuclei and electrons push alike
  const cost = (M, Q) => { const T = M / MK, v = 6 * T * T * KEV * KEV / ((.2 + 1 / Q) * react(T) * FUS / 4 - GLOW * Math.sqrt(T)) / 1e5; return v > 0 ? v : Infinity; }; // pressure times time for a gain Q, in bar seconds
  let best = 0, least = Infinity; for (let M = 60; M < 600; M++) if (cost(M, Infinity) < least) { least = cost(M, Infinity); best = M; }
  let M = 60, n = 1, tau = 1, keep = "p", hold = press(M, n), aim = M, off = false, state = "", trail = [], bits = [], out = [], due = 0;
  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side"), two = v => +v.toPrecision(2), show = v => v >= 100 ? L.nf(two(v)) : v >= .01 ? String(two(v)) : v ? "<0.01" : "0";
  const KIND = [[0, "--link", "deuterium"], [1, "--g1", "tritium"], [3, "--gold", "helium"], [4, "--ink-2", "neutron"]], many = () => Math.round(L.clamp(70 + 55 * lg(n), 14, 130));
  const born = (kind, s = R() < .5 ? 1 : -1, r = .95 * Math.sqrt(R()), a = 6.283 * R()) => ({ kind, s, r, a, life: 0, v: .75 + .5 * R() });
  const S = L.canvas(stage, w => w < 460 ? 350 : Math.min(480, w * .8), "A slice through a doughnut-shaped machine. Nuclei circle in two D-shaped halves; where two fuse, helium stays and a neutron flies out. Below, two bars compare the heat that comes in with the heat that gets out.", (g, w, h) => {
    const [ink, line, soft, card, gold, blue, rose] = ["--ink", "--line", "--ink-3", "--card", "--gold", "--link", "--g1"].map(L.css), tint = KIND.map(k => L.css(k[1])), top = 30, low = h - 108, cy = (top + low) / 2, a = Math.min((w / 2 - 14) / 3, (low - top - 16) / 3.4), R0 = 1.85 * a;
    const at = (s, r, t) => [w / 2 + s * (R0 + a * r * Math.cos(t + .42 * Math.sin(t))), cy - 1.6 * a * r * Math.sin(t)], loop = (s, r) => { g.beginPath(); for (let i = 0; i <= 48; i++) g.lineTo(...at(s, r, i * Math.PI / 24)); g.closePath(); };
    const heat = L.clamp(lg(M / 10) / 2, 0, 1); for (const s of [-1, 1]) { loop(s, 1.16); g.strokeStyle = soft; g.lineWidth = 5; g.stroke(); for (let i = 5; i > 0; i--) { loop(s, i / 5); g.globalAlpha = .06 + .1 * heat; g.fillStyle = Paint.mix("ylorbr", .25 + .5 * heat); g.fill(); g.globalAlpha = 1; g.strokeStyle = line; g.lineWidth = 1; g.stroke(); } }
    L.line(g, [[w / 2, cy - 1.75 * a], [w / 2, cy + 1.75 * a]], line, 1.5, [6, 5]);
    bits.forEach(b => { const [x, y] = at(b.s, b.r, b.a); g.globalAlpha = b.kind === 2 ? L.clamp(4 - b.life, 0, 1) : 1; Paint.dot(g, KIND[b.kind][0], x, y, b.kind === 2 ? 4 : 2.7, tint[b.kind], { w: b.kind === 2 ? 1 : 0 }); }); g.globalAlpha = 1;
    out.forEach(o => { if (o.x == null) [o.x, o.y] = at(o.s, o.r, o.a); const x = o.x + o.dx * o.t, y = o.y + o.dy * o.t; if (y > top - 8 && y < low + 2) { L.line(g, [[x - o.dx * .07, y - o.dy * .07], [x, y]], tint[3], 1); Paint.dot(g, 4, x, y, 2.6, tint[3]); } });
    let x = 4; KIND.forEach(([i, , s], k) => { Paint.dot(g, i, x + 5, 12, 4, tint[k]); const q = Paint.on ? 13 : 12; L.text(g, s, x + q, 16, { s: 11.5 }); x += q + g.measureText(s).width + (w < 300 ? 5 : 14); });
    // the two bars: solid and pale parts, so that nothing depends on the colour alone
    const f = flows(M, n, tau), give = off ? 0 : Math.max(0, f.need), most = Math.max(f.he + give, f.leak + f.glow), bar = (y, name, parts) => { let x = 0; L.text(g, name, 0, y - 6, { w: 650, c: ink }); const lab = parts.map(([s, v]) => `${s} ${show(v)}`).join(" + "); L.text(g, lab, w, y - 6, { a: "right", s: w < 300 ? 11.5 : 12 });
      parts.forEach(([, v, col], i) => { const q = v / most * (w - 2); if (q > .5) { g.globalAlpha = i ? .3 : 1; g.fillStyle = col; g.fillRect(x + 1, y, q, 14); g.globalAlpha = 1; g.strokeStyle = Paint.on ? ink : col; g.lineWidth = 1; g.strokeRect(x + 1, y, q, 14); } x += q; }); };
    bar(h - 78, "Heat in", [["helium", f.he, gold], ["heaters", give, blue]]); bar(h - 32, "Heat out", [["leaks", f.leak, rose], ["X-rays", f.glow, soft]]); L.text(g, "in MW per cubic metre", w, h - 4, { a: "right", s: 11.5 });
  });
  const [gain, power, bars] = L.add(stage, "div", "nums3", ["Q: power out for power in", "MW of fusion per m³", "bar of pressure"].map(s => `<div><b></b>${s}</div>`).join("")).querySelectorAll("b");

  L.add(stage, "p", "fine", "The magnets hold a pressure, not a temperature, so a hotter plasma has to be a thinner one, unless the magnets get stronger. Q counts the heat that reaches the plasma, not the electricity bill.");

  L.add(side, "p", "say", "A plasma is heated from outside, until the helium made by fusion can do the job alone. That is called ignition. <b>Light it, then switch the heaters off.</b> Can you do it with little pressure and little time? And why not simply hotter?");
  const set = v => v.toFixed(3), deg = v => `${L.nf(two(v))} million °C`;
  const hot = L.slider(side, { label: "Temperature", min: 1, max: 3, step: .005, value: lg(M), fmt: v => deg(10 ** v) }, v => { M = aim = 10 ** v; if (keep === "p") { n = L.clamp(hold / press(M, 1), .05, 10); thick.set(set(lg(n)), false); } relight(); });
  L.choice(side, "What stays the same when you change the temperature", Object.entries(KEEP), keep, v => { keep = v; hold = press(M, n); });
  const thick = L.slider(side, { label: "Density, nuclei per m³", min: -1.3, max: 1, step: .005, value: 0, fmt: v => `${two(10 ** v)} × 10²⁰` }, v => { n = 10 ** v; hold = press(M, n); relight(); });
  L.slider(side, { label: "Heat stays inside for", min: -1, max: 1, step: .005, value: 0, fmt: v => `${two(10 ** v)} s` }, v => { tau = 10 ** v; relight(); });
  const say = L.voice(side), relight = () => { if (off) { off = false; aim = M; face(); } trail = []; all(); };
  function tell() {
    const f = flows(M, n, tau), x = press(M, n) * tau, c = cost(M, Infinity); gain.textContent = off ? "–" : f.Q === Infinity ? "∞" : show(f.Q); power.textContent = show(f.fus); bars.textContent = show(press(M, n));
    if (off) { const s = state; say(s === "out" ? "<b>It went out.</b> The helium could not keep up with the losses. Hold the heat longer, or raise the pressure, and try again." : s === "top" ? "<b>It burns, and gets hotter than this model goes.</b> A real plasma would push its way out of the magnets first." : s === "burn" ? `<b>It burns by itself</b>, with the heaters off. It has settled at ${deg(M)}, where the losses catch up with the helium.` : s === "up" ? "The heaters are off, and it is still getting hotter." : "The heaters are off, and it is cooling."); return; }
    const why = M < 50 ? `<b>Too cold, whatever else you do.</b> Below 50 million degrees, X-rays carry off more heat than the helium brings.` : f.Q === Infinity ? `<b>It burns by itself.</b> Switch the heaters off and watch. It took ${show(x)} bar seconds; ${x < 1.12 * least ? "that is about as little as it gets." : `the least possible is ${show(least)}, at ${best} million degrees.`}`
      : (f.Q >= 10 ? "<b>Ten times more out than in.</b> ITER is being built for this. Not yet a fire of its own." : f.Q >= 1 ? "<b>More out than in.</b> No machine that holds its plasma with magnets has managed this yet." : "<b>You put in more than you get out.</b>") + (c > 1.3 * least ? M < best ? " Too cool: the nuclei seldom come close enough to fuse. Try hotter." : ` Too hot: ${keep === "p" ? "at the same pressure, a hotter plasma is a thinner one" : "a hotter plasma pushes harder and loses more heat"}, and fusion does not speed up enough to make good for it.` : ` The temperature is right. Now it needs ${show(c / x)} times as much pressure, or time, or some of both.`);
    say(why);
  }
  const all = () => { tell(); S.draw(); C.draw(); };
  // with the heaters off the temperature goes where the balance takes it; one second here is one confinement time there
  function burn(s) { const m = 40; for (let i = 0; i < m; i++) { const f = flows(M, n, tau); M = L.clamp(M - f.need * 1e6 * tau / (3 * n * 1e20 * KEV) * MK * s / m, 10, 1000); }
    const f = flows(M, n, tau), drift = -f.need / (f.leak + f.glow); state = M <= 10.5 ? "out" : M >= 999 ? "top" : Math.abs(drift) < .004 ? "burn" : drift > 0 ? "up" : "down"; trail.push([M, press(M, n) * tau]); if (trail.length > 600) trail.splice(1, 1); hot.set(set(lg(M)), false); }
  function move(s) {
    const want = many(), fuel = bits.filter(b => b.kind < 2).length; for (let i = fuel; i < want; i++) bits.push(born(i % 2)); if (fuel > want) bits.splice(bits.findIndex(b => b.kind < 2), 1);
    const fast = .55 * (M / 100) ** .5; bits.forEach(b => { b.a += b.s * b.v * fast * s; b.r += (.05 / Math.sqrt(tau) + .12 * (R() - .5)) * s; b.life += s; if (b.r > 1 && b.kind < 2) Object.assign(b, born(b.kind)); b.r = L.clamp(b.r, .04, 1); }); bits = bits.filter(b => b.kind < 2 || b.life < 4);
    due += Math.min(9, 2.2 * flows(M, n, tau).fus ** .45) * s; while (due > 1) { due--; const b = bits[R() * bits.length | 0]; if (!b || out.length > 40) break; const t = 6.283 * R(); bits.push(born(2, b.s, Math.min(b.r, .7), b.a)); out.push({ s: b.s, r: b.r, a: b.a, t: 0, dx: 260 * Math.cos(t), dy: 260 * Math.sin(t) }); } // drawn, not to scale
    out = out.filter(o => (o.t += s) < 1.6);
  }
  const row = L.add(side, "div", "acts"), time = L.clock(box, s => { move(s); if (off && state !== "out" && state !== "top" && state !== "burn") { burn(s); tell(); C.draw(); } S.draw(); });
  L.play(row, time); const plug = L.button(row, "", () => { if (off) { off = false; M = aim; hot.set(set(lg(M)), false); trail = []; } else { off = true; aim = M; trail = []; burn(.001); if (!time.on) for (let i = 0; i < 1600 && !["out", "top", "burn"].includes(state); i++) burn(.05); } face(); all(); }), face = () => { plug.textContent = off ? "Heat it up again" : "Switch the heaters off"; };
  // the map: how hot against pressure times time, the triple product in everyday units
  const REAL = [["W7-X 2017", 3.5, 6.2e19, -8], ["JET 1997", 28, 4.7e20, 16], ["TFTR 1995", 43, 7.9e20, 4, 8], ["ITER, planned", 20, 7.4e21, -8]].map(([s, T, x, dy, dx = 0]) => ({ s, M: T * MK, v: 2 * x * KEV / 1e5, dy, dx }));   // dx: the name stands to the right of its point
  const C = L.canvas(L.add(side, "div", "small"), w => w < 330 ? w * .92 : 245, "Pressure times time against temperature, both on logarithmic scales. The line above which a plasma burns by itself is lowest near 165 million degrees and climbs on both sides.", (g, w, h) => {
    const box = [40, 20, w - 10, h - 38], { X, Y } = L.axes(g, box, { x: [1.3, 3], y: [-1, 2.3], xt: [30, 100, 300, 1000].map(v => [lg(v), v]), yt: [.1, 1, 10, 100].map(v => [lg(v), v]), xl: "temperature, million °C →", yl: "pressure × time, bar seconds ↑" }), [ink, soft, card, blue, gold] = ["--ink", "--ink-3", "--card", "--link", "--gold"].map(L.css), P = (M, v) => [X(lg(M)), Y(lg(v))];
    g.save(); g.beginPath(); g.rect(box[0], box[1], box[2] - box[0], box[3] - box[1]); g.clip(); const curve = Q => { const e = []; for (let u = 1.3; u <= 3.001; u += .01) { const v = cost(10 ** u, Q); if (v < 1e4) e.push([X(u), Y(lg(v))]); } return e; }, burn = curve(Infinity);
    g.beginPath(); burn.forEach(p => g.lineTo(...p)); g.lineTo(box[2], box[1]); g.lineTo(burn[0][0], box[1]); g.closePath(); g.globalAlpha = .2; g.fillStyle = gold; g.fill(); g.globalAlpha = 1; L.line(g, burn, ink, 2.2); L.line(g, curve(1), soft, 1.6, [6, 4]);
    L.text(g, "burns by itself", ...P(best * 1.02, 75), { a: "center", w: 650, c: ink }); L.text(g, w < 330 ? "Q = 1" : "Q = 1: as much out as in", ...P(best * 1.02, 2.4), { a: "center", s: 11.5, halo: card });
    REAL.forEach(m => { const [x, y] = P(m.M, m.v); Paint.dot(g, 0, x, y, 3.6, blue); L.text(g, m.s, x + m.dx, y + m.dy, { a: m.dx ? "left" : "center", s: 11.5, halo: card }); });
    if (trail.length > 1) L.line(g, trail.map(([M, v]) => P(M, v)), gold, 2.5); Paint.dot(g, 3, ...P(L.clamp(M, 22, 920), L.clamp(press(M, n) * tau, .125, 150)), 7, gold, { w: 2, ring: ink }); g.restore();
  });
  L.add(side, "p", "fine", "The large point is your plasma, the small ones are the hot centres of real machines. ITER is still being built, and over its whole plasma it aims at Q = 10.");
  face(); for (let i = 0; i < 90; i++) move(.05); all();
};
