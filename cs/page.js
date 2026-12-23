/* The CS students page: draws everything from window.CS (built by scripts/build.py). */
(function () {
  "use strict";
  const { aspects, record, companies: CO, stats: S, spaces, unis: U } = window.CS;
  const $ = s => document.querySelector(s), esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const pct = v => Math.round(100 * v) + "%", BY = Object.fromEntries(U.map((u, i) => [u.id, i]));
  // region: name, colour, marker shape (shape repeats the colour's message)
  const REG = { uk: ["UK", "c"], us: ["US", "c"], ca: ["Canada", "t"], eu: ["Continental Europe", "s"], ea: ["East Asia", "c"], sa: ["South & Southeast Asia", "d"], me: ["Middle East", "s"], ru: ["Russia, Belarus, Kazakhstan", "s"], la: ["Latin America", "d"], anz: ["Australia", "t"] };
  const GSH = ["d", "c", "t", "s"];
  const LOW = 30;                                        // below this "how well do you know them", marks are hollow
  const AIX = Object.fromEntries(aspects.map(([k], i) => [k, i])), RIX = Object.fromEntries(record.map(([k], i) => [k, i]));
  const TECH = "tech", COI = Object.fromEntries(CO.map(([k], i) => [k, i])), few = v => v < 0 ? "under 3" : v.toLocaleString("en-GB");   // −1 stands for one or two people
  const LABEL = Object.fromEntries([...aspects, ...record, [TECH, "People at 15 tech companies"]]);
  const val = (u, k) => k in AIX ? u.m[AIX[k]] : k === "know" ? u.m[12] : k === TECH ? Math.abs(u.co[CO.length]) : u.e[RIX[k]];
  const SHARE = new Set(["top10", "focus", "ai_share", "theory_share", "systems_share", "company", "intl"]), LOGK = new Set(["volume", "alumni", TECH]);
  const fmt = (k, v) => SHARE.has(k) ? (100 * v).toFixed(100 * v < 10 ? 1 : 0) + "%" : k === TECH && v === 1 ? "under 3" : k in RIX || k === TECH ? Math.round(v).toLocaleString("en-GB") : String(Math.round(v));
  const med = a => { const b = [...a].sort((x, y) => x - y), n = b.length; return n % 2 ? b[(n - 1) / 2] : (b[n / 2 - 1] + b[n / 2]) / 2; };
  const st = { x: "cracked", y: "insufferable", reg: "", a: BY.imperial, b: -1, space: "claude", lay: 0, col: "region", co: "all", sort: "cracked", dir: -1 };

  document.querySelectorAll("[data-s]").forEach(e => { const v = S[e.dataset.s]; e.textContent = e.dataset.f === "pct" ? pct(v) : e.dataset.f === "int" ? v.toLocaleString("en-GB") : v; });
  $("#tiles").innerHTML = [[S.n, `universities in ${S.countries} countries and territories`], [S.raters, "separate runs of Claude Opus 5.6, averaged"],
    [pct(S.halo), "of the spread in all twelve ratings is one overall “how good are they” score"], [pct(S.r2.cracked.record), "of the brilliance score can be predicted from measured facts"]]
    .map(([v, k]) => `<div class="tile"><div class="v">${v}</div><div class="k">${k}</div></div>`).join("");

  /* ---- marks */
  function shape(kind, x, y, r, attrs) {
    if (kind === "c") return `<circle cx="${x}" cy="${y}" r="${r}" ${attrs}/>`;
    const p = kind === "s" ? [[-.9, -.9], [.9, -.9], [.9, .9], [-.9, .9]] : kind === "d" ? [[0, -1.25], [1.25, 0], [0, 1.25], [-1.25, 0]] : [[0, -1.2], [1.15, .85], [-1.15, .85]];
    return `<path d="M${p.map(([a, b]) => (x + a * r).toFixed(1) + " " + (y + b * r).toFixed(1)).join("L")}Z" ${attrs}/>`;
  }
  const swatch = (kind, col) => `<svg viewBox="-7 -7 14 14" aria-hidden="true">${shape(kind, 0, 0, 4.6, `fill="${col}"`)}</svg>`;
  const ticks = (a, b, n = 6) => { const s0 = (b - a) / n, p = 10 ** Math.floor(Math.log10(s0)), s = [1, 2, 5, 10].map(m => m * p).find(v => v >= s0); const o = []; for (let v = Math.ceil(a / s) * s; v <= b + 1e-9; v += s) o.push(+v.toFixed(6)); return o; };

  // labels: most noticeable first, each tried on four sides, dropped if it would cover a mark or another label
  function labels(pts, box, first, max) {
    const placed = [], out = [], hit = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];
    const dots = pts.map(p => [p.x - 5, p.y - 5, p.x + 5, p.y + 5]);
    for (const p of [...pts].sort((a, b) => first(b) - first(a))) {
      if (out.length >= max && p.i !== st.a && p.i !== st.b) continue;
      const on = p.i === st.a || p.i === st.b, w = U[p.i].s.length * (on ? 7.3 : 6.1) + 4, h = on ? 15 : 13;
      const o = on ? 12 : 9;
      const sides = [[o, 0, "start"], [-o, 0, "end"], [0, -o - 5, "middle"], [0, o + 5, "middle"]];
      // the selected university is always named: beside a clear side if there is one, over a mark if not
      for (const [dx, dy, an, over] of on ? [...sides, ...sides.map(v => [...v, true])] : sides) {
        const x = p.x + dx, x0 = an === "start" ? x : an === "end" ? x - w : x - w / 2, b = [x0, p.y + dy - h / 2, x0 + w, p.y + dy + h / 2];
        if (b[0] < box[0] || b[2] > box[2] || b[1] < box[1] || b[3] > box[3]) continue;
        if (placed.some(q => hit(b, q)) || (!over && dots.some((d, j) => pts[j] !== p && hit(b, d)))) continue;
        placed.push(b); out.push(`<text class="lab${on ? " on" : ""}" x="${x.toFixed(1)}" y="${(p.y + dy + 4).toFixed(1)}" text-anchor="${an}">${esc(U[p.i].s)}</text>`); break;
      }
    }
    return out.join("");
  }
  function hover(plot, pts, html) {
    const svg = plot.querySelector("svg"), tip = plot.querySelector(".tip");
    const near = e => { const r = svg.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let b = null, d = 22; for (const p of pts) { const q = Math.hypot(p.x - x, p.y - y); if (q < d) { d = q; b = p; } } return b; };
    svg.onpointermove = e => { const p = near(e); svg.style.cursor = p ? "pointer" : ""; if (!p) { tip.hidden = true; return; }
      tip.innerHTML = html(U[p.i]); tip.hidden = false; const W = plot.clientWidth, H = plot.clientHeight, w = tip.offsetWidth, h = tip.offsetHeight;
      tip.style.left = Math.max(4, p.x + 14 + w > W ? p.x - w - 14 : p.x + 14) + "px"; tip.style.top = Math.min(Math.max(4, p.y - h / 2), H - h - 4) + "px"; };
    svg.onpointerleave = () => { tip.hidden = true; };
    svg.onclick = e => { const p = near(e); if (p) select(p.i); };
  }
  const regCol = u => `var(--${u.r})`;

  /* ---- 1. two axes */
  const isDef = () => st.x === "cracked" && st.y === "insufferable";
  function draw1() {
    const plot = $("#p1"), svg = plot.querySelector("svg"), W = plot.clientWidth, H = Math.round(Math.min(720, Math.max(430, W * .66))), nar = W < 600;
    const m = { l: nar ? 42 : 58, r: nar ? 12 : 22, t: 34, b: 56 };
    const sc = (k, a, b) => { const v = U.map(u => LOGK.has(k) ? Math.log10(1 + val(u, k)) : val(u, k)); let lo = Math.min(...v), hi = Math.max(...v); const p = (hi - lo) * .05; lo -= p; hi += p; if (k === "insufferable") [a, b] = [b, a];
      const f = x => a + (x - lo) / (hi - lo) * (b - a); const t = LOGK.has(k) ? [0, 10, 100, 1000, 10000].filter(x => Math.log10(1 + x) >= lo && Math.log10(1 + x) <= hi).map(x => [x, f(Math.log10(1 + x))]) : ticks(lo, hi, nar ? 4 : 6).filter(x => x >= 0).map(x => [x, f(x)]);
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
    const mark = (p, dim) => { const u = U[p.i], on = p.i === st.a || p.i === st.b, low = u.m[12] < LOW;
      return shape(REG[u.r][1], p.x, p.y, on ? 7 : 4.8, dim ? `fill="var(--ink-3)" opacity=".16"` : low ? `fill="var(--card)" stroke="${regCol(u)}" stroke-width="1.8"` : `fill="${regCol(u)}" stroke="${on ? "var(--ink)" : "var(--card)"}" stroke-width="${on ? 2 : 1}"`); };
    g += pts.filter(p => !vis.includes(p)).map(p => mark(p, true)).join("");
    const s = pts[st.a], u = U[st.a], rx = st.x in AIX, ry = st.y in AIX;
    if (rx) g += `<line x1="${X.at(u.lo[AIX[st.x]])}" x2="${X.at(u.hi[AIX[st.x]])}" y1="${s.y}" y2="${s.y}" stroke="var(--ink)" stroke-width="1.5"/>`;
    if (ry) g += `<line x1="${s.x}" x2="${s.x}" y1="${Y.at(u.lo[AIX[st.y]])}" y2="${Y.at(u.hi[AIX[st.y]])}" stroke="var(--ink)" stroke-width="1.5"/>`;
    g += vis.filter(p => p.i !== st.a).map(p => mark(p)).join("") + mark(s) + qs;
    const zx = W / 2, zy = H / 2;
    g += labels(vis, [m.l + 2, m.t + (isDef() ? 22 : 2), W - m.r, H - m.b - (isDef() ? 20 : 2)], p => (p.i === st.a || p.i === st.b ? 1e6 : 0) + Math.hypot((p.x - zx) / W, (p.y - zy) / H) * 100 + U[p.i].m[12] * .5, nar ? 22 : 90);
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.style.height = H + "px"; svg.innerHTML = g;
    hover(plot, vis, u => `<b>${esc(u.n)}</b><br><span class="m">${esc(u.c)}</span><br>${LABEL[st.x]}: <b>${fmt(st.x, val(u, st.x))}</b><br>${LABEL[st.y]}: <b>${fmt(st.y, val(u, st.y))}</b><br><span class="m">Claude knows them: ${Math.round(u.m[12])}/100</span>`);
  }

  /* ---- 2. profile */
  function drawProfile() {
    const a = U[st.a], b = st.b >= 0 ? U[st.b] : null, meds = aspects.map((_, i) => med(U.map(u => u.m[i])));
    $("#pkey").innerHTML = `<span>${`<i style="width:11px;height:11px;border-radius:50%;background:${regCol(a)}"></i>`}${esc(a.s)}</span>` + (b ? `<span><i style="width:11px;height:11px;border-radius:50%;border:2.5px solid var(--ink-2)"></i>${esc(b.s)}</span>` : "") +
      `<span><i style="width:18px;height:4px;border-radius:2px;opacity:.35;background:${regCol(a)}"></i>range of six runs</span><span><i style="width:2px;height:12px;background:var(--ink-3)"></i>typical university</span>`;
    $("#prof").style.setProperty("--a", regCol(a));
    $("#prof").innerHTML = aspects.map(([k, l], i) => `<div class="row"><span>${l}</span><span class="t"><i class="med" style="left:${meds[i]}%"></i><i class="rng" style="left:${a.lo[i]}%;width:${a.hi[i] - a.lo[i]}%"></i>${b ? `<i class="dot b" style="left:${b.m[i]}%"></i>` : ""}<i class="dot" style="left:${a.m[i]}%"></i></span><span class="n">${Math.round(a.m[i])}${b ? ` <span>/ ${Math.round(b.m[i])}</span>` : ""}</span></div>`).join("");
    const g = S.groups[a.g], rank = (i) => 1 + U.filter(u => u.e[i] > a.e[i]).length, know = Math.round(a.m[12]);
    const link = j => `<button class="btn" type="button" data-u="${j}">${esc(U[j].s)}</button>`;
    const why = { chart: "in the original charts", research: "highly cited research", icpc: "ICPC record" };
    $("#facts").innerHTML = `<h3>${esc(a.n)}</h3><p>${esc(a.c)}. Claude says it knows these students <b>${know}/100</b>${know < LOW ? ", so treat the ratings as guesses" : ""}. Reputation: <b>${g.name.toLowerCase()}</b> (${pct(a.gk)} of refits).</p>
      <h3>The measured record</h3><table><thead><tr><th>Fact</th><th class="n">${esc(a.s)}</th>${b ? `<th class="n">${esc(b.s)}</th>` : ""}<th class="n">Rank of ${S.n}</th></tr></thead><tbody>${record.map(([k, l], i) => `<tr><td>${k === "icpc" ? "ICPC finals reached, of 10" : l}</td><td class="n">${k === "icpc" ? a.f[0] + (a.f[1] ? ` (${a.f[1]} medal${a.f[1] > 1 ? "s" : ""})` : "") : fmt(k, a.e[i])}</td>${b ? `<td class="n">${k === "icpc" ? b.f[0] + (b.f[1] ? ` (${b.f[1]})` : "") : fmt(k, b.e[i])}</td>` : ""}<td class="n">${k === "icpc" && !a.f[0] ? "–" : rank(i)}</td></tr>`).join("")}</tbody></table>
      <h3 style="margin-top:16px">Most alike in Claude's eyes</h3><div class="near">${a.nc.map(link).join("")}</div>
      <h3>Most alike on the record</h3><div class="near" style="margin-bottom:8px">${a.ne.map(link).join("")}</div><p class="hint" style="margin:0">Included for: ${a.by.map(k => why[k]).join(", ")}.</p>`;
  }

  /* ---- companies */
  function drawCo() {
    const T = S.tech, j = st.co === "all" ? CO.length : COI[st.co], name = st.co === "all" ? "one of the fifteen companies" : CO[j][1], sum = o => Object.values(o).reduce((a, b) => a + b, 0);
    $("#cos").innerHTML = [["all", "All fifteen"], ...CO].map(([k, l]) => `<button type="button" style="padding-left:10px" data-k="${k}" aria-pressed="${k === st.co}">${l}</button>`).join("");
    const bar = (lab, v, mx) => `<div class="row"><span>${lab}</span><span class="t">${v > 0 ? `<i style="width:${100 * v / mx}%"></i>` : ""}</span><span class="n">${v < 0 ? "&lt;3" : v}</span></div>`;
    const L = U.map((u, i) => [u.co[j], i]).filter(x => x[0] > 0).sort((a, b) => b[0] - a[0]), top = L.slice(0, 15), low = U.filter(u => u.co[j] < 0).length;
    $("#coh").textContent = st.co === "all" ? "Now at one of the fifteen, by earlier university" : `Now at ${name}, by earlier university`;
    $("#cobars").innerHTML = top.map(([v, i]) => bar(`<button type="button" data-u="${i}">${esc(U[i].s)}</button> <span>${esc(U[i].c)}</span>`, v, top[0][0])).join("");
    const n = st.co === "all" ? sum(T.people) : T.people[st.co], p = st.co === "all" ? sum(T.past) : T.past[st.co];
    $("#cohint").textContent = `${n.toLocaleString("en-GB")} people on ORCID say they are at ${name} now; ${p.toLocaleString("en-GB")} of them also list a past institution, anywhere in the world.` + (st.co === "all" ? " Anyone who lists two companies counts twice." : "") + (p < 100 ? ` That is too few to rank universities, so read this as examples.` : "") + (L.length > 15 ? ` ${L.length - 15} more of our ${S.n} universities ${L.length === 16 ? "has" : "have"} three or more.` : low ? ` ${low} more of our ${S.n} universities ${low === 1 ? "has" : "have"} one or two.` : "");
    const a = U[st.a], b = st.b >= 0 ? U[st.b] : null, C = CO.map(([, l], i) => [l, a.co[i], b ? b.co[i] : 0]).filter(x => x[1] || x[2]).sort((x, y) => y[1] - x[1] || y[2] - x[2]), mx = Math.max(3, ...C.map(x => x[1]));
    $("#cuh").textContent = `Where people from ${a.s} are now`;
    $("#cubars").innerHTML = C.filter(x => x[1]).map(([l, v]) => bar(l, v, mx)).join("") || `<p>No one on ORCID links ${esc(a.s)} to these companies.</p>`;
    const r = 1 + U.filter(u => u.co[CO.length] > a.co[CO.length]).length, t = a.co[CO.length];
    $("#cuhint").textContent = (t ? `${t < 0 ? "Under 3" : t.toLocaleString("en-GB")} in all${t > 0 ? `, rank ${r} of ${S.n}` : ""}. ` : "") + (b ? `${b.s}: ${few(b.co[CO.length])}. ` : "") + "Bigger universities have more people to count. Choose another university in the section above, or click a name in the company list.";
  }

  /* ---- 3. map */
  const SPACE = { claude: "Claude's twelve ratings", character: "Character only", record: "Measured record" };
  const MAPSAY = {
    claude: `On Claude's ratings the main direction is simply “better on everything”: it holds ${pct(S.halo)} of all the spread.`,
    character: "Here that overall level has been taken out, so what is left is style: what each student body is known for, given how good it is thought to be.",
    record: "Here Claude has no say. Positions come only from the ten measured facts." };
  const ends = (sp, i) => { const cols = sp === "record" ? record : aspects, w = spaces[sp].load[i].map((v, j) => [v, cols[j][1]]).sort((a, b) => a[0] - b[0]); return [w.slice(0, 2).filter(x => x[0] < -.15).map(x => x[1].toLowerCase()), w.slice(-2).reverse().filter(x => x[0] > .15).map(x => x[1].toLowerCase())]; };
  function colour() {
    if (st.col === "region") return { f: u => [regCol(u), REG[u.r][1]], key: Object.entries(REG).map(([k, [n, s]]) => `<span>${swatch(s, `var(--${k})`)}${n}</span>`).join("") };
    if (st.col === "group") return { f: u => [`var(--g${u.g})`, GSH[u.g]], key: S.groups.map((g, i) => `<span>${swatch(GSH[i], `var(--g${i})`)}${g.name}</span>`).join("") };
    const v = U.map(u => LOGK.has(st.col) ? Math.log10(1 + val(u, st.col)) : val(u, st.col)), lo = Math.min(...v), hi = Math.max(...v), raw = U.map(u => val(u, st.col));
    return { f: (u, i) => [`color-mix(in oklab, var(--seq1) ${Math.round(100 * (v[i] - lo) / (hi - lo))}%, var(--seq0))`, "c"], key: `<span>${fmt(st.col, Math.min(...raw))}<i style="width:150px;height:10px;border-radius:3px;background:linear-gradient(90deg in oklab, var(--seq0), var(--seq1))"></i>${fmt(st.col, Math.max(...raw))} · ${LABEL[st.col] || "How well Claude knows them"}</span>` };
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
    const mark = p => { const u = U[p.i], [c, k] = C.f(u, p.i), on = p.i === st.a || p.i === st.b; return shape(k, p.x, p.y, on ? 7.5 : 5, `fill="${c}" stroke="${on ? "var(--ink)" : "var(--card)"}" stroke-width="${on ? 2 : 1}"`); };
    g += pts.filter(p => p.i !== st.a).map(mark).join("") + mark(pts[st.a]);
    g += labels(pts, [m.l + 2, m.t, W - m.r, H - m.b], p => (p.i === st.a || p.i === st.b ? 1e6 : 0) + U[p.i].m[12] + Math.hypot((p.x - W / 2) / W, (p.y - H / 2) / H) * 60, nar ? 20 : 80);
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.style.height = H + "px"; svg.innerHTML = g; $("#mkey").innerHTML = C.key;
    $("#mapsay").textContent = MAPSAY[st.space];
    $("#maphint").textContent = pca ? "PCA: each direction is a mix of all the measures; the ends name the ones that weigh most. Percentages are the share of the spread it shows." : "UMAP: only closeness matters. The axes have no meaning, and gaps between distant clusters say little.";
    hover(plot, pts, u => `<b>${esc(u.n)}</b><br><span class="m">${esc(u.c)} · ${S.groups[u.g].name.toLowerCase()}</span>${st.col in LABEL || st.col === "know" ? `<br>${LABEL[st.col] || "Claude knows them"}: <b>${fmt(st.col, val(u, st.col))}</b>` : ""}<br><span class="m">Most alike: ${(st.space === "record" ? u.ne : u.nc).slice(0, 3).map(j => esc(U[j].s)).join(", ")}</span>`);
  }
  function drawGroups() {
    $("#gcards").innerHTML = S.groups.map((g, i) => { const w = g.means.map((v, j) => [v, aspects[j][1].toLowerCase()]).sort((a, b) => b[0] - a[0]), mem = U.map((u, j) => [u, j]).filter(([u]) => u.g === i).sort((a, b) => b[0].gk - a[0].gk || b[0].m[0] - a[0].m[0]);
      const top = Object.entries(g.regions).slice(0, 2).map(([k, n]) => `${REG[k][0]} (${n})`).join(" and ");
      return `<div class="panel"><h3>${swatch(GSH[i], `var(--g${i})`)}${g.name}</h3><p>Higher than its level suggests: ${w.slice(0, 3).map(x => x[1]).join(", ")}. Lower: ${w.slice(-2).reverse().map(x => x[1]).join(", ")}.</p><p>${g.n} universities, mostly ${top}. Average refit ${pct(g.refit)}.</p><details><summary>See all ${g.n}</summary>${mem.map(([u]) => esc(u.s)).join(", ")}</details></div>`; }).join("");
  }

  /* ---- 4. what the ratings rest on */
  function drawR2() {
    const o = aspects.map(([k, l]) => ({ k, l, ...S.r2[k] })).sort((a, b) => b.record - a.record), c = v => Math.max(0, 100 * v);
    $("#r2key").innerHTML = `<span><i style="width:11px;height:11px;border-radius:50%;background:var(--pos)"></i>ten measured facts</span><span><i style="width:11px;height:11px;border-radius:50%;border:2.5px solid var(--ink-2)"></i>facts and world region</span><span><i style="width:2px;height:12px;background:var(--ink-3)"></i>fame alone</span>`;
    $("#r2").style.setProperty("--a", "var(--pos)");
    $("#r2").innerHTML = o.map(r => { const a = c(r.record), b = c(r.both); return `<div class="row"><span>${r.l}</span><span class="t"><i class="med" style="left:${c(r.fame)}%"></i><i class="rng" style="left:${Math.min(a, b)}%;width:${Math.abs(b - a)}%"></i><i class="dot b" style="left:${b}%"></i><i class="dot" style="left:${a}%"></i></span><span class="n">${Math.round(a)}% <span>/ ${Math.round(b)}</span></span></div>`; }).join("");
    const r = S.r2, big = o.map(x => [x.both - x.record, x]).sort((a, b) => b[0] - a[0]);
    $("#r2say").innerHTML = `<p><b>Mostly evidence, for talent.</b> Research, contests and alumni predict ${pct(r.cracked.record)} of the brilliance score. How famous the university is (its number of Wikipedia languages) predicts ${pct(r.cracked.fame)} by itself and adds nothing once the facts are known.</p>
      <p><b>Contest scores match real results.</b> Claude's contest score and the actual ICPC World Finals record rank universities almost the same way (rank correlation ${S.contests_icpc.toFixed(2)}).</p>
      <p><b>Much less evidence, for personality.</b> The facts predict only ${pct(r.teamwork.record)} of the teamwork score and ${pct(r.insufferable.record)} of “hard to sit next to”. Knowing the world region alone predicts teamwork better (${pct(r.teamwork.region)}) than all ten facts do, a sign that stereotypes are filling the gap.</p>
      <p><b>A halo.</b> Places Claude knows well get higher marks: its “how well do I know them” score tracks its brilliance score at ${S.know_cracked} and its top-jobs score at ${S.know_bigtech}, where 1 is a perfect match.</p>`;
    const d = U.map((u, i) => [u.m[0] - u.p[0], i]).sort((a, b) => a[0] - b[0]), mx = Math.max(...d.map(x => Math.abs(x[0])));
    const list = (t, L, col) => `<div><h3>${t}</h3>${L.map(([v, i]) => `<div class="row"><span>${esc(U[i].s)}</span><span class="t" style="background:none"><i style="left:0;width:${100 * Math.abs(v) / mx}%;height:10px;border-radius:0 4px 4px 0;background:var(--${col});transform:translateY(-50%)"></i></span><span class="n">${v > 0 ? "+" : "−"}${Math.abs(v).toFixed(0)}</span></div>`).join("")}</div>`;
    $("#gap").innerHTML = list("Rated above the record", d.slice(-10).reverse(), "pos") + list("Rated below the record", d.slice(0, 10), "neg");
  }

  /* ---- 5. table */
  function drawTable() {
    const cols = [...aspects, ["know", "Claude knows them"]], rows = U.map((u, i) => [u, i]).sort(([a], [b]) => st.sort === "name" ? st.dir * a.s.localeCompare(b.s) : st.dir * (val(a, st.sort) - val(b, st.sort)) || a.s.localeCompare(b.s));
    const th = (k, l, n) => `<th${n ? ' class="n"' : ""}${st.sort === k ? ` aria-sort="${st.dir < 0 ? "descending" : "ascending"}"` : ""}><button type="button" data-k="${k}">${l}${st.sort === k ? (st.dir < 0 ? " ↓" : " ↑") : ""}</button></th>`;
    $("#full").innerHTML = `<thead><tr>${th("name", "University")}${cols.map(([k, l]) => th(k, l, true)).join("")}</tr></thead><tbody>${rows.map(([u, i]) => `<tr><td><button type="button" data-u="${i}">${esc(u.s)}</button></td>${u.m.map(v => `<td class="n">${Math.round(v)}</td>`).join("")}</tr>`).join("")}</tbody>`;
  }

  /* ---- words that depend on the numbers */
  const top = (k, n, d = -1) => [...U].filter(u => u.m[12] >= LOW).sort((a, b) => d * (val(a, k) - val(b, k))).slice(0, n).map(u => u.s), ls = a => a.length < 2 ? a[0] : a.slice(0, -1).join(", ") + " and " + a[a.length - 1];
  $("#say1").innerHTML = `The more brilliant Claude thinks the students are, the less it wants to sit next to them (correlation ${S.cracked_insufferable.toFixed(2)}). It finds ${ls(top("insufferable", 3))} the hardest work, and ${ls(top("insufferable", 3, 1))} the best company. Its order closely matches the original charts': rank correlation ${S.charts.na.cracked} on brilliance and ${S.charts.na.insufferable} on company for North America, and ${S.charts.uk.cracked} and ${S.charts.uk.insufferable} for the UK version, which asked a different AI model.`;
  { const g = S.groups.find(x => x.name.startsWith("Intense")), as = (g.regions.ea || 0) + (g.regions.sa || 0), t = S.regions;
    $("#say2").innerHTML = `<b>Take the last group with care.</b> ${as} of its ${g.n} universities are in East, South and Southeast Asia. Claude gives East Asian students ${Math.round(t.ea.teamwork)} for teamwork and continental European ones ${Math.round(t.eu.teamwork)}, and we have no data that supports the gap. It was told not to use national stereotypes and may have done so anyway.`; }

  { const T = S.tech; $("#say3").innerHTML = `<b>Does Claude's “top jobs” score agree?</b> Roughly: across all ${S.n} universities the two rank places alike at ${T.jobs}, where 1 is a perfect match. It is closer within East Asia (${T.jobs_by.ea}) than within the US (${T.jobs_by.us}) or continental Europe (${T.jobs_by.eu}). As a check on ORCID itself, its US ranking matches <a href="https://www.collegetransitions.com/dataverse/top-feeders-tech">College Transitions' LinkedIn count</a> of graduates in tech at ${T.linkedin.rho} over the ${T.linkedin.n} universities on both lists. That is moderate agreement, so read this as a rough picture of who goes where, not a ranking.`; }

  /* ---- controls */
  const opt = (v, t, s) => `<option value="${v}"${s ? " selected" : ""}>${esc(t)}</option>`, axes = s => `<optgroup label="Claude's ratings">${aspects.map(([k, l]) => opt(k, l, k === s)).join("")}</optgroup><optgroup label="Measured facts">${record.map(([k, l]) => opt(k, l, k === s)).join("")}</optgroup><optgroup label="Tech companies (ORCID)">${opt(TECH, LABEL[TECH], TECH === s)}</optgroup>`;
  const names = U.map((u, i) => [u.n, i]).sort((a, b) => a[0].localeCompare(b[0]));
  $("#names").innerHTML = names.map(([n]) => `<option value="${esc(n)}">`).join("");
  $("#col").innerHTML = opt("region", "World region") + opt("group", "Kind of reputation") + axes("") + opt("know", "How well Claude knows them");
  const chips = () => { $("#regs").innerHTML = `<button type="button" data-r="" aria-pressed="${!st.reg}">${swatch("c", "var(--ink-3)")}All</button>` + Object.entries(REG).map(([k, [n, s]]) => `<button type="button" data-r="${k}" aria-pressed="${st.reg === k}">${swatch(s, `var(--${k})`)}${n}</button>`).join(""); };
  const seg = (el, o, cur) => { $(el).innerHTML = Object.entries(o).map(([k, l]) => `<button type="button" data-k="${k}" aria-pressed="${k === String(cur)}">${l}</button>`).join(""); };
  const segs = () => { seg("#sSpace", SPACE, st.space); seg("#sLay", { 0: "PCA", 1: "UMAP" }, st.lay); };
  const pick = () => { $("#ua").innerHTML = names.map(([n, i]) => opt(i, n, i === st.a)).join(""); $("#ub").innerHTML = opt(-1, "No one", st.b < 0) + names.map(([n, i]) => opt(i, n, i === st.b)).join(""); };
  const axsel = () => { $("#ax").innerHTML = axes(st.x); $("#ay").innerHTML = axes(st.y); };
  function select(i, b) { st.a = i; if (b !== undefined) st.b = b; if (st.b === st.a) st.b = -1; history.replaceState(null, "", "#u=" + U[st.a].id + (st.b >= 0 ? "&v=" + U[st.b].id : "")); pick(); drawProfile(); drawCo(); draw1(); draw2(); }
  function fromHash() { const h = new URLSearchParams(location.hash.slice(1)); if (h.get("u") in BY) st.a = BY[h.get("u")]; st.b = h.get("v") in BY && h.get("v") !== h.get("u") ? BY[h.get("v")] : -1; }

  $("#ax").onchange = e => { st.x = e.target.value; draw1(); }; $("#ay").onchange = e => { st.y = e.target.value; draw1(); };
  $("#reset").onclick = () => { st.x = "cracked"; st.y = "insufferable"; st.reg = ""; $("#find").value = ""; axsel(); chips(); draw1(); };
  $("#find").addEventListener("input", e => { const q = e.target.value.trim().toLowerCase(); if (q.length < 2) return; const i = U.findIndex(u => u.n.toLowerCase() === q || u.s.toLowerCase() === q); const L = U.map((u, j) => j).filter(j => (U[j].n + " " + U[j].s).toLowerCase().includes(q)); if (i >= 0) select(i); else if (L.length === 1) select(L[0]); });
  $("#regs").onclick = e => { const b = e.target.closest("button"); if (b) { st.reg = st.reg === b.dataset.r ? "" : b.dataset.r; chips(); draw1(); } };
  $("#ua").onchange = e => select(+e.target.value); $("#ub").onchange = e => select(st.a, +e.target.value);
  $("#facts").onclick = e => { const b = e.target.closest("[data-u]"); if (b) select(+b.dataset.u); };
  $("#cos").onclick = e => { const b = e.target.closest("button"); if (b) { st.co = b.dataset.k; drawCo(); } };
  $("#cobars").onclick = e => { const b = e.target.closest("[data-u]"); if (b) select(+b.dataset.u); };
  $("#sSpace").onclick = e => { const b = e.target.closest("button"); if (b) { st.space = b.dataset.k; segs(); draw2(); } };
  $("#sLay").onclick = e => { const b = e.target.closest("button"); if (b) { st.lay = +b.dataset.k; segs(); draw2(); } };
  $("#col").onchange = e => { st.col = e.target.value; draw2(); };
  $("#full").onclick = e => { const k = e.target.closest("[data-k]"), u = e.target.closest("[data-u]"); if (k) { st.dir = st.sort === k.dataset.k ? -st.dir : k.dataset.k === "name" ? 1 : -1; st.sort = k.dataset.k; drawTable(); } else if (u) { select(+u.dataset.u); $("#profile").scrollIntoView(); } };
  window.addEventListener("hashchange", () => { fromHash(); pick(); drawProfile(); drawCo(); draw1(); draw2(); });
  let t = 0, w0 = innerWidth; window.addEventListener("resize", () => { if (innerWidth === w0) return; w0 = innerWidth; clearTimeout(t); t = setTimeout(() => { draw1(); draw2(); }, 120); });

  fromHash(); axsel(); chips(); segs(); pick(); draw1(); drawProfile(); drawCo(); draw2(); drawGroups(); drawR2(); drawTable();
})();
