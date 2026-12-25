/* The models on the page about Imperial's new logo. Data: new-logo-data.js. Drawing kit: students/models/lab.js.
   imperial/scripts/rebrand.py works out the same numbers in another way. */
(function () {
  "use strict";
  const L = window.Lab, D = window.LOGO, $ = s => document.querySelector(s), nf = L.nf, c = L.css, exp = Math.exp, log = Math.log;
  const pc = (v, d = 0) => (100 * v).toFixed(d) + "%", signed = v => (v < 0 ? "−" : "+") + Math.abs(100 * v).toFixed(1) + "%", gbp = v => "£" + nf(+v.toPrecision(v < 1e5 ? 2 : 3));
  const two = box => [L.add(box, "div", "stage"), L.add(box, "div", "side")];
  const area = (g, up, down, col, a) => { g.save(); g.globalAlpha = a; g.fillStyle = col; g.beginPath(); up.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); [...down].reverse().forEach(([x, y]) => g.lineTo(x, y)); g.closePath(); g.fill(); g.restore(); };
  const from = (g, X, Y, v, y0, y1, col, dash = []) => L.line(g, [[X(v), Y(y0)], [X(v), Y(y1)]], col, 2, dash);
  const run = (id, f) => { const box = $(id); try { f(box); } catch (e) { console.error(e); box.hidden = true; } };

  /* 1. Who answers? A share p of everyone wants a vote; those who do are k times as likely to answer. */
  run("#m-poll", box => {
    const share = 247 / 289, G = 400, [stage, side] = two(box); let k = 1, n = 289;
    const post = (k, n) => { const w = []; let top = -Infinity; for (let i = 0; i <= G; i++) { const p = i / G, q = k * p / (k * p + 1 - p), l = p <= 0 || p >= 1 ? -Infinity : n * (share * log(q) + (1 - share) * log(1 - q)); w.push(l); top = Math.max(top, l); }
      let s = 0; for (let i = 0; i <= G; i++) s += w[i] = exp(w[i] - top); return w.map(v => v / s); };
    const at = (w, f) => { let s = 0; for (let i = 0; i <= G; i++) if ((s += w[i]) >= f) return i / G; return 1; };
    const C = L.canvas(stage, w => Math.max(250, Math.min(330, w * .56)), "How likely each possible share of people who want a vote is, given the poll", (g, w, h) => {
      const now = post(k, n), was = post(1, n), hi = Math.max(...now, ...was) * 1.12, { X, Y } = L.axes(g, [14, 24, w - 14, h - 40], { x: [0, 1], y: [0, hi], xt: [0, .25, .5, .75, 1].map(v => [v, pc(v)]), xl: "share of everyone who wants a vote →", yl: "more likely ↑" });
      const pts = q => q.map((v, i) => [X(i / G), Y(v)]); from(g, X, Y, .5, 0, hi, c("--gold"), [2, 4]); L.text(g, "half", X(.5) - 6, Y(hi) + 16, { a: "right", w: 650 });
      if (k > 1.02) { L.line(g, pts(was), c("--ink-3"), 1.6, [6, 4]); const m = at(was, .5); L.text(g, "taken at face value", X(m), Y(Math.max(...was)) - 6, { a: "center", s: 11.5, halo: c("--card") }); }
      area(g, pts(now), [[X(0), Y(0)], [X(1), Y(0)]], c("--link"), .22); L.line(g, pts(now), c("--link"), 2.6); const m = at(now, .5); Paint.dot(g, 0, X(m), Y(now[Math.round(m * G)]), 6, c("--link"), { w: 2 });
    });
    L.add(side, "p", "say", "The student newspaper asked on Instagram whether there should be a vote on the logo: <b>247 of 289 said yes</b>. Nobody picked those 289 at random. <b>How much keener must the unhappy be to answer before the majority is gone?</b>");
    L.slider(side, { label: "Those who want a vote are more likely to answer by", min: 0, max: 1, step: .005, value: 0, fmt: v => (10 ** v).toFixed(1) + " times" }, v => { k = 10 ** v; go(); });
    L.slider(side, { label: "What if more people had answered the same way?", min: 1.5, max: 4, step: .01, value: Math.log10(289), fmt: v => nf(Math.abs(10 ** v - 289) < 4 ? 289 : +(10 ** v).toPrecision(2)) + " answers" }, v => { n = Math.abs(10 ** v - 289) < 4 ? 289 : +(10 ** v).toPrecision(2); go(); });
    const say = L.voice(side); L.add(side, "p", "fine", "More answers make the hill narrower. They do not move it to the right place. That is the trouble with 350 answers from volunteers, and with 8,140 signatures too.");
    function go() { const w = post(k, n), m = at(w, .5), over = w.reduce((s, v, i) => s + (i / G > .5 ? v : i / G === .5 ? v / 2 : 0), 0);
      say(`<b>${pc(m)} of everyone wants a vote</b> (90% sure: between ${pc(at(w, .05))} and ${pc(at(w, .95))}). The chance that it is a majority: <b>${over > .995 ? "over 99%" : over < .005 ? "under 1%" : pc(over)}</b>.${k < 1.05 ? " This is the poll taken at face value." : over < .05 ? " The majority is gone, but the unhappy had to be far keener to answer for that." : over < .95 ? " Only now is the majority in doubt: the unhappy would have to be about six times as likely to answer." : ""}`); C.draw(); }
    go();
  });

  /* 2. Do petitions stop logos? Bayesian logistic regression on log10(signatures); normal priors, sd 2.5, around 10^3.5. */
  run("#m-petition", box => {
    const use = D.cases.filter(r => !r[5]), [stage, side] = two(box), IMP = 8140, NA = 121, NB = 101, HI = 4.85, LO = 2.4, S = [...Array(50)].map((_, i) => LO + (HI - LO) * i / 49); let only = false, missed = 1, sig = Math.log10(IMP), near = null, fit;
    function learn() { const a = [], b = []; for (let i = 0; i < NA; i++) a.push(-6 + 11 * i / (NA - 1)); for (let j = 0; j < NB; j++) b.push(-2.5 + 11 * j / (NB - 1));
      const X = use.map(r => Math.log10(r[3]) - 3.5), y = use.map(r => +(only ? r[4] === "withdrawn" : r[4] !== "kept")), W = []; let top = -Infinity, s = 0;
      for (const i of a) for (const j of b) { let l = -(i * i + j * j) / 12.5; for (let t = 0; t < X.length; t++) { const e = i + j * X[t]; l += y[t] * e - (e > 0 ? e + Math.log1p(exp(-e)) : Math.log1p(exp(e))); } W.push([l, i, j]); if (l > top) top = l; }
      const keep = W.map(([l, i, j]) => [exp(l - top), i, j]).filter(v => v[0] > 1e-5); keep.forEach(v => s += v[0]);
      const q = z => { const e = keep.map(([w, i, j]) => [i + j * (z - 3.5), w / s]).sort((p, r) => p[0] - r[0]), out = []; let t = 0, k = 0; const f = [.05, .5, .95]; for (const [v, w] of e) { t += w; while (k < 3 && t >= f[k]) { out.push(v); k++; } } return out; }; fit = { q, band: S.map(q) }; }
    const P = e => 1 / (1 + missed * exp(-e)); learn();
    const spot = (() => { const m = new Map(); return use.map(r => { const key = (r[4] === "kept" ? 0 : 1) + ":" + Math.round((Math.log10(r[3])) * 22), n = m.get(key) || 0; m.set(key, n + 1); return n; }); })();
    const C = L.canvas(stage, w => Math.max(320, Math.min(400, w * .66)), "Forty-four university rebrands by number of signatures against them, with the chance that the university gave way", (g, w, h) => {
      const { X, Y } = L.axes(g, [46, 24, w - 12, h - 40], { x: [LO, HI], y: [-.22, 1.2], xt: [2.5, 3, 3.5, 4, 4.5].filter(v => w > 460 || v % 1 === 0).map(v => [v, nf(+(10 ** v).toPrecision(1))]), yt: [0, .25, .5, .75, 1].map(v => [v, pc(v)]), xl: "signatures against it →", yl: "chance that the university gives way ↑" });
      area(g, S.map((s, i) => [X(s), Y(P(fit.band[i][2]))]), S.map((s, i) => [X(s), Y(P(fit.band[i][0]))]), c("--link"), .18); L.line(g, S.map((s, i) => [X(s), Y(P(fit.band[i][1]))]), c("--link"), 2.6);
      use.forEach((r, i) => { const up = r[4] !== "kept", x = X(Math.log10(r[3])), y = Y(up ? 1.08 : -.05) + (up ? -1 : 1) * spot[i] * 9; r.at = [x, y]; Paint.dot(g, up ? r[4] === "withdrawn" ? 3 : 2 : 0, x, y, 4.6, up ? c("--gold") : c("--ink-3"), { w: 1.2 }); });
      L.text(g, "gave way", X(LO) + 6, Y(1.08) + 4, { w: 650, halo: c("--card") }); L.text(g, "kept it", X(HI) - 6, Y(-.09) + 4, { a: "right", w: 650, halo: c("--card") });
      const v = fit.q(sig).map(P), x = X(sig); L.line(g, [[x, Y(-.22)], [x, Y(1.2)]], c("--ink-2"), 1.4, [3, 4]); L.line(g, [[x, Y(v[0])], [x, Y(v[2])]], c("--ink"), 3); Paint.dot(g, 1, x, Y(v[1]), 7, c("--link"), { w: 2 });
      const here = Math.abs(sig - Math.log10(IMP)) < .012; L.text(g, here ? "Imperial" : nf(+(10 ** sig).toPrecision(2)), x + (x > w * .7 ? -11 : 11), Y(v[1]) + (x > w * .7 ? -8 : 18), { a: x > w * .7 ? "right" : "left", w: 700, s: 13, c: c("--ink"), halo: c("--card") });
      if (near) { const [x, y] = near.at, t = `${near[0].replace(/ \(.*/, "")} ${near[1]}: ${nf(near[3])}`; g.font = `600 12px ${c("--font")}`; const m = g.measureText(t).width / 2; L.text(g, t, Math.max(m + 50, Math.min(w - m - 14, x)), y < h / 2 ? y + 22 : y - 14, { a: "center", w: 600, c: c("--ink"), halo: c("--card") }); L.dot(g, x, y, 3, c("--ink")); }
    });
    C.c.addEventListener("pointermove", e => { const r = C.c.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let best = null, d = 18; use.forEach(u => { const q = Math.hypot(u.at[0] - x, u.at[1] - y); if (q < d) { d = q; best = u; } }); if (best !== near) { near = best; C.draw(); } }); C.c.addEventListener("pointerleave", () => { near = null; C.draw(); });
    L.add(side, "p", "say", `We found 69 disputed university names and logos; for ${use.length} of them we know both the number of signatures and the end of the story. <b>How many signatures does it take?</b>`);
    const s1 = L.slider(side, { label: "Signatures", min: 2.5, max: 4.8, step: .005, value: sig, fmt: v => nf(Math.abs(v - Math.log10(IMP)) < .012 ? IMP : +(10 ** v).toPrecision(2)) }, v => { sig = v; go(); });
    L.choice(side, "What counts as giving way", [["any", "Withdrawn or changed"], ["only", "Withdrawn only"]], "any", k => { only = k === "only"; learn(); go(); });
    L.slider(side, { label: "Failed campaigns we never heard of, for each one we did", min: 0, max: 9, step: .5, value: 0, fmt: v => v % 1 ? v.toFixed(1) : String(v) }, v => { missed = 1 + v; go(); });
    const say = L.voice(side), row = L.add(side, "div", "acts"); L.button(row, "Back to Imperial", () => { s1.v = Math.log10(IMP); });
    function go() { const v = fit.q(sig).map(P), here = Math.abs(sig - Math.log10(IMP)) < .012, m = v[1];
      say(`<b>With ${nf(here ? IMP : +(10 ** sig).toPrecision(2))} signatures: a ${pc(m)} chance</b> that the university ${only ? "takes it back" : "gives way"} (90% sure: between ${pc(v[0])} and ${pc(v[2])}).${here ? ` Imperial did not. In our list no larger petition was turned down: the next largest that failed had 7,511.` : ""}${missed > 1 ? ` If ${missed - 1 === 1 ? "one failed campaign" : (missed - 1) + " failed campaigns"} went unnoticed for each one we found, the curve sinks this far.` : ""}`); C.draw(); }
    go();
  });

  /* 3. The petition, played again from an earlier day: counts between the known ones by straight lines. */
  run("#m-email", box => {
    const T = D.petition, [stage, side] = two(box), END = 158, SURVEY = 21, day0 = Date.UTC(2023, 8, 22); let start = 10, zeal = Math.log10(.25);
    const seen = d => { if (d <= 0) return 0; for (let i = 1; i < T.length; i++) if (d <= T[i][0]) return T[i - 1][1] + (T[i][1] - T[i - 1][1]) * (d - T[i - 1][0]) / (T[i][0] - T[i - 1][0]); return T[T.length - 1][1]; };
    const date = d => new Date(day0 + d * 864e5).toLocaleDateString("en-GB", { day: "numeric", month: "long", timeZone: "UTC" }), signs = d => 10 ** zeal * seen(d - start);
    const C = L.canvas(stage, w => Math.max(270, Math.min(340, w * .58)), "Signatures over time if the logo had been shown in an email", (g, w, h) => {
      const mon = [[9, "Oct"], [40, "Nov"], [70, "Dec"], [101, "Jan"], [132, "Feb"]], { X, Y } = L.axes(g, [50, 24, w - 12, h - 40], { x: [0, END + 8], y: [0, 8600], xt: mon, yt: [0, 2000, 4000, 6000, 8000].map(v => [v, nf(v)]), xl: "2023 to 2024 →", yl: "signatures ↑" });
      g.fillStyle = c("--chip"); g.fillRect(X(0), Y(8600), X(SURVEY) - X(0), Y(0) - Y(8600)); L.text(g, "survey", X(SURVEY / 2), Y(8600) + 15, { a: "center", s: 11.5, w: 600 }); L.text(g, "open", X(SURVEY / 2), Y(8600) + 29, { a: "center", s: 11.5, w: 600 });
      L.line(g, [[X(END), Y(0)], [X(END), Y(8600)]], c("--ink-2"), 1.6, [2, 4]); L.text(g, "launch", X(END) - 6, Y(8600) + 15, { a: "right", w: 650 });
      L.line(g, [[X(0), Y(350)], [X(END + 8), Y(350)]], c("--gold"), 2, [7, 4]); L.text(g, "350 answers to the survey", X(END) - 8, Y(350) - 7, { a: "right", w: 600, halo: c("--card") });
      const p = []; for (let d = start; d <= END + 8; d++) p.push([X(d), Y(signs(d))]); if (p.length > 1) L.line(g, p, c("--link"), 2.8); Paint.dot(g, 0, X(start), Y(0), 6, c("--link"), { w: 2 }); const e = signs(END); Paint.dot(g, 0, X(END), Y(e), 6, c("--link"), { w: 2 });
    });
    L.add(side, "p", "say", "On 2 October 2023 everyone was sent an email about the new brand. According to the student newspaper, none of the university's emails showed the logo. <b>What if that one had?</b> We play the petition of 2024 again, starting on that day.");
    L.slider(side, { label: "The picture is sent on", min: 0, max: 150, step: 1, value: start, fmt: date }, v => { start = v; go(); });
    L.slider(side, { label: "People react to an email as strongly as to signs on campus", min: -2, max: 0, step: .01, value: zeal, fmt: v => pc(10 ** v, 10 ** v < .1 ? 1 : 0) }, v => { zeal = v; go(); });
    const say = L.voice(side), need = 350 / seen(SURVEY - 10); L.add(side, "p", "fine", `Sent on 2 October, a reaction only ${pc(need)} as strong as the real one would have matched all 350 answers before the survey closed on 13 October.`);
    function go() { const s = signs(SURVEY), e = signs(END), left = END - start;
      say(`<b>${start < SURVEY && s >= 1 ? `${nf(+s.toPrecision(2))} signatures before the survey closes` : "The survey is already closed"}, ${nf(+e.toPrecision(2))} before the launch.</b> ${s >= 350 ? `That is ${(s / 350).toFixed(1)} times the answers the survey got. ` : ""}And ${left} days left to do something about it. In the real story the petition began nine days before the launch.`); C.draw(); }
    go();
  });

  /* 4. Applications: growth in the logarithm, regressed on the mean growth of the others, 2015-2024; prediction for 2025 has a t distribution with 8 degrees of freedom. */
  const T95 = 1.8595, tcdf = t => { let s = 0; const N = 2000, a = -60, f = x => (1 + x * x / 8) ** -4.5; for (let i = 0; i < N; i++) s += f(a + (t - a) * (i + .5) / N); return s * (t - a) / N * .386699; }; // density of t8 at 0
  const PEERS = Object.keys(D.apps).filter(k => !k.startsWith("Imperial")), grow = v => v.slice(1).map((x, i) => log(x / v[i])), mean = v => v.reduce((a, b) => a + b, 0) / v.length;
  function forecast(target, peers) { const G = grow(target), Q = grow(target).map((_, i) => mean(peers.map(p => grow(p)[i]))), n = 10, mx = mean(Q.slice(0, n)), my = mean(G.slice(0, n)); let xx = 0, xy = 0; for (let i = 0; i < n; i++) { xx += (Q[i] - mx) ** 2; xy += (Q[i] - mx) * (G[i] - my); }
    const b = xy / xx; let r = 0; for (let i = 0; i < n; i++) r += (G[i] - my - b * (Q[i] - mx)) ** 2; const d = Q[n] - mx, se = Math.sqrt(r / (n - 2) * (1 + 1 / n + d * d / xx)), m = my + b * d; return { m, se, act: G[n], gap: G[n] - m }; }
  const MISS = forecast(D.apps.Imperial, PEERS.map(k => D.apps[k])).se * T95;
  run("#m-apps", box => {
    const [stage, side] = two(box); let count = "Imperial", big = true, tests = 0;
    const peers = () => PEERS.filter(k => big || k !== "UCL"), YR = [...Array(12)].map((_, i) => 2014 + i);
    const C = L.canvas(stage, w => Math.max(260, Math.min(320, w * .54)), "Applications to Imperial by year, with the forecast for 2025", (g, w, h) => {
      const v = D.apps[count], f = forecast(v, peers().map(k => D.apps[k])), { X, Y } = L.axes(g, [50, 24, w - 18, h - 40], { x: [2013.6, 2025.7], y: [14000, 41000], xt: YR.filter(y => y % 2 && (w > 430 || y % 4 === 1)).map(y => [y, y]), yt: [15000, 20000, 25000, 30000, 35000, 40000].map(y => [y, nf(y)]), xl: "year of entry →", yl: "applications to Imperial ↑" }), last = v[10];
      from(g, X, Y, 2024.42, 14000, 41000, c("--gold"), [2, 4]); L.text(g, "new logo", X(2024.42) - 6, h - 50, { a: "right", w: 650 });
      const lo = last * exp(f.m - T95 * f.se), hi = last * exp(f.m + T95 * f.se), mid = last * exp(f.m); L.line(g, [[X(2024), Y(last)], [X(2025), Y(mid)]], c("--ink-3"), 1.6, [5, 4]); g.save(); g.globalAlpha = .3; L.line(g, [[X(2025), Y(lo)], [X(2025), Y(hi)]], c("--ink-3"), 14); g.restore(); Paint.dot(g, 3, X(2025), Y(mid), 5, c("--card"), { w: 2, ring: c("--ink-2") });
      L.line(g, v.map((n, i) => [X(YR[i]), Y(n)]), c("--link"), 2.6); v.forEach((n, i) => Paint.dot(g, 0, X(YR[i]), Y(n), i > 10 ? 6 : 4, c("--link"), { w: 1.5 }));
      L.text(g, "forecast", X(2025) - 13, Y(hi) + 4, { a: "right", w: 600, halo: c("--card") });
    });
    const mini = L.add(stage, "div", "small"), M = L.canvas(mini, w => 9 * 23 + 66, "How far each university was from its own forecast in 2025", (g, w, h) => {
      const rows = [[count, "Imperial"], ...PEERS.map(k => [k, k])].map(([k, name]) => ({ name, ...forecast(D.apps[k], (k === count ? peers() : PEERS.filter(q => q !== k)).map(q => D.apps[q])) })).sort((a, b) => a.gap - b.gap), left = Math.min(150, w * .36), { X } = L.axes(g, [left, 24, w - 14, h - 38], { x: [-.2, .24], y: [0, 9], xt: [-.2, -.1, 0, .1, .2].map(v => [v, (v < 0 ? "−" : v ? "+" : "") + Math.abs(v * 100).toFixed(0) + "%"]), xl: "above or below its own forecast →" });
      L.line(g, [[X(0), 24], [X(0), h - 38]], c("--ink-2"), 1.6); rows.forEach((r, i) => { const y = 24 + (i + .5) * (h - 62) / 9, me = r.name === "Imperial", cl = v => Math.max(-.2, Math.min(.24, v)); L.line(g, [[X(cl(exp(r.gap - T95 * r.se) - 1)), y], [X(cl(exp(r.gap + T95 * r.se) - 1)), y]], me ? c("--link") : c("--ink-3"), me ? 3 : 2); Paint.dot(g, me ? 0 : 1, X(exp(r.gap) - 1), y, me ? 6 : 4.4, me ? c("--link") : c("--ink-3"), { w: 1.5 });
        L.text(g, r.name === "King's College London" && w < 520 ? "King's" : r.name, left - 9, y + 4, { a: "right", w: me ? 700 : 500, c: me ? c("--ink") : c("--ink-2") }); });
    });
    L.add(side, "p", "say", "We cannot see the world without the new logo. But eight similar universities had no new logo that year. <b>Their growth, and how Imperial moved with them for ten years, gives a forecast for 2025</b>, the first full year after the change.");
    L.choice(side, "Whose count", [["Imperial", "UCAS count"], ["Imperial, own count", "Imperial's own count"]], count, k => { count = k; go(); });
    L.choice(side, "With or without UCL", [["y", "All eight"], ["n", "Without UCL"]], "y", k => { big = k === "y"; go(); });
    L.slider(side, { label: "What if the new entrance tests alone cost Imperial", min: 0, max: 15, step: .5, value: 0, fmt: v => v.toFixed(1) + "%" }, v => { tests = v / 100; go(); });
    const say = L.voice(side); L.add(side, "p", "fine", "The same year brought new entrance tests for many Imperial degrees (announced in January 2024, before the logo) and second place in the QS ranking. One year of totals cannot pull the three apart. And in nine universities, one is always last.");
    function go() { const v = D.apps[count], f = forecast(v, peers().map(k => D.apps[k])), g = f.gap - log(1 - tests), lo = g - T95 * f.se, hi = g + T95 * f.se, below = 1 - tcdf(-g / f.se) ;
      say(`Forecast ${nf(v[10] * exp(f.m))}, received ${nf(v[11])}: <b>${signed(exp(f.gap) - 1)}</b>. ${tests ? `Take away the tests, and ${signed(exp(g) - 1)} is left` : "If the logo were the only news that year, that would be its effect"} (90% sure: between ${signed(exp(lo) - 1)} and ${signed(exp(hi) - 1)}). ${lo < 0 && hi > 0 ? "<b>That range includes no effect at all.</b>" : hi < 0 ? "<b>But it was not the only news.</b>" : "<b>Now the logo would even have helped.</b>"}`); C.draw(); M.draw(); }
    go();
  });

  /* 5. What would it take to earn the money back? */
  run("#m-money", box => {
    const [stage, side] = two(box), COST = 434801, FEE = 43300, YEARS = 3, INTAKE = 3495; let keep = .2, life = 20, extra = 1;
    const C = L.canvas(stage, () => 214, "The effect the logo needs to pay for itself, next to the smallest effect that could be noticed", (g, w, h) => {
      const need = COST * extra / (FEE * YEARS * keep) / life / INTAKE, lo = -4, hi = -.7, { X } = L.axes(g, [24, 26, w - 14, h - 40], { x: [lo, hi], y: [0, 2], xt: [-4, -3, -2, -1].map(v => [v, pc(10 ** v, Math.max(0, -v - 2))]), xl: "change in the number of students or applicants →" });
      [[need, "needed to earn the money back", "--link", 0], [exp(MISS) - 1, "smallest change our forecast could notice", "--gold", 1]].forEach(([v, name, col, k]) => { const y = 26 + (k + .5) * (h - 66) / 2 + 8, x = X(Math.max(lo + .03, Math.min(hi, Math.log10(v)))); g.fillStyle = c(col); g.fillRect(X(lo), y - 9, x - X(lo), 18); if (Paint.on) { g.strokeStyle = c("--ink"); g.lineWidth = 1; g.strokeRect(X(lo), y - 9, x - X(lo), 18); }
        L.text(g, name, X(lo) + 6, y - 16, { w: 600, c: c("--ink"), halo: c("--card") }); const t = pc(v, v < .001 ? 3 : v < .01 ? 2 : 1); L.text(g, t, x > w - 60 ? x - 6 : x + 7, y + 4, { a: x > w - 60 ? "right" : "left", w: 700, c: x > w - 60 ? Paint.ink(c(col)) : c("--ink") }); });
    });
    L.add(side, "p", "say", "The bill was £434,801. A student from abroad paid £43,300 a year in Engineering in 2025. <b>How many more of them must the logo bring?</b>");
    L.slider(side, { label: "Of each fee, left over after teaching", min: 2, max: 60, step: 1, value: 20, fmt: v => v + "%" }, v => { keep = v / 100; go(); });
    L.slider(side, { label: "Years before the next new logo", min: 3, max: 40, step: 1, value: 20, fmt: v => v + " years" }, v => { life = v; go(); });
    L.slider(side, { label: "The whole bill, with staff time and every sign, is", min: 1, max: 10, step: .5, value: 1, fmt: v => v + " × £434,801" }, v => { extra = v; go(); });
    const say = L.voice(side); L.add(side, "p", "fine", "The share left over and the lifetime are ours; the last logo lasted 21 years. Imperial took 3,495 new students through UCAS in 2025. A degree is counted as three years.");
    function go() { const n = COST * extra / (FEE * YEARS * keep), y = n / life, need = y / INTAKE, r = (exp(MISS) - 1) / need;
      say(`<b>${n < 1.5 ? "One more student" : nf(Math.ceil(n)) + " more students"} in ${life} years.</b> That is ${y < 1 ? "less than one" : y.toFixed(1)} a year. A change that small would have to be ${r >= 2 ? `<b>about ${nf(+r.toPrecision(2))} times larger</b> before our forecast could notice it` : "noticed easily"}. So nobody can show that the logo paid for itself, and nobody can show that it did not.`); C.draw(); }
    go();
  });

  /* 6. Show it first, or launch? Expected cost of both. */
  run("#m-ask", box => {
    const [stage, side] = two(box), SEE = .9, REDO = 5e4; let p = .5, harm = Math.log10(4e5), ask = Math.log10(3e4);
    const cost = q => [q * 10 ** harm, 10 ** ask + q * (SEE * Math.min(REDO, 10 ** harm) + (1 - SEE) * 10 ** harm)];
    const C = L.canvas(stage, w => Math.max(250, Math.min(320, w * .55)), "Expected cost of launching unseen and of showing the logo first, by the chance that people dislike it", (g, w, h) => {
      const top = Math.max(cost(1)[0], cost(1)[1]) * 1.1, step = 10 ** Math.floor(Math.log10(top / 2)) * (top / 10 ** Math.floor(Math.log10(top / 2)) > 5 ? 2 : 1), yt = []; for (let v = 0; v <= top; v += step) yt.push([v, v >= 1e6 ? "£" + (v / 1e6).toFixed(1) + "m" : v ? "£" + nf(v / 1e3) + "k" : "£0"]);
      const { X, Y } = L.axes(g, [58, 24, w - 14, h - 40], { x: [0, 1], y: [0, top], xt: [0, .25, .5, .75, 1].map(v => [v, pc(v)]), yt, xl: "chance that people will dislike it →", yl: "expected cost ↑" });
      const a = cost(1); L.line(g, [[X(0), Y(0)], [X(1), Y(a[0])]], c("--gold"), 2.8, [8, 4]); L.line(g, [[X(0), Y(10 ** ask)], [X(1), Y(a[1])]], c("--link"), 2.8); const [u, v] = cost(p), up = u > v; L.line(g, [[X(p), Y(0)], [X(p), Y(top)]], c("--ink-3"), 1.3, [3, 4]); Paint.dot(g, 3, X(p), Y(u), 6, c("--gold"), { w: 2 }); Paint.dot(g, 0, X(p), Y(v), 6, c("--link"), { w: 2 });
      const side = p > .55 ? "right" : "left", dx = p > .55 ? -12 : 12; L.text(g, "launch unseen", X(p) + dx, Y(u) + (up ? -10 : 20), { a: side, w: 650, halo: c("--card") }); L.text(g, "show it first", X(p) + dx, Y(v) + (up ? 20 : -10), { a: side, w: 650, halo: c("--card") });
    });
    L.add(side, "p", "say", "You run the brand project. The design is ready. You can launch it, or email a picture to everyone first, listen, and change it if you must. <b>These pounds are invented: put in your own.</b>");
    L.slider(side, { label: "Chance that people will dislike it", min: 0, max: 100, step: 1, value: 50, fmt: v => v + "%" }, v => { p = v / 100; go(); });
    L.slider(side, { label: "What a bad launch costs in goodwill and time", min: 4, max: 6.7, step: .01, value: harm, fmt: v => gbp(10 ** v) }, v => { harm = v; go(); });
    L.slider(side, { label: "What it costs to show it first", min: 3, max: 5.7, step: .01, value: ask, fmt: v => gbp(10 ** v) }, v => { ask = v; go(); });
    const say = L.voice(side); L.add(side, "p", "fine", "We assume that asking uncovers a dislike nine times in ten, and that a redraw then costs £50,000.");
    function go() { const [u, v] = cost(p), d = 10 ** harm - cost(1)[1] + 10 ** ask, q = d > 0 ? 10 ** ask / d : 2;
      say(`<b>${u > v ? "Show it first" : "Launch"}.</b> ${q > 1 ? "At these prices asking never pays." : `Showing it first pays as soon as the chance of a bad reception is above <b>${pc(q, q < .1 ? 1 : 0)}</b>.`} At ${pc(p)}, it ${u > v ? `saves ${gbp(u - v)}` : `costs ${gbp(v - u)} more than it saves`} on average.`); C.draw(); }
    go();
  });

  /* 7. Two rankings around the launch */
  run("#m-rank", box => {
    const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
    L.canvas(stage, w => Math.max(240, Math.min(300, w * .5)), "Imperial in two world rankings: QS 9, 8, 7, 6, 6 and after the logo 2, 2, 2; Times Higher Education 8 before the logo and 9, 8, 8 after it", (g, w, h) => {
      const { X, Y } = L.axes(g, [34, 24, w - 60, h - 40], { x: [2019.6, 2027.4], y: [10.6, .4], xt: [2020, 2021, 2022, 2023, 2024, 2025, 2026, 2027].filter(y => w > 460 || y % 2 === 0).map(y => [y, y]), yt: [1, 2, 4, 6, 8, 10].map(v => [v, v]), xl: "edition of the ranking →", yl: "place ↑" });
      L.line(g, [[X(2024.5), 24], [X(2024.5), h - 40]], c("--gold"), 2, [2, 4]); L.text(g, "new logo", X(2024.5) - 6, h - 50, { a: "right", w: 650 });
      [["QS", "--link", 0, []], ["THE", "--ink-3", 1, [6, 4]]].forEach(([k, col, s, dash]) => { L.line(g, D.ranks[k].map(([x, y]) => [X(x), Y(y)]), c(col), 2.6, dash); D.ranks[k].forEach(([x, y]) => Paint.dot(g, s, X(x), Y(y), 5, c(col), { w: 1.5 })); const e = D.ranks[k].at(-1); L.text(g, k, X(e[0]) + 11, Y(e[1]) + 4, { w: 700, c: c("--ink") }); });
    });
    L.add(side, "p", "say", "Ninety-eight days after the launch, Imperial rose from 6th to 2nd in the QS ranking. <b>Did the logo do that?</b>");
    L.add(side, "p", "say", "No. QS counts opinions from five years of surveys, so almost all of them came from people who had only ever seen the old logo. In the next ranking by Times Higher Education, Imperial went from 8th to 9th. That was not the logo either.");
    L.add(side, "p", "fine", "“After it” is not “because of it”. The same rule protects the logo in the forecast above: a weak year for applications does not convict it.");
  });

  /* the list of cases */
  const T = $("#cases"); if (T) { const word = { withdrawn: "withdrawn", changed: "changed", kept: "kept", unknown: "not known", undecided: "undecided" };
    T.innerHTML = `<thead><tr><th>University</th><th class="n">Year</th><th>What was new</th><th class="n">Signatures</th><th>End</th></tr></thead><tbody>${[...D.cases].sort((a, b) => (b[3] || 0) - (a[3] || 0)).map(r => `<tr><td><a href="${r[6].replace(/&/g, "&amp;").replace(/"/g, "&quot;")}">${r[0]}</a>${r[5] ? `<br><small>not in the model: ${r[5]}</small>` : ""}</td><td class="n">${r[1]}</td><td>${r[2]}</td><td class="n">${r[3] ? nf(r[3]) : "–"}</td><td>${word[r[4]]}</td></tr>`).join("")}</tbody>`; }
})();
