/* The retraction index page. Data: window.RETRACTIONS (world/scripts/retraction_index.py). */
(function () {
  "use strict";
  const { meta: M, unis } = window.RETRACTIONS, { esc, regCol, shape, mark, swatch, pic, labels, hover, med } = window.Kit, $ = s => document.querySelector(s);
  const K = M.keys, NK = K.length, nf = n => n.toLocaleString("en-GB"), f1 = v => Number.isNaN(v) ? "–" : v >= 99.5 ? nf(Math.round(v)) : v >= 9.95 ? v.toFixed(0) : v.toFixed(1);
  const NAME = { eu: "Europe", na: "North America", sam: "South America", anz: "Australia & New Zealand", ea: "East Asia", sa: "South & Southeast Asia", me: "Middle East", af: "Africa" };
  const SHORT = { retracted: "All reasons", copy: "Plagiarism & duplication", mill: "Paper mills & fake review", data: "Fake or unreliable data", ethics: "Ethics & authorship", error: "Honest error" };
  const LOW = { retracted: "retractions for any reason", copy: "retractions for plagiarism or duplication", mill: "retractions for paper mills or fake peer review", data: "retractions for fake, manipulated or unreliable data", ethics: "retractions over ethics, consent or authorship", error: "retractions for honest error" };
  const U = unis.map(([id, n, s, e, c, p, ...x], i) => ({ i, id, n, s: s && !/[()]/.test(s) ? s : n, e, c, p, x })), ALL = U.filter(u => u.p >= M.min), EDS = Object.keys(NAME).filter(e => ALL.some(u => u.e === e));
  const st = { k: "retracted", h: false, e: "", u: null, all: false, sort: "rate", dir: -1 };

  /* Reasons, and which papers were Hindawi's, come from Retraction Watch, which has not been read yet for the universities in M.unread:
     they are left out wherever a figure needs them. */
  const UNREAD = new Set(M.unread || []), told = (u, k = st.k, h = st.h) => (k === "retracted" && !h) || !UNREAD.has(u.i);
  const tag = e => pic(e, regCol(e));   // the mark of a region before a name, in accessible mode only

  /* ---- the index: the log rates of all universities follow one bell curve (fitted in retraction_index.py); each university gets the middle of the
     rates that fit both that curve and its own count, and the middle 90% as its range */
  const cnt = (u, k = st.k, h = st.h) => { const j = K.indexOf(k); return u.x[j] - (h ? u.x[NK + j] : 0); }, POST = {};
  function post(k, h) {
    const key = k + (h ? "-" : ""); if (POST[key]) return POST[key];
    const [mu, s] = M.prior[k][h ? 1 : 0], v = s * s, m = 121, p = new Float64Array(m);
    return POST[key] = U.map(u => {
      const n = u.p, r = cnt(u, k, h); if (n < M.min || !told(u, k, h)) return null;
      let x = Math.log((r + .5) / (n + .5 * Math.exp(-mu))), top = -Infinity, sum = 0;
      for (let i = 0; i < 60; i++) { const e = n * Math.exp(x), d = Math.max(-2, Math.min(2, (r - e - (x - mu) / v) / (e + 1 / v))); x += d; if (Math.abs(d) < 1e-10) break; }
      const sd = 1 / Math.sqrt(n * Math.exp(x) + 1 / v), X = i => x + sd * (i / 10 - 6);
      for (let i = 0; i < m; i++) { const y = X(i); p[i] = r * y - n * Math.exp(y) - (y - mu) ** 2 / (2 * v); if (p[i] > top) top = p[i]; }
      for (let i = 0; i < m; i++) sum += p[i] = Math.exp(p[i] - top);
      return [.5, .05, .95].map(a => { let c = 0, was = 0; for (let i = 0; i < m; i++) { const now = (c + p[i] / 2) / sum; if (now >= a) return Math.exp(i ? X(i - 1) + (X(i) - X(i - 1)) * (a - was) / (now - was) : X(0)) * 1e4; c += p[i]; was = now; } return Math.exp(X(m - 1)) * 1e4; });
    });
  }
  const rate = (u, k = st.k, h = st.h) => (post(k, h)[u.i] || [NaN])[0], range = (u, k = st.k, h = st.h) => (post(k, h)[u.i] || [NaN, NaN, NaN]).slice(1), typical = (k = st.k, h = st.h) => Math.exp(M.prior[k][h ? 1 : 0][0]) * 1e4;
  const pool = (all, k = st.k, h = st.h) => { const us = all.filter(u => told(u, k, h)); return !us.length ? NaN : us.reduce((t, u) => t + cnt(u, k, h), 0) / us.reduce((t, u) => t + u.p, 0) * 1e4; };

  /* ---- address: #r=copy&h=1&e=eu&u=uk:10003270 */
  function read() {
    const q = new URLSearchParams(location.hash.slice(1)); st.k = K.includes(q.get("r")) ? q.get("r") : "retracted"; st.h = q.get("h") === "1"; const e = { uk: "eu", us: "na", ca: "na" }[q.get("e")] || q.get("e"); st.e = EDS.includes(e) ? e : "";   // links from before the regions were merged
    st.u = U.find(u => u.id === q.get("u")) || U.find(u => u.n === "Imperial College London") || ALL[0];
  }
  const write = () => { const q = new URLSearchParams(); if (st.k !== "retracted") q.set("r", st.k); if (st.h) q.set("h", "1"); if (st.e) q.set("e", st.e); q.set("u", st.u.id); history.replaceState(null, "", "#" + q); };

  /* ---- chart */
  function draw() {
    const plot = $("#p"), svg = plot.querySelector("svg"), W = plot.clientWidth, H = Math.min(560, Math.max(400, W * .55)), m = { l: 46, r: 16, t: 34, b: 44 }, R = ALL.filter(u => told(u));
    const v = R.map(u => rate(u)), lo = Math.min(...v) * .8, hi = Math.max(...v) * 1.25, px = R.map(u => u.p), X0 = Math.log10(M.min * .9), X1 = Math.log10(Math.max(...px) * 1.15);
    const x = p => m.l + (Math.log10(p) - X0) / (X1 - X0) * (W - m.l - m.r), y = r => H - m.b - (Math.log10(r) - Math.log10(lo)) / (Math.log10(hi) - Math.log10(lo)) * (H - m.t - m.b);
    let s = "";
    const steps = [.01, .02, .05, .1, .2, .5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000].filter(t => t > lo && t < hi);
    for (const t of steps) s += `<line x1="${m.l}" x2="${W - m.r}" y1="${y(t)}" y2="${y(t)}" stroke="var(--grid)"/><text class="ax" x="${m.l - 7}" y="${y(t) + 4}" text-anchor="end">${t}</text>`;
    for (const t of [1e3, 1e4, 1e5].concat(W > 600 ? [3e3, 3e4] : [])) s += `<line x1="${x(t)}" x2="${x(t)}" y1="${m.t}" y2="${H - m.b}" stroke="var(--grid)"/><text class="ax" x="${x(t)}" y="${H - m.b + 17}" text-anchor="middle">${nf(t)}</text>`;
    const g = pool(R), acc = Paint.on, rim = Object.fromEntries(EDS.map(e => [e, Paint.ink(Paint.css("--" + e))]));   // accessible mode: whole marks, outlined in black or white, whichever stands out
    const pts = R.map((u, j) => ({ i: u.i, u, x: x(u.p), y: y(v[j]), on: !st.e || u.e === st.e }));
    for (const p of [...pts].sort((a, b) => a.on - b.on || a.u.p - b.u.p)) if (p.u !== st.u) s += shape(p.u.e, p.x, p.y, Paint.size((p.on ? 3.7 : 2.4) * (W < 600 ? .72 : 1)), `fill="${regCol(p.u.e)}" fill-opacity="${!p.on ? .1 : acc ? 1 : Paint.dark() ? .92 : .72}" stroke="${acc ? rim[p.u.e] : "var(--card)"}" stroke-width="${p.on ? .7 : 0}"`);
    s += `<line x1="${m.l}" x2="${W - m.r}" y1="${y(g)}" y2="${y(g)}" stroke="var(--ink-2)" stroke-width="1.5" stroke-dasharray="5 4"/><text class="lab" style="font-weight:650" x="${W - m.r - 4}" y="${y(g) - 7}" text-anchor="end" paint-order="stroke" stroke="var(--card)" stroke-width="4" stroke-linejoin="round">All together: ${f1(g)}</text>`;
    const me = pts.find(p => p.u === st.u); if (me) s += mark(st.u.e, me.x, me.y, 7, regCol(st.u.e), { on: true });
    const seen = pts.filter(p => p.on || p.u === st.u), mid = Math.log(g);
    s += labels(seen, [m.l, m.t, W - m.r, H - m.b], p => p.u === st.u ? 1e9 : Math.abs(Math.log(rate(p.u)) - mid) * Math.sqrt(p.u.p) + p.u.p / 900, W > 700 ? 26 : 9, i => U[i].s, i => U[i] === st.u, [[W - m.r - 118, y(g) - 20, W, y(g) + 2]]);
    s += `<text class="axt" x="${m.l}" y="18">Retractions per 10,000 papers: ${esc(SHORT[st.k].toLowerCase())}</text><text class="axt" x="${W - m.r}" y="${H - 8}" text-anchor="end">Papers published ${M.years[0]}–${M.years[1]} →</text>`;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.setAttribute("height", H); svg.innerHTML = s;
    hover(plot, seen, i => { const u = U[i], [a, b] = range(u); return `<b>${esc(u.n)}</b><br>${tag(u.e)}<span class="m">${esc(u.c)}</span><br>${f1(rate(u))} per 10,000 <span class="m">(${f1(a)}–${f1(b)})</span><br><span class="m">${nf(cnt(u))} of ${nf(u.p)} papers</span>`; }, i => { st.u = U[i]; draw(); one(); write(); });
    const zero = R.filter(u => cnt(u) === 0).length;
    $("#csub").innerHTML = `Each mark is a university: papers published across, ${LOW[st.k]} per 10,000 papers up. Both scales are logarithmic, so each step up is a multiple.`;
    $("#chint").textContent = `Universities with few papers are drawn towards the typical level (${f1(typical())}), because one or two retractions there say little. The stripes are universities with none, one, two and so on; ${nf(zero)} of the ${nf(R.length)} have none of this kind. Click a mark for the university's reasons.`;
  }

  /* ---- how concentrated a university's retractions are among its own authors (retraction_authors.py).
     Nobody is named or counted here: a university's figure is the share of its retracted papers that have at
     least one of its five most-retracted authors on them, and it is shown against the share usual at its size. */
  const CONC = Object.fromEntries((M.conc || []).map(c => [c[0], { p: c[1], a: c[2], t1: c[3], t5: c[4] }]));
  const line = p => M.fit.length ? M.fit[0] + M.fit[1] * Math.log10(p) : 0;

  function spread() {
    const box = document.querySelector("#spread"); if (!M.conc || !M.conc.length) { if (box) box.hidden = true; return; }
    const plot = $("#sp"), svg = plot.querySelector("svg"), W = plot.clientWidth, H = Math.min(520, Math.max(380, W * .5)), m = { l: 44, r: 16, t: 30, b: 44 };
    const C = U.filter(u => CONC[u.id]).map(u => ({ u, c: CONC[u.id] }));
    const X0 = Math.log10(Math.min(...C.map(d => d.c.p)) * .85), X1 = Math.log10(Math.max(...C.map(d => d.c.p)) * 1.2);
    const x = p => m.l + (Math.log10(p) - X0) / (X1 - X0) * (W - m.l - m.r), y = v => H - m.b - v / 100 * (H - m.t - m.b);
    let s = "";
    for (const t of [0, 20, 40, 60, 80, 100]) s += `<line x1="${m.l}" x2="${W - m.r}" y1="${y(t)}" y2="${y(t)}" stroke="var(--grid)"/><text class="ax" x="${m.l - 7}" y="${y(t) + 4}" text-anchor="end">${t}%</text>`;
    for (const t of [20, 50, 100, 200, 500, 1000].concat(W > 600 ? [2000] : [])) if (Math.log10(t) > X0 && Math.log10(t) < X1)
      s += `<line x1="${x(t)}" x2="${x(t)}" y1="${m.t}" y2="${H - m.b}" stroke="var(--grid)"/><text class="ax" x="${x(t)}" y="${H - m.b + 17}" text-anchor="middle">${nf(t)}</text>`;
    const acc = Paint.on, rim = Object.fromEntries(EDS.map(e => [e, Paint.ink(Paint.css("--" + e))]));
    const pts = C.map(d => ({ i: d.u.i, u: d.u, c: d.c, x: x(d.c.p), y: y(d.c.t5), on: !st.e || d.u.e === st.e }));
    for (const p of [...pts].sort((a, b) => a.on - b.on)) s += shape(p.u.e, p.x, p.y, Paint.size((p.on ? 3.7 : 2.4) * (W < 600 ? .72 : 1)),
      `fill="${regCol(p.u.e)}" fill-opacity="${!p.on ? .1 : acc ? 1 : Paint.dark() ? .92 : .72}" stroke="${acc ? rim[p.u.e] : "var(--card)"}" stroke-width="${p.on ? .7 : 0}"`);
    const ends = [Math.pow(10, X0), Math.pow(10, X1)];
    s += `<line x1="${x(ends[0])}" y1="${y(line(ends[0]))}" x2="${x(ends[1])}" y2="${y(line(ends[1]))}" stroke="var(--ink-2)" stroke-width="1.5" stroke-dasharray="5 4"/>`;
    s += `<text class="lab" style="font-weight:650" x="${x(ends[0]) + 6}" y="${y(line(ends[0])) - 9}" paint-order="stroke" stroke="var(--card)" stroke-width="4" stroke-linejoin="round">usual at this size</text>`;
    const seen = pts.filter(p => p.on);
    s += labels(seen, [m.l, m.t, W - m.r, H - m.b], p => Math.abs(p.c.t5 - line(p.c.p)) / (M.fit[2] || 1) + Math.log10(p.c.p) / 4, W > 700 ? 16 : 7, i => U[i].s, () => false,
      [[m.l, y(line(ends[0])) - 22, m.l + 128, y(line(ends[0])) - 2]]);
    s += `<text class="axt" x="${m.l}" y="18">Share of its retracted papers with one of its five most-retracted authors on them</text>`;
    s += `<text class="axt" x="${W - m.r}" y="${H - 8}" text-anchor="end">Its retracted papers \u2192</text>`;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.setAttribute("height", H); svg.innerHTML = s;
    hover(plot, seen, i => { const u = U[i], c = CONC[u.id], d = Math.round(c.t5 - line(c.p));
      return `<b>${esc(u.n)}</b><br>${tag(u.e)}<span class="m">${esc(u.c)}</span><br>${c.t5}% of its ${nf(c.p)} retracted papers <span class="m">(usual at this size: ${Math.round(line(c.p))}%)</span><br><span class="m">${nf(c.a)} of its authors wrote them; the busiest one is on ${c.t1}%</span>`;
    }, i => { const u = U[i]; if (ALL.includes(u)) { go(u); $("#one").scrollIntoView({ block: "center" }); } });
    const far = C.slice().sort((a, b) => (b.c.t5 - line(b.c.p)) - (a.c.t5 - line(a.c.p)));
    $("#ssub").innerHTML = `A rate says how often a university's papers are withdrawn, not whether they come from one group or from all over it. `
      + `Each mark is one of the ${nf(C.length)} universities with at least 20 retracted papers and at least 10 authors on them: how many it has across, `
      + `and up the side how many of those its five most-retracted authors are on. Nobody is named, and no figure here belongs to a person.`;
    $("#shint").innerHTML = `The share falls with size on its own \u2014 the more retractions a university has, the harder it is for any five people to be on many of them \u2014 so the dashed line is the share usual at each size, and what matters is the distance from it. `
      + `Above it, the retractions sit with a few people: ${esc(far[0].u.s)} is the furthest, at ${far[0].c.t5}% where ${Math.round(line(far[0].c.p))}% is usual. Below it they are spread across the place. `
      + `A retraction is not by itself misconduct, and a co-author may have had nothing to do with why a paper was withdrawn.`;
  }

  /* ---- one university */
  function one() {
    const u = st.u, box = $("#one"); if (u.p < M.min) { box.innerHTML = `<h3>${esc(u.n)}</h3><p>${esc(u.c)} · ${u.p ? `${nf(u.p)} papers in ${M.years[0]}–${M.years[1]}, too few for a rate` : "no paper count in OpenAlex"}. Retractions found: ${nf(cnt(u))}.</p>`; return; }
    const R = ALL.filter(q => told(q)), unread = UNREAD.has(u.i);
    const same = R.filter(q => q.e === u.e), r = rate(u), [a, b] = range(u), more = same.filter(q => rate(q) < r).length / Math.max(1, same.length - 1), g = pool(R), ks = K.slice(1), top = Math.max(...ks.map(k => Math.max(range(u, k)[1], pool(same, k), pool(R, k)))) * 1.06, sc = v => (Math.sqrt(v / top) * 100).toFixed(1);
    const rows = ks.map(k => { const [p, q] = range(u, k), v = rate(u, k); return `<div class="row"><span>${esc(SHORT[k])}</span><span class="t" style="--a:${regCol(u.e)}"><i class="rng" style="left:${sc(p)}%;width:${(sc(q) - sc(p)).toFixed(1)}%"></i><i class="med" style="left:${sc(pool(same, k))}%"></i><i class="dot b" style="left:${sc(pool(R, k))}%"></i><i class="dot" style="left:${sc(v)}%"></i></span><span class="n">${f1(v)} <span>(${nf(cnt(u, k))})</span></span></div>`; }).join("");
    if (!told(u)) { box.innerHTML = `<h3>${esc(u.n)} <span style="font-weight:400;color:var(--ink-3)">${tag(u.e)}${esc(u.c)}</span></h3><p>${f1(rate(u, "retracted", false))} retractions per 10,000 papers for any reason (${nf(u.x[0])} of ${nf(u.p)}). Its reasons, and which papers were Hindawi's, have not been read from Retraction Watch yet, so it is left out of this view.</p>`; return; }
    box.innerHTML = `<h3>${esc(u.n)} <span style="font-weight:400;color:var(--ink-3)">${tag(u.e)}${esc(u.c)}</span></h3>
      <div class="two"><div><div class="key" style="--a:${regCol(u.e)}"><span><i class="dot"></i>${esc(u.s)}</span><span><i class="rng"></i>its likely range</span><span><i class="med"></i>${esc(NAME[u.e])}</span><span><i class="dot b"></i>all universities</span></div>${unread ? `<p>The reasons for its retractions have not been read from Retraction Watch yet.</p>` : `${rows}<p class="hint" style="margin:6px 0 0">Per 10,000 papers, on a square-root scale; number of retracted papers in brackets.</p>`}</div>
      <div><div class="bigrate">${f1(r)} <small>${LOW[st.k]} per 10,000 papers</small></div><p>${nf(cnt(u))} of ${nf(u.p)} articles and reviews from ${M.years[0]}–${M.years[1]}${st.k === "retracted" ? "" : " that Retraction Watch lists"}. The likely range is ${f1(a)} to ${f1(b)}, against ${f1(g)} for all universities together${b < g ? ": clearly below it" : a > g ? ": clearly above it" : ", which is inside the range"}.</p>
      <p>${more === 1 ? "The highest of" : more === 0 ? "The lowest of" : `Higher than ${Math.min(99, Math.max(1, Math.round(more * 100)))}% of`} the universities in ${u.e === "me" ? "the " : ""}${esc(NAME[u.e])}.${!st.h && u.x[NK] ? ` ${nf(u.x[NK])} of its ${nf(u.x[0])} retracted papers ${u.x[NK] === 1 ? "was" : "were"} published by Hindawi, which withdrew over 11,000 papers after a fake-review scandal.` : ""}</p><p class="hint">${u.x[0] && !unread ? M.known[u.i] >= u.x[0] ? "The reasons are known for all of them." : `Retraction Watch gives reasons for ${nf(M.known[u.i])} of its ${nf(u.x[0])} retracted papers. The bars count only those.` : ""}</p></div></div>`;
  }

  /* ---- lists */
  const row = (u, top, name) => { const [a, b] = range(u), w = v => Math.min(100, v / top * 100).toFixed(1), v = rate(u); return `<div class="row"><span><button type="button" data-u="${u.i}">${esc(name || u.s)}</button> <small>${tag(u.e)}${esc(u.c)}</small></span><span class="t" style="--a:${regCol(u.e)}"><i class="fill" style="width:${w(v)}%"></i><i class="whisk" style="left:${w(a)}%;width:${(w(b) - w(a)).toFixed(1)}%"></i></span><span class="n">${f1(v)}</span></div>`; };
  function lists() {
    const R = ALL.filter(u => told(u)), min = +$("#minp").value, L = R.filter(u => u.p >= min && (!st.e || u.e === st.e)).sort((a, b) => rate(b) - rate(a)), n = Math.min(15, Math.floor(L.length / 2)), hi = L.slice(0, n), lo = L.slice(-n).reverse(), where = st.e ? `, ${NAME[st.e]}` : "";
    $("#hh").textContent = `Highest: ${SHORT[st.k].toLowerCase()}${where}`; $("#hl").innerHTML = n ? hi.map(u => row(u, Math.max(...hi.map(q => range(q)[1])))).join("") : "<p>Too few universities this size here.</p>";
    $("#lh").textContent = `Lowest: ${SHORT[st.k].toLowerCase()}${where}`; $("#ll").innerHTML = n ? lo.map(u => row(u, Math.max(...lo.map(q => range(q)[1])))).join("") + `<p class="hint">Not the same scale as the list beside it.</p>` : "";
    const by = {}; for (const u of R) (by[u.c] = by[u.c] || []).push(u);
    const C = Object.entries(by).map(([c, us]) => ({ c, us, p: us.reduce((t, u) => t + u.p, 0), v: pool(us) })).filter(d => d.p >= 20000 && (!st.e || d.us[0].e === st.e)).sort((a, b) => b.v - a.v), top = Math.max(...C.map(d => d.v));
    $("#ch").textContent = `Countries and territories: ${SHORT[st.k].toLowerCase()} per 10,000 papers`;
    $("#cl").innerHTML = C.map(d => `<div class="row" style="break-inside:avoid"><span>${tag(d.us[0].e)}${esc(d.c)} <small>${d.us.length}</small></span><span class="t" style="--a:${regCol(d.us[0].e)}"><i class="fill" style="width:${(d.v / top * 100).toFixed(1)}%"></i></span><span class="n">${f1(d.v)}</span></div>`).join("");
    const max = Object.fromEntries(K.map(k => [k, Math.max(...EDS.map(e => pool(R.filter(u => u.e === e), k) || 0))]));
    const cell = (v, k) => `<td class="heat" style="background:color-mix(in srgb, ${Paint.seq(.6, "ylorbr")} ${Math.round((v || 0) / max[k] * 42)}%, transparent)">${f1(v)}</td>`;
    const hin = us => { const t = us.filter(u => !UNREAD.has(u.i)), a = t.reduce((t, u) => t + u.x[0], 0); return a ? Math.round(t.reduce((t, u) => t + u.x[NK], 0) / a * 100) + "%" : "–"; };
    $("#rt").innerHTML = `<thead><tr><th>Region</th><th class="n">Universities</th>${K.map(k => `<th class="n">${esc(SHORT[k])}</th>`).join("")}<th class="n">From Hindawi</th></tr></thead><tbody>` + EDS.map(e => { const us = R.filter(u => u.e === e); return `<tr><td>${tag(e)}${esc(NAME[e])}</td><td class="n">${nf(us.length)}</td>${K.map(k => cell(pool(us, k), k)).join("")}<td class="n">${hin(us)}</td></tr>`; }).join("") + `<tr><td><b>All</b></td><td class="n">${nf(R.length)}</td>${K.map(k => `<td class="n"><b>${f1(pool(R, k))}</b></td>`).join("")}<td class="n"><b>${hin(R)}</b></td></tr></tbody>`;
  }

  /* ---- table */
  const COLS = [["n", "University", u => u.n, 1], ["c", "Country", u => u.c, 1], ["p", "Papers", u => u.p], ["r", "Retracted", u => cnt(u, "retracted")], ["rate", "Per 10,000", u => rate(u, "retracted")], ...K.slice(1).map(k => [k, SHORT[k], u => rate(u, k)])];
  function table() {
    const c = COLS.find(d => d[0] === st.sort), L = ALL.filter(u => !st.e || u.e === st.e).sort((a, b) => { if (c[3]) return c[2](a).localeCompare(c[2](b)) * st.dir; const p = c[2](a), q = c[2](b); return Number.isNaN(p) || Number.isNaN(q) ? Number.isNaN(p) - Number.isNaN(q) : (p - q) * st.dir; }), show = st.all ? L : L.slice(0, 100);
    $("#tsub").textContent = `${nf(ALL.length)} universities with at least ${nf(M.min)} papers${st.e ? `, of which ${nf(L.length)} in ${NAME[st.e]}` : ""}. The columns after “Retracted” are rates per 10,000 papers${st.h ? ", without Hindawi" : ""}. Click a heading to sort.`;
    $("#tb").innerHTML = `<thead><tr>${COLS.map(([k, n, , t]) => `<th class="${t ? "" : "n"}"${st.sort === k ? ` aria-sort="${st.dir < 0 ? "descending" : "ascending"}"` : ""}><button type="button" data-s="${k}">${esc(n)}${st.sort === k ? (st.dir < 0 ? " ↓" : " ↑") : ""}</button></th>`).join("")}</tr></thead><tbody>` +
      show.map(u => `<tr>${COLS.map(([k, , g, t]) => k === "n" ? `<td><button type="button" data-u="${u.i}">${esc(u.n)}</button></td>` : t ? `<td>${esc(g(u))}</td>` : `<td class="n">${k === "p" || k === "r" ? nf(g(u)) : f1(g(u))}</td>`).join("")}</tr>`).join("") + "</tbody>";
    $("#more").hidden = L.length <= 100; $("#more").textContent = st.all ? "Show the first 100" : `Show all ${nf(L.length)}`;
  }

  /* ---- words that depend on the numbers */
  function words() {
    const S = M.summary, W = M.world, pc = (a, b) => Math.round(a / b * 100) + "%", T = ALL.filter(u => !UNREAD.has(u.i)), sum = f => T.reduce((t, u) => t + f(u), 0);
    $("#nU").textContent = nf(ALL.length);
    $("#tiles").innerHTML = [[nf(W[0]), `papers from ${S.years[0]}–${S.years[1]} retracted so far worldwide: ${f1(W[0] / W[1] * 1e4)} in every 10,000`], [f1(pool(ALL, "retracted", false)), "per 10,000 at the universities here, all together; half of them are below " + f1(med(ALL.map(u => rate(u, "retracted", false))))], [pc(S.mill, S.papers), "of retractions with a listed reason name a paper mill, computer-made text or fake peer review"], [pc(S.copy, S.papers), "name plagiarism or duplication"]].map(([v, k]) => `<div class="tile"><div class="v">${v}</div><div class="k">${k}</div></div>`).join("");
    $("#meth").innerHTML = `<div>
      <p><b>Retractions.</b> OpenAlex, an open index of research, marks ${nf(W[0])} of the ${(W[1] / 1e6).toFixed(1)} million articles and reviews of ${S.years[0]}–${S.years[1]} as retracted (December 2026). We checked a random 590 of them: 92% were in the Retraction Watch database or say “retracted” in their own title, 5% were withdrawn before final publication, and 3% showed no mark. Conference papers and book chapters are left out, both here and in the papers published.</p>
      <p><b>Which university.</b> Every university among a paper's affiliations gets one count, whoever was at fault. The exception: ${nf(S.forged_affiliation)} papers with a false or forged affiliation count for no one. Papers signed only with a hospital's own name are missed where OpenAlex files the hospital apart from its university, and so are that hospital's other papers, so the rate stays fair.</p>
      <p><b>Papers published.</b> Articles and reviews from the same years in OpenAlex, including those of the hospitals and institutes OpenAlex files under each university, and of the universities it replaced. Universities with fewer than ${nf(M.min)} papers get no rate.</p></div><div>
      <p><b>The index.</b> Retracted papers per 10,000 published. A small university with one bad paper would otherwise top the list, so we first fit how the rates of all universities spread out (a log-normal curve around ${f1(typical("retracted", false))}), then give each one the middle of the rates that fit both its own count and that spread. With many papers its own count decides; with few it stays near the typical level. The range covers 90% of the likely values. The <a href="../world/atlas.html#m=umap&c=retract">atlas</a> uses the same rate as one of its dimensions.</p>
      <p><b>Reasons.</b> From the Retraction Watch database, open through Crossref. It lists ${pc(sum(u => M.known[u.i]), sum(u => u.x[0]))} of the retractions here, so the rates by reason are on the low side; its own totals would put universities in nearly the same order (rank correlation ${M.agree.toFixed(2)}). Each paper has one or more of about a hundred reasons, grouped into five here. “Fake review” includes journals' general doubts about how a paper was reviewed, and “plagiarism” includes copying one's own work. The wording follows the journal's notice, which is often vague, so a reason is not a finding of guilt. ${nf(S.no_reason_group)} papers have only reasons too general to group, and ${nf(S.left_out)} withdrawn over a publisher's own mistake, or replaced by a corrected version, get none.${UNREAD.size ? ` It has not been read yet for ${nf(UNREAD.size)} universities added since (most of Africa, Russia, Norway, Switzerland, Japan and Mexico among them): they have a rate for all reasons together, and none by reason.` : ""}</p>
      <p><b>Read with care.</b> Hindawi alone withdrew ${nf(S.hindawi)} of these papers, so universities that published a lot there stand out; the switch above leaves them out. Fields differ in how often papers are checked, and these rates are not adjusted for a university's mix of fields. Recent papers have had less time to be retracted. At a small university, one author can account for most of the retractions. A low rate can mean careful work, or that nobody has looked.</p></div>`;
  }

  /* ---- controls */
  const why = () => { $("#why").innerHTML = K.map(k => `<button type="button" data-k="${k}" aria-pressed="${st.k === k}">${esc(SHORT[k])}</button>`).join(""); };
  const chips = () => { $("#regs").innerHTML = `<button type="button" data-e="" aria-pressed="${!st.e}">${swatch("c", "var(--ink-3)")}All</button>` + EDS.map(e => `<button type="button" data-e="${e}" aria-pressed="${st.e === e}">${swatch(e, regCol(e))}${esc(NAME[e])}</button>`).join(""); };
  const all = () => { why(); chips(); $("#noh").checked = st.h; draw(); spread(); one(); lists(); table(); };
  const go = u => { st.u = u; if (st.e && u.e !== st.e) { st.e = ""; chips(); lists(); table(); } draw(); one(); write(); };
  $("#why").onclick = e => { const b = e.target.closest("button"); if (b) { st.k = b.dataset.k; all(); write(); } };
  $("#noh").onchange = e => { st.h = e.target.checked; all(); write(); };
  $("#regs").onclick = e => { const b = e.target.closest("button"); if (b) { st.e = st.e === b.dataset.e ? "" : b.dataset.e; all(); write(); } };
  $("#one").onclick = e => { if (e.target.closest('a[href="#method"]')) { e.preventDefault(); $("#method").scrollIntoView({ behavior: "smooth" }); } };   // the address after # holds the page's settings
  $("#minp").onchange = lists; $("#more").onclick = () => { st.all = !st.all; table(); };
  $("#tb").onclick = e => { const s = e.target.closest("[data-s]"), b = e.target.closest("[data-u]"); if (s) { const k = s.dataset.s; st.dir = st.sort === k ? -st.dir : COLS.find(c => c[0] === k)[3] ? 1 : -1; st.sort = k; table(); } if (b) { go(U[+b.dataset.u]); $("#one").scrollIntoView({ block: "center" }); } };
  for (const q of ["#hl", "#ll"]) $(q).onclick = e => { const b = e.target.closest("[data-u]"); if (b) { go(U[+b.dataset.u]); $("#one").scrollIntoView({ block: "center" }); } };
  $("#names").innerHTML = U.map(u => `<option value="${esc(u.n)}">`).join("");
  $("#find").addEventListener("input", e => { const q = e.target.value.trim().toLowerCase(); if (q.length < 3) return; let u = U.find(d => d.n.toLowerCase() === q || d.s.toLowerCase() === q); if (!u) { const L = U.filter(d => (d.n + " " + d.s).toLowerCase().includes(q)); if (L.length === 1) u = L[0]; } if (u) go(u); });
  let t = 0, w0 = innerWidth; addEventListener("resize", () => { if (innerWidth === w0) return; w0 = innerWidth; clearTimeout(t); t = setTimeout(() => { draw(); spread(); }, 120); });
  addEventListener("hashchange", () => { read(); all(); }); Paint.redraw(all); matchMedia("(prefers-color-scheme: dark)").addEventListener("change", all);
  read(); words(); all();
})();
