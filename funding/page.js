/* The research funding page. Data: window.FUNDING (funding/scripts/build.py). */
(function () {
  "use strict";
  const { unis, funders: F, places: P } = window.FUNDING, { esc, regCol, pic } = window.Kit, $ = s => document.querySelector(s);
  const nf = n => n.toLocaleString("en-GB"), U = unis.map(([id, n, s, c, e], i) => ({ i, id, n, s: s || n, c, e })), by = id => F.find(f => f.id === id), FEW = 25;
  // amounts are kept in thousands
  const num = v => v >= 99.5 ? nf(Math.round(v)) : v >= 9.95 ? v.toFixed(1).replace(/\.0$/, "") : v.toFixed(1);
  const money = (cur, k) => !k ? "–" : cur + (k >= 1e6 && !["£", "€"].includes(cur) || k >= 1e7 ? num(k / 1e6) + "bn" : k >= 1e3 ? num(k / 1e3) + "m" : k >= 100 ? (k / 1e3).toFixed(1) + "m" : nf(k) + "k");
  const col = e => e ? regCol(e) : "var(--ink-3)", tag = e => e ? pic(e, regCol(e)) : "", th = n => n + (n % 100 > 10 && n % 100 < 14 ? "th" : ["th", "st", "nd", "rd"][n % 10] || "th");
  const named = u => u.id ? `<a href="../university/#${esc(u.id)}">${esc(u.n)}</a>` : esc(u.n);
  const src = f => `<a href="${esc(f.src[1])}">${esc(f.src[0])}</a>${f.src[2] ? ` (${esc(f.src[2])})` : ""}`;

  /* ---- ranks: w, which years; m, by money or by grants. Equal figures share a rank */
  const val = (r, w, m) => r[1 + 2 * w + (m ? 1 : 0)], has = (f, w) => !!f.cur && f.rows.some(r => val(r, w, true) > 0);
  function ranked(f, w, m) {
    const R = f.rows.filter(r => val(r, w, m) > 0).sort((a, b) => val(b, w, m) - val(a, w, m) || val(b, w, !m) - val(a, w, !m) || a[0] - b[0]); let was = -1, k = 0;
    return R.map((r, i) => { const v = val(r, w, m); if (v !== was) { k = i + 1; was = v; } return { r, u: U[r[0]], k, n: val(r, w, false), a: val(r, w, true), v }; });
  }
  const usual = f => f.d, Cap = t => t[0].toUpperCase() + t.slice(1);

  /* ---- three groups: p public funders, c charities, b companies. Address: #f=epsrc&w=2&by=n&c=wellcome&cw=1&cby=n&co=pfizer&u=uk:10003270; the names of the sections work too */
  const G = ["p", "c", "b"], fresh = () => ({ f: null, w: 0, m: true, all: false, q: "" }), st = { p: fresh(), c: fresh(), b: fresh(), pk: "n", u: null };
  const KEYS = { p: ["f", "w", "by"], c: ["c", "cw", "cby"], b: ["co", "cow", "coby"] }, START = { p: "erc", c: "wellcome", b: "us-companies" }, TITLE = { p: "Public funders", c: "Charities, foundations and academies", b: "Companies" };
  const pickF = (g, id) => { const s = st[g], f = by(id); s.f = f && f.g === g ? f : by(START[g]); s.w = usual(s.f); s.m = has(s.f, s.w); s.all = false; };
  function read() {
    const q = new URLSearchParams(location.hash.slice(1));
    for (const g of G) { const [f, w, b] = KEYS[g], s = st[g]; pickF(g, q.get(f)); if (q.has(w) && s.f.wins[+q.get(w)]) s.w = +q.get(w); if (q.get(b) === "n") s.m = false; }
    st.u = U.find(u => u.id && u.id === q.get("u")) || U.find(u => u.n === "Imperial College London") || U[0];
  }
  function write() {
    const q = new URLSearchParams();
    for (const g of G) { const [f, w, b] = KEYS[g], s = st[g]; if (s.f.id !== START[g]) q.set(f, s.f.id); if (s.w !== usual(s.f)) q.set(w, s.w); if (!s.m && has(s.f, s.w)) q.set(b, "n"); }
    if (st.u.id) q.set("u", st.u.id); history.replaceState(null, "", "#" + q);
  }

  /* ---- a board: the funders of one group, and the ranking of the one chosen */
  function frame(g) {
    const box = $("#b" + g), fs = F.filter(f => f.g === g), where = [...new Set(fs.map(f => f.place))].sort((a, b) => a.localeCompare(b, "en"));
    const chips = p => fs.filter(f => f.place === p).sort((a, b) => b.sum - a.sum).map(f => `<button type="button" data-f="${f.id}">${esc(f.chip)}</button>`).join("");
    // a long list of funders is opened one place at a time
    box.innerHTML = (fs.length > 40 ? `<div class="pick"><span>Place</span><div class="chips" role="group" aria-label="Place">${where.map(p => `<button type="button" data-pl="${esc(p)}">${esc(p)} <small>${fs.filter(f => f.place === p).length}</small></button>`).join("")}</div>
      <span>Funder</span>${where.map(p => `<div class="chips" role="group" aria-label="Funders: ${esc(p)}" data-in="${esc(p)}" hidden>${chips(p)}</div>`).join("")}</div>`
      : `<div class="pick">${where.map(p => `<span>${esc(p)}</span><div class="chips" role="group" aria-label="Funders: ${esc(p)}">${chips(p)}</div>`).join("")}</div>`) + `
      <h3 class="fh"></h3><p class="about"></p><p class="about care"></p>
      <div class="bar"><span class="seg yr" role="group" aria-label="Years"></span><span class="seg by" role="group" aria-label="Rank by"></span><label>Find in this list<input type="search" class="q" placeholder="name or place" autocomplete="off"></label></div>
      <div class="scroll"><table class="ft"></table></div><p class="hint"></p>`;
    box.onclick = e => {
      const b = e.target.closest("button"), s = st[g]; if (!b) return;
      const id = b.dataset.f || b.dataset.pl && box.querySelector(`[data-in="${b.dataset.pl}"] [data-f]`).dataset.f;
      if (id) { pickF(g, id); s.q = box.querySelector(".q").value = ""; } else if (b.dataset.w) { s.w = +b.dataset.w; if (!has(s.f, s.w)) s.m = false; } else if (b.dataset.m) s.m = b.dataset.m === "1"; else if (b.dataset.all) s.all = !s.all; else return;
      board(g); write();
    };
    box.querySelector(".q").oninput = e => { st[g].q = e.target.value; list(g); };
  }
  function board(g) {
    const box = $("#b" + g), { f, w, m } = st[g], cash = has(f, w);
    box.querySelectorAll("[data-f]").forEach(b => b.setAttribute("aria-pressed", b.dataset.f === f.id));
    box.querySelectorAll("[data-pl]").forEach(b => b.setAttribute("aria-pressed", b.dataset.pl === f.place)); box.querySelectorAll("[data-in]").forEach(d => { d.hidden = d.dataset.in !== f.place; });
    box.querySelector(".fh").innerHTML = `${esc(f.chip === f.name ? f.name : f.chip)}${f.chip === f.name ? "" : ` <small>${esc(f.name)}</small>`}`;
    const [what, care] = box.querySelectorAll(".about"); what.innerHTML = `${esc(f.what)} Source: ${src(f)}.`; care.textContent = f.note; care.hidden = !f.note;
    box.querySelector(".yr").innerHTML = f.wins.map((y, i) => `<button type="button" data-w="${i}" aria-pressed="${i === w}">${esc(y)}</button>`).join("");
    box.querySelector(".by").innerHTML = (cash ? [["1", "Money"]] : []).concat(f.noun ? [["0", Cap(f.noun)]] : []).map(([k, t]) => `<button type="button" data-m="${k}" aria-pressed="${(k === "1") === m}">${esc(t)}</button>`).join("");
    list(g);
  }
  function list(g) {
    const box = $("#b" + g), { f, w, m, all, q } = st[g], cash = has(f, w), R = ranked(f, w, m), t = f.all[w], top = R.length ? R[0].v : 1, mixed = new Set(R.map(d => d.u.c)).size > 1, s = q.trim().toLowerCase();
    const hit = s ? R.filter(d => `${d.u.n} ${d.u.s} ${d.u.c}`.toLowerCase().includes(s)) : R, show = s ? hit.slice(0, 200) : all ? R : R.slice(0, FEW), whole = t && t[m ? 1 : 0], pc = v => { const x = v / whole * 100; return x >= 9.95 ? x.toFixed(0) : x >= .05 ? x.toFixed(1) : "<0.1"; };
    box.querySelector("table").innerHTML = `<thead><tr><th scope="col">University</th>${mixed ? `<th scope="col" class="pc">Place</th>` : ""}${f.noun ? `<th scope="col" class="n">${esc(Cap(f.noun))}</th>` : ""}${cash ? `<th scope="col" class="n">Money</th>` : ""}${whole ? `<th scope="col" class="n pc">Share of all</th>` : ""}<th class="b" aria-hidden="true"></th></tr></thead><tbody>` +
      show.map(d => `<tr><th scope="row"><span class="r">${d.k}</span>${mixed ? tag(d.u.e) : ""}${named(d.u)}</th>${mixed ? `<td class="p pc">${esc(d.u.c)}</td>` : ""}${f.noun ? `<td class="n">${m ? nf(d.n) : `<b>${nf(d.n)}</b>`}</td>` : ""}${cash ? `<td class="n">${m ? `<b>${money(f.cur, d.a)}</b>` : money(f.cur, d.a)}</td>` : ""}${whole ? `<td class="n pc">${pc(d.v)}%</td>` : ""}<td class="b" aria-hidden="true" style="--a:${col(d.u.e)}"><i style="width:${Math.max(0, d.v / top * 100).toFixed(1)}%"></i></td></tr>`).join("") + "</tbody>";
    const inn = whole ? R.reduce((x, d) => x + d.v, 0) / whole : 0;
    box.querySelector(".hint").innerHTML = (s ? `${nf(hit.length)} of ${nf(R.length)} universities match. ` : R.length > FEW ? `<button type="button" class="btn" data-all="1">${all ? `Show the first ${FEW}` : `Show all ${nf(R.length)}`}</button> ` : "") +
      (whole ? `${inn > .985 ? "Nearly all" : Math.round(inn * 100) + "%"} of ${m ? `the ${money(f.cur, whole)}` : `the ${nf(whole)} ${esc(f.noun)}`} went to the universities ranked here; any rest went to institutes, hospitals, companies and others. ` : "") + (mixed ? "Bars have the colour of the region. " : "") + `<a href="data/funding.csv" download>Download every funder, by year (CSV, 8.9 MB)</a>`;
  }

  /* ---- ERC grants by host country */
  const KIND = { n: ["Grants", d => d.n, d => nf(d.n)], per: ["Per million people", d => d.per, d => d.per.toFixed(d.per < 9.95 ? 1 : 0)], a: ["Money", d => d.a, d => money("€", d.a)] };
  function places() {
    const D = P.map(([c, n, a, pop, e]) => ({ c, n, a, per: pop ? n / pop * 1e6 : 0, e })), [, v] = KIND[st.pk], R = D.sort((a, b) => v(b) - v(a)), top = v(R[0]), all = D.reduce((t, d) => t + d.n, 0);
    $("#pk").innerHTML = Object.entries(KIND).map(([k, [t]]) => `<button type="button" data-k="${k}" aria-pressed="${k === st.pk}">${t}</button>`).join("");
    $("#pt").innerHTML = `<thead><tr><th scope="col">Host country</th><th scope="col" class="n">Grants</th><th scope="col" class="n">Per million people</th><th scope="col" class="n">Money</th><th class="b" aria-hidden="true"></th></tr></thead><tbody>` +
      R.map((d, i) => `<tr><th scope="row"><span class="r">${i + 1}</span>${tag(d.e)}${esc(d.c)}</th>${["n", "per", "a"].map(k => `<td class="n">${k === st.pk ? `<b>${KIND[k][2](d)}</b>` : KIND[k][2](d)}</td>`).join("")}<td class="b" aria-hidden="true" style="--a:${col(d.e)}"><i style="width:${(v(d) / top * 100).toFixed(1)}%"></i></td></tr>`).join("") + "</tbody>";
    $("#psub").textContent = `Every host counts here, research institutes included: ${nf(all)} Starting, Consolidator, Advanced and Synergy Grants from the calls of 2007 to 2026, in the ${D.length} countries that host at least five. A Synergy Grant counts once for each of its hosts. The country is the host's, not the researcher's.`;
    $("#phint").textContent = "People are counted as of 2024. The United Kingdom has almost no grants in these records for the calls of 2021 to 2023, nor Switzerland for 2021 to 2024, because their governments paid the winners instead. In a country with few people, a handful of grants makes a high rate.";
  }

  /* ---- one university */
  function one() {
    const u = st.u, L = F.map(f => { const m = has(f, 0), R = ranked(f, 0, m), d = R.find(x => x.u === u); return d && { f, m, d, of: R.length }; }).filter(Boolean);
    $("#oh").innerHTML = `${named(u)} <small>${tag(u.e)}${esc(u.c)}</small>`;
    $("#ot").innerHTML = `<thead><tr><th scope="col">Funder</th><th scope="col" class="n">Rank</th><th scope="col" class="n">Number</th><th scope="col" class="n">Money</th><th scope="col" class="pc">Years</th></tr></thead>` +
      G.map(g => [g, L.filter(x => x.f.g === g)]).filter(([, l]) => l.length).map(([g, l]) => `<tbody><tr class="gh"><th scope="rowgroup" colspan="5">${TITLE[g]}</th></tr>` +
        l.map(({ f, m, d, of }) => `<tr><th scope="row"><a href="#${KEYS[g][0]}=${f.id}" data-go="${f.id}">${esc(f.chip)}</a>${g === "p" ? "" : ` <small>${esc(f.place)}</small>`}</th><td class="n"><b>${th(d.k)}</b> of ${nf(of)}</td><td class="n">${f.noun ? `${nf(d.n)} <small class="pc">${esc(f.noun)}</small>` : "–"}</td><td class="n">${m ? money(f.cur, d.a) : "–"}</td><td class="p pc">${esc(f.wins[0])}</td></tr>`).join("") + "</tbody>").join("");
  }

  /* ---- words that depend on the numbers */
  function words() {
    const real = F.filter(f => !f.sum && !["ukri", "ukri-wide", "jsps-fellows"].includes(f.id)), erc = by("erc");
    $("#nF").textContent = nf(real.length);
    $("#tiles").innerHTML = [[nf(real.length), `funders: ${real.filter(f => f.g === "p").length} public, ${real.filter(f => f.g === "c").length} charities, foundations and academies, ${real.filter(f => f.g === "b").length} drug companies; and the totals of all companies or all charities in ${new Set(F.filter(f => f.sum && f.place !== "Worldwide").map(f => f.place)).size} places`], [nf(U.length), `universities with at least one grant or payment; ${nf(U.filter(u => u.id).length)} of them have a page on this site`],
      [nf(erc.all[0][0]), "ERC grants since the first call in 2007, by host"], [money("£", by("ukri").all[0][1]), "of UKRI awards since 2006, in " + nf(by("ukri").all[0][0]) + " awards"]].map(([v, k]) => `<div class="tile"><div class="v">${v}</div><div class="k">${esc(k)}</div></div>`).join("");
    const seen = new Set(), OA = f => f.src[1] === "https://openalex.org"; $("#srcs").innerHTML = F.filter(f => !/360Giving/.test(f.src[0]) && !OA(f) && !seen.has(f.src[0]) && seen.add(f.src[0])).map(src).concat(`open grants files of ${F.filter(f => /360Giving/.test(f.src[0])).map(f => `<a href="${esc(f.src[1])}">${esc(f.chip)}</a>`).join(", ")} (360Giving standard, CC BY 4.0)`, `<a href="https://openalex.org">OpenAlex</a> (CC0) for its reading of the award lists of ${F.filter(OA).map(f => esc(f.chip)).join(", ")}`).join("; ");
    $("#meth").innerHTML = `<div>
      <p><b>Grants.</b> Every figure is counted from the funder's own records, or from an open copy of them, downloaded between the end of December 2026 and 1 January 2027. Studentships, training grants and block grants are left out where the records tell them apart. Amounts are as published, in the funder's currency, and not adjusted for prices.</p>
      <p><b>Who gets the credit.</b> The organisation that leads or hosts a grant gets all of it. Partners at other universities get nothing, because most funders do not publish how a grant is shared out. A researcher who moves may take a grant along; the records differ in whether they follow.</p>
      <p><b>Money and count.</b> The two can tell different stories. Some funders publish no amounts, and some list a part of their awards without one: the note under each funder says so.</p>
      <p><b>Company money is measured in three ways.</b> <i>Payments</i>: a law of the United States makes drug and device makers report what they pay for research, trial by trial. <i>Yearly totals</i>: in Australia, Japan, Norway, Sweden, Taiwan, the United Kingdom and the United States, universities report what all companies together paid them, or what they spent of it. <i>Trials</i>: a register shows which trials led by a university have a company taking part, without amounts. The three overlap, so they must not be added. No open source was found for company money by university in most other places, among them Mainland China, South Korea, Canada and most of the European Union: a university that is missing here may still have much of it.</p></div><div>
      <p><b>Which university.</b> Hosts are matched by official number where there is one, then by name through ROR, and the names with many grants were checked by eye. Medical schools and campuses without a page of their own count with their university. Institutes that hold grants in their own name are not ranked. For the public funders, and for the charities of the United Kingdom, hospitals are not ranked either, even when a university stands behind them. For companies, and for the foundations of other places, where hospitals receive much more, a hospital that belongs to a university or carries its name counts with it. Independent hospitals where a university only teaches do not count, nor do the few that two universities share. The table of <a href="data/funding_hosts.csv" download>which name became which university</a> is open for the first group; for the second, the <a href="https://github.com/sthsci/cooked-whatif/tree/main/funding/scripts">rules</a> are.</p>
      <p><b>Check.</b> For the ERC, 439 of the 528 universities that we could pair with George J. Pappas's <a href="https://pappasgj.github.io/erc-ranking/">ERC ranking</a> had exactly the same count at the first comparison; most others differ in which schools and institutes count with a university.</p>
      <p><b>Read with care.</b> These rankings measure money won, not the quality of research. They favour large universities, and those with medicine and engineering, where grants are bigger. One large facility or programme can lift a university by many places. Universities whose names we could not match are missing.</p></div>`;
    $("#names").innerHTML = U.map(u => `<option value="${esc(u.n)}">`).join("");
  }

  const all = () => { G.forEach(board); places(); one(); }, show = el => el.scrollIntoView({ block: "start" });
  $("#pk").onclick = e => { const b = e.target.closest("button"); if (b) { st.pk = b.dataset.k; places(); } };
  $("#ot").onclick = e => { const a = e.target.closest("[data-go]"); if (!a) return; e.preventDefault(); const f = by(a.dataset.go); pickF(f.g, f.id); st[f.g].w = 0; st[f.g].m = has(f, 0); $(`#b${f.g} .q`).value = st[f.g].q = ""; board(f.g); write(); show($(`#b${f.g}`)); };
  $("#find").addEventListener("input", e => { const q = e.target.value.trim().toLowerCase(); if (q.length < 3) return; let u = U.find(d => d.n.toLowerCase() === q || d.s.toLowerCase() === q); if (!u) { const L = U.filter(d => (d.n + " " + d.s).toLowerCase().includes(q)); if (L.length === 1) u = L[0]; } if (u) { st.u = u; one(); write(); } });
  const anchor = () => { const h = location.hash.slice(1); return /^[a-z]+$/.test(h) && document.getElementById(h); };
  addEventListener("hashchange", () => { const a = anchor(); if (a) return show(a); read(); all(); }); Paint.redraw(all);
  const first = anchor(); read(); G.forEach(frame); words(); all(); if (first) show(first);
})();
