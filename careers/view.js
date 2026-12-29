/* Career paths, five fields side by side and one at a time. Reads fields.js (window.FIELDS, written by scripts/build_fields.py).
   The address keeps the choice: #f=maths. No hash, or #f=all: the comparison. Colours and stripes come from assets/paint.js. */
(function () {
  "use strict";
  const F = window.FIELDS, $ = id => document.getElementById(id), D = F.data;
  const NAME = Object.fromEntries(F.fields), KEYS = F.fields.map(f => f[0]), LOWER = { maths: "mathematics", computing: "computing", theory: "theoretical physics", experiment: "experimental physics", life: "the life sciences" };
  const COL = { maths: "--fam1", computing: "--fam4", theory: "--fam5", experiment: "--fam2", life: "--fam3" }, MARK = { maths: 0, computing: 1, theory: 2, experiment: 3, life: 6 };
  const KIND = {
    lead: ["Faculty or group-leader post", "--g0"], postdoc: ["Postdoc or fixed-term research", "--g4"], acad: ["Other post at a university or institute", "--g3"],
    company: ["Company", "--g1"], public: ["Government, school, hospital, other or unclear", "--g5"], none: ["No job listed for that year", ""],
  };
  const KINDS = F.kinds, REGION = { eu: "Europe", na: "North America", anz: "Australia and New Zealand", sa: "South and South-East Asia", ea: "East Asia", me: "Middle East", af: "Africa", other: "Elsewhere" };
  const WORK = { software: "Software, data and computing", research: "Research and science", engineer: "Engineering and technical work", manage: "Management, direction, founders", advice: "Consulting, policy, regulation, writing",
    finance: "Finance and risk", teaching: "Teaching", rest: "Other titles", untitled: "No title given" };
  const EMP = { company: "Company", government: "Government or public agency", school: "School", health: "Hospital or clinic", other: "Other or unclear" };
  // shares as counted, not as rounded for the file, so that every figure rounds the same way
  (function exact(o) { if (Array.isArray(o) && o.length === 5 && o[0] != null && o[4] >= F.min_group && o[3] <= o[4] && Math.abs(100 * o[3] / o[4] - o[0]) < .051) o[0] = 100 * o[3] / o[4]; else if (o && typeof o === "object") Object.values(o).forEach(exact); })([F.data, F.sub, F.inspire, F.split, F.check]);
  const nf = n => Number(n).toLocaleString("en-GB"), r0 = v => Math.round(v), css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const yrs = v => `${v} ${v === 1 ? "year" : "years"}`, ci = s => `${r0(s[1])}–${r0(s[2])}%`, ok = s => s && s[0] != null;

  // ---- marks -------------------------------------------------------------------------------------------------------------
  const fill = k => k === "none" ? "background:var(--card);box-shadow:inset 0 0 0 1.5px var(--ink-3)" : `background-color:var(${KIND[k][1]});${Paint.stripes(KINDS.indexOf(k))}${Paint.on ? ";box-shadow:inset 0 0 0 1px var(--ink)" : ""}`;
  const legend = (ks = [...KINDS, "none"]) => `<div class="legend">${ks.map(k => `<span><i style="${fill(k)}"></i>${KIND[k][0]}</span>`).join("")}</div>`;
  const dotOf = (f, px = 13) => Paint.icon(MARK[f], `var(${COL[f]})`, px);

  /* One row per group: name, a dot with its 95% interval on a common scale, the value. The same drawing everywhere on the page.
     rows: { name, s: [value, low, high, k, n], mark, on } ; o: { max, unit } */
  function dots(rows, o = {}) {
    if (!rows.length) return `<p class="fs">Too few people for a figure.</p>`;
    const top = Math.max(...rows.map(r => ok(r.s) ? r.s[2] : 0)), max = o.max || Math.min(100, Math.ceil((top + 2) / 10) * 10), step = max > 60 ? 25 : max > 30 ? 20 : max > 12 ? 10 : max > 6 ? 4 : 2, unit = o.unit ?? "%";
    const x = v => 100 * v / max, grid = []; for (let v = 0; v <= max + 1e-9; v += step) grid.push(v);
    const g = grid.map(v => `<u style="left:${x(v)}%"></u>`).join("");
    const body = rows.map(r => {
      const s = r.s, val = ok(s) ? (o.fmt || (v => r0(v) + unit))(s[0]) : "–", col = r.col || "var(--navy)", kind = r.mark ?? 0;
      const tip = ok(s) ? `${r.name}: ${val}, ${o.span || "95% interval"} ${o.fmt ? `${s[1]} to ${s[2]}` : ci(s)}${s[4] ? `, ${nf(s[3])} of ${nf(s[4])} people` : ""}` : `${r.name}: too few people (${nf(s ? s[4] : 0)})`;
      return `<div class="dr${r.on ? " on" : ""}" title="${esc(tip)}"><span class="dn">${r.icon || ""}${r.link ? `<a href="#f=${r.link}">${esc(r.name)}</a>` : esc(r.name)}</span><span class="dt">${g}${ok(s) ? `<i style="left:${x(s[1])}%;width:${Math.max(.5, x(Math.min(max, s[2])) - x(s[1]))}%;background:${col}"></i><b style="left:${x(s[0])}%">${Paint.icon(kind, col, Paint.on ? 17 : 13)}</b>` : `<em>too few people</em>`}</span><span class="dv">${val}<small>${ok(s) ? (o.fmt ? `${s[1]}–${s[2]}` : ci(s)) : ""}</small></span></div>`;
    }).join("");
    return `<div class="dots">${body}<div class="dr ax" aria-hidden="true"><span class="dn"></span><span class="dt">${grid.map(v => `<s style="left:${x(v)}%">${v}${v === max || !v ? unit : ""}</s>`).join("")}</span><span class="dv"></span></div></div>`;
  }
  const fieldRows = (get, on) => KEYS.map(k => ({ name: NAME[k], link: k, s: get(D[k]), mark: MARK[k], col: `var(${COL[k]})`, on: k === on }));
  const med = q => q ? [q.median, q.q[0], q.q[1], q.n, q.n] : null;
  const card = (title, sub, body, cls = "", id = "") => `<article class="fig ${cls}"${id ? ` id="${id}"` : ""}><h3>${title}</h3>${sub ? `<p class="fs">${sub}</p>` : ""}${body}</article>`;

  // ---- ten years on: one stacked bar a field --------------------------------------------------------------------------------
  function stack(parts, label, big) {
    const all = parts.reduce((a, p) => a + p[1], 0);
    return `<div class="stk${big ? " big" : ""}" role="img" aria-label="${esc(label + ": " + parts.map(p => `${KIND[p[0]][0]} ${r0(100 * p[1] / all)}%`).join(", "))}">${parts.filter(p => p[1]).map(([k, v]) => {
      const w = 100 * v / all, c = k === "none" ? css("--card") : css(KIND[k][1]);
      return `<div style="flex:${v} 1 0;${fill(k)};color:${k === "none" ? "var(--ink-2)" : Paint.ink(c)}" title="${esc(`${KIND[k][0]}: ${r0(w)}%, ${nf(v)} of ${nf(all)}`)}">${w >= 7 ? `<span>${r0(w)}%</span>` : ""}</div>`;
    }).join("")}</div>`;
  }

  // ---- year by year: a column of stacked shares for every year after the PhD -------------------------------------------------
  function years(d, name) {
    const rows = d.by_year, H = 230;
    const cols = rows.map((r, t) => {
      const n = r[0], v = [["none", r[6]], ...KINDS.map((k, i) => [k, r[i + 1]]).reverse()];
      return `<div class="yc" title="${esc(`${t} ${t === 1 ? "year" : "years"} after the PhD (${nf(n)} people): ${v.map(([k, x]) => `${KIND[k][0]} ${r0(100 * x / n)}%`).join(", ")}`)}">${v.map(([k, x]) => x ? `<i style="flex:${x} 1 0;${fill(k)}"></i>` : "").join("")}</div>`;
    }).join("");
    return `<div class="yrs" role="img" aria-label="${esc(`${name}: what people did in each year after the PhD. The numbers are in the table below the figure.`)}"><div class="yy" aria-hidden="true"><span>100%</span><span>50%</span><span>0</span></div><div class="ys" style="height:${H}px">${cols}</div>
      <div class="yx" aria-hidden="true">${rows.map((r, t) => `<span>${t % 5 ? "" : t}</span>`).join("")}</div></div><p class="fs ax">Years after the PhD. ${nf(rows[0][0])} people at the start, ${nf(rows[10][0])} seen for ten years, ${nf(rows[15][0])} for fifteen.</p>`;
  }
  const yearTable = d => `<details class="nums"><summary>The numbers</summary><div class="scroll"><table class="t"><thead><tr><th>Years after the PhD</th><th class="n">People</th>${[...KINDS, "none"].map(k => `<th class="n">${KIND[k][0]}</th>`).join("")}</tr></thead><tbody>${d.by_year.map((r, t) => `<tr><td>${t}</td><td class="n">${nf(r[0])}</td>${r.slice(1).map(v => `<td class="n">${r0(100 * v / r[0])}%</td>`).join("")}</tr>`).join("")}</tbody></table></div></details>`;

  // ---- how long it takes: a curve for each field -----------------------------------------------------------------------------
  function curve(el, on) {
    const W = Math.max(280, el.clientWidth), small = W < 520, H = small ? 270 : 300, m = { l: 36, r: small ? 12 : 184, t: 10, b: 34 }, T = 15;
    const top = Math.ceil((Math.max(...KEYS.map(k => D[k].curve[T])) + 4) / 10) * 10, x = t => m.l + (W - m.l - m.r) * t / T, y = v => H - m.b - (H - m.t - m.b) * v / top;
    const path = a => a.map((v, t) => `${t ? "L" : "M"}${x(t).toFixed(1)},${y(v).toFixed(1)}`).join("");
    const order = on ? [...KEYS.filter(k => k !== on), on] : KEYS;
    let s = "";
    for (let v = 0; v <= top; v += 20) s += `<path class="gl" d="M${x(0)},${y(v)}H${x(T)}"/><text class="at" x="${m.l - 6}" y="${y(v) + 4}" text-anchor="end">${v}%</text>`;
    for (let t = 0; t <= T; t += 5) s += `<text class="at" x="${x(t)}" y="${H - m.b + 17}" text-anchor="middle">${t}</text>`;
    s += `<text class="at" x="${x(T)}" y="${H - 3}" text-anchor="end">years after the PhD</text>`;
    if (on) s += `<path d="${D[on].curve_ci.map((v, t) => `${t ? "L" : "M"}${x(t)},${y(v[1])}`).join("")}${D[on].curve_ci.map((v, t) => [v, t]).reverse().map(([v, t]) => `L${x(t)},${y(v[0])}`).join("")}Z" fill="var(${COL[on]})" opacity=".18"/>`;
    order.forEach((k, i) => {
      const lit = !on || k === on, c = lit ? `var(${COL[k]})` : "var(--ref)";
      s += `<path d="${path(D[k].curve)}" fill="none" stroke="${c}" stroke-width="${on === k ? 3.2 : lit ? 2.4 : 1.3}" stroke-linejoin="round"/>`;
      if (Paint.on && lit) for (let t = 2 + i % 3; t <= T; t += 4) s += `<path transform="translate(${x(t)},${y(D[k].curve[t])})" d="${Paint.path(MARK[k], 5)}" fill="${c}" stroke="var(--ink)" stroke-width=".9"/>`;
    });
    if (!small) {
      const ends = KEYS.map(k => ({ k, y: y(D[k].curve[T]) })).sort((a, b) => a.y - b.y);
      for (let i = 1; i < ends.length; i++) ends[i].y = Math.max(ends[i].y, ends[i - 1].y + 16);
      const over = ends.at(-1).y - (H - m.b); if (over > 0) ends.forEach(e => { e.y -= over; });
      ends.forEach(e => { s += `<text class="nlab" x="${x(T) + 9}" y="${e.y + 4}" style="${on === e.k ? "font-weight:700" : on ? "fill:var(--ink-3)" : ""}">${NAME[e.k]} ${r0(D[e.k].curve[T])}%</text>`; });
    }
    el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Share with a first faculty or group-leader post by years after the PhD. The numbers are in the table below the figure.">${s}</svg>`;
  }
  const curveKey = on => `<div class="legend ckey">${KEYS.map(k => `<span>${!on || on === k ? dotOf(k) : '<i class="ln" style="background:var(--ref)"></i>'}${NAME[k]}</span>`).join("")}</div>`;
  const curveTable = () => `<details class="nums"><summary>The numbers</summary><div class="scroll"><table class="t"><thead><tr><th>Field</th><th class="n">People</th><th class="n">By year 2</th><th class="n">By year 5</th><th class="n">By year 10</th><th class="n">By year 15</th></tr></thead><tbody>${KEYS.map(k => `<tr><td>${NAME[k]}</td><td class="n">${nf(D[k].curve_n)}</td>${[2, 5, 10, 15].map(t => `<td class="n">${r0(D[k].curve[t])}% <small>${r0(D[k].curve_ci[t][0])}–${r0(D[k].curve_ci[t][1])}</small></td>`).join("")}</tr>`).join("")}</tbody></table></div></details>`;

  // ---- bars for counts -----------------------------------------------------------------------------------------------------------
  const bars = (rows, total, note) => { const mx = Math.max(...rows.map(r => r[1])); return `<div class="bl">${rows.map(([l, v]) => `<div class="br"><span>${esc(l)}</span><i><b style="width:${100 * v / mx}%"></b></i><em>${total ? `${r0(100 * v / total)}%` : nf(v)}</em></div>`).join("")}</div>${note ? `<p class="fs">${note}</p>` : ""}`; };

  // ---- the United States, official ----------------------------------------------------------------------------------------------
  const O = F.official, OF = { maths: "maths", computing: "computing", theory: "physics", experiment: "physics", life: "life" };
  function official(on) {
    const usd = v => "$" + nf(v), L = (k, t) => `<a href="${O.links[k]}">${t}</a>`;
    const table = (cap, heads, cells) => `<div class="fig"><h3>${cap}</h3><table class="t off"><thead><tr><th>PhD in</th>${heads.map(h => `<th class="n">${h}</th>`).join("")}</tr></thead><tbody>${Object.entries(O.rows).map(([k, r]) => `<tr${on && OF[on] === k ? ' class="on"' : ""}><td>${r.name}</td>${cells(r).map(c => `<td class="n">${c}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
    return `<div class="cards two">${table("The next step", ["Postdoc", "Of the others: industry", "Of the others: academia"], r => [r.postdoc, r.industry, r.academia].map(v => r0(v) + "%"))}<p class="fs">Shares of people with a definite plan in the United States; “of the others” means of those with a definite job that is not a postdoc. Sources: ${L("postdoc", "postdoc rate, figure 15")}; ${L("industry", "industry, figure 14")}; ${L("academia", "academia, figure 13")}.</p></div>
      ${table("Expected pay in the first year", ["Industry", "Academia", "Postdoc"], r => r.pay.map(usd))}<p class="fs">Median yearly pay in US dollars. Industry here includes government and non-profit employers. Source: ${L("pay", "NSF 26-312")}.</p></div></div>
      <p class="hint">Survey of Earned Doctorates ${O.year}, National Center for Science and Engineering Statistics, for people who finished a PhD in the United States. The survey does not separate theory from experiment, and counts physics together with chemistry and astronomy.</p>`;
  }

  // ---- all five ---------------------------------------------------------------------------------------------------------------------
  // the field with the largest and the smallest share, in words. The gap is tested as one of the ten pairs of five fields
  // (two-proportion z, Bonferroni at 5%: 2.81); below that the text says it may be chance
  const gap = (a, b) => { const p = (a[3] + b[3]) / (a[4] + b[4]); return Math.abs(a[3] / a[4] - b[3] / b[4]) / Math.sqrt(p * (1 - p) * (1 / a[4] + 1 / b[4])); };
  function range(get, high, low) {
    const v = KEYS.map(k => [k, get(D[k])]).filter(a => ok(a[1])).sort((a, b) => b[1][0] - a[1][0]);
    if (v.length < 2) return "";
    const [t, u] = [v[0], v.at(-1)], up = s => s[0].toUpperCase() + s.slice(1), pc = q => `<b>${r0(q[1][0])}%</b>`;
    return `${up(high(LOWER[t[0]], pc(t)))}, ${low(LOWER[u[0]], pc(u))}${gap(t[1], u[1]) > 2.81 ? "" : "; with five fields compared, this gap may still be chance"}. `;
  }
  function all() {
    const t10 = k => d => d.ten[k];
    $("all").innerHTML = `<section>
      <h2>Ten years after the PhD</h2>
      <p class="sub">What people were doing ten years after a PhD finished in ${F.years[0]} to ${F.now - 11}, as they list it in ORCID. Shares are of those with a job listed for that year.</p>
      <div class="fig">${legend(KINDS)}<div class="tenrows">${KEYS.map(k => `<div class="tr"><a href="#f=${k}">${dotOf(k)}${NAME[k]}</a>${stack(KINDS.map(q => [q, D[k].ten[q][3]]), NAME[k], true)}<span>${nf(D[k].ten.lead[4])} people</span></div>`).join("")}</div></div>
      <p class="callout">${range(d => d.ten.company, (f, v) => `the largest share in companies is in ${f} (${v})`, (f, v) => `the smallest in ${f} (${v})`)}${range(d => d.ten.lead, (f, v) => `a faculty or group-leader post is most common after a PhD in ${f} (${v})`, (f, v) => `least after one in ${f} (${v})`)}${range(d => d.postdoc, (f, v) => `a postdoc is most common in ${f} (${v} list one)`, (f, v) => `least in ${f} (${v})`)}</p>
      <p class="notice"><b>Read the company shares as too low.</b> ORCID is used by people who publish. Someone who left for a company often has no record, or stopped updating it. The gap may also differ from field to field. The <a href="#official">official figures</a> below come from a survey that does not depend on ORCID.</p>
    </section>
    <section><h2>The same questions for every field</h2><p class="sub">The dot is the value, the bar behind it the 95% interval, or the middle half of people where the value is a number of years. Choose a field's name to see it on its own.</p>
      <div class="cards">
        ${card("Has a faculty or group-leader post", "Ten years after the PhD: assistant professor, lecturer, group leader or above.", dots(fieldRows(t10("lead")), { max: 100 }))}
        ${card("Works for a company", "Ten years after the PhD.", dots(fieldRows(t10("company")), { max: 40 }))}
        ${card("Years to that post", "From the PhD to the first faculty or group-leader post, for people who got one within ten years. Median and middle half.", dots(fieldRows(d => med(d.first)), { max: 10, unit: "", fmt: v => String(v), span: "middle half" }))}
        ${card("Did a postdoc", "At least one postdoc or fixed-term research post in the first ten years and before a faculty post, among people with a job listed ten years on.", dots(fieldRows(d => d.postdoc), { max: 100 }))}
        ${card("Years as a postdoc", "Within the first ten years, for people who did at least one. Median and middle half.", dots(fieldRows(d => med(d.pd_years)), { max: 10, unit: "", fmt: v => String(v), span: "middle half" }))}
        ${card("Worked in another country", "Listed a job outside the country of the PhD in the first ten years.", dots(fieldRows(d => d.abroad.ever), { max: 100 }))}
      </div></section>
    <section><h2>How long to a post of one's own</h2><p class="sub">The share who have started a first faculty or group-leader post, by years after the PhD. People who already held one before the PhD ended are left out.</p>
      <div class="fig">${curveKey()}<div class="cv" id="cvAll"></div>${curveTable()}</div></section>
    <section id="official"><h2>What the official figures say</h2><p class="sub">A survey of everyone who finishes a PhD in the United States, on the way out. It does not depend on who keeps a record.</p>${official()}</section>`;
    curve($("cvAll"));
  }

  // ---- one field ----------------------------------------------------------------------------------------------------------------------
  const tile = (v, k, f) => `<div class="tile"><div class="v">${v}</div><div class="k">${k}</div><div class="f">${f}</div></div>`;
  function inspireCard(on) {
    const I = F.inspire, me = I[on], ten = D[on].ten.lead;
    return card("A second source: INSPIRE", `INSPIRE is the literature database of high-energy physics. Its author records state positions by rank. It covers particle physics, gravitation, astrophysics and nuclear physics only.`,
      `<div class="halves">` + dots([
        { name: "Theory: got a post in ten years", s: I.theory.by10, mark: MARK.theory, col: `var(${COL.theory})`, on: on === "theory" },
        { name: "Experiment: got a post in ten years", s: I.experiment.by10, mark: MARK.experiment, col: `var(${COL.experiment})`, on: on === "experiment" },
        { name: "Theory: did a postdoc", s: I.theory.postdoc, mark: MARK.theory, col: `var(${COL.theory})`, on: on === "theory" },
        { name: "Experiment: did a postdoc", s: I.experiment.postdoc, mark: MARK.experiment, col: `var(${COL.experiment})`, on: on === "experiment" },
      ], { max: 100 }) + `<p class="fs">${nf(I.theory.n)} theorists and ${nf(I.experiment.n)} experimenters whose PhD ended in ${F.years[0]} to 2016. A post is a junior or senior position in INSPIRE's ranking. Here everyone counts, including the ${r0(me.none_after[0])}% in ${LOWER[on]} with no position after the PhD, so the share is a lower bound: ${r0(me.by10[0])}% in INSPIRE against ${r0(ten[0])}% of those with a job listed in ORCID. Those who got the post had done ${me.posts_lead.toFixed(1)} postdocs on average, and got it a median of ${yrs(me.median)} after the PhD.</p></div>`, "wide", "inspire");
  }
  function subCard() {
    const s = [...F.sub].filter(x => x.key !== "biology").sort((a, b) => b.lead[0] - a.lead[0]).concat(F.sub.filter(x => x.key === "biology"));
    const row = k => s.map(x => ({ name: `${x.name} (${nf(x.n)})`, s: x[k], col: "var(--fam3)", mark: MARK.life }));
    return `<section><h2>By subfield</h2><p class="sub">The subfield is the one the PhD itself names. Ten years after the PhD, in shares of those with a job listed; the number of people is in brackets. Where two bars overlap a lot, the difference may be chance.</p><div class="cards two">${card("Has a faculty or group-leader post", "", dots(row("lead"), { max: 100 }))}${card("Works for a company", "", dots(row("company"), { max: 60 }))}</div></section>`;
  }
  function one(k) {
    const d = D[k], t = d.ten, W = Object.entries(d.outside.work).filter(e => e[1] >= F.min_named).sort((a, b) => (a[0] === "untitled") - (b[0] === "untitled") || (a[0] === "rest") - (b[0] === "rest") || b[1] - a[1]);
    const E = Object.entries(d.outside.emp).filter(e => e[1] >= F.min_named).sort((a, b) => (a[0] === "other") - (b[0] === "other") || b[1] - a[1]), P = d.posts, pn = P.reduce((a, b) => a + b, 0), phys = k === "theory" || k === "experiment";
    const R = key => d.regions.map(r => ({ name: `${REGION[r.key]} (${nf(r.n)})`, s: r[key], mark: r.key, col: `var(--${r.key})` })), notTen = 100 - t.lead[0];
    $("one").innerHTML = `<section class="fhead"><h2>${NAME[k]}</h2>
      <p class="sub">${nf(d.n)} people whose ORCID record lists a PhD in ${LOWER[k]} finished between ${F.years[0]} and ${F.years[1]}. ${nf(d.listed)} of them list a job after it.${phys ? ` Whether someone is a theorist or an experimenter is stated by the PhD's name for some and inferred from the words in keywords and paper titles for the rest.` : ""}</p>
      <div class="tiles">
        ${tile(r0(t.lead[0]) + "%", "have a faculty or group-leader post ten years on", `95% interval ${ci(t.lead)}, ${nf(t.lead[4])} people`)}
        ${tile(r0(t.company[0]) + "%", "work for a company ten years on", `95% interval ${ci(t.company)}; likely too low`)}
        ${tile(d.first ? yrs(d.first.median) : "–", "from the PhD to that first post, median", d.first ? `middle half ${d.first.q[0]}–${d.first.q[1]} years` : "")}
        ${tile(r0(d.postdoc[0]) + "%", "did a postdoc in the first ten years", d.pd_years ? `${yrs(d.pd_years.median)} in all, median; middle half ${d.pd_years.q[0]}–${d.pd_years.q[1]}` : "")}
        ${tile(r0(d.abroad.ever[0]) + "%", "worked in another country", ok(d.abroad.back) ? `${r0(d.abroad.back[0])}% of them were back ten years on` : "")}
      </div></section>
    <section><div class="cards two">
      ${card("Year by year after the PhD", "What people list for each year. The hollow part at the top is people with no job listed for that year.", legend() + years(d, NAME[k]) + yearTable(d))}
      ${card("How long to a post of one's own", `The share who have started a first faculty or group-leader post. The band is the 95% interval; the other fields are in grey.`, `<div class="cv" id="cvOne"></div>${curveTable()}`)}
      ${card("How many postdocs", `Postdoc or fixed-term research posts in the first ten years and before a faculty post, listed by ${nf(pn)} people with a job ten years on.`, bars(["None", "One", "Two", "Three", "Four or more"].map((l, i) => [l, P[i]]), pn, `Of those who got a faculty or group-leader post within ten years, ${r0(d.lead_postdoc[0])}% had done a postdoc (${ci(d.lead_postdoc)}).`))}
      ${card("Jobs outside universities and institutes", `${nf(d.outside.n)} people, ${r0(d.outside.share[0])}% of those who list a job, have their latest one outside. By the words in the job title, kinds with at least ${F.min_named} people:`, bars(W.map(([q, v]) => [WORK[q], v]), d.outside.n) + `<p class="fs">Employers: ${E.map(([q, v]) => `${EMP[q].toLowerCase()} ${nf(v)}`).join(", ")}.${d.companies.length ? ` Companies that at least ${F.min_named} people list at any time: ${d.companies.map(c => `${esc(c[0])} (${c[1]})`).join(", ")}.` : ""}</p>`)}
      ${phys ? inspireCard(k) : ""}
    </div></section>
    ${d.regions.length > 1 ? `<section><h2>By region of the PhD</h2><p class="sub">Regions with at least ${F.min_group} people who list a job ten years on; the number of people is in brackets. Elsewhere includes Switzerland, Norway, Latin America and Africa.</p><div class="cards two">
      ${card("Has a faculty or group-leader post", "Ten years after the PhD.", dots(R("lead"), { max: 100 }))}
      ${card("Works for a company", "Ten years after the PhD.", dots(R("company"), { max: 60 }))}
      ${card("Worked in another country", "At least one job outside the country of the PhD in the first ten years.", dots(R("ever"), { max: 100 }))}
      ${card("And came back", "Of those who worked abroad: back in the country of the PhD ten years on.", dots(R("back"), { max: 100 }))}</div></section>` : ""}
    ${k === "life" ? subCard() : ""}
    <section><h2>What the official figures say</h2><p class="sub">Plans on the day of the PhD, from a survey of everyone who finishes one in the United States. It does not depend on who keeps a record.</p>${official(k)}</section>`;
    curve($("cvOne"), k);
  }

  // ---- how good is it ---------------------------------------------------------------------------------------------------------------------
  function method() {
    const S = F.split, un = F.kept.unclear, I = F.inspire, rd = F.reads;
    const put = (id, v) => { const e = $(id); if (e) e.innerHTML = v; };
    const split = () => {   // the words against the PhD's own name, where both are known, side by side: they do better for experiment than for theory
      if (!S.agree || !ok(S.agree)) return "";
      const v = (a, b) => (S.table.find(r => r[0] === a && r[1] === b) || [0, 0, 0])[2], one = a => { const n = v(a, "theory") + v(a, "experiment"); return `${v(a, a)} of ${n}`; };
      return `Where both were known, the words agreed with the PhD's own name for ${r0(S.agree[0])}% of ${nf(S.agree[4])} people (${ci(S.agree)}): ${one("experiment")} experimenters, but only ${one("theory")} theorists. So some theorists sit among the experimenters, and the two fields probably differ more than the figures show.`;
    };
    put("mReads", `Mathematics ${nf(rd.maths)} of ${nf(F.frames.maths)}, computing ${nf(rd.computing)} of ${nf(F.frames.computing)}, physics ${nf(rd.physics)} of ${nf(F.frames.physics)}, life sciences ${nf(rd.life)} of ${nf(F.frames.life)}`);
    put("mKept", KEYS.map(k => `${LOWER[k]} ${nf(D[k].n)}`).join(", "));
    put("mSplit", `Of ${nf(F.kept.physics)} physics PhDs, ${nf(S.how.named || 0)} name theory or experiment themselves and ${nf(S.how.words || 0)} were placed by such words. ${nf(un)} could not be placed and are in neither field. ${split()}`);
    put("mInspire", `${nf(I.theory.n)} theorists (hep-th, hep-ph, gr-qc, hep-lat, math-ph or nucl-th) and ${nf(I.experiment.n)} experimenters (hep-ex, nucl-ex, instrumentation or accelerators)`);
    if (F.check) put("mCheck", `A second reading of ${nf(F.check.n)} randomly drawn jobs, without seeing the rule's answer, agreed with it on ${r0(F.check.agree[0])}% (${ci(F.check.agree)}); for faculty and group-leader posts, ${F.check.lead_ok} of the ${F.check.lead_n} the rule found were right and it missed ${F.check.lead_missed}. Of ${F.check.company_read} company jobs it found ${F.check.company_found}, another reason why the company shares are too low. The reading was done by Claude, not by a person.`);
  }

  // ---- choosing ---------------------------------------------------------------------------------------------------------------------------
  const TABS = [["all", "All five"], ...F.fields];
  let cur = null;
  function read() {   // which field the address asks for; #u=harvard and the places inside the life sciences part belong to that field
    const h = decodeURIComponent(location.hash.slice(1)), q = new URLSearchParams(h), f = q.get("f");
    if (f && TABS.some(t => t[0] === f)) return [f, ""];
    if (q.get("u")) return ["life", "eight"];
    const e = h && /^[\w-]+$/.test(h) ? $(h) : null;
    if (e && $("deep").contains(e)) return ["life", h];
    return [cur && e ? cur : "all", e ? h : ""];
  }
  function show(first) {
    const [k, at] = read();
    if (k !== cur) {
      cur = k;
      $("fieldSeg").querySelectorAll("a").forEach(a => { const me = a.dataset.k === k; me ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current"); });
      $("all").hidden = k !== "all"; $("one").hidden = k === "all"; $("deep").hidden = k !== "life";
      draw();
      if (!first && !at) { const top = $("fieldSeg").getBoundingClientRect().top; if (top < 0) $("fieldSeg").scrollIntoView({ block: "start" }); }
    }
    for (let e = at && $(at); e; e = e.parentElement) if (e.tagName === "DETAILS") e.open = true;   // a link into a fold opens it
    if (at && $(at)) setTimeout(() => $(at).scrollIntoView({ block: "start" }), first ? 60 : 0);
  }
  function draw() { if (cur === "all") all(); else one(cur); if (cur === "life" && window.LifePilot) LifePilot.draw(); }
  $("fieldSeg").innerHTML = TABS.map(([k, l]) => `<a href="#f=${k}" data-k="${k}">${l}</a>`).join("");
  window.CareerDots = dots;
  method(); show(true);
  addEventListener("hashchange", () => show());
  let rt, w0 = innerWidth; addEventListener("resize", () => { if (innerWidth === w0) return; w0 = innerWidth; clearTimeout(rt); rt = setTimeout(() => { const c = $("cvAll") || $("cvOne"); if (cur === "all") curve($("cvAll")); else curve($("cvOne"), cur); }, 150); });
  const again = () => { const open = [...document.querySelectorAll("#all details, #one details")].map(e => e.open); draw(); document.querySelectorAll("#all details, #one details").forEach((e, i) => { e.open = !!open[i]; }); };
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", again);
  Paint.redraw(again);
})();
