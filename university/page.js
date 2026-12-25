/* One page for every university, two side by side, or the table of all of them.
   Address: #<id> a profile, #<id>&vs=<id> a comparison, #sort=impact&dir=asc&r=eu&c=Spain&g=2&q=tech&p=2 the table. */
(function () {
  "use strict";
  const D = window.PROFILES, M = D.measures, N = D.unis.length, view = document.getElementById("view"), head = document.getElementById("head"), plain = head.innerHTML;
  const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  const U = D.unis.map((a, i) => ({ i, id: a[0], name: a[1], short: a[2], where: a[3], country: a[4], founded: a[5], raw: a[6], flag: a[7], memb: a[8], xy: a[9], near: a[10], abroad: a[11], hype: a[12], ret: a[13], rated: a[14], b: a[15], ed: a[0].split(":")[0], src: a[0].slice(a[0].indexOf(":") + 1) }));
  const BY = new Map(U.map(u => [u.id, u]));
  const K = Object.fromEntries(M.map((m, j) => [m[0], j]));
  const LOG = new Set(["research", "profile", "age", "retract"]), RANKED = new Set(["research", "impact", "profile", "age"]);
  /* Switzerland and Japan are regions of the world pool with no edition page of their own: their link opens the world map on that country. */
  const PAGE = { uk: "../universities/", eu: "../eu/", us: "../us/", ca: "../canada/", anz: "../anz/", ea: "../east-asia/", sa: "../south-asia/", me: "../middle-east/",
    ch: "../world/map.html#country=Switzerland", jp: "../world/map.html#country=Japan" };
  const THE = { uk: "the UK", eu: "the EU", us: "the US", ca: "Canada", anz: "Australia and New Zealand", ea: "East Asia", sa: "South and Southeast Asia", me: "the Middle East", ch: "Switzerland", jp: "Japan" };
  const BOX = [0, 1].flatMap(k => { const a = U.map(u => u.xy[k]); return [Math.min(...a), Math.max(...a)]; });  // the map's extent
  let S = null;  // window.SiteNav, once the shell is up
  const nf = (v, d = 0) => v.toLocaleString("en-GB", { minimumFractionDigits: d, maximumFractionDigits: d });
  const val = (j, v, unit = true) => v == null ? "–" : j === K.tuition ? `$${nf(v)}` : nf(v, M[j][3]) + (unit && M[j][2] === "%" ? "%" : "");
  const ord = n => `${nf(n)}${["th", "st", "nd", "rd"][n % 100 > 10 && n % 100 < 14 ? 0 : n % 10 < 4 ? n % 10 : 0]}`;

  // ---- each measure in the world and in each region, sorted once
  const sorted = {}, all = (j, ed) => sorted[`${j}|${ed || ""}`] || (sorted[`${j}|${ed || ""}`] = Float64Array.from(U.filter(u => (!ed || u.ed === ed) && u.raw[j] != null), u => u.raw[j]).sort());
  function below(a, v) { let lo = 0, hi = a.length; while (lo < hi) { const m = (lo + hi) >> 1; if (a[m] < v) lo = m + 1; else hi = m; } return lo; }
  function above(a, v) { let lo = 0, hi = a.length; while (lo < hi) { const m = (lo + hi) >> 1; if (a[m] <= v) lo = m + 1; else hi = m; } return a.length - lo; }
  const pct = (j, v, ed) => { const a = all(j, ed); return a.length < 2 ? 0 : 100 * below(a, v) / (a.length - 1); };
  const rank = (j, v, ed) => above(all(j, ed), v) + 1;
  const med = a => a.length ? a[a.length >> 1] : null;
  const share = p => `${p < 100 ? Math.min(99, Math.max(1, Math.round(p))) : 100}%`;
  const over = p => p >= 100 ? "the highest" : p <= 0 ? "none lower" : `over ${share(p)}`;   // "over 98%": higher than 98% of the universities
  const overOf = (p, where) => p >= 100 ? `the highest in ${where}` : p <= 0 ? `none lower in ${where}` : `over ${share(p)} of ${where}`;
  const est = (u, j) => (j === K.research && u.flag.includes("p")) || (j === K.impact && u.flag.includes("c")) ? "Estimated from OpenAlex: the Leiden Ranking does not cover it"
    : [K.ai, K.hands_on, K.stem, K.health, K.arts].includes(j) && u.flag.includes("f") ? "Estimated from its research: no open data on its graduates by subject"
      : j === K.tuition && u.flag.includes("t") ? "A typical fee for its country and sector, not its own figure" : "";

  // ---- the strip: how all universities spread over a measure, with this one marked
  const f = (j, v) => LOG.has(M[j][0]) ? Math.log10(v + (M[j][0] === "retract" ? .5 : 1)) : v;
  const shape = {};
  function spread(j) {
    if (shape[j]) return shape[j];
    const a = all(j), lo = f(j, a[Math.floor(a.length * .004)]), hi = f(j, a[Math.ceil(a.length * .996) - 1]), n = 44, h = new Array(n).fill(0);
    a.forEach(v => { h[Math.max(0, Math.min(n - 1, Math.floor((f(j, v) - lo) / (hi - lo) * n)))]++; });
    const top = [...h].sort((x, y) => y - x)[1] || 1, y = v => 34 - 30 * Math.min(1, v / top);
    return shape[j] = { lo, hi, path: `M0 34${h.map((v, i) => `L${i} ${y(v).toFixed(1)}L${i + 1} ${y(v).toFixed(1)}`).join("")}L${n} 34Z`, n };
  }
  const at = (j, v) => { const s = spread(j); return Math.max(1.5, Math.min(98.5, 100 * (f(j, v) - s.lo) / (s.hi - s.lo))); };
  function strip(j, us) {
    const s = spread(j), m = med(all(j, us[0].ed)), one = us.length === 1;
    return `<div class="strip" role="img" aria-label="${M[j][1]}: ${us.map(u => `${u.name} ${val(j, u.raw[j])}`).join("; ")}"><svg viewBox="0 0 ${s.n} 34" preserveAspectRatio="none" aria-hidden="true"><path d="${s.path}"/></svg>` +
      (one && m != null ? `<i class="med" style="left:${at(j, m)}%" title="Middle of ${THE[us[0].ed]}: ${val(j, m)}"></i>` : "") +
      us.map((u, k) => u.raw[j] == null ? "" : `<i class="dot${k ? " b" : ""}" style="left:${at(j, u.raw[j])}%" title="${S.esc(u.name)}: ${val(j, u.raw[j])}"></i>`).join("") + `</div>`;
  }

  const link = u => `#${u.id}`;
  const mini = u => `<a href="${link(u)}">${S.badge(u)}<span><b>${S.esc(u.name)}</b><small>${S.esc(place(u))}</small></span></a>`;
  const place = u => u.country === u.where || u.where.includes(u.country) ? u.where : `${u.where}, ${u.country}`;
  const say = (j, u) => { const v = u.raw[j]; if (v == null) return "No open figure"; if (!pct(j, v)) return "No university is lower"; return RANKED.has(M[j][0]) && rank(j, v) <= 100 ? `<b>${ord(rank(j, v))}</b> of ${nf(all(j).length)} worldwide` : `Higher than <b>${share(pct(j, v))}</b> of universities`; };
  const sayIn = (j, u) => { const v = u.raw[j]; return v == null ? "" : `${ord(rank(j, v, u.ed))} of ${nf(all(j, u.ed).length)} in ${THE[u.ed]}`; };

  // ================================================================ one university
  function profile(u, v) {
    const us = v ? [u, v] : [u], g = D.groups[u.memb[0]];
    document.title = v ? `${u.name} and ${v.name} compared` : `${u.name}: profile`;
    head.className = "one";
    head.innerHTML = v ? `<div class="kicker"><a href="#" style="color:inherit">University profiles</a> · side by side</div><h1>${S.esc(u.name)} and ${S.esc(v.name)}</h1>`
      : `<div class="kicker"><a href="#" style="color:inherit">University profiles</a> · ${S.REGIONS[u.ed]}</div><div class="who">${S.badge(u, true)}<h1>${S.esc(u.name)}</h1></div>
        <p class="lede">${S.esc(place(u))}${u.founded ? ` · founded in ${u.founded < 0 ? `${-u.founded} BC` : u.founded}` : ""}. Its profile fits the group “${g[0]}” (${g[1]}), with ${nf(g[2] - 1)} others.</p>${u.id === "uk:10003270" ? `<p class="notice"><b>This is Imperial's old logo, and only the old one. On purpose.</b> The new one, from 2024, is ugly in our opinion. <a href="../imperial/new-logo.html">What 350 survey answers, 8,140 signatures and seven models say about it</a>.</p>` : ""}`;
    head.insertAdjacentHTML("beforeend", `<div class="tags">${["measured", "modelled"].concat(us.some(x => x.rated.some(Boolean)) ? ["rated"] : []).map(k => S.kindTag(k)).join("")}<span class="tag">${S.ICON.edition}Edition ${S.EDITION}</span><button type="button" class="tag" data-cite>${S.ICON.cite}Cite and sources</button></div>
      <div class="acts"><button type="button" class="btn go" id="cmp">${v ? "Compare with another" : "Compare with…"}</button>${v ? `<a class="btn" href="${link(u)}">Only ${S.esc(u.short || u.name)}</a><a class="btn" href="${link(v)}">Only ${S.esc(v.short || v.name)}</a>` : `<a class="btn" href="../world/atlas.html#m=umap&c=group&u=${encodeURIComponent(u.id)}">Show on the map</a>`}<button type="button" class="btn" data-find>Find another</button><a class="btn" href="#">All universities</a></div>`);
    const tile = (j, unit) => `<div class="t"><b>${val(j, u.raw[j])}${unit && u.raw[j] != null ? ` <small>${unit}</small>` : ""}${est(u, j) ? `<span class="est" style="margin-left:8px" title="${est(u, j)}">est.</span>` : ""}</b><span>${M[j][1]}</span><span>${say(j, u)}</span>${u.raw[j] == null || !RANKED.has(M[j][0]) ? "" : `<span>${sayIn(j, u)}</span>`}</div>`;
    const row = j => v
      ? `<div class="mr"><span class="k">${M[j][1]}<small>${unit(j)}</small></span>${strip(j, us)}${us.map(x => `<span class="v">${tagEst(x, j)}${val(j, x.raw[j])}<small>${x.raw[j] == null ? "no open figure" : over(pct(j, x.raw[j]))}</small></span>`).join("")}</div>`
      : `<div class="mr"><span class="k" title="${M[j][4]}">${M[j][1]}<small>${unit(j)}</small></span>${strip(j, us)}<span class="v">${tagEst(u, j)}${val(j, u.raw[j])}</span><span class="p">${u.raw[j] == null ? "No open figure" : `${overOf(pct(j, u.raw[j]), "the world")}, ${overOf(pct(j, u.raw[j], u.ed), THE[u.ed]).replace(/^over /, pct(j, u.raw[j]) > 0 && pct(j, u.raw[j]) < 100 ? "" : "over ")}`}</span></div>`;
    const unit = j => ({ research: "papers, 2021–2024", impact: "in the world's top 10%", profile: "Wikipedia languages", ai: "0 to 1", hands_on: "of its graduates' work", age: "years", women: "of graduates", stem: "of graduates", health: "of graduates", arts: "of graduates", retract: "per 10,000 papers", tuition: "US$ a year, home student" })[M[j][0]];
    const tagEst = (x, j) => est(x, j) ? `<span class="est" title="${est(x, j)}">est.</span>` : "";
    const any = us.some(x => M.some((_, j) => est(x, j)));
    view.innerHTML = (v ? "" : `<div class="four">${tile(K.research, "papers")}${tile(K.impact)}${tile(K.profile, "languages")}${tile(K.ai)}</div>`) +
      `<section><h2>Measure by measure</h2><p class="sub">The shape in the background is all ${nf(N)} universities.${v ? ` The dot is ${S.esc(u.short || u.name)}, the diamond ${S.esc(v.short || v.name)}; “over 80%” means higher than 80% of universities.` : ` The dot is ${S.esc(u.short || u.name)}; the upright line is the middle university in ${THE[u.ed]}. Higher is not always better: most of these describe a university rather than grade it.`}</p>
        <div class="panel ms${v ? " duo" : ""}">${v ? `<div class="mr h"><span></span><span class="strip" style="height:auto"></span><span class="v"><i class="dot"></i>${S.esc(u.short || u.name)}</span><span class="v"><i class="dot b"></i>${S.esc(v.short || v.name)}</span></div>` : ""}${M.map((_, j) => row(j)).join("")}</div>
        ${any ? `<p class="note"><span class="est">est.</span> marks an estimate; hold the pointer over it to see from what. <a href="../methods/#gaps">How gaps are filled</a></p>` : ""}</section>` +
      where(us) + (v ? "" : retracted(u)) + rated(us) + (v ? "" : further(u));
    drawMini(us); credit(us);
    document.getElementById("cmp").onclick = () => pickOther(u);
  }

  // ---- where it sits, and what is most like it
  function where(us) {
    const u = us[0], list = us.length > 1 ? us : [...u.near.map(i => U[i]), ...(u.abroad >= 0 && !u.near.includes(u.abroad) ? [U[u.abroad]] : [])];
    const fame = u.hype == null ? "" : `<p class="note"><b>Fame against its look-alikes:</b> ${Math.abs(u.hype) < .25 ? "about as well known as" : u.hype > 0 ? "better known than" : "less well known than"} the 15 universities most like it in research and subjects.</p>`;
    return `<section><h2>${us.length > 1 ? "Where they sit" : "Where it sits, and its nearest matches"}</h2><div class="place"><div class="panel"><canvas id="mini" role="img" aria-label="Map of all universities with ${us.map(x => S.esc(x.name)).join(" and ")} marked"></canvas></div>
      <div class="panel"><p class="sub" style="margin:0">${us.length > 1 ? "On the map of all universities, near means alike in eleven measures." : `The universities closest to ${S.esc(u.short || u.name)} in all eleven measures${list.length > 3 ? ", the last one from another region" : ""}.`}</p><ul class="near">${list.map(x => `<li>${mini(x)}</li>`).join("")}</ul>${us.length > 1 ? "" : fame}</div></div></section>`;
  }
  // where the logos come from, under the page
  async function credit(us) {
    const box = document.getElementById("logocredit"); if (!box) return; box.textContent = "";
    if (!us.some(u => S.logo(u.id) || S.logo(u.id, "w"))) return;
    credit.rows = credit.rows || fetch(S.at("assets/logos/credits.csv")).then(r => r.text()).then(t => t.split(/\r?\n/).slice(1).map(l => [...l.matchAll(/("(?:[^"]|"")*"|[^,]*)(?:,|$)/g)].map(m => m[1].replace(/^"|"$/g, "").replace(/""/g, '"'))));
    const rows = await credit.rows.catch(() => []), mine = us.flatMap(u => rows.filter(r => r[0].split(" ").includes(u.id)));
    box.innerHTML = mine.map(r => `<b>Logo${us.length > 1 ? ` of ${S.esc(r[1])}` : ""}.</b> <a href="${S.esc(r[4])}">${S.esc(r[3])}</a>${r[5] ? ` by ${S.esc(r[5])}` : ""}, ${r[7] ? `<a href="${S.esc(r[7])}">${S.esc(r[6])}</a>` : S.esc(r[6])}, from Wikimedia Commons${r[8] ? `; ${S.esc(r[8])}` : ""}.`).join(" ") + (mine.length ? ` It ${mine.length > 1 ? "and the other belong to their universities" : "belongs to the university"} and is shown only to tell universities apart. No university has any part in this site.` : "");
  }

  function drawMini(us) {
    const cv = document.getElementById("mini");
    if (!cv) return;
    const W = cv.clientWidth || 520, H = Math.round(Math.min(W * .74, 440)), r = devicePixelRatio || 1, g = cv.getContext("2d");
    cv.width = W * r; cv.height = H * r; cv.style.height = `${H}px`; g.scale(r, r);
    const [x0, x1, y0, y1] = BOX, k = Math.min((W - 24) / (x1 - x0), (H - 24) / (y1 - y0)), X = u => W / 2 + (u.xy[0] - (x0 + x1) / 2) * k, Y = u => H / 2 - (u.xy[1] - (y0 + y1) / 2) * k;
    g.fillStyle = css("--ink-3"); g.globalAlpha = Paint.on ? .4 : .3; U.forEach(u => { g.beginPath(); g.arc(X(u), Y(u), Paint.size(1.5), 0, 7); g.fill(); }); g.globalAlpha = 1;
    const u = us[0], near = us.length > 1 ? [] : [...new Set([...u.near, u.abroad].filter(i => i >= 0))].map(i => U[i]);
    g.strokeStyle = css("--ink-2"); g.lineWidth = 1; near.forEach(n => { g.beginPath(); g.moveTo(X(u), Y(u)); g.lineTo(X(n), Y(n)); g.stroke(); });
    const close = us[1] && Math.hypot(X(us[1]) - X(u), Y(us[1]) - Y(u)) < 14 ? Paint.size(7) : 0;  // two that almost coincide stand side by side
    const mark = (p, col, r, shape = 0, dx = 0) => { Paint.trace(g, shape, X(p) + dx, Y(p), Paint.size(r), true); g.fillStyle = col; g.strokeStyle = css(Paint.on ? "--ink" : "--card"); g.lineWidth = 2; g.fill(); g.stroke(); };
    near.forEach(n => mark(n, css("--ink-2"), 4.5)); if (us[1]) mark(us[1], css("--gold"), 7.5, 3, close); mark(u, css("--link"), 7.5, 0, -close);  // the second is a diamond, as on the strips
    // names: the marked ones first, each on the side where it does not run into another
    g.font = `650 12.5px ${css("--font")}`; g.textBaseline = "middle"; g.lineJoin = "round"; const at = p => X(p) + (p === us[1] ? close : p === u ? -close : 0), marks = [...us, ...near].map(p => [at(p) - 6, Y(p) - 6, at(p) + 6, Y(p) + 6]), boxes = [];  // no name on top of a mark, if there is any other place
    [...us, ...near].forEach(p => {
      const t = p.short || p.name, w = g.measureText(t).width, x = at(p), y = Y(p), [dx, dy] = Paint.on ? [17, 24] : [14, 18];
      const spots = [1, 1.7].flatMap(m => [[x + dx, y], [x - dx - w, y], [x - w / 2, y - dy * m], [x - w / 2, y + dy * m], [x + dx, y - dy * m], [x - dx - w, y - dy * m], [x + dx, y + dy * m], [x - dx - w, y + dy * m]]);
      const free = others => spots.find(([bx, by]) => bx >= 2 && bx + w <= W - 2 && by >= 10 && by <= H - 10 && !others.some(q => bx < q[2] + 2 && q[0] < bx + w + 2 && by - 8 < q[3] && q[1] < by + 8));
      const spot = free([...marks, ...boxes]) || (us.includes(p) && free(boxes));
      if (!spot) return;
      const [bx, by] = spot; boxes.push([bx, by - 8, bx + w, by + 8]); g.strokeStyle = css("--card"); g.lineWidth = 4; g.strokeText(t, bx, by); g.fillStyle = css("--ink"); g.fillText(t, bx, by);
    });
    cv.onclick = () => { location.href = `../world/atlas.html#m=umap&c=group&u=${encodeURIComponent(u.id)}`; }; cv.style.cursor = "pointer"; cv.title = "Open in the atlas";
  }

  // ---- retractions
  const WHY = ["Plagiarism and duplication", "Paper mills and fake peer review", "Fake or unreliable data and images", "Ethics, consent and authorship", "Honest error"];
  function retracted(u) {
    const [papers, n, lo, hi, known, ...why] = u.ret, r = u.raw[K.retract], top = Math.max(...why, 1);
    if (papers < 500) return `<section><h2>Retracted papers</h2><p class="sub">${papers ? `Only ${nf(papers)} papers from 2015–2024` : "No papers found from 2015–2024"}: too few for a fair rate.</p></section>`;
    return `<section><h2>Retracted papers</h2><div class="panel"><p style="margin:0"><b>${nf(n)}</b> of ${nf(papers)} papers from 2015–2024 ${n === 1 ? "has" : "have"} been retracted. Allowing for chance, that is <b>${nf(r, 1)}</b> per 10,000 (likely between ${nf(lo, 1)} and ${nf(hi, 1)}), higher than ${share(pct(K.retract, r))} of universities.</p>
      ${known ? `<p class="note">Reasons given for the ${nf(known)} listed by Retraction Watch; a paper can have several.</p><div class="bars" style="--c:var(--link)">${why.map((c, i) => `<div><span>${WHY[i]}</span><i style="width:${100 * c / top}%"></i><b>${c}</b></div>`).join("")}</div>` : ""}
      <p class="note">A retraction names a paper, not a guilty university. <a href="../retractions/#u=${encodeURIComponent(u.id)}">Compare in the retraction index</a></p></div></section>`;
  }

  // ---- Claude's ratings, subject by subject
  function rated(us) {
    // first every brilliance score on one page, students and researchers side by side; then each subject with its strongest aspects
    const one = field => { const L = D.subjects.map((s, k) => [s, k]).filter(([s, k]) => !!s.field === field && us.some(x => x.rated[k])); if (!L.length) return "";
      const rows = L.sort((a, b) => Math.max(...us.map(x => (x.rated[b[1]] || [0, 0])[1])) - Math.max(...us.map(x => (x.rated[a[1]] || [0, 0])[1]))).map(([s, k]) => `<a class="row" href="../students/${s.key}/#${field ? "p" : "u"}=${us.find(x => x.rated[k]).rated[k][0]}"><span>${s.name}</span><span class="tr">${us.map(x => x.rated[k] ? `<i style="width:${x.rated[k][1]}%;background:var(--${us.length > 1 ? (x === us[0] ? "link" : "gold") : "k-rated"})"></i>` : "").join("")}</span><b>${us.map(x => x.rated[k] ? Math.round(x.rated[k][1]) : "–").join(" · ")}</b></a>`).join("");
      return `<div class="panel"><h3>${field ? "Its researchers" : "Its students"}</h3><p class="sub" style="margin:0">Technical brilliance out of 100${us.length > 1 ? `: ${us.map(x => S.esc(x.short || x.name)).join(" · ")}` : ""}</p><div class="brows">${rows}</div></div>`; };
    const cards = D.subjects.map((s, k) => {
      const xs = us.filter(x => x.rated[k]);
      if (!xs.length) return "";
      return `<div class="panel"><h3>${s.name}</h3><p class="sub" style="margin:0">${s.field ? "Its researchers" : "Its students"}, out of 100, among ${s.n} ${s.field ? "places" : "universities"}</p>${xs.map(x => { const [slug, br, top] = x.rated[k];
        return `${us.length > 1 ? `<p class="note" style="margin-top:12px"><b>${S.esc(x.short || x.name)}</b></p>` : ""}<div class="bars" style="--c:var(--k-rated)"><div><span>${s.aspects[0]}</span><i style="width:${br}%"></i><b>${Math.round(br)}</b></div>${top.map(([j, m]) => `<div><span>${s.aspects[j]}</span><i style="width:${m}%"></i><b>${Math.round(m)}</b></div>`).join("")}</div>`; }).join("")}
        <p class="note"><a href="../students/${s.key}/#${s.field ? "p" : "u"}=${xs[0].rated[k][0]}${xs[1] ? `&v=${xs[1].rated[k][0]}` : ""}">All aspects, checked against ${s.field ? "papers" : "facts"} →</a></p></div>`;
    }).join("");
    return cards && `<section><h2>How Claude rates its people ${S.kindTag("rated")}</h2><p class="sub">Nine student subjects and seventeen research fields, where we have them. These are a language model's impressions, not measurements.</p><div class="rated two">${one(false)}${one(true)}</div><details class="more-rated"><summary>The three strongest aspects in each subject</summary><div class="rated">${cards}</div></details></section>`;
  }

  function further(u) {
    const more = { "uk:10003270": ["../imperial/", "Every Imperial programme"], "uk:10007774": ["../oxford/", "Every Oxford course"], "uk:10007788": ["../cambridge/", "Every Cambridge course"] }[u.id];
    return `<section><h2>Go further</h2><div class="acts" style="margin-top:8px">${more ? `<a class="btn" href="${more[0]}">${more[1]}</a>` : ""}<a class="btn" href="${PAGE[u.ed]}#x=ai&y=fame&p=${encodeURIComponent(u.src)}">On the map of ${THE[u.ed]}</a><a class="btn" href="../universities/number-one.html#u=${encodeURIComponent(u.id)}&e=world">Make it the world's #1</a><a class="btn" href="../world/atlas.html#m=bonsai&c=group&u=${encodeURIComponent(u.id)}">On the Bonsai tree</a></div></section>`;
  }

  function pickOther(u) {  // the search box, but its answer goes next to this university
    S.find("", w => { location.hash = `${u.id}&vs=${w}`; });
  }

  // ================================================================ the table of all of them
  const T = { sort: "research", dir: "desc", r: "", c: "", g: "", q: "", p: 1 }, PER = 50;
  const COLS = ["research", "impact", "profile", "ai", "retract", "tuition"];
  const fold = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const text = U.map(u => fold(`${u.name} ${u.short} ${u.where} ${u.country}`));
  function table(keep) {
    document.title = "University profiles: 3,424 universities, measure by measure";
    if (!keep) {
      head.className = ""; head.innerHTML = plain;
      const lede = head.querySelector(".lede"); lede.insertAdjacentHTML("afterend", `<div class="tags">${S.kindTag("measured")}${S.kindTag("modelled")}<span class="tag">${S.ICON.place}3,424 universities, eight regions</span><span class="tag">${S.ICON.edition}Edition ${S.EDITION}</span><a class="tag" href="https://github.com/sthsci/cooked-whatif/blob/main/world/data/world.csv">${S.ICON.data}Open data (CSV)</a><button type="button" class="tag" data-cite>${S.ICON.cite}Cite and sources</button></div>`);
      view.innerHTML = `<div class="ctl"><label>Search<input type="search" id="q" placeholder="Name or place" value=""></label>
        <label>Region<select id="r"><option value="">All ten regions</option>${Object.entries(S.REGIONS).map(([k, n]) => `<option value="${k}">${n}</option>`).join("")}</select></label>
        <label>Country<select id="c"></select></label>
        <label>Profile group<select id="g"><option value="">All seven groups</option>${D.groups.map((g, i) => `<option value="${i}">${g[0]}</option>`).join("")}</select></label>
        <label>Sort by<select id="s">${M.map(m => `<option value="${m[0]}">${m[1]}</option>`).join("")}</select></label></div>
        <div class="tw"><table class="all"><thead></thead><tbody></tbody></table></div><div class="pager"></div><p class="note" id="what"></p>`;
      const on = (id, key) => { const e = document.getElementById(id); e.addEventListener(id === "q" ? "input" : "change", () => { T[key] = e.value; if (key === "r") T.c = ""; if (key === "sort") T.dir = "desc"; T.p = 1; write(); table(true); }); };
      on("q", "q"); on("r", "r"); on("c", "c"); on("g", "g"); on("s", "sort");
    }
    const $ = id => document.getElementById(id), j = K[T.sort], q = fold(T.q.trim()).split(/\s+/).filter(Boolean);
    const countries = [...new Set(U.filter(u => !T.r || u.ed === T.r).map(u => u.country))].sort();
    $("c").innerHTML = `<option value="">${countries.length === 1 ? countries[0] : `All ${countries.length} countries`}</option>` + (countries.length > 1 ? countries.map(c => `<option${c === T.c ? " selected" : ""}>${S.esc(c)}</option>`).join("") : "");
    if (document.activeElement !== $("q")) $("q").value = T.q; $("r").value = T.r; $("g").value = T.g; $("s").value = T.sort;
    const rows = U.filter(u => (!T.r || u.ed === T.r) && (!T.c || u.country === T.c) && (T.g === "" || u.memb[0] === +T.g) && q.every(w => text[u.i].includes(w)));
    const d = T.dir === "asc" ? 1 : -1; rows.sort((a, b) => (a.raw[j] == null) - (b.raw[j] == null) || d * (a.raw[j] - b.raw[j]) || a.name.localeCompare(b.name));
    const pages = Math.max(1, Math.ceil(rows.length / PER)); T.p = Math.max(1, Math.min(pages, T.p));
    const cols = COLS.includes(T.sort) ? COLS : [...COLS.slice(0, 5), T.sort], from = (T.p - 1) * PER;
    view.querySelector("thead").innerHTML = `<tr><th class="l"><span>#</span></th><th class="l"><span>University</span></th>${cols.map(k => `<th${k === T.sort ? ` aria-sort="${T.dir === "asc" ? "ascending" : "descending"}"` : ""}><button type="button" data-s="${k}" title="${M[K[k]][4]}">${M[K[k]][1]}${k === T.sort ? (T.dir === "asc" ? " ↑" : " ↓") : ""}</button></th>`).join("")}</tr>`;
    let rk = 0, prev = NaN;
    const ranks = rows.map((u, i) => { if (u.raw[j] !== prev) { rk = i + 1; prev = u.raw[j]; } return u.raw[j] == null ? "–" : nf(rk); });  // equal values share a rank
    view.querySelector("tbody").innerHTML = rows.slice(from, from + PER).map((u, i) => `<tr><td class="rk">${ranks[from + i]}</td><td class="l"><a class="u" href="${link(u)}">${S.badge(u)}<span><span>${S.esc(u.name)}</span><small>${S.esc(place(u))}</small></span></a></td>${cols.map(k => { const z = K[k], w = u.raw[z]; return `<td class="${k === T.sort ? "on" : ""}${w == null ? " na" : ""}">${est(u, z) ? `<span class="est" title="${est(u, z)}">est.</span>` : ""}${val(z, w)}</td>`; }).join("")}</tr>`).join("") || `<tr><td class="l" colspan="8">No university fits. <button type="button" class="tag" id="clear">Clear the filters</button></td></tr>`;
    view.querySelector(".pager").innerHTML = `<button type="button" data-p="-1"${T.p === 1 ? " disabled" : ""}>← Previous</button><span>${rows.length ? `${nf(from + 1)}–${nf(Math.min(rows.length, from + PER))} of ${nf(rows.length)}` : "0"}</span><button type="button" data-p="1"${T.p === pages ? " disabled" : ""}>Next →</button>`;
    $("what").innerHTML = `<b>${M[j][1]}.</b> ${M[j][4]}. The rank only says who has more of it, not who is better. ${rows.some(u => est(u, j)) ? "“est.” marks an estimate. " : ""}Japan, Switzerland, Norway, Russia, Latin America and most of Africa are not in the regional editions yet.`;
    const cl = $("clear"); if (cl) cl.onclick = () => { Object.assign(T, { r: "", c: "", g: "", q: "", p: 1 }); $("q").value = ""; write(); table(true); };
  }
  view.addEventListener("click", e => {
    const s = e.target.closest("[data-s]"), p = e.target.closest("[data-p]");
    if (s) { if (T.sort === s.dataset.s) T.dir = T.dir === "desc" ? "asc" : "desc"; else { T.sort = s.dataset.s; T.dir = "desc"; } T.p = 1; write(); table(true); }
    if (p) { T.p += +p.dataset.p; write(); table(true); view.scrollIntoView({ block: "start" }); }
  });
  function write() {
    const q = new URLSearchParams(); if (T.sort !== "research" || T.dir !== "desc") q.set("sort", T.sort); if (T.dir !== "desc") q.set("dir", T.dir);
    ["r", "c", "g", "q"].forEach(k => { if (T[k] !== "") q.set(k, T[k]); }); if (T.p > 1) q.set("p", T.p);
    history.replaceState(null, "", q.toString() ? "#" + q : location.pathname + location.search);
  }

  function route(first) {
    const h = decodeURIComponent(location.hash.slice(1)), [id, ...rest] = h.split("&"), u = BY.get(id);
    if (u) { const q = new URLSearchParams(rest.join("&")), v = BY.get(q.get("vs")); profile(u, v && v !== u ? v : null); if (!first) scrollTo(0, 0); return; }
    const q = new URLSearchParams(location.hash.slice(1));
    Object.assign(T, { sort: q.get("sort") in K ? q.get("sort") : "research", dir: q.get("dir") === "asc" ? "asc" : "desc", r: q.get("r") in S.REGIONS ? q.get("r") : "", c: q.get("c") || "", g: D.groups[q.get("g")] ? q.get("g") : "", q: q.get("q") || "", p: +q.get("p") || 1 });
    table(false); if (!first) scrollTo(0, 0);
  }
  const start = () => { S = window.SiteNav; route(true); };
  if (document.querySelector(".site-head")) start(); else document.addEventListener("sitenav", start);
  addEventListener("hashchange", () => route(false));
  let w = innerWidth, cur; addEventListener("resize", () => { if (innerWidth === w) return; w = innerWidth; clearTimeout(cur); cur = setTimeout(() => { const [id, ...r] = decodeURIComponent(location.hash.slice(1)).split("&"), u = BY.get(id); if (u) { const v = BY.get(new URLSearchParams(r.join("&")).get("vs")); drawMini(v ? [u, v] : [u]); } }, 150); });
  const again = () => { if (BY.get(decodeURIComponent(location.hash.slice(1)).split("&")[0])) route(true); };  // the table needs no redrawing: its colours are all variables
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", again); Paint.redraw(again);
})();
