/* Every subject page of the students channel: draws everything from window.DATA (built by scripts/build.py). */
(function () {
  "use strict";
  const { esc, REG, med, mark, swatch, pic, ticks } = window.Kit, regCol = u => window.Kit.regCol(u.r);
  const { key: SUBJ, short: SHORT, who: WHO, jobs: JOBS, aspects, record, xfacts, focus: FO, facts: XL = {}, companies: CO, cgroups: CG, stats: S, spaces, unis: U } = window.DATA;
  const NA = aspects.length, NF = record.length, WORD = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split(" "), nA = WORD[NA], nF = WORD[NF], nR = WORD[S.raters];
  const $ = s => document.querySelector(s);
  const pct = v => Math.round(100 * v) + "%", BY = Object.fromEntries(U.map((u, i) => [u.id, i]));
  const LOW = 30;                                        // below this "how well do you know them", marks are hollow
  const AIX = Object.fromEntries(aspects.map(([k], i) => [k, i])), RIX = Object.fromEntries(record.map(([k], i) => [k, i]));
  const few = v => v < 0 ? "under 3" : v.toLocaleString("en-GB");   // −1 stands for one or two people
  const GRP = Object.fromEntries(CG), CGI = Object.fromEntries(["all", ...CG.map(g => g[0])].map((g, i) => ["co:" + g, i])), CNAME = Object.fromEntries(CO.map(([k, l]) => [k, l]));
  const XIX = Object.fromEntries(xfacts.map((k, i) => [k, i]));
  const low1 = l => /^(AI|Asia|ICPC|CS|EEE|DNA|RNA)/.test(l) ? l : l[0].toLowerCase() + l.slice(1);          // lower case, but not for names
  const COL = [["co:all", `People at the ${S.companies} companies`], ...CG.map(([k, l]) => ["co:" + k, "People at " + low1(l)])];
  const LABEL = Object.fromEntries([...aspects, ["know", "How well Claude knows them"], ...record, ...Object.entries(XL), ...COL]);
  const val = (u, k) => k in AIX ? u.m[AIX[k]] : k === "know" ? u.m[NA] : k in CGI ? Math.abs(u.cg[CGI[k]]) : k in XIX ? u.x[XIX[k]] : u.e[RIX[k]];
  const KIND = Object.fromEntries(record.map(([k, , t]) => [k, t])), LOGK = { has: k => k in CGI || k in XIX || KIND[k] === "log" };
  const fmt = (k, v) => KIND[k] === "share" ? (100 * v).toFixed(100 * v < 10 ? 1 : 0) + "%" : k in CGI && v === 1 ? "under 3" : k in RIX || k in CGI || k in XIX ? Math.round(v).toLocaleString("en-GB") : String(Math.round(v));
  const st = { x: "cracked", y: "insufferable", reg: "", a: BY.imperial, b: -1, space: "claude", lay: 0, col: "region", cg: "all", co: "", fo: 0, sort: "cracked", dir: -1 };

  document.querySelectorAll("[data-s]").forEach(e => { const v = S[e.dataset.s]; e.textContent = e.dataset.f === "pct" ? pct(v) : e.dataset.f === "int" ? v.toLocaleString("en-GB") : v; });
  $("#tiles").innerHTML = [[S.n, `universities in ${S.countries} countries and territories`], [S.raters, "separate runs of Claude Opus 5.6, averaged"],
    [pct(S.halo), `of the spread in all ${nA} ratings is one overall “how good are they” score`], [pct(S.r2.cracked.record), "of the brilliance score can be predicted from measured facts"]]
    .map(([v, k]) => `<div class="tile"><div class="v">${v}</div><div class="k">${k}</div></div>`).join("");

  const FS = [...S.focus].sort((a, b) => b[2] - a[2]), PART = FS.filter(f => !(f[1] in CGI));   // strands with a count of papers, best match first

  /* ---- 1. two axes */
  const isDef = () => st.x === "cracked" && st.y === "insufferable";
  const picked = i => i === st.a || i === st.b, labels = (p, box, first, max) => window.Kit.labels(p, box, first, max, i => U[i].s, picked), hover = (plot, p, html) => window.Kit.hover(plot, p, i => html(U[i]), select);
  function draw1() {
    const plot = $("#p1"), svg = plot.querySelector("svg"), W = plot.clientWidth, H = Math.round(Math.min(720, Math.max(430, W * .66))), nar = W < 600;
    const m = { l: nar ? 42 : 58, r: nar ? 12 : 22, t: 34, b: 56 };
    const sc = (k, a, b) => { const v = U.map(u => LOGK.has(k) ? Math.log10(1 + val(u, k)) : val(u, k)); let lo = Math.min(...v), hi = Math.max(...v); const p = (hi - lo) * .05; lo -= p; hi += p; if (k === "insufferable") [a, b] = [b, a];
      const f = x => a + (x - lo) / (hi - lo) * (b - a); const t = LOGK.has(k) ? [0, 10, 100, 1000, 10000, 100000].filter(x => Math.log10(1 + x) >= lo && Math.log10(1 + x) <= hi).map(x => [x, f(Math.log10(1 + x))]) : ticks(lo, hi, nar ? 4 : 6).filter(x => x >= 0).map(x => [x, f(x)]);
      return { at: x => f(LOGK.has(k) ? Math.log10(1 + x) : x), t }; };
    const X = sc(st.x, m.l, W - m.r), Y = sc(st.y, H - m.b, m.t);
    const mx = X.at(med(U.map(u => val(u, st.x)))), my = Y.at(med(U.map(u => val(u, st.y))));
    let g = `<rect x="${mx}" y="${m.t}" width="${W - m.r - mx}" height="${my - m.t}" fill="var(--quad)"/>`;
    g += X.t.map(([v, x]) => `<line x1="${x}" x2="${x}" y1="${m.t}" y2="${H - m.b}" stroke="var(--grid)"/><text class="ax" x="${x}" y="${H - m.b + 17}" text-anchor="middle">${fmt(st.x, v)}</text>`).join("");
    g += Y.t.map(([v, y]) => `<line x1="${m.l}" x2="${W - m.r}" y1="${y}" y2="${y}" stroke="var(--grid)"/><text class="ax" x="${m.l - 7}" y="${y + 4}" text-anchor="end">${fmt(st.y, v)}</text>`).join("");
    g += `<line x1="${mx}" x2="${mx}" y1="${m.t}" y2="${H - m.b}" stroke="var(--line)" stroke-dasharray="3 4"/><line x1="${m.l}" x2="${W - m.r}" y1="${my}" y2="${my}" stroke="var(--line)" stroke-dasharray="3 4"/>`;
    g += `<text class="axt" x="${(m.l + W - m.r) / 2}" y="${H - 12}" text-anchor="middle">${LABEL[st.x]}${st.x === "cracked" && !nar ? " (“how cracked”)" : ""} →</text>`;
    g += `<text class="axt" transform="translate(13 ${(m.t + H - m.b) / 2}) rotate(-90)" text-anchor="middle">${st.y === "insufferable" ? "← Hard to sit next to at a meal" : LABEL[st.y] + " →"}</text>`;
    const qs = !isDef() ? "" : [[m.l + 8, m.t + 16, "start", "Lovely company"], [W - m.r - 8, m.t + 16, "end", nar ? "Brilliant, lovely" : "Brilliant and lovely company"], [m.l + 8, H - m.b - 9, "start", "Hard work"], [W - m.r - 8, H - m.b - 9, "end", nar ? "…but hard work" : "Brilliant, but hard work"]]
      .map(([x, y, a, t]) => `<text class="q" x="${x}" y="${y}" text-anchor="${a}">${t}</text>`).join("");
    const pts = U.map((u, i) => ({ i, x: X.at(val(u, st.x)), y: Y.at(val(u, st.y)) })), vis = pts.filter(p => !st.reg || U[p.i].r === st.reg || p.i === st.a);
    const put = (p, dim) => { const u = U[p.i], on = picked(p.i); return mark(u.r, p.x, p.y, on ? 7 : 4.3, regCol(u), { on, low: u.m[NA] < LOW, dim }); };
    g += pts.filter(p => !vis.includes(p)).map(p => put(p, true)).join("");
    const s = pts[st.a], u = U[st.a], rx = st.x in AIX, ry = st.y in AIX;
    if (rx) g += `<line x1="${X.at(u.lo[AIX[st.x]])}" x2="${X.at(u.hi[AIX[st.x]])}" y1="${s.y}" y2="${s.y}" stroke="var(--ink)" stroke-width="1.5"/>`;
    if (ry) g += `<line x1="${s.x}" x2="${s.x}" y1="${Y.at(u.lo[AIX[st.y]])}" y2="${Y.at(u.hi[AIX[st.y]])}" stroke="var(--ink)" stroke-width="1.5"/>`;
    g += vis.filter(p => p.i !== st.a).map(p => put(p)).join("") + put(s) + qs;
    const zx = W / 2, zy = H / 2;
    g += labels(vis, [m.l + 2, m.t + (isDef() ? 22 : 2), W - m.r, H - m.b - (isDef() ? 20 : 2)], p => (p.i === st.a || p.i === st.b ? 1e6 : 0) + Math.hypot((p.x - zx) / W, (p.y - zy) / H) * 100 + U[p.i].m[NA] * .5, nar ? 22 : 90);
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.style.height = H + "px"; svg.innerHTML = g;
    hover(plot, vis, u => `<b>${esc(u.n)}</b><br>${pic(u.r, regCol(u))}<span class="m">${esc(u.c)}</span><br>${LABEL[st.x]}: <b>${fmt(st.x, val(u, st.x))}</b><br>${LABEL[st.y]}: <b>${fmt(st.y, val(u, st.y))}</b><br><span class="m">Claude knows them: ${Math.round(u.m[NA])}/100</span>`);
  }

  /* ---- 2. profile */
  function drawProfile() {
    const a = U[st.a], b = st.b >= 0 ? U[st.b] : null, meds = aspects.map((_, i) => med(U.map(u => u.m[i])));
    $("#pkey").innerHTML = `<span><i class="dot"></i>${esc(a.s)}</span>` + (b ? `<span><i class="dot b"></i>${esc(b.s)}</span>` : "") + `<span><i class="rng"></i>range of ${nR} runs</span><span><i class="med"></i>typical university</span>`;
    $("#prof").parentNode.style.setProperty("--a", regCol(a));
    $("#prof").innerHTML = aspects.map(([k, l], i) => `<div class="row"><span>${l}</span><span class="t"><i class="med" style="left:${meds[i]}%"></i><i class="rng" style="left:${a.lo[i]}%;width:${a.hi[i] - a.lo[i]}%"></i>${b ? `<i class="dot b" style="left:${b.m[i]}%"></i>` : ""}<i class="dot" style="left:${a.m[i]}%"></i></span><span class="n">${Math.round(a.m[i])}${b ? ` <span>/ ${Math.round(b.m[i])}</span>` : ""}</span></div>`).join("");
    const g = S.groups[a.g], rank = (i) => 1 + U.filter(u => u.e[i] > a.e[i]).length, know = Math.round(a.m[NA]);
    const link = j => `<button class="btn" type="button" data-u="${j}">${esc(U[j].s)}</button>`;
    const why = { chart: "in the original charts", research: "first edition", icpc: "first edition (ICPC record)", cs: "highly cited computer science", eee: "highly cited electrical engineering", tech: "many people at large tech companies", country: "leads its country", science: "highly cited science", science_country: "leads its country in science" };
    $("#facts").innerHTML = `<h3>${esc(a.n)}</h3><p>${esc(a.c)}. Claude says it knows these students <b>${know}/100</b>${know < LOW ? ", so treat the ratings as guesses" : ""}. Reputation: <b>${low1(g.name)}</b> (${pct(a.gk)} of refits).</p>
      <h3>The measured record</h3><table><thead><tr><th>Fact</th><th class="n">${esc(a.s)}</th>${b ? `<th class="n">${esc(b.s)}</th>` : ""}<th class="n">Rank of ${S.n}</th></tr></thead><tbody>${record.map(([k, l], i) => `<tr><td>${k === "icpc" ? "ICPC finals reached, of 10" : l}</td><td class="n">${k === "icpc" ? a.icpc[0] + (a.icpc[1] ? ` (${a.icpc[1]} medal${a.icpc[1] > 1 ? "s" : ""})` : "") : fmt(k, a.e[i])}</td>${b ? `<td class="n">${k === "icpc" ? b.icpc[0] + (b.icpc[1] ? ` (${b.icpc[1]})` : "") : fmt(k, b.e[i])}</td>` : ""}<td class="n">${k === "icpc" && !a.icpc[0] ? "–" : rank(i)}</td></tr>`).join("")}</tbody></table>
      <h3 style="margin-top:16px">Most alike in Claude's eyes</h3><div class="near">${a.nc.map(link).join("")}</div>
      <h3>Most alike on the record</h3><div class="near" style="margin-bottom:8px">${a.ne.map(link).join("")}</div><p class="hint" style="margin:0">Included for: ${a.by.map(k => why[k]).join(", ")}.</p>`;
  }

  /* ---- one strand of the subject: Claude's score beside the nearest measured fact */
  function drawFocus() {
    const [k, f, rho] = S.focus[st.fo], A = [...U.keys()].filter(i => U[i].m[NA] >= LOW || val(U[i], f) > 0).sort((a, b) => val(U[b], k) - val(U[a], k)).slice(0, 12), B = [...U.keys()].sort((a, b) => val(U[b], f) - val(U[a], f)).slice(0, 12);
    $("#sFocus").innerHTML = S.focus.map(([a], i) => `<button type="button" data-k="${i}" aria-pressed="${i === st.fo}">${LABEL[a]}</button>`).join("");
    const list = (L, q, both) => { const mx = val(U[L[0]], q); return L.map(i => `<div class="row${both.includes(i) ? " same" : ""}"><span><button type="button" data-u="${i}">${esc(U[i].s)}</button> <span>${esc(U[i].c)}</span></span><span class="t"><i style="width:${100 * val(U[i], q) / mx}%"></i></span><span class="n">${fmt(q, val(U[i], q))}</span></div>`).join(""); };
    $("#fah").textContent = "Claude rates highest"; $("#fbh").textContent = LABEL[f]; $("#fa").innerHTML = list(A, k, B); $("#fb").innerHTML = list(B, f, A);
    const n = A.filter(i => B.includes(i)).length;
    $("#fhint").textContent = `Bold: on both lists (${n} of 12). Over all ${S.n} universities the two orders agree at ${rho.toFixed(2)}, where 1 is a perfect match. ` + (f === "co:ai" ? "Few people at AI labs are on ORCID, so small differences mean little." : f in CGI ? "ORCID counts mostly people with a PhD, so read this as a hint." : "Counts favour bigger departments.");
  }

  /* ---- companies */
  function drawCo() {
    const T = S.tech, gi = CGI["co:" + st.cg], one = st.co, at = u => one ? u.co[one] || 0 : u.cg[gi], inG = CO.filter(c => st.cg === "all" || c[2] === st.cg), name = one ? CNAME[one] : st.cg === "all" ? `one of the ${S.companies} companies` : `one of these ${inG.length} companies`;
    $("#cgs").innerHTML = [["all", "All companies"], ...CG].map(([k, l]) => `<button type="button" data-k="${k}" aria-pressed="${k === st.cg}">${l}</button>`).join("");
    $("#cos").innerHTML = st.cg === "all" ? "" : [["", `All ${inG.length}`], ...inG].map(([k, l]) => `<button type="button" style="padding-left:10px" data-k="${k}" aria-pressed="${k === one}">${esc(l)}</button>`).join("");
    const bar = (lab, v, mx) => `<div class="row"><span>${lab}</span><span class="t">${v > 0 ? `<i style="width:${100 * v / mx}%"></i>` : ""}</span><span class="n">${v < 0 ? "&lt;3" : v}</span></div>`;
    const L = U.map((u, i) => [at(u), i]).filter(x => x[0] > 0).sort((a, b) => b[0] - a[0]), top = L.slice(0, 15), low = U.filter(u => at(u) < 0).length;
    $("#coh").textContent = `Now at ${name}, by earlier university`;
    $("#cobars").innerHTML = top.map(([v, i]) => bar(`<button type="button" data-u="${i}">${esc(U[i].s)}</button> <span>${esc(U[i].c)}</span>`, v, top[0][0])).join("") || "<p>No university here has three or more people at this company on ORCID.</p>";
    const n = one ? T.cpeople[one] : T.people[gi], p = one ? T.cpast[one] : T.past[gi];
    $("#cohint").textContent = `${n.toLocaleString("en-GB")} people on ORCID say they are at ${name} now; ${p.toLocaleString("en-GB")} of them also list a past institution, anywhere in the world.` + (one ? "" : " Anyone who lists two companies counts once.") + (p < 150 ? ` That is too few to rank universities, so read this as examples.` : "") + (L.length > 15 ? ` ${L.length - 15} more of our ${S.n} universities ${L.length === 16 ? "has" : "have"} three or more.` : low ? ` ${low} more of our ${S.n} universities ${low === 1 ? "has" : "have"} one or two.` : "");
    const a = U[st.a], b = st.b >= 0 ? U[st.b] : null, C = inG.map(([k, l]) => [l, a.co[k] || 0]).filter(x => x[1]).sort((x, y) => y[1] - x[1]), mx = Math.max(3, ...C.map(x => x[1])), t = a.cg[gi], where = st.cg === "all" ? "these companies" : low1(GRP[st.cg]);
    $("#cuh").textContent = `Where people from ${a.s} are now` + (st.cg === "all" ? "" : `: ${low1(GRP[st.cg])}`);
    $("#cubars").innerHTML = C.slice(0, 15).map(([l, v]) => bar(esc(l), v, mx)).join("") || `<p>No one on ORCID links ${esc(a.s)} to ${where}.</p>`;
    const r = 1 + U.filter(u => u.cg[gi] > t).length;
    $("#cuhint").textContent = (C.length > 15 ? `${C.length - 15} more companies have someone from here. ` : "") + (t ? `${t < 0 ? "Under 3" : t.toLocaleString("en-GB")} in all${t > 0 ? `, rank ${r} of ${S.n}` : ""}. ` : "") + (b ? `${b.s}: ${few(b.cg[gi])}. ` : "") + "Bigger universities have more people to count. Choose another university above, or click a name in the company list.";
  }

  /* ---- 3. map */
  const SPACE = { claude: `Claude's ${nA} ratings`, character: "Character only", record: "Measured record" };
  const MAPSAY = {
    claude: `On Claude's ratings the main direction is simply “better on everything”: it holds ${pct(S.halo)} of all the spread.`,
    character: "Here that overall level has been taken out, so what is left is style: what each student body is known for, given how good it is thought to be.",
    record: `Here Claude has no say. Positions come only from the ${nF} measured facts.` };
  const ends = (sp, i) => { const cols = sp === "record" ? record : aspects, w = spaces[sp].load[i].map((v, j) => [v, cols[j][1]]).sort((a, b) => a[0] - b[0]); return [w.slice(0, 2).filter(x => x[0] < -.15).map(x => low1(x[1])), w.slice(-2).reverse().filter(x => x[0] > .15).map(x => low1(x[1]))]; };
  const SIZE = t => 2.2 + 4.8 * t;
  function colour() {
    if (st.col === "region") return { f: u => [u.r, regCol(u)], key: Object.entries(REG).map(([k, [n]]) => `<span>${swatch(k, `var(--${k})`)}${n}</span>`).join("") };
    if (st.col === "group") return { f: u => [u.g, `var(--g${u.g})`], key: S.groups.map((g, i) => `<span>${swatch(i, `var(--g${i})`)}${g.name}</span>`).join("") };
    const v = U.map(u => LOGK.has(st.col) ? Math.log10(1 + val(u, st.col)) : val(u, st.col)), lo = Math.min(...v), hi = Math.max(...v), raw = U.map(u => val(u, st.col));
    // in accessible mode a mark also grows with the amount
    const t = i => (v[i] - lo) / (hi - lo), end = q => Paint.on ? `<svg width="22" height="22" viewBox="-11 -11 22 22" aria-hidden="true">${mark(0, 0, 0, SIZE(q), Paint.seq(q))}</svg>` : "";
    return { f: (u, i) => [0, Paint.seq(t(i)), Paint.on ? SIZE(t(i)) : 0], key: `<span>${end(0)}${fmt(st.col, Math.min(...raw))}<i style="width:150px;height:10px;border-radius:3px;background:${Paint.gradient(Paint.seq)}"></i>${fmt(st.col, Math.max(...raw))}${end(1)} · ${LABEL[st.col]}</span>` };
  }
  function draw2() {
    const plot = $("#p2"), svg = plot.querySelector("svg"), W = plot.clientWidth, H = Math.round(Math.min(660, Math.max(400, W * .6))), nar = W < 600, pca = st.lay === 0, m = pca ? { l: nar ? 24 : 34, r: 14, t: 26, b: 40 } : { l: 14, r: 14, t: 14, b: 14 };
    const xy = U.map(u => u.xy[st.space][st.lay]), rng = j => { const v = xy.map(p => p[j]), a = Math.min(...v), b = Math.max(...v), p = (b - a) * .05; return [a - p, b + p]; }, [x0, x1] = rng(0), [y0, y1] = rng(1);
    const pts = xy.map((p, i) => ({ i, x: m.l + (p[0] - x0) / (x1 - x0) * (W - m.l - m.r), y: H - m.b - (p[1] - y0) / (y1 - y0) * (H - m.t - m.b) })), C = colour();
    let g = "";
    if (pca) {
      const ev = spaces[st.space].evr, [l0, h0] = ends(st.space, 0), [l1, h1] = ends(st.space, 1), one = a => a.slice(0, nar ? 1 : 2).join(", "), zx = m.l + (0 - x0) / (x1 - x0) * (W - m.l - m.r), zy = H - m.b - (0 - y0) / (y1 - y0) * (H - m.t - m.b);
      g += `<line x1="${zx}" x2="${zx}" y1="${m.t}" y2="${H - m.b}" stroke="var(--grid)"/><line x1="${m.l}" x2="${W - m.r}" y1="${zy}" y2="${zy}" stroke="var(--grid)"/>`;
      g += (l0.length ? `<text class="end" x="${m.l}" y="${H - 13}">← ${one(l0)}</text>` : "") + (h0.length ? `<text class="end" x="${W - m.r}" y="${H - 13}" text-anchor="end">${st.space === "claude" ? "rated higher on almost everything" : one(h0)} →</text>` : "") + (nar ? "" : `<text class="axt" x="${(m.l + W - m.r) / 2}" y="${H - 13}" text-anchor="middle">Direction 1 · ${pct(ev[0])}</text>`);
      const mid = (m.t + H - m.b) / 2, v1 = a => a[0]; g += `<g transform="translate(${nar ? 14 : 18} ${H - m.b}) rotate(-90)">` + (l1.length ? `<text class="end">← ${v1(l1)}</text>` : "") + (h1.length ? `<text class="end" x="${H - m.b - m.t}" text-anchor="end">${v1(h1)} →</text>` : "") + (nar ? "" : `<text class="axt" x="${H - m.b - mid}" text-anchor="middle">Direction 2 · ${pct(ev[1])}</text>`) + `</g>`;
    }
    const put = p => { const [k, c, r] = C.f(U[p.i], p.i), on = picked(p.i); return mark(k, p.x, p.y, r || (on ? 7.5 : 4.4), c, { on }); };
    g += pts.filter(p => p.i !== st.a).map(put).join("") + put(pts[st.a]);
    g += labels(pts, [m.l + 2, m.t, W - m.r, H - m.b], p => (p.i === st.a || p.i === st.b ? 1e6 : 0) + U[p.i].m[NA] + Math.hypot((p.x - W / 2) / W, (p.y - H / 2) / H) * 60, nar ? 20 : 80);
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.style.height = H + "px"; svg.innerHTML = g; $("#mkey").innerHTML = C.key;
    $("#mapsay").textContent = MAPSAY[st.space];
    $("#maphint").textContent = pca ? "PCA: each direction is a mix of all the measures; the ends name the ones that weigh most. Percentages are the share of the spread it shows." : "UMAP: only closeness matters. The axes have no meaning, and gaps between distant clusters say little.";
    hover(plot, pts, u => `<b>${esc(u.n)}</b><br>${st.col === "region" ? pic(u.r, regCol(u)) : ""}<span class="m">${esc(u.c)} · ${st.col === "group" ? pic(u.g, `var(--g${u.g})`) : ""}${low1(S.groups[u.g].name)}</span>${st.col in LABEL ? `<br>${LABEL[st.col]}: <b>${fmt(st.col, val(u, st.col))}</b>` : ""}<br><span class="m">Most alike: ${(st.space === "record" ? u.ne : u.nc).slice(0, 3).map(j => esc(U[j].s)).join(", ")}</span>`);
  }
  function drawGroups() {
    $("#gcards").innerHTML = S.groups.map((g, i) => { const w = g.means.map((v, j) => [v, low1(aspects[j][1])]).sort((a, b) => b[0] - a[0]), mem = U.map((u, j) => [u, j]).filter(([u]) => u.g === i).sort((a, b) => b[0].gk - a[0].gk || b[0].m[0] - a[0].m[0]);
      const top = Object.entries(g.regions).slice(0, 2).map(([k, n]) => `${REG[k][0]} (${n})`).join("; ");
      return `<div class="panel"><h3>${swatch(i, `var(--g${i})`)}${g.name}</h3><p>Higher than its level suggests: ${w.slice(0, 3).map(x => x[1]).join(", ")}. Lower: ${w.slice(-2).reverse().map(x => x[1]).join(", ")}.</p><p>${g.n} universities. Commonest regions: ${top}. Average refit ${pct(g.refit)}.</p><details><summary>See all ${g.n}</summary>${mem.map(([u]) => esc(u.s)).join(", ")}</details></div>`; }).join("");
  }

  /* ---- 4. what the ratings rest on */
  function drawR2() {
    const o = aspects.map(([k, l]) => ({ k, l, ...S.r2[k] })).sort((a, b) => b.record - a.record), c = v => Math.max(0, 100 * v);
    $("#r2key").innerHTML = `<span><i class="dot"></i>${nF} measured facts</span><span><i class="dot b"></i>facts and world region</span><span><i class="med"></i>fame alone</span>`;
    $("#r2").parentNode.style.setProperty("--a", "var(--single)");
    $("#r2").innerHTML = o.map(r => { const a = c(r.record), b = c(r.both); return `<div class="row"><span>${r.l}</span><span class="t"><i class="med" style="left:${c(r.fame)}%"></i><i class="rng" style="left:${Math.min(a, b)}%;width:${Math.abs(b - a)}%"></i><i class="dot b" style="left:${b}%"></i><i class="dot" style="left:${a}%"></i></span><span class="n">${Math.round(a)}% <span>/ ${Math.round(b)}</span></span></div>`; }).join("");
    const r = S.r2, add = Math.round(100 * (r.cracked.record_fame - r.cracked.record)), ch = S.focus[0], both = Math.round(100 * r.teamwork.both), P = [], src = SUBJ === "cs" ? "Research, contests and alumni" : "Research and alumni";
    P.push(`<b>${r.cracked.record >= .6 ? "Mostly evidence, for talent." : "Partly evidence, for talent."}</b> ${src} predict ${pct(r.cracked.record)} of the brilliance score. How famous the university is (its number of Wikipedia languages) predicts ${pct(r.cracked.fame)} by itself and adds ${add < 1 ? "nothing" : add < 4 ? "almost nothing" : `${add} points`} once the facts are known.`);
    P.push(S.contests_icpc ? `<b>Contest scores match real results.</b> Claude's contest score and the actual ICPC World Finals record rank universities almost the same way (rank correlation ${S.contests_icpc.toFixed(2)}).`
      : SUBJ !== "eee" ? `<b>${LABEL[FS[0][0]]}: closest to the count.</b> Claude's score for it and ${/papers/.test(LABEL[FS[0][1]]) ? "the number of papers" : low1(LABEL[FS[0][1]])} rank universities at ${FS[0][2].toFixed(2)}, where 1 is a perfect match. Furthest apart: ${low1(LABEL[FS[FS.length - 1][0]])}, at ${FS[FS.length - 1][2].toFixed(2)}.`
      : `<b>${LABEL[ch[0]]} scores match real output.</b> Claude's ${LABEL[ch[0]].toLowerCase()} score and the number of papers in the core chip journals rank universities much the same way (rank correlation ${ch[2].toFixed(2)}).`);
    P.push(`<b>${r.teamwork.record < .6 * r.cracked.record ? "Much less" : "Less"} evidence, for personality.</b> The facts predict only ${pct(r.teamwork.record)} of the teamwork score and ${pct(r.insufferable.record)} of “hard to sit next to”. ` + (r.teamwork.region > r.teamwork.record ? `Knowing the world region alone predicts teamwork better (${pct(r.teamwork.region)}) than all ${nF} facts do, a sign that stereotypes are filling the gap.` : `The world region by itself predicts ${pct(r.teamwork.region)} of teamwork, and adding it to the facts takes them to ${both}%, a sign that stereotypes fill part of the gap.`));
    P.push(`<b>A halo.</b> Places Claude knows well get higher marks: its “how well do I know them” score tracks its brilliance score at ${S.know_cracked} and its “${low1(LABEL[JOBS])}” score at ${S.know_jobs}, where 1 is a perfect match.`);
    $("#r2say").innerHTML = P.map(p => `<p>${p}</p>`).join("");
    const d = U.map((u, i) => [u.m[0] - u.p, i]).filter(([, i]) => U[i].m[NA] >= LOW).sort((a, b) => a[0] - b[0]), mx = Math.max(...d.map(x => Math.abs(x[0])));
    const list = (t, L, col) => `<div><h3>${t}</h3>${L.map(([v, i]) => `<div class="row"><span>${esc(U[i].s)}</span><span class="t" style="background:none"><i style="left:0;width:${100 * Math.abs(v) / mx}%;height:10px;border-radius:0 4px 4px 0;background:var(--${col});${Paint.stripes(col === "neg" ? 1 : 0)};transform:translateY(-50%)"></i></span><span class="n">${v > 0 ? "+" : "−"}${Math.abs(v).toFixed(0)}</span></div>`).join("")}</div>`;
    $("#gap").innerHTML = list("Rated above the record", d.slice(-10).reverse(), "pos") + list("Rated below the record", d.slice(0, 10), "neg");
  }

  /* ---- 5. table */
  function drawTable() {
    const cols = [...aspects, ["know", "Claude knows them"]], rows = U.map((u, i) => [u, i]).sort(([a], [b]) => st.sort === "name" ? st.dir * a.s.localeCompare(b.s) : st.dir * (val(a, st.sort) - val(b, st.sort)) || a.s.localeCompare(b.s));
    const th = (k, l, n) => `<th${n ? ' class="n"' : ""}${st.sort === k ? ` aria-sort="${st.dir < 0 ? "descending" : "ascending"}"` : ""}><button type="button" data-k="${k}">${l}${st.sort === k ? (st.dir < 0 ? " ↓" : " ↑") : ""}</button></th>`;
    $("#full").innerHTML = `<thead><tr>${th("name", "University")}${cols.map(([k, l]) => th(k, l, true)).join("")}</tr></thead><tbody>${rows.map(([u, i]) => `<tr><td><button type="button" data-u="${i}">${esc(u.s)}</button></td>${u.m.map(v => `<td class="n">${Math.round(v)}</td>`).join("")}</tr>`).join("")}</tbody>`;
  }

  /* ---- words that depend on the numbers */
  const top = (k, n, d = -1) => [...U].filter(u => u.m[NA] >= LOW).sort((a, b) => d * (val(a, k) - val(b, k))).slice(0, n).map(u => u.s), ls = a => a.length < 2 ? a[0] : a.slice(0, -1).join(", ") + " and " + a[a.length - 1];
  const as = k => S.teamwork[k][0].toFixed(0), c = S.charts, cor = S.cracked_insufferable;
  $("#say1").innerHTML = `${cor > .25 ? `The more brilliant Claude thinks the students are, the less it wants to sit next to them (correlation ${cor.toFixed(2)}).` : `Here brilliance says little about the company: the two scores are almost unrelated (correlation ${cor.toFixed(2)}).`} It finds ${ls(top("insufferable", 3))} the hardest work, and ${ls(top("insufferable", 3, 1))} the best company.` + (c ? ` Its order closely matches the original charts': rank correlation ${c.na.cracked} on brilliance and ${c.na.insufferable} on company for North America, and ${c.uk.cracked} and ${c.uk.insufferable} for the UK version, which asked a different AI model.` : "");
  $("#sayf").innerHTML = `<b>One thing to know about the AI score.</b> ` + (S.cracked_ai >= .85 ? `It is almost the same as the brilliance score (correlation ${S.cracked_ai}): where Claude thinks the students are strong, it assumes they are strong at AI too.` : `It follows the brilliance score at ${S.cracked_ai}, where 1 would be the same order.`) + (SUBJ === "cs" ? ` Its AI score follows actual AI research less closely (${S.focus[0][2].toFixed(2)}) than its computing score follows computing research (${S.focus[1][2].toFixed(2)}).` : `${SUBJ === "eee" ? " We have no measured fact for AI within EEE, so it has no list here." : ""} Of the ${WORD[PART.length]} parts we can check, Claude's order is closest to actual research for ${low1(LABEL[PART[0][0]])} (${PART[0][2].toFixed(2)}) and furthest for ${low1(LABEL[PART[PART.length - 1][0]])} (${PART[PART.length - 1][2].toFixed(2)}).`);
  $("#say2").innerHTML = `<b>Take the personality scores with care.</b> Claude gives East Asian students ${as("ea")} for teamwork and continental European ones ${as("eu")}, on average, and we have no data that supports the gap. It was told not to use national stereotypes and may have done so anyway. The groups are only fairly steady too: two groupings of resampled data agree at ${S.stability}, where 1 is identical and 0 is chance.`;
  { const T = S.tech, L = T.linkedin; $("#say3").innerHTML = `<b>Does Claude's “${low1(LABEL[JOBS])}” score agree?</b> ${T.jobs >= .8 ? "Fairly well" : T.jobs >= .55 ? "Roughly" : "Only loosely"}: across all ${S.n} universities the two rank places alike at ${T.jobs}, where 1 is a perfect match. Within the UK it is ${T.jobs_by.uk.toFixed(2)}, East Asia ${T.jobs_by.ea.toFixed(2)}, continental Europe ${T.jobs_by.eu.toFixed(2)} and the US ${T.jobs_by.us.toFixed(2)}. As a check on ORCID itself, its US ranking for six big tech companies matches <a href="https://www.collegetransitions.com/dataverse/top-feeders-tech">College Transitions' LinkedIn count</a> of graduates at ${L.rho} over the ${L.n} universities on both lists. Read this as a rough picture of who goes where, not a ranking.`; }

  /* ---- controls */
  const opt = (v, t, s) => `<option value="${v}"${s ? " selected" : ""}>${esc(t)}</option>`, axes = s => `<optgroup label="Claude's ratings">${aspects.map(([k, l]) => opt(k, l, k === s)).join("")}</optgroup><optgroup label="Measured facts">${[...record.map(r => r[0]), ...xfacts].map(k => opt(k, LABEL[k], k === s)).join("")}</optgroup><optgroup label="Companies (ORCID)">${COL.map(([k, l]) => opt(k, l, k === s)).join("")}</optgroup>`;
  const names = U.map((u, i) => [u.n, i]).sort((a, b) => a[0].localeCompare(b[0]));
  $("#names").innerHTML = names.map(([n]) => `<option value="${esc(n)}">`).join("");
  $("#col").innerHTML = opt("region", "World region") + opt("group", "Kind of reputation") + axes("") + opt("know", "How well Claude knows them");
  const chips = () => { $("#regs").innerHTML = `<button type="button" data-r="" aria-pressed="${!st.reg}">${swatch("c", "var(--ink-3)")}All</button>` + Object.entries(REG).map(([k, [n]]) => `<button type="button" data-r="${k}" aria-pressed="${st.reg === k}">${swatch(k, `var(--${k})`)}${n}</button>`).join(""); };
  const seg = (el, o, cur) => { $(el).innerHTML = Object.entries(o).map(([k, l]) => `<button type="button" data-k="${k}" aria-pressed="${k === String(cur)}">${l}</button>`).join(""); };
  const segs = () => { seg("#sSpace", SPACE, st.space); seg("#sLay", { 0: "PCA", 1: "UMAP" }, st.lay); };
  const pick = () => { $("#ua").innerHTML = names.map(([n, i]) => opt(i, n, i === st.a)).join(""); $("#ub").innerHTML = opt(-1, "No one", st.b < 0) + names.map(([n, i]) => opt(i, n, i === st.b)).join(""); };
  const axsel = () => { $("#ax").innerHTML = axes(st.x); $("#ay").innerHTML = axes(st.y); };
  function select(i, b) { st.a = i; if (b !== undefined) st.b = b; if (st.b === st.a) st.b = -1; history.replaceState(null, "", "#u=" + U[st.a].id + (st.b >= 0 ? "&v=" + U[st.b].id : "")); links(); pick(); drawProfile(); drawCo(); draw1(); draw2(); }
  function fromHash() { const h = new URLSearchParams(location.hash.slice(1)); if (h.get("u") in BY) st.a = BY[h.get("u")]; st.b = h.get("v") in BY && h.get("v") !== h.get("u") ? BY[h.get("v")] : -1; }

  // moving to another subject keeps the chosen university
  const links = () => document.querySelectorAll(".subs a").forEach(a => { if (!/^(hub|other)$/.test(a.dataset.k)) a.hash = location.hash.startsWith("#u=") ? location.hash : ""; });

  $("#ax").onchange = e => { st.x = e.target.value; draw1(); }; $("#ay").onchange = e => { st.y = e.target.value; draw1(); };
  $("#reset").onclick = () => { st.x = "cracked"; st.y = "insufferable"; st.reg = ""; $("#find").value = ""; axsel(); chips(); draw1(); };
  $("#find").addEventListener("input", e => { const q = e.target.value.trim().toLowerCase(); if (q.length < 2) return; const i = U.findIndex(u => u.n.toLowerCase() === q || u.s.toLowerCase() === q); const L = U.map((u, j) => j).filter(j => (U[j].n + " " + U[j].s).toLowerCase().includes(q)); if (i >= 0) select(i); else if (L.length === 1) select(L[0]); });
  $("#regs").onclick = e => { const b = e.target.closest("button"); if (b) { st.reg = st.reg === b.dataset.r ? "" : b.dataset.r; chips(); draw1(); } };
  $("#ua").onchange = e => select(+e.target.value); $("#ub").onchange = e => select(st.a, +e.target.value);
  $("#facts").onclick = e => { const b = e.target.closest("[data-u]"); if (b) select(+b.dataset.u); };
  $("#cgs").onclick = e => { const b = e.target.closest("button"); if (b) { st.cg = b.dataset.k; st.co = ""; drawCo(); } };
  $("#cos").onclick = e => { const b = e.target.closest("button"); if (b) { st.co = b.dataset.k; drawCo(); } };
  $("#sFocus").onclick = e => { const b = e.target.closest("button"); if (b) { st.fo = +b.dataset.k; drawFocus(); } };
  $("#focus").addEventListener("click", e => { const b = e.target.closest("[data-u]"); if (b) select(+b.dataset.u); });
  $("#cobars").onclick = e => { const b = e.target.closest("[data-u]"); if (b) select(+b.dataset.u); };
  $("#sSpace").onclick = e => { const b = e.target.closest("button"); if (b) { st.space = b.dataset.k; segs(); draw2(); } };
  $("#sLay").onclick = e => { const b = e.target.closest("button"); if (b) { st.lay = +b.dataset.k; segs(); draw2(); } };
  $("#col").onchange = e => { st.col = e.target.value; draw2(); };
  $("#full").onclick = e => { const k = e.target.closest("[data-k]"), u = e.target.closest("[data-u]"); if (k) { st.dir = st.sort === k.dataset.k ? -st.dir : k.dataset.k === "name" ? 1 : -1; st.sort = k.dataset.k; drawTable(); } else if (u) { select(+u.dataset.u); $("#profile").scrollIntoView(); } };
  window.addEventListener("hashchange", () => { fromHash(); links(); pick(); drawProfile(); drawCo(); draw1(); draw2(); });
  let t = 0, w0 = innerWidth; window.addEventListener("resize", () => { if (innerWidth === w0) return; w0 = innerWidth; clearTimeout(t); t = setTimeout(() => { draw1(); draw2(); }, 120); });

  fromHash(); links(); axsel(); chips(); segs(); pick(); draw1(); drawProfile(); drawFocus(); drawCo(); draw2(); drawGroups(); drawR2(); drawTable();
  Paint.redraw(() => { window.Kit.renew(); draw1(); draw2(); drawR2(); }); matchMedia("(prefers-color-scheme: dark)").addEventListener("change", draw2);
})();
