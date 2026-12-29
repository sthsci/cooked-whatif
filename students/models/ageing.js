/* Gompertz's law (1825): the yearly risk of death grows by the same factor every year. Fitted to England and Wales in 2025; the causes of death are from the same table.
   Everybody carries four clocks, one for each cause, and dies when the first of them rings. End a cause, and only the people whose clock it was live on. */
Lab.models["ageing"] = (box, L) => {
  "use strict";
  const N = 300, A0 = 2.57e-5, B = .09194, END = 150, DX = .5, M = 400, SPEED = 10, one = v => Math.abs(v).toFixed(1);
  // cause, share of all deaths, colour, shape in accessible mode, and its share of the deaths at ages 32.5, 37.5, … 87.5 and past 90
  const KIND = [["cancer", "Cancer", 26, "--gold", 3, [.14, .20, .24, .28, .31, .37, .40, .40, .38, .34, .28, .21, .12]], ["heart", "Heart and circulation", 23, "--g1", 2, [.11, .14, .17, .20, .22, .24, .24, .24, .24, .23, .23, .24, .24]],
    ["dementia", "Dementia", 13, "--g8", 1, [0, 0, 0, 0, 0, 0, .01, .02, .04, .09, .14, .20, .23]], ["other", "anything else", 38, "--ink-3", 0]];
  const REAL = [.88, 1.36, 2.10, 3.29, 4.81, 7.12, 11.21, 18.01, 29.85, 53.42, 100.19]; // deaths a year per 1,000 people aged 35–39, 40–44, … 85–89
  const part = (k, y) => { const v = KIND[k][5], p = L.clamp((y - 32.5) / 5, 0, 12), i = Math.min(11, Math.floor(p)); return v[i] + (v[i + 1] - v[i]) * (p - i); };
  const NOW = { slow: 0, from: 0, start: 1, off: [false, false, false] }, set = { slow: 0, from: 0, start: 1, off: [false, false, false] };
  const body = (o, x) => x < o.from ? x : o.from + (1 - o.slow) * (x - o.from), risk = (o, x) => { const y = body(o, x); let left = 1; o.off.forEach((c, k) => { if (c) left -= part(k, y); }); return o.start * A0 * Math.exp(B * y) * left; };
  /* The risks added up along life, for each cause, and the average age at death */
  function life(o) {
    const H = [0, 1, 2, 3].map(() => new Float64Array(M + 1)); const by = [0, 0, 0, 0]; let mean = 0, was = 1;
    for (let i = 1; i <= M; i++) { const x = (i - .5) * DX, y = body(o, x), all = o.start * A0 * Math.exp(B * y) * DX; let rest = 1, sum = 0; for (let k = 0; k < 3; k++) { const s = part(k, y); rest -= s; H[k][i] = H[k][i - 1] + (o.off[k] ? 0 : s * all); sum += H[k][i]; } H[3][i] = H[3][i - 1] + rest * all; const S = Math.exp(-sum - H[3][i]), h = sum + H[3][i] - H.reduce((a, q) => a + q[i - 1], 0); H.forEach((q, k) => { by[k] += (was - S) * (q[i] - q[i - 1]) / h; }); mean += (was + S) / 2 * DX; was = S; }
    return { H, mean, by }; // by: the share of people who die of each cause
  }
  const when = (h, e) => { if (h[M] < e) return 1e3; let a = 0, b = M; while (b - a > 1) { const m = a + b >> 1; h[m] < e ? a = m : b = m; } return (a + (e - h[a]) / (h[b] - h[a])) * DX; };
  const fate = (w, luck) => { let t = 1e3, c = 3; for (let k = 0; k < 4; k++) { const x = when(w.H[k], luck[k]); if (x < t) { t = x; c = k; } } return [Math.min(t, END - .1), c]; };
  const now = life(NOW), alone = [0, 1, 2].map(k => life({ ...NOW, off: [0, 1, 2].map(j => j === k) })), both = life({ ...NOW, off: [true, true, false] }).mean - now.mean, cure = alone[0].mean - now.mean;
  // of eighty crowds drawn by lot, the one whose averages are closest to the law
  let luck, least = 1e9; for (let r = 0; r < 80; r++) { const c = Array.from({ length: N }, () => [0, 1, 2, 3].map(() => -Math.log(1 - Math.random()))), off = [now, ...alone].reduce((s, w) => s + Math.abs(c.reduce((a, p) => a + fate(w, p)[0], 0) / N - w.mean), 0); if (off < least) { least = off; luck = c; } }
  let w0 = now, age = 0, people = luck.map((p, i) => ({ luck: p, seat: i, x: 0, y: 0 })), placed = 0; const queue = people.map((_, i) => i); for (let i = N - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [queue[i], queue[j]] = [queue[j], queue[i]]; } queue.forEach((s, i) => { people[i].seat = s; });

  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
  const bin = w => w < 460 ? 3 : 2, geo = (w, h) => { const l = 8, r = w - 8, u = (r - l) / END; return { l, r, u, d: u * bin(w), base: h - 38 }; }; let step = 1;
  /* Everybody gets a place: in the crowd while alive, on the pile of their age at death afterwards */
  function seats(w, h) { const { l, u, d, base } = geo(w, h), b = bin(w), cols = Math.floor(47 * u / d), pile = {}; people.forEach(p => { const k = Math.floor(p.dies / b); pile[k] = (pile[k] || 0) + 1; }); step = Math.min(d, (base - 42) / Math.max(...Object.values(pile))); for (const k in pile) pile[k] = 0; [...people].sort((p, q) => p.dies - q.dies).forEach(p => { const k = Math.floor(p.dies / b), n = pile[k] = (pile[k] || 0) + 1; if (p.dies <= age) { p.tx = l + (k + .5) * d; p.ty = base - (n - .5) * step; } else { p.tx = l + 6 + (p.seat % cols + .5) * d; p.ty = 48 + (Math.floor(p.seat / cols) + .5) * d; } }); }
  const S = L.canvas(stage, w => w < 460 ? 310 : 340, "Three hundred people. The living stand together at the top left; everyone who dies drops onto a pile at the age of their death.", (g, w, h) => {
    seats(w, h); if (placed !== w) { placed = w; people.forEach(p => { p.x = p.tx; p.y = p.ty; }); }
    const { l, r, d, base } = geo(w, h), t = 38, { X } = L.axes(g, [l, t, r, base], { x: [0, END], y: [0, 1], xt: [0, 20, 40, 60, 80, 100, 120, 140].map(v => [v, v ? v : ""]), xl: "age at death →" }), ink = L.css("--ink"), mute = L.css("--ink-2"), alive = people.filter(p => p.dies > age).length;
    if (alive) L.line(g, [[X(age), t], [X(age), base]], mute, 1.4);
    [[p => p.dies > age, "--link", 0], ...KIND.map((k, i) => [p => p.dies <= age && p.of === i, k[3], k[4]])].forEach(([f, c, shape]) => { g.fillStyle = L.css(c); g.strokeStyle = ink; g.lineWidth = .7; people.forEach(p => { if (f(p)) { Paint.trace(g, shape, p.x, p.y, d * (Paint.on ? .38 : .43)); g.fill(); if (Paint.on) g.stroke(); } }); });
    const moved = w0 !== now, a = X(now.mean), b = X(w0.mean), right = b >= a, halo = L.css("--card");
    if (moved) { const e = []; for (let x = 0; x < END; x += bin(w)) { const at = v => Math.exp(-now.H.reduce((s, q) => s + q[Math.min(M, Math.round(v / DX))], 0)); e.push([X(x + bin(w) / 2), base - N * (at(x) - at(x + bin(w))) * step]); } L.line(g, e, halo, 4); L.line(g, e, mute, 1.6, [5, 4]); }
    L.line(g, [[a, 22], [a, base]], mute, 1.6, moved ? [5, 4] : []); L.text(g, `${moved ? "now" : "average"} ${now.mean.toFixed(1)}`, a + (right && moved ? -5 : 5), 32, { a: right && moved ? "right" : "left", w: 600, halo });
    if (moved) { L.line(g, [[b, 22], [b, base]], ink, 2); L.text(g, w0.mean.toFixed(1), b + (right ? 5 : -5), 32, { a: right ? "left" : "right", w: 700, s: 13, c: ink, halo }); }
    L.text(g, alive ? `Age ${Math.floor(age)}: ${alive} of ${N} alive` : `${N} lives, by age at death`, l, 14, { w: 650, c: ink });
  });
  const key = L.add(stage, "p", "fine"), legend = () => { key.innerHTML = "Each dot is a person. " + KIND.map(k => `<span style="white-space:nowrap;margin-right:10px">${Paint.icon(k[4], `var(${k[3]})`)} ${k[1].toLowerCase()}</span>`).join(" "); }; legend(); Paint.redraw(legend);

  L.add(side, "p", "say", "Three hundred people, living and dying as in England and Wales in 2025. The risk of dying doubles every seven or eight years. <b>Can you give them ten more years, on average? Try ending diseases first.</b>");
  const togs = L.add(side, "div", "togs"), bt = [0, 1, 2].map(k => { const b = L.button(togs, "", () => { set.off[k] = !set.off[k]; change(); }, ""), name = () => { b.innerHTML = `${Paint.icon(KIND[k][4], `var(${KIND[k][3]})`)} Nobody dies of ${["cancer", "heart disease or stroke", "dementia"][k]} <small>${KIND[k][2]}% of deaths</small>`; }; name(); Paint.redraw(name); return b; });
  const s1 = L.slider(side, { label: "How fast people age", min: -20, max: 20, step: 1, value: 0, fmt: v => v ? `${Math.abs(v)}% ${v > 0 ? "more slowly" : "faster"}` : "as now" }, v => { set.slow = v / 100; change(); });
  const s2 = L.slider(side, { label: "and that begins", min: 0, max: 80, step: 5, value: 0, fmt: v => v ? `at the age of ${v}` : "at birth" }, v => { set.from = v; change(); });
  const s3 = L.slider(side, { label: "Risk at the start, and so at every age", min: -1, max: 1, step: .1, value: 0, fmt: v => v ? `${Math.round(100 * 2 ** v)}% of now` : "as now" }, v => { set.start = 2 ** v; change(); });
  const say = L.voice(side);
  const [bM, bG, bN] = L.add(side, "div", "nums3", `<div><b></b>years, the average life</div><div><b></b>years against now</div><div><b></b>of ${N} see their 90th birthday</div>`).querySelectorAll("b");
  const mini = L.add(stage, "div", "small"), C = L.canvas(mini, w => Math.min(230, w * .6), "The risk of dying at each age on a logarithmic scale: a straight line, with the real figures as dots", (g, w, h) => {
    const lg = Math.log10, { X, Y } = L.axes(g, [46, 20, w - 8, h - 38], { x: [30, 110], y: [-.7, 3.1], xt: [40, 60, 80, 100].map(v => [v, v]), yt: [[0, "1"], [1, "10"], [2, "100"], [3, "1,000"]], xl: "age →", yl: "deaths a year in 1,000 people ↑" });
    const path = o => { const e = []; for (let x = 30; x <= 110; x++) { const v = lg(1000 * risk(o, x)); if (v <= 3.1) e.push([X(x), Y(Math.max(-.7, v))]); } return e; };
    if (w0 !== now) L.line(g, path(NOW), L.css("--ink-2"), 1.5, [5, 4]); REAL.forEach((v, i) => L.dot(g, X(37.5 + 5 * i), Y(lg(v)), 3, L.css("--ink-3"))); L.line(g, path(set), L.css("--link"), 2.4);
  });
  L.add(stage, "p", "fine", "Dots: the real figures of 2025. Line: the law, with your changes. Each step up the scale is ten times the risk. Slower ageing tilts the line; ending a disease only dents it.");
  const same = gain => { let a = 0, b = .4; for (let i = 0; i < 18; i++) { const m = (a + b) / 2; life({ ...NOW, slow: m }).mean - now.mean < gain ? a = m : b = m; } return 100 * a; };
  function tell() {
    const gain = w0.mean - now.mean, off = set.off.filter(Boolean).length, hit = now.by.reduce((a, v, k) => a + (set.off[k] ? v : 0), 0), s = set.slow, f = set.start, parts = (off > 0) + (s !== 0) + (Math.abs(f - 1) > .01), head = `<b>${gain >= 9.95 ? `Done: ${one(gain)} years more.` : gain >= .05 ? `${one(gain)} years more.` : gain <= -.05 ? `${one(gain)} years less.` : "No difference."}</b> `;
    const slower = `Ageing ${same(gain).toFixed(gain < 2 ? 1 : 0)}% more slowly from birth would do as much.`;
    say(!parts ? "<b>As now.</b> Change something, and the same people live again with the same luck." : parts > 1 ? `${head}Several changes at once. They do not simply add up: each works on the lives the others have already changed.` :
      off ? `${head}Only those it would have killed move, ${Math.round(100 * hit)}% of all. They gain about ${Math.round(gain / hit)} years each, and then meet something else. ${slower}` :
        s > 0 ? `${head}The risk doubles every ${(Math.LN2 / B / (1 - s)).toFixed(1)} years${set.from ? ` from the age of ${set.from}` : ", not every 7.5"}. ${gain > both ? `That is more than the end of cancer and of heart disease together would bring (${one(both)}).` : gain > cure ? `The end of cancer would bring ${one(cure)}.` : `The end of cancer would bring more: ${one(cure)}.`} ${set.from ? "The later it begins, the less there is to win." : "But that is from birth on. Let it begin at 50, and see what is left."}` :
          s < 0 ? `${head}The risk doubles every ${(Math.LN2 / B / (1 - s)).toFixed(1)} years. All the old diseases come too, only sooner.` : `${head}${f < 1 ? "Halving the risk at every age buys one doubling time, 7.5 years, and no more." : "Twice the risk at every age costs one doubling time, 7.5 years."}`);
    bM.textContent = w0.mean.toFixed(1); bG.textContent = Math.abs(gain) < .05 ? "±0" : (gain > 0 ? "+" : "−") + one(gain); bN.textContent = people.filter(p => p.dies >= 90).length;
  }
  function change() {
    const none = !set.slow && Math.abs(set.start - 1) < .01 && !set.off.some(Boolean); w0 = none ? now : life(set); people.forEach(p => { [p.dies, p.of] = fate(w0, p.luck); }); bt.forEach((b, k) => b.setAttribute("aria-pressed", set.off[k]));
    tell(); C.draw(); if (time.on) return; if (L.still.matches) { placed = 0; S.draw(); } else glide.set(true);
  }
  const ease = s => { let far = 0; const c = 1 - Math.exp(-7 * s); people.forEach(p => { const a = p.tx - p.x, b = p.ty - p.y; p.x += a * c; p.y += b * c; far = Math.max(far, Math.abs(a) + Math.abs(b)); }); return far; };
  const glide = L.clock(box, s => { if (time.on) return glide.set(false); if (ease(s) < .4) { placed = 0; glide.set(false); } S.draw(); }); // after a change: everybody walks to their new place
  const time = L.clock(box, s => { age = Math.min(END, age + SPEED * s); const far = ease(s); S.draw(); if (age >= END && far < .4) time.set(false); });
  glide.set(false); time.heard.push(on => { if (on && age >= END) { age = 0; placed = 0; } });
  const row = L.add(side, "div", "acts"); L.play(row, time); L.button(row, "Back to now", () => { set.off = [false, false, false]; s1.set(0, false); s2.set(0, false); s3.set(0, false); Object.assign(set, { slow: 0, from: 0, start: 1 }); change(); });
  if (L.still.matches) age = END; change();
};
