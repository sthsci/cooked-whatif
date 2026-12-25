/* Find the bump: a particle is a small peak on a large hill of ordinary photon pairs, and chance makes peaks of its own. */
Lab.models["particle-physics"] = (box, L) => {
  "use strict";
  const R = Math.random, M = 60, K = 240, MOST = 150, CUTS = 25, S0 = 18.7, B0 = 5975; // S0, B0: pairs per fb⁻¹ from the particle and from all else, 100 to 160 GeV (ATLAS 2012, 8 TeV)
  let blur = 3.5, cut = 1, aim = 25, mode = "on", there = true, mass = 125, known = true, k = 0, now = 0, since = 0, right = 0, asked = 0, state = "", held = 0, drops = [], fit = null;
  // the normal curve: the chance of more than z sigma, and back
  const tail = z => { const x = Math.abs(z) / Math.SQRT2, t = 1 / (1 + x / 2), q = t / 2 * Math.exp([.17087277, -.82215223, 1.48851587, -1.13520398, .27886807, -.18628806, .09678418, .37409196, 1.00002368, -1.26551223].reduce((s, c) => s * t + c, 0) - x * x); return z < 0 ? 1 - q : q; };
  const sigma = p => { let a = -9, b = 30; for (let i = 0; i < 50; i++) { const c = (a + b) / 2; tail(c) > p ? a = c : b = c; } return a; };
  const gauss = () => Math.sqrt(-2 * Math.log(1 - R())) * Math.cos(6.283185 * R());
  const pois = m => { if (m > 30) return Math.max(0, Math.round(m + Math.sqrt(m) * gauss())); const e = Math.exp(-m); let n = 0, p = R(); while (p > e) { n++; p *= R(); } return n; };
  // the photon check: stricter, it loses some real photons and many more jets that look like one. At 90% the mix is as measured: 75% real pairs, 22% with one jet, 3% with two
  const keep = j => .98 - .02 * j, jet = j => tail(4.82 + sigma(keep(j))), RATE = [...Array(CUTS).keys()].map(j => { const a = keep(j) / .9, q = jet(j) / jet(4), real = .75 * a * a, b = real + .22 * a * q + .03 * q * q; return { s: S0 * a * a, b: B0 * b, fake: 1 - real / b }; });
  const lum = i => MOST * (i / K) ** 2, slice = l => K * Math.sqrt(l / MOST), stop = () => Math.round(slice(aim));
  const hill = Float64Array.from({ length: M }, (_, i) => Math.exp(-i / 43) * (1 - Math.exp(-1 / 43)) / (1 - Math.exp(-M / 43))), root = hill.map(Math.sqrt);
  // the fit: a peak as wide as the blur, on a hill whose height, slope and bend are fitted along. The search tries every half GeV from 110 to 150
  const dot = (a, b) => a.reduce((t, x, i) => t + x * b[i], 0), base = [], clean = v => { base.forEach(q => { const c = dot(v, q); v = v.map((x, i) => x - c * q[i]); }); const len = Math.sqrt(dot(v, v)); return { len, u: v.map(x => x / len) }; };
  for (let p = 0; p < 3; p++) base.push(clean(root.map((r, i) => r * ((i - 30) / 30) ** p)).u);
  let tries, path; const bell = (m, i) => Math.exp(-((100.5 + i - m) ** 2) / 2 / blur ** 2) / blur / 2.506628;
  const focus = () => { tries = [...Array(81).keys()].map(t => { const m = 110 + t / 2, c = clean(root.map((r, i) => bell(m, i) / r)); return { m, ...c, w: c.u.map((x, i) => x / root[i]) }; }); path = 0; for (let t = 1; t < 81; t++) path += Math.hypot(...tries[t].u.map((x, i) => x - tries[t - 1].u[i])); };
  const mean = l => RATE[cut].s * tries[30].len * Math.sqrt(l / RATE[cut].b); // what a particle at 125 gives on average, in sigma
  // the collisions, in slices of data. Each pair carries the strictest check it passes, so the same data can be looked at again with other settings
  let slices, rows, best;
  function collect() { const d = lum(slices.length + 1) - lum(slices.length), bg = new Uint16Array(CUTS * M), sig = []; for (let j = 0; j < CUTS; j++) for (let i = 0; i < M; i++) bg[j * M + i] = pois(d * hill[i] * (RATE[j].b - (RATE[j + 1] || { b: 0 }).b)); for (let n = pois(d * RATE[0].s); n > 0; n--) { const u = R() * RATE[0].s; sig.push([RATE.filter(r => r.s > u).length - 1, gauss()]); } slices.push({ bg, sig }); }
  function look() { const n = rows.length, a = Float64Array.from(rows[n - 1]), { bg, sig } = slices[n - 1]; for (let j = cut * M; j < CUTS * M; j++) a[j % M] += bg[j]; if (there) for (const [j, z] of sig) { const x = Math.floor(mass + z * blur - 100); if (j >= cut && x >= 0 && x < M) a[x]++; } rows.push(a);
    let z = -9, at; for (const t of tries) { let v = 0; for (let i = 0; i < M; i++) v += t.w[i] * a[i]; if (v > z) { z = v; at = t; } } const all = RATE[cut].b * lum(n); best.push({ z: all < 1000 ? 0 : z / Math.sqrt(all), at }); } // too few pairs to speak of sigma
  const upTo = n => { while (slices.length < n) collect(); while (rows.length <= n) look(); k = n; }, again = () => { rows = [new Float64Array(M)]; best = [{ z: 0, at: tries[30] }]; upTo(k); };
  const fresh = () => { slices = []; drops = []; k = now = 0; if (mode === "coin") { there = R() < .5; mass = 115 + 30 * R(); known = false; } again(); face(); };
  function measure() {
    const { z, at } = best[k], a = z * Math.sqrt(RATE[cut].b * lum(k)) / at.len, v = rows[k].map((c, i) => (c - a * bell(at.m, i)) / root[i]), c = base.map(q => dot(q, v)); since = 0;
    fit = { z, m: at.m, l: lum(k) || 1, bump: root.map((_, i) => a * bell(at.m, i)), hill: root.map((r, i) => r * (c[0] * base[0][i] + c[1] * base[1][i] + c[2] * base[2][i])), all: tail(z) - (1 - tail(z)) * Math.expm1(-path / 6.283185 * Math.exp(-z * z / 2)) }; // all: the chance of a bump this tall anywhere from 110 to 150 (Gross and Vitells)
    one.textContent = Math.max(0, z).toFixed(1); many.textContent = Math.max(0, sigma(fit.all)).toFixed(1); count.textContent = L.nf(rows[k].reduce((p, q) => p + q)); tell(); C.draw();
  }
  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side"), step = v => { const p = 10 ** Math.floor(Math.log10(v)); return p * (v / p >= 5 ? 5 : v / p >= 2 ? 2 : 1); };
  const S = L.canvas(stage, w => w < 460 ? 420 : 490, "Above, a histogram of the masses of photon pairs: a hill that falls smoothly from 100 to 160 GeV. Below, the same without the smooth hill, so that bumps stand out.", (g, w, h) => {
    if (!fit) return; const l = 55, r = w - 10, mid = Math.round(h * .5), [ink, blue, gold, halo] = ["--ink", "--link", "--gold", "--card"].map(L.css), grow = lum(k) / fit.l, per = RATE[cut].b * aim, xt = [100, 110, 120, 130, 140, 150, 160].filter(t => w >= 460 || t % 20 === 0), n = i => rows[k][2 * i] + rows[k][2 * i + 1];
    const most = per * (hill[0] + hill[1]), top = most * 1.1 + 3.5 * Math.sqrt(most), q = step(top / 2), A = L.axes(g, [l, 24, r, mid], { x: [100, 160], y: [0, top], xt: xt.map(t => [t, ""]), yt: [0, q, 2 * q, 3 * q, 4 * q].filter(v => v < top).map(v => [v, L.nf(v)]), yl: "photon pairs in each 2 GeV ↑" });
    g.beginPath(); g.moveTo(l, mid); for (let i = 0; i < 30; i++) { g.lineTo(A.X(100 + 2 * i), A.Y(n(i))); g.lineTo(A.X(102 + 2 * i), A.Y(n(i))); } g.lineTo(r, mid); g.closePath(); g.globalAlpha = .25; g.fillStyle = blue; g.fill(); g.globalAlpha = 1; g.strokeStyle = blue; g.lineWidth = 1.5; g.stroke();
    const flat = i => 2 * grow * fit.hill[i], near = [...hill.keys()].filter(i => Math.abs(100.5 + i - fit.m) < 3.2 * blur + 1), P = (Y, f) => i => [A.X(100.5 + i), Y(f(i))];
    const peak = (Y, low) => { g.beginPath(); [...near.map(P(Y, i => low(i) + 2 * grow * fit.bump[i])), ...near.map(P(Y, low)).reverse()].forEach(p => g.lineTo(...p)); g.closePath(); g.fillStyle = gold; g.globalAlpha = .75; g.fill(); g.globalAlpha = 1; g.strokeStyle = Paint.on ? ink : gold; g.lineWidth = 1.2; g.stroke(); };
    if (k) { peak(A.Y, flat); L.line(g, [...hill.keys()].map(P(A.Y, flat)), ink, 1.5, [5, 4]); }
    drops.forEach(d => L.dot(g, A.X(d.x), 30 + (A.Y(n((d.x - 100) / 2 | 0)) - 30) * d.t * d.t, 2.4, blue)); L.text(g, "dashed: the hill without a bump", r - 8, 42, { a: "right", halo });
    // below: what is left when the hill is taken away
    const far = 2 * RATE[cut].s * aim / blur / 2.5 + 2.8 * Math.sqrt(per * 2 * hill[0]), s = step(far * .8), t0 = mid + 34, b = h - 40, B = L.axes(g, [l, t0, r, b], { x: [100, 160], y: [-.85 * far, 1.45 * far], xt: xt.map(t => [t, t]), yt: [[-s, "−" + L.nf(s)], [0, 0], [s, "+" + L.nf(s)]].filter(t => t[0] > -.8 * far), xl: "mass of the pair, GeV →", yl: "the same, minus the hill ↑" });
    g.save(); g.beginPath(); g.rect(l, t0, r - l, b - t0); g.clip(); L.line(g, [[l, B.Y(0)], [r, B.Y(0)]], ink, 1.5, [5, 4]);
    if (k) { peak(B.Y, () => 0); for (let i = 0; i < 30; i++) { const x = B.X(101 + 2 * i), y = n(i) - flat(2 * i) / 2 - flat(2 * i + 1) / 2, e = Math.sqrt(n(i)); L.line(g, [[x, B.Y(y - e)], [x, B.Y(y + e)]], ink, 1.2); L.dot(g, x, B.Y(y), w < 460 ? 2.2 : 3, ink); } } g.restore();
    if (known && there) { const x = B.X(mass); Paint.trace(g, 2, x, b - 10, 5, true); g.fillStyle = gold; g.fill(); g.strokeStyle = ink; g.lineWidth = 1; g.stroke(); L.text(g, "the particle", x + 11, b - 6, { w: 650, c: ink, halo }); }
    if (k) L.text(g, `${Math.max(0, fit.z).toFixed(1)} sigma at ${Math.round(fit.m)} GeV`, fit.m < 130 ? r - 8 : l + 8, t0 + 17, { a: fit.m < 130 ? "right" : "left", w: 650, s: 13, c: ink, halo }); // on the side without the bump
  });
  const [one, many, count] = L.add(stage, "div", "nums3", ["sigma, the tallest bump", "sigma, counting that you looked everywhere", "photon pairs"].map(s => `<div><b></b>${s}</div>`).join("")).querySelectorAll("b");
  L.add(stage, "p", "fine", "The photon check throws out jets that look like photons, and loses some real ones. You can change a setting afterwards and look at the same collisions again, even with a sharper detector, which only a model allows. Real teams fix their choices before they look: tuning until the bump grows is a good way to discover nothing.");

  L.add(side, "p", "say", "A particle that falls apart into two photons is hidden in this hill, at 125 GeV. <b>Can you lift it to five sigma?</b> Then switch it off to see what chance can do alone, or toss a coin and judge for yourself.");
  const all = () => { measure(); S.draw(); }, go = () => { if (L.still.matches) { upTo(stop()); now = aim; all(); } else time.set(true); };
  L.choice(side, "Is there a particle?", [["on", "Particle at 125"], ["off", "No particle"], ["coin", "Toss a coin"]], mode, v => { mode = v; if (v === "coin") { fresh(); go(); } else { there = v === "on"; mass = 125; known = true; again(); face(); } all(); });
  L.slider(side, { label: "Data to collect", min: 0, max: 2.176, step: .016, value: Math.log10(aim), fmt: v => `${+(10 ** v).toPrecision(2)} fb⁻¹` }, v => { const done = k >= stop(); aim = +(10 ** v).toPrecision(2); if (k >= stop()) { upTo(stop()); now = lum(k); } else if (done || L.still.matches) go(); all(); });
  L.slider(side, { label: "Blur of the detector", min: 1, max: 6, step: .1, value: blur, fmt: v => `± ${v.toFixed(1)} GeV` }, v => { blur = v; focus(); again(); all(); });
  L.slider(side, { label: "Strictness of photon check", min: 0, max: CUTS - 1, step: 1, value: cut, fmt: j => `keeps ${Math.round(100 * keep(j))}%` }, v => { cut = v; again(); all(); });
  const say = L.voice(side);
  const hint = () => blur > 2.4 ? "A sharper detector would pile the same pairs into fewer bins." : keep(cut) > .93 ? `About ${Math.round(10 * RATE[cut].fake)} in 10 of these pairs contain a jet dressed up as a photon. Check more strictly.` : keep(cut) < .75 ? "The check is so strict that it throws the particle away too." : "More data, then: four times as much doubles the sigma.";
  function tell() {
    const { z, m, all } = fit, band = z >= 5 ? 3 : z >= 3 ? 2 : z >= 2 ? 1 : 0, at = `${Math.round(m)} GeV`, once = all > .5 ? "more often than not" : all < 1e-6 ? "less than once in a million tries" : `about one time in ${L.nf(+(1 / all).toPrecision(all > .05 ? 1 : 2))}`;
    if (time.on) { const s = lum(k) < aim * .06 ? 4 : band; held = s === state ? held + 1 : 0; state = s; if (held > 1 || s === 4) say(["Nothing stands out. Every bin wobbles, by about the square root of what is in it.", "Something sticks out. Bumps like this come and go by themselves.", "<b>Evidence</b>, by the habit of the field. Not a discovery yet.", "<b>Five sigma.</b> Here physicists allow themselves the word discovery.", "The first pairs arrive. No single one can tell you where it came from. Only the pile can."][s]); return; } // a change has to last before it is announced
    say(!known ? `The tallest bump is ${z.toFixed(1)} sigma, at ${at}. Without a particle, one this tall turns up somewhere ${once}. <b>So: is there one?</b>`
      : !there ? band ? `<b>A bump of ${z.toFixed(1)} sigma at ${at}, made of nothing.</b> With forty GeV to look through, chance builds one this tall ${once}.` : "<b>No particle, no real bump.</b> Just wobbles, as it should be."
      : Math.abs(m - mass) > 1.8 * blur ? `<b>Wrong bump.</b> The tallest one is at ${at}, where nothing lives. The particle is still lost in the wobble. ${hint()}`
      : band === 3 ? "<b>Five sigma: a discovery.</b> At one chosen place, a hill without a particle does this once in 3.5 million tries. Can you do it with less data?" : band === 2 ? `<b>Evidence, not yet a discovery.</b> ${hint()}` : `<b>A hint at most.</b> The bump is about where it should be, but no taller than wobbles get. ${hint()}`);
  }
  const vote = L.add(side, "div", "acts"), row = L.add(side, "div", "acts"), score = L.add(side, "p", "fine"), face = () => { vote.style.display = known ? "none" : ""; score.style.display = mode === "coin" && asked ? "" : "none"; };
  const judge = yes => { const ok = yes === there; known = true; asked++; right += ok; time.set(false); face(); all(); more.focus({ preventScroll: true }); score.textContent = `${right} of ${asked} right. New data tosses the coin again.`;
    say(`<b>${ok ? "Right" : "No"}: there is ${there ? `one, at ${Math.round(mass)} GeV` : "nothing in there"}.</b> ${ok ? there ? "" : "Saying so is a result too." : there ? "It was lost in the wobble." : "You found a wobble, and you are in good company."}`); };
  L.button(vote, "There is a particle", () => judge(true)); L.button(vote, "Nothing there", () => judge(false));
  const time = L.clock(box, s => {
    now = Math.min(aim, now + aim / 13 * s); since += s; upTo(L.clamp(Math.floor(slice(now)), k, stop())); drops = drops.filter(d => (d.t += 2.2 * s) < 1); if (R() < 30 * s) drops.push({ x: 100 - 43 * Math.log(1 - R() * .75), t: 0 });
    if (now >= aim) { upTo(stop()); time.set(false); } else { if (since > .5) measure(); S.draw(); } });
  time.heard.push(on => { state = ""; if (on && k >= stop()) fresh(); if (!on) drops = []; all(); }); L.play(row, time); const more = L.button(row, "New data", () => { fresh(); go(); });
  const C = L.canvas(L.add(side, "div", "small"), w => Math.min(220, w * .6), "The height of the tallest bump, in sigma, against the data collected. A dashed line shows what a particle gives on average.", (g, w, h) => {
    if (!fit) return; const halo = L.css("--card"), high = Math.max(6.4, mean(aim) + 1.2, ...best.slice(0, k + 1).map(b => b.z + .4)), q = step(aim / 2), { X, Y } = L.axes(g, [30, 20, w - 10, h - 38], { x: [0, aim], y: [0, high], xt: [0, 1, 2, 3, 4].filter(i => i * q <= aim).map(i => [i * q, +(i * q).toFixed(2)]), yt: [0, 3, 5, 10].filter(v => v < high).map(v => [v, v]), xl: "data, fb⁻¹ →", yl: "tallest bump, sigma ↑" }), at = i => X(Math.min(aim, lum(i)));
    L.line(g, [[X(0), Y(5)], [X(aim), Y(5)]], L.css("--ink-2"), 1.5);
    L.line(g, [...Array(61).keys()].map(i => [X(aim * i / 60), Y(mean(aim * i / 60))]), L.css("--ink-3"), 1.6, [5, 4]); L.line(g, best.slice(0, k + 1).map((b, i) => [at(i), Y(b.z), b.z]).filter(p => p[2] > 0), L.css("--link"), 2); if (k) Paint.dot(g, 3, at(k), Y(Math.max(0, best[k].z)), 6, L.css("--gold"), { w: 2 }); [[5, "discovery"], [3, "evidence"]].forEach(([v, s]) => L.text(g, s, high > 8 ? X(aim) - 8 : X(0) + 6, Y(v) - 5, { a: high > 8 ? "right" : "left", w: 650, halo }));
  });
  L.add(side, "p", "fine", "Dashed: what a particle gives on average with these settings. It climbs with the square root of the data. Flukes wander.");
  focus(); fresh(); if (L.still.matches) upTo(stop()); all();
};
