/* Kinetic proofreading: how a T cell can ignore a thousand of the body's own peptides and still notice one from a virus. */
Lab.models["t-cells"] = (box, L) => {
  "use strict";
  let N = 2, own = 1, alien = 10, rate = .3, many = 1000; const R = Math.random;
  const pass = tau => (rate * tau / (1 + rate * tau)) ** N;                    // the chance that one binding lasts through all N steps
  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
  const make = foreign => ({ foreign, wait: R() * 1.2, hold: 0, at: 0, next: 0, flash: 0 });
  const rec = [...Array(6)].map(() => make(false)).concat([...Array(6)].map(() => make(true))), tally = { a: [0, 0], b: [0, 0] };
  const S = L.canvas(stage, w => w < 460 ? 380 : 330, "Twelve T cell receptors. Six meet the body's own peptides and let go quickly; six meet a foreign peptide and hold on.", (g, w, h) => {
    const own1 = L.css("--link"), al = L.css("--gold"), ink = L.css("--ink-3"), row = h / 2, shapes = Paint.on, edge = L.css("--ink"); // in accessible mode: a circle for the body's own peptide, a diamond for the foreign one
    [[0, "The body's own peptide", tally.a, own1], [1, "A foreign peptide", tally.b, al]].forEach(([k, name, c, col]) => {
      const y0 = k * row, mem = y0 + row * .5 + (shapes && w < 460 ? 6 : 0); g.fillStyle = L.css("--chip"); g.fillRect(0, mem - 5, w, 10); if (shapes) Paint.dot(g, 3 * k, 20, y0 + 15, 5, col); L.text(g, name, shapes ? 34 : 12, y0 + 20, { w: 650, s: 13, c: L.css("--ink") });
      L.text(g, `${c[1]} ${c[1] === 1 ? "alarm" : "alarms"} from ${c[0]} bindings`, w < 460 ? 12 : w - 12, y0 + (w < 460 ? 37 : 20), { a: w < 460 ? "left" : "right" });
      rec.filter(r => r.foreign === !!k).forEach((r, i) => {
        const x = (i + .5) * w / 6, on = r.hold > 0; if (r.flash > 0) { g.globalAlpha = r.flash * .35; L.dot(g, x, mem, 26 + 20 * (1 - r.flash), col); g.globalAlpha = 1; }
        g.strokeStyle = ink; g.lineWidth = 3; g.beginPath(); g.moveTo(x - 5, mem - 20); g.lineTo(x - 5, mem + 14); g.moveTo(x + 5, mem - 20); g.lineTo(x + 5, mem + 14); g.stroke(); // the receptor
        const py = on ? mem - 27 : mem - 39 - 6 * Math.sin(r.wait * 5); if (shapes) Paint.dot(g, 3 * k, x, py - 3, 5.4, col); else { g.fillStyle = col; g.beginPath(); g.roundRect(x - 9, py - 6, 18, 9, 4.5); g.fill(); } // the peptide on its MHC
        for (let j = 0; j < N; j++) { const cx = x + (j % 2 ? 5 : -5), cy = mem + 20 + Math.floor(j / 2) * 9; g.beginPath(); g.arc(cx, cy, 3.4, 0, 7); g.fillStyle = j < r.at ? col : L.css("--card"); g.fill(); g.strokeStyle = shapes ? edge : j < r.at ? col : ink; g.lineWidth = 1.3; g.stroke(); }
      });
    });
  });
  const exp = m => -Math.log(1 - R()) * m;
  function tick(s) {
    s *= 1.6; rec.forEach(r => { r.flash = Math.max(0, r.flash - s); const c = r.foreign ? tally.b : tally.a;
      if (r.hold > 0) { r.hold -= s; r.next -= s; while (r.next <= 0 && r.at < N) { r.at++; r.next += exp(1 / rate); } if (r.at >= N && !r.done) { r.done = true; c[1]++; r.flash = 1; } if (r.hold <= 0) { r.wait = .4 + R() * 1.4; r.at = 0; } }
      else if ((r.wait -= s) <= 0) { r.hold = exp(r.foreign ? alien : own); r.at = 0; r.done = false; r.next = exp(1 / rate); c[0]++; if (N === 0) { r.done = true; c[1]++; r.flash = 1; } } });
    S.draw();
  }
  const reset = () => { tally.a = [0, 0]; tally.b = [0, 0]; rec.forEach(r => { r.hold = 0; r.at = 0; r.wait = R() * 1.4; }); C.draw(); tell(); if (!time.on) S.draw(); };
  L.add(side, "p", "say", "A receptor must stay bound while it is stamped, one step after another. Let go early, and the stamps are lost. <b>Find a setting that ignores the body's own peptides and still notices the foreign one.</b>");
  L.slider(side, { label: "Steps before the alarm", min: 0, max: 14, step: 1, value: N }, v => { N = v; reset(); });
  L.slider(side, { label: "Foreign peptide stays", min: .3, max: 1.6, step: .01, value: 1, fmt: v => `${(10 ** v).toFixed(10 ** v < 10 ? 1 : 0)} s` }, v => { alien = 10 ** v; reset(); });
  L.slider(side, { label: "The body's own stays", min: -.7, max: .8, step: .01, value: 0, fmt: v => `${(10 ** v).toFixed(1)} s` }, v => { own = 10 ** v; reset(); });
  L.slider(side, { label: "Own peptides for each foreign one", min: 0, max: 5, step: .1, value: 3, fmt: v => L.nf(+(10 ** v).toPrecision(2)) }, v => { many = +(10 ** v).toPrecision(2); reset(); });
  const say = L.voice(side);
  const pc = v => v >= .1 ? Math.round(100 * v) + "%" : v >= .001 ? (100 * v).toFixed(1) + "%" : "less than 0.1%";
  function tell() {
    const f = pass(alien), o = pass(own), share = f / (f + many * o);
    say(`<b>${f < .01 ? "Too strict: it misses the virus." : share < .5 ? "Autoimmune: most alarms are about the body itself." : share < .9 ? "Close. One alarm in " + (1 / (1 - share)).toFixed(share > .8 ? 0 : 1) + " is still false." : "It works: a T cell you would want."}</b> The foreign peptide sets off the alarm in ${pc(f)} of its bindings. Of all alarms, ${pc(share)} are about the virus.`);
  }
  const mini = L.add(stage, "div", "small"), C = L.canvas(mini, w => Math.min(230, w * .56), "The chance of an alarm against how long a peptide stays bound, on logarithmic scales", (g, w, h) => {
    const lg = Math.log10, { X, Y } = L.axes(g, [46, 20, w - 8, h - 38], { x: [-1, 2], y: [-6, .1], xt: [-1, 0, 1, 2].map(v => [v, `${10 ** v} s`]), yt: [-6, -4, -2, 0].map(v => [v, v ? `10${{ 2: "⁻²", 4: "⁻⁴", 6: "⁻⁶" }[-v]}` : "1"]), xl: "how long it stays bound →", yl: "chance of an alarm ↑" });
    const at = v => Math.max(-6, lg(pass(10 ** v) || 1e-9)), e = []; for (let v = -1; v <= 2; v += .03) e.push([X(v), Y(at(v))]); L.line(g, e, L.css("--ink-2"), 2);
    [[own, "--link", "own", -1], [alien, "--gold", "foreign", 1]].forEach(([v, c, s, d], k) => { const x = X(lg(v)), y = Y(at(lg(v))); Paint.dot(g, 3 * k, x, y, 6.5, L.css(c), { w: 2 }); if (Paint.on) L.text(g, s, Math.min(x + 13 * d, w - 54), d > 0 ? y + 18 : Math.max(y - 8, 38), { a: d > 0 ? "left" : "right", w: 650, c: L.css("--ink"), halo: L.css("--card") }); });
  });
  L.add(stage, "p", "fine", "More steps make the curve steeper, so a small difference in time becomes a large difference in alarms. But every step also loses some true ones.");
  const row = L.add(side, "div", "acts"), time = L.clock(box, tick); L.play(row, time);
  tell(); C.draw(); if (L.still.matches) { rec.forEach((r, i) => { r.hold = 1; r.at = r.foreign ? N : i % 2; }); S.draw(); }
};
