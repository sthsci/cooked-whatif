/* What a year costs. Data: window.MONEY (world/scripts/money.py). Drawing helpers: window.Kit (students/common.js). */
(function () {
  "use strict";
  const M = window.MONEY, F = {}; M.fields.forEach((k, i) => F[k] = i);
  const { esc, regCol, mark, swatch, pic, renew, ticks, labels, hover, med } = window.Kit;
  const $ = s => document.querySelector(s);
  const nf = n => (n == null ? "–" : Math.round(n).toLocaleString("en-GB"));
  const money = v => v == null ? "–" : v <= 0 ? "Nothing" : "$" + nf(v);
  const U = M.unis.map((u, i) => ({ i, id: u[F.id], n: u[F.name], s: u[F.short], c: u[F.country], e: u[F.ed],
    fee: u[F.fee], local: u[F.local], cur: u[F.cur], sector: u[F.sector], basis: u[F.basis], year: u[F.year], src: u[F.src],
    papers: u[F.papers], top10: u[F.top10], profile: u[F.profile] }));
  const EDS = Object.keys(M.regions).filter(e => U.some(u => u.e === e));
  const L = v => Math.log10(1 + Math.max(0, v));

  const YS = { top10: ["Highly cited papers", u => u.top10, v => v == null ? "–" : v.toFixed(1) + "%"],
               papers: ["Papers 2021–2024", u => u.papers, nf],
               profile: ["Wikipedia languages", u => u.profile, nf] };
  const st = { y: "top10", reg: "", pick: -1, q: "", rows: 40, sort: "fee", dir: -1 };

  /* ---- the tiles */
  $("#tiles").innerHTML = [[nf(M.n), "universities with a published fee"], [money(med(U.map(u => u.fee))), "the middle one, a year, at purchasing-power parity"],
    [nf(U.filter(u => u.fee <= 0).length), "charge their own students nothing"], [nf(M.none), "publish no figure we could find"]]
    .map(([v, k]) => `<div class="tile"><div class="v">${v}</div><div class="k">${k}</div></div>`).join("");

  /* ---- 1. the scatter: fee against what the place publishes */
  function keys() {
    $("#regs").innerHTML = EDS.map(e => `<button type="button" class="chip" data-e="${e}" aria-pressed="${st.reg === e}">${swatch(e, regCol(e))}${esc(M.regions[e])}</button>`).join("") +
      `<button type="button" class="chip" data-e="" aria-pressed="${!st.reg}">All regions</button>`;
    $("#regs").querySelectorAll("button").forEach(b => b.onclick = () => { st.reg = b.dataset.e; keys(); draw(); });
  }
  function draw() {
    const plot = $("#p1"), svg = plot.querySelector("svg"), W = plot.clientWidth, H = Math.round(Math.min(640, Math.max(400, W * .62))), nar = W < 600;
    const m = { l: nar ? 46 : 62, r: nar ? 14 : 24, t: 20, b: 54 };
    const [yl, yv, yf] = YS[st.y];
    const xs = U.map(u => L(u.fee)), ys = U.filter(u => yv(u) != null && yv(u) > 0).map(u => L(yv(u))).sort((a, b) => a - b);
    const x0 = -0.16, x1 = Math.max(...xs) * 1.02;   // the free ones sit a little clear of the axis                              // the axis holds the middle 99%, so one empty university cannot squash the rest
    const y0 = ys[Math.floor(ys.length * .005)] * .98, y1 = ys[Math.floor(ys.length * .995)] * 1.02;
    const inr = u => yv(u) != null && yv(u) > 0 && L(yv(u)) >= y0 && L(yv(u)) <= y1;   // the tails are left out rather than drawn over the frame
    const vis = U.filter(u => (!st.reg || u.e === st.reg) && inr(u));
    if (!vis.length) { svg.innerHTML = ""; return; }
    const X = v => m.l + (L(v) - x0) / (x1 - x0) * (W - m.r - m.l), Y = v => H - m.b - (L(v) - y0) / (y1 - y0) * (H - m.b - m.t);
    const xt = (nar ? [0, 1000, 10000] : [0, 1000, 3000, 10000, 30000]).filter(v => L(v) <= x1), yt = (st.y === "top10" ? [2, 5, 10, 20, 40] : [10, 100, 1000, 10000, 100000]).filter(v => L(v) >= y0 && L(v) <= y1);
    let g = xt.map(v => `<line x1="${X(v)}" x2="${X(v)}" y1="${m.t}" y2="${H - m.b}" stroke="var(--grid)"/><text class="ax" x="${X(v)}" y="${H - m.b + 17}" text-anchor="middle">${v ? "$" + nf(v) : "Free"}</text>`).join("");
    g += yt.map(v => `<line x1="${m.l}" x2="${W - m.r}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--grid)"/><text class="ax" x="${m.l - 7}" y="${Y(v) + 4}" text-anchor="end">${st.y === "top10" ? v + "%" : nf(v)}</text>`).join("");
    g += `<text class="axt" x="${(m.l + W - m.r) / 2}" y="${H - 12}" text-anchor="middle">A year of tuition →</text>`;
    g += `<text class="axt" transform="translate(14 ${(m.t + H - m.b) / 2}) rotate(-90)" text-anchor="middle">${esc(yl)} →</text>`;
    const pts = vis.map(u => ({ i: u.i, x: X(u.fee), y: Y(yv(u)) }));
    const dim = U.filter(u => st.reg && u.e !== st.reg && inr(u)).map(u => ({ x: X(u.fee), y: Y(yv(u)) }));
    g += dim.map(p => `<g opacity=".14">${mark(0, p.x, p.y, 3.6, "var(--ink-3)")}</g>`).join("");
    g += pts.map(p => { const u = U[p.i], on = p.i === st.pick; return mark(u.e, p.x, p.y, on ? 7 : 4, regCol(u.e), { on }); }).join("");
    g += labels(pts, [m.l + 2, m.t + 2, W - m.r, H - m.b - 2], p => (p.i === st.pick ? 1e6 : 0) + (U[p.i].papers || 0), nar ? 14 : 34, i => U[i].s, i => i === st.pick);
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.style.height = H + "px"; svg.innerHTML = g;
    hover(plot, pts, i => { const u = U[i]; return `<b>${esc(u.n)}</b><br>${pic(u.e, regCol(u.e))}<span class="m">${esc(u.c)}</span><br>A year: <b>${money(u.fee)}</b>` +
      `${u.local != null && u.cur && u.cur !== "USD" ? ` <span class="m">(${nf(u.local)} ${esc(u.cur)})</span>` : ""}<br>${esc(yl)}: <b>${yf(yv(u))}</b><br><span class="m">${esc(u.sector || "")}${u.basis ? " · " + esc(u.basis) : ""}${u.year ? " · " + esc(u.year) : ""}</span>`; },
      i => { st.pick = i; draw(); card(); });
    $("#csub").textContent = `${nf(vis.length)} universities${st.reg ? " in " + M.regions[st.reg] : ""} with both a fee and a figure for ${yl.toLowerCase()}. ` +
      "A fee of nothing sits at the left. Click a mark to hold it.";
  }
  function card() {
    const u = U[st.pick]; if (!u) return;
    $("#one").innerHTML = `<h3>${esc(u.n)}</h3><p class="m">${esc(u.c)} · ${esc(M.regions[u.e] || "")}</p>` +
      `<dl><dt>A year of tuition</dt><dd>${money(u.fee)}</dd>${u.local != null && u.cur ? `<dt>As published</dt><dd>${nf(u.local)} ${esc(u.cur)}</dd>` : ""}` +
      `<dt>Papers 2021–2024</dt><dd>${nf(u.papers)}</dd><dt>Highly cited</dt><dd>${u.top10 == null ? "–" : u.top10.toFixed(1) + "%"}</dd></dl>` +
      `<p class="m">${esc([u.sector, u.basis, u.year].filter(Boolean).join(" · "))}${u.src ? "<br>Source: " + esc(u.src) : ""}</p>` +
      `<p><a href="../university/?u=${encodeURIComponent(u.id)}">Its profile here</a></p>`;
  }

  /* ---- the answer to the question in the heading, in the page's own numbers */
  (function () {
    const f = M.fit || {};
    $("#answer").innerHTML = f.all_top10 == null ? "" :
      `<b>Barely.</b> Across all ${nf(M.n)} universities, the fee and the share of highly cited papers rank together at ` +
      `${f.all_top10.toFixed(2)} (Spearman), and the fee and the number of papers at ${f.all_papers.toFixed(2)}: weak. ` +
      `Inside one country, where the fee means the same thing for everyone, the middle of the ${f.within_n} countries large enough to ask ` +
      `is ${f.within_top10.toFixed(2)}, weaker still. Most of what little there is comes from rich countries having both high fees and large ` +
      `research budgets, which is not the same as a fee buying research.`;
  })();

  /* ---- 2. countries */
  function countries() {
    const P = M.places.filter(p => p.n >= 3);
    const hi = Math.max(...P.map(p => p.hi));
    const row = p => {
      const w = v => (L(v) / L(hi) * 100).toFixed(1);
      return `<div class="row"><span>${pic(p.ed, regCol(p.ed))}${esc(p.country)} <small>${p.n}</small></span>` +
        `<span class="t"><i class="fill" style="width:${w(p.med)}%;--a:${regCol(p.ed)}"></i>` +
        `<i class="whisk" style="left:${w(p.lo)}%;width:${Math.max(.6, w(p.hi) - w(p.lo))}%"></i></span>` +
        `<span class="n">${money(p.med)}</span></div>`;
    };
    $("#dear").innerHTML = P.slice(0, 14).map(row).join("");
    $("#cheap").innerHTML = P.slice(-14).reverse().map(row).join("");
    const both = M.places.filter(p => p.pub != null && p.priv != null && p.n >= 8).sort((a, b) => (b.priv - b.pub) - (a.priv - a.pub)).slice(0, 10);
    $("#sect").innerHTML = `<table><thead><tr><th>Country</th><th>Public</th><th>Private</th><th>Difference</th></tr></thead><tbody>` +
      both.map(p => `<tr><td>${esc(p.country)}</td><td>${money(p.pub)}</td><td>${money(p.priv)}</td><td>${p.priv - p.pub >= 0 ? "+" : ""}$${nf(p.priv - p.pub)}</td></tr>`).join("") + "</tbody></table>";
    $("#ssub").textContent = `Public universities: ${nf(M.sector.public[0])}, middle fee ${money(M.sector.public[1])}. ` +
      `Private: ${nf(M.sector.private[0])}, middle fee ${money(M.sector.private[1])}. The countries where the gap is widest:`;
  }

  /* ---- 3. the table */
  const SORT = { name: u => u.n, country: u => u.c, fee: u => u.fee, papers: u => u.papers || 0, top10: u => u.top10 || 0 };
  function table() {
    const q = st.q.toLowerCase();
    const rows = U.filter(u => !q || u.n.toLowerCase().includes(q) || u.c.toLowerCase().includes(q))
      .sort((a, b) => { const x = SORT[st.sort](a), y = SORT[st.sort](b); return (typeof x === "string" ? x.localeCompare(y) : x - y) * st.dir; });
    const head = [["name", "University"], ["country", "Country"], ["fee", "A year"], ["papers", "Papers"], ["top10", "Highly cited"]]
      .map(([k, t]) => `<th data-k="${k}" aria-sort="${st.sort === k ? (st.dir < 0 ? "descending" : "ascending") : "none"}"><button type="button">${t}</button></th>`).join("");
    $("#tb").innerHTML = `<thead><tr>${head}</tr></thead><tbody>` + rows.slice(0, st.rows).map(u =>
      `<tr><td>${pic(u.e, regCol(u.e))}<a href="../university/?u=${encodeURIComponent(u.id)}">${esc(u.n)}</a></td><td>${esc(u.c)}</td><td>${money(u.fee)}</td>` +
      `<td>${nf(u.papers)}</td><td>${u.top10 == null ? "–" : u.top10.toFixed(1) + "%"}</td></tr>`).join("") + "</tbody>";
    $("#tsub").textContent = `${nf(rows.length)} universities${q ? " matching “" + st.q + "”" : ""}; showing ${Math.min(st.rows, rows.length)}.`;
    $("#more").hidden = rows.length <= st.rows;
    $("#tb").querySelectorAll("th button").forEach(b => b.onclick = () => { const k = b.parentElement.dataset.k; st.dir = st.sort === k ? -st.dir : (k === "name" || k === "country" ? 1 : -1); st.sort = k; table(); });
  }

  /* ---- start */
  $("#ysel").onchange = e => { st.y = e.target.value; draw(); };
  $("#find").oninput = e => { st.q = e.target.value.trim(); st.rows = 40; table(); };
  $("#more").onclick = () => { st.rows += 200; table(); };
  window.addEventListener("resize", () => { clearTimeout(window._mw); window._mw = setTimeout(draw, 160); });
  if (window.Paint && Paint.redraw) Paint.redraw(() => { renew(); keys(); draw(); countries(); table(); });
  keys(); draw(); countries(); table();
  const want = new URLSearchParams(location.search).get("u");
  const first = want && U.find(u => u.id === want);
  if (first) { st.pick = first.i; draw(); card(); }
})();
