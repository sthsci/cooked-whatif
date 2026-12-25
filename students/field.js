/* Every research-field page of the students channel: draws everything from window.FIELD (built by scripts/build_field.py). */
(function () {
  "use strict";
  if (!window.FIELD || !window.Kit) { document.querySelector("#try").insertAdjacentHTML("beforebegin", '<p class="notice"><b>The data for this page did not load.</b> Please reload the page.</p>'); return; }
  const { esc, REG, med, regCol, mark, swatch, pic, ticks } = window.Kit, F = window.FIELD, S = F.stats;
  const $ = s => document.querySelector(s), nf = v => Math.round(v).toLocaleString("en-GB"), pct = v => Math.round(100 * v) + "%";
  const U = F.places.map((r, i) => ({ i, id: r[0], n: r[1], w: r[2], city: r[3], c: r[4], r: r[5], kind: r[6], site: r[7], top: r[8], all: r[9], m: r[10], lo: r[11], hi: r[12], t: r[13], g: r[14], gk: r[15], xy: r[16], near: r[17], why: r[18], also: r[19], s: r[20] }));
  const A = F.aspects, NA = A.length, KNOW = NA, LOW = 30, BY = Object.assign(Object.create(null), Object.fromEntries(U.map(u => [u.id, u.i]))), IX = Object.fromEntries(A.map((a, i) => [a[0], i])), LAB = Object.fromEntries(A.map(a => [a[0], a[1]]));
  const CK = Object.fromEntries(F.check.map(c => [c[0], { size: c[1], special: c[2], n: c[3], low: c[4], src: c[5] }]));
  const low1 = s => /^(?!A )([A-Z][A-Z0-9]|[A-Z] |Turing)/.test(s) ? s : s[0].toLowerCase() + s.slice(1), where = u => u.n.includes(",") || u.n.includes(u.city) ? u.c : `${u.city}, ${u.c}`;
  const LOOSE = F.stats.loose, WAIT = F.stats.wait; // single subjects are counted beyond the field's own papers
  const FACT = { top: "Highly cited papers", all: "Papers", know: "How well Claude knows them" };
  Object.assign(LAB, FACT);
  const CC = c => ({ "United States": "US", "United Kingdom": "UK" })[c] || c;
  // a value: Claude's aspect, how well it knows the place, papers in all ("all", "top") or on one aspect ("n:aspect"). null: below the last one listed
  const val = (u, k) => k in IX ? u.m[IX[k]] : k === "know" ? u.m[KNOW] : k === "top" || k === "all" ? u[k] : u.t[IX[k.slice(2)] - 1];
  const floor = k => k === "top" ? S.lowTop : k === "all" ? S.lowAll : k.startsWith("n:") ? CK[k.slice(2)].low : 0, isLog = k => k === "top" || k === "all" || k.startsWith("n:");
  const label = k => k.startsWith("n:") ? `Papers: ${low1(LAB[k.slice(2)])}` : LAB[k], show = (k, v) => v === null ? `under ${nf(floor(k))}` : nf(v);
  const st = { a: BY[F.start] ?? 0, b: -1, asp: A[1][0], mode: "axes", x: "top", y: "cracked", reg: "", sort: "cracked", dir: -1 };

  /* ---- the model */
  try { window.Lab.models[F.key]($("#lab"), window.Lab); } catch (e) { console.error(e); $("#try").hidden = true; }

  document.querySelectorAll("[data-s]").forEach(e => { const v = S[e.dataset.s]; e.textContent = e.dataset.f === "pct" ? pct(v) : v; });

  /* ---- who is known for what */
  function drawKnown() {
    const k = st.asp, j = IX[k], c = CK[k], q = c ? "n:" + k : "top";
    $("#asp").innerHTML = A.slice(1).map(a => `<button type="button" data-k="${a[0]}" aria-pressed="${a[0] === k}">${a[1]}</button>`).join("");
    $("#means").innerHTML = `<b>${esc(A[j][1])}:</b> ${esc(A[j][2])}.`;
    const L = U.filter(u => u.m[KNOW] >= LOW).sort((a, b) => b.m[j] - a.m[j]).slice(0, 10), P = U.filter(u => val(u, q) !== null).sort((a, b) => val(b, q) - val(a, q)).slice(0, 10);
    const row = (u, v, w, same) => `<div class="row${same ? " same" : ""}"><span><button type="button" data-u="${u.i}">${esc(u.n)}</button></span><span class="t"><i style="width:${w}%"></i></span><span class="n">${v}</span></div>`;
    $("#ka").innerHTML = L.map(u => row(u, Math.round(u.m[j]), u.m[j], P.includes(u))).join(""); const mx = val(P[0], q);
    $("#kbh").textContent = c ? "Papers, 2016–2025" : "Highly cited papers in the whole field"; $("#kb").innerHTML = P.map(u => row(u, nf(val(u, q)), 100 * val(u, q) / mx, L.includes(u))).join("");
    const n = L.filter(u => P.includes(u)).length;
    $("#khint").textContent = c ? `Bold: on both lists, ${n} of 10. Bigger places publish more on everything, so the list of papers favours size.${c.src === "inspire" ? " Counted on INSPIRE by arXiv category." : c.n ? ` ${nf(c.n)} papers in all.` : ""}` : WAIT ? "Papers on single aspects are still to be counted, so for now the second list shows the field as a whole. Bold: on both lists." : "There is no fair way to count this one from papers, so the second list shows the field as a whole. Bold: on both lists.";
  }

  /* ---- all places */
  const OPT = () => `<optgroup label="Claude's opinion">${A.map(a => `<option value="${a[0]}">${a[1]}</option>`).join("")}<option value="know">${FACT.know}</option></optgroup><optgroup label="Counted">${(WAIT ? ["top"] : ["top", "all"]).map(k => `<option value="${k}">${FACT[k]}</option>`).join("")}${F.check.map(c => `<option value="n:${c[0]}">${label("n:" + c[0])}</option>`).join("")}</optgroup>`;
  $("#ax").innerHTML = OPT(); $("#ay").innerHTML = OPT(); $("#ax").value = st.x; $("#ay").value = st.y;
  $("#names").innerHTML = U.map(u => `<option value="${esc(u.n)}">`).join("");
  $("#regs").innerHTML = `<button type="button" data-r="" aria-pressed="true" style="padding-left:10px">All</button>` + Object.entries(REG).filter(([r]) => U.some(u => u.r === r)).map(([r, [n]]) => `<button type="button" data-r="${r}" aria-pressed="false">${swatch(r, regCol(r))}${n}</button>`).join("");
  const picked = i => i === st.a || i === st.b;
  function draw() {
    const map = st.mode === "map", plot = $("#p1"), svg = plot.querySelector("svg"), W = plot.clientWidth, H = Math.round(Math.min(640, Math.max(420, W * .58))), nar = W < 600, m = map ? { l: 14, r: 14, t: 16, b: 14 } : { l: nar ? 46 : 60, r: nar ? 12 : 22, t: 18, b: 54 };
    document.querySelectorAll("[data-only]").forEach(e => { e.hidden = map; }); $("#mode").querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", b.dataset.k === st.mode));
    $("#gkey").hidden = !map; $("#regs").classList.toggle("plain", map); let g = "", pts, out = 0; // on the map the shapes are the groups, not the regions
    if (map) {
      pts = U.map(u => ({ i: u.i, x: m.l + 12 + u.xy[0] * (W - m.l - m.r - 24), y: m.t + 12 + (1 - u.xy[1]) * (H - m.t - m.b - 24) }));
      $("#gkey").innerHTML = F.groups.map((q, i) => `<span>${swatch(i, `var(--g${i})`)}${esc(q.name)} (${q.n})</span>`).join("");
    } else {
      const sc = (k, a, b) => { const lg = isLog(k), v = U.map(u => val(u, k)).filter(x => x !== null).map(x => lg ? Math.log10(Math.max(1, x)) : x); let lo = Math.min(...v), hi = Math.max(...v); const p = (hi - lo) * .05 || 1; lo -= p; hi += p; const f = x => a + (x - lo) / (hi - lo) * (b - a);
        const t = lg ? [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000].filter(x => Math.log10(x) >= lo && Math.log10(x) <= hi).filter((x, i, q) => q.length < 7 || /^(1|5)0*$/.test(x)).map(x => [nf(x), f(Math.log10(x))]) : ticks(lo, hi, nar ? 4 : 6).map(x => [x, f(x)]); return { at: x => f(lg ? Math.log10(Math.max(1, x)) : x), t }; };
      const X = sc(st.x, m.l, W - m.r), Y = sc(st.y, H - m.b, m.t);
      g += X.t.map(([v, x]) => `<line x1="${x}" x2="${x}" y1="${m.t}" y2="${H - m.b}" stroke="var(--grid)"/><text class="ax" x="${x}" y="${H - m.b + 17}" text-anchor="middle">${v}</text>`).join("") + Y.t.map(([v, y]) => `<line x1="${m.l}" x2="${W - m.r}" y1="${y}" y2="${y}" stroke="var(--grid)"/><text class="ax" x="${m.l - 7}" y="${y + 4}" text-anchor="end">${v}</text>`).join("");
      g += `<text class="axt" x="${(m.l + W - m.r) / 2}" y="${H - 12}" text-anchor="middle">${esc(label(st.x))} →</text><text class="axt" transform="translate(13 ${(m.t + H - m.b) / 2}) rotate(-90)" text-anchor="middle">${esc(label(st.y))} →</text>`;
      pts = U.filter(u => val(u, st.x) !== null && val(u, st.y) !== null).map(u => ({ i: u.i, x: X.at(val(u, st.x)), y: Y.at(val(u, st.y)) })); out = U.length - pts.length;
      const s = pts.find(p => p.i === st.a), u = U[st.a];
      if (s && st.x in IX) g += `<line x1="${X.at(u.lo[IX[st.x]])}" x2="${X.at(u.hi[IX[st.x]])}" y1="${s.y}" y2="${s.y}" stroke="var(--ink)" stroke-width="1.5"/>`;
      if (s && st.y in IX) g += `<line x1="${s.x}" x2="${s.x}" y1="${Y.at(u.lo[IX[st.y]])}" y2="${Y.at(u.hi[IX[st.y]])}" stroke="var(--ink)" stroke-width="1.5"/>`;
    }
    const seen = p => !st.reg || U[p.i].r === st.reg || picked(p.i), look = u => map ? [u.g, `var(--g${u.g})`] : [u.r, regCol(u.r)], put = p => { const u = U[p.i], [kind, col] = look(u), on = picked(p.i); return mark(kind, p.x, p.y, on ? 7.5 : 5, col, { on, low: u.m[KNOW] < LOW, dim: !seen(p) }); };
    const vis = pts.filter(seen); g += pts.filter(p => !seen(p)).map(put).join("") + vis.filter(p => !picked(p.i)).map(put).join("") + vis.filter(p => picked(p.i)).map(put).join("");
    g += window.Kit.labels(vis, [m.l + 2, m.t + 2, W - m.r, H - m.b - 2], p => (picked(p.i) ? 1e6 : 0) + U[p.i].m[KNOW] + Math.hypot((p.x - W / 2) / W, (p.y - H / 2) / H) * 60, nar ? 16 : 70, i => U[i].s, picked);
    svg.setAttribute("aria-label", map ? "Map of the places by speciality" : `${label(st.y)} against ${label(st.x)}, ${pts.length} places; the numbers are in the table below`); svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.style.height = H + "px"; svg.innerHTML = g;
    window.Kit.hover(plot, vis, i => { const u = U[i], best = A.slice(1).map((a, j) => [u.m[j + 1], a[1]]).sort((a, b) => b[0] - a[0]).slice(0, 2).map(x => low1(x[1]));
      return `<b>${esc(u.n)}</b><br>${pic(...look(u))}<span class="m">${esc(where(u))}</span><br>` + (map ? `Highest for ${esc(best.join(" and "))}` : `${esc(label(st.x))}: <b>${show(st.x, val(u, st.x))}</b><br>${esc(label(st.y))}: <b>${show(st.y, val(u, st.y))}</b>`) + `<br><span class="m">Claude knows them: ${Math.round(u.m[KNOW])}/100</span>`; }, select);
    $("#csub").textContent = map ? "Places close together are known for the same things, however famous they are. Each shape is one of four groups found by a clustering method and named after what its members share, if anything." : "Each mark is one place. Pick any two of Claude's opinions or our counts for the axes.";
    $("#chint").textContent = (S.low ? `Hollow marks: Claude says it knows little about these people (below ${LOW} out of 100), so it is mostly guessing. That covers ${S.low} of ${S.n}. ` : `Claude says it knows something about every place here (${LOW} out of 100 or more). `) + (out ? `${out === 1 ? "One place is" : `${out} places are`} not shown, because ${out === 1 ? "its" : "their"} count is below the last one OpenAlex lists. ` : "") + (map ? "" : "Lines on the selected mark span the lowest and highest of the four runs. ") + "Click a mark to open its profile.";
  }

  /* ---- one place */
  const link = i => `<button class="btn" type="button" data-u="${i}">${esc(U[i].n)}</button>`;
  $("#ua").innerHTML = [...U].sort((a, b) => a.n.localeCompare(b.n)).map(u => `<option value="${u.i}">${esc(u.n)}</option>`).join(""); $("#ub").innerHTML = `<option value="-1">nobody</option>` + $("#ua").innerHTML;
  const MED = A.map((_, j) => med(U.map(u => u.m[j])));
  function drawProfile() {
    const a = U[st.a], b = st.b >= 0 ? U[st.b] : null; $("#ua").value = st.a; $("#ub").value = st.b; $("#profile h2").setAttribute("aria-label", "One place up close: " + a.n);
    $("#pkey").innerHTML = `<span><i class="dot"></i>${esc(a.n)}</span>` + (b ? `<span><i class="dot b"></i>${esc(b.n)}</span>` : "") + `<span><i class="rng"></i>range of four runs</span><span><i class="med"></i>typical place</span>`;
    $("#prof").parentNode.style.setProperty("--a", regCol(a.r));
    $("#prof").innerHTML = A.map(([k, l, t], j) => `<div class="row" title="${esc(t)}"><span>${esc(l)}</span><span class="t"><i class="med" style="left:${MED[j]}%"></i><i class="rng" style="left:${a.lo[j]}%;width:${a.hi[j] - a.lo[j]}%"></i>${b ? `<i class="dot b" style="left:${b.m[j]}%"></i>` : ""}<i class="dot" style="left:${a.m[j]}%"></i></span><span class="n">${Math.round(a.m[j])}${b ? ` <span>/ ${Math.round(b.m[j])}</span>` : ""}</span></div>`).join("");
    $("#alike").innerHTML = `<h3>Known for the same things</h3><div class="near">${a.near.map(link).join("")}</div>${Object.keys(a.also).length ? `<h3>The same place in other fields</h3><div class="near">${Object.entries(a.also).map(([k, id]) => `<a class="btn" href="../${k}/#p=${id}">${F.names[k]}</a>`).join("")}</div>` : ""}`;
    const know = Math.round(a.m[KNOW]), rank = k => a[k] === null ? "" : ` <span class="m">${ord(1 + U.filter(u => u[k] > a[k]).length)} of ${S.n}</span>`, here = F.found.filter(f => f[4] === a.id);
    const spec = F.check.map(c => [c[0], a.t[IX[c[0]] - 1]]).filter(x => x[1] > 0).sort((x, y) => y[1] - x[1]).slice(0, 4);
    $("#facts").innerHTML = `<h3>${esc(a.n)}</h3><p>${esc(where(a))}${a.w ? `; ${esc(a.w)}` : ""}. Claude says it knows these people <b>${know}/100</b>${know < LOW ? ", so treat the ratings as guesses" : ""}.${a.why ? ` Added by us: ${esc(a.why)}.` : ""}</p>
      <h3>Counted, 2016–2025</h3><table><tbody>${WAIT ? "" : `<tr><td>Papers in the field</td><td class="n">${show("all", a.all)}${rank("all")}</td></tr>`}<tr><td>Highly cited</td><td class="n">${show("top", a.top)}${rank("top")}</td></tr>${spec.length ? `<tr class="by"><td colspan="2">Papers by subject; one can count for several${LOOSE ? ", and some fall outside the total above" : ""}</td></tr>` : ""}${spec.map(([k, v]) => `<tr><td>${esc(LAB[k])}</td><td class="n">${nf(v)}</td></tr>`).join("")}</tbody></table>
      ${here.length ? `<h3 style="margin-top:16px">Found out here</h3><p>${here.map(f => `${f[0]}: ${esc(f[2])} <a href="https://doi.org/${f[5]}">${esc(f[1])}</a>`).join("<br>")}</p>` : ""}
      ${a.site ? `<p><a href="../../university/#${encodeURIComponent(a.site).replace("%3A", ":")}">Its page in the university profiles</a></p>` : ""}`;
  }
  const ord = n => n + (n % 100 > 10 && n % 100 < 14 ? "th" : ["th", "st", "nd", "rd"][n % 10] || "th");

  /* ---- discoveries */
  $("#tl").innerHTML = F.found.map(f => `<li><b class="y">${f[0]}</b><div><p>${esc(f[2])}</p><p class="m">${f[4] ? f[3].replace(/^[^;]+/, t => `<button type="button" data-u="${BY[f[4]]}">${t}</button>`) : f[3]} · <a href="https://doi.org/${f[5]}">${esc(f[1])}</a></p></div></li>`).join("");

  /* ---- opinion against papers */
  function drawCheck() {
    if (WAIT) return;
    const bar = (j, w) => `<i style="width:${w};background:var(--g${j});${Paint.stripes(j)}"></i>`;
    $("#ckey").innerHTML = ["rated higher when it publishes more", "knows the speciality"].map((t, j) => `<span>${bar(j, "18px")}${t}</span>`).join("");
    $("#cbars").innerHTML = [...F.check].sort((a, b) => b[1] - a[1]).map(c => `<div class="duo"><span>${esc(LAB[c[0]])}</span><span class="b">${[1, 2].map(j => bar(j - 1, Math.max(0, 100 * c[j]) + "%")).join("")}</span><span class="n">${c[1].toFixed(2)}<br>${c[2].toFixed(2)}</span></div>`).join("");
  }
  { const EAST = S.gap <= -8 && S.rest - S.brilliant >= .1 ? ` East Asia explains part of the difference. With the same number of highly cited papers, Claude rates places there about ${Math.round(-S.gap)} points lower than places in the United States; among all other places the link is ${S.rest.toFixed(2)}.` : "";
    const word = v => v >= .75 ? "closely" : v >= .5 ? "fairly well" : v >= .3 ? "loosely" : v >= .15 ? "only faintly" : "hardly at all", best = [...F.check].sort((a, b) => b[2] - a[2]), un = A.slice(1).filter(a => !CK[a[0]]).map(a => `“${a[1]}”`);
    if (WAIT) { $("#check .two").classList.remove("two"); $("#ckey").parentNode.remove(); $("#cksub").textContent = "So far we can compare one thing: brilliance against highly cited papers. The papers on single aspects are still to be counted.";
      $("#csay").innerHTML = `<h3>What this says</h3><p>Claude's score for technical brilliance follows the number of highly cited papers <b>${word(S.brilliant)}</b> (rank correlation ${S.brilliant.toFixed(2)}, where 1 is the same order and 0 means no link). It follows how well Claude says it knows a place far more closely (${S.halo.toFixed(2)}): the places it knows get the higher marks.${EAST}</p>`; } else
    $("#csay").innerHTML = `<h3>What this says</h3><p>The numbers are rank correlations: 1 means the same order, 0 means no link.</p><p>Claude's score for technical brilliance follows the number of highly cited papers <b>${word(S.brilliant)}</b> (${S.brilliant.toFixed(2)}). It follows how well Claude says it knows a place far more closely (${S.halo.toFixed(2)}): the places it knows get the higher marks.${EAST}</p><p>On single aspects it follows the papers on that subject ${word(S.size)} (${S.size.toFixed(2)} on average).</p><p>To set overall reputation aside, we take each score minus the place's own average and compare it with the share of the place's papers on that subject. The match is ${S.special.toFixed(2)} on average: Claude knows what places specialise in <b>${word(S.special)}</b>. It does best on ${low1(LAB[best[0][0]])} (${best[0][2].toFixed(2)}) and worst on ${low1(LAB[best.at(-1)[0]])} (${best.at(-1)[2].toFixed(2)}). Only places with a count enter here: ${Math.min(...F.check.map(c => c[6]))} to ${Math.max(...F.check.map(c => c[6]))} of ${S.n}, depending on the aspect.</p><p>Single subjects are counted by automatic keywords, which cover some of them only in part. A low match can be the fault of the count, not of Claude.</p>${un.length ? `<p>We found no fair count for ${un.length > 1 ? un.slice(0, -1).join(", ") + " or " + un.at(-1) : un[0]}. There you have only Claude's word.</p>` : ""}`; }

  /* ---- dinner: one number per field, because some of these groups are only a handful of people */
  { const D = Object.values(F.dinner).map(d => Math.round(d.mean)), me = Math.round(F.dinner[F.key].mean); $("#din").innerHTML = `<b>And at the conference dinner?</b> As with the students, we asked how much you'd dread being seated next to them. ${F.name} gets ${me} out of 100. All ${D.length} subjects land between ${Math.min(...D)} and ${Math.max(...D)}, too close to tell apart. Some of these groups are only a handful of people, so we don't show this score by place.`; }

  /* ---- table */
  function drawTable() {
    const cols = [["n", "Place"], ["c", "Country"], ["know", "Known to Claude"], ...A.map(a => [a[0], a[1]]), ["top", "Highly cited papers"]], get = (u, k) => k === "n" || k === "c" ? u[k] : val(u, k);
    const R = [...U].sort((a, b) => { const x = get(a, st.sort), y = get(b, st.sort); return (typeof x === "string" ? x.localeCompare(y) : (x ?? -1) - (y ?? -1)) * st.dir || a.n.localeCompare(b.n); });
    $("#full").innerHTML = `<thead><tr>${cols.map(([k, l]) => `<th${k === "n" || k === "c" ? "" : ' class="n"'}${k === st.sort ? ` aria-sort="${st.dir > 0 ? "ascending" : "descending"}"` : ""}><button type="button" data-k="${k}">${esc(l)}${k === st.sort ? (st.dir > 0 ? " ↑" : " ↓") : ""}</button></th>`).join("")}</tr></thead><tbody>${R.map(u => `<tr>${cols.map(([k]) => k === "n" ? `<th scope="row"><button type="button" data-u="${u.i}">${esc(u.n)}</button></th>` : k === "c" ? `<td>${esc(CC(u.c))}</td>` : `<td class="n">${show(k, val(u, k))}</td>`).join("")}</tr>`).join("")}</tbody>`;
  }

  /* ---- choosing */
  const address = () => history.replaceState(null, "", "#p=" + U[st.a].id + (st.b >= 0 ? "&v=" + U[st.b].id : ""));
  function select(i, stay) { st.a = +i; if (st.b === st.a) st.b = -1; drawProfile(); draw(); address(); if (stay) return; const h = $("#profile h2"); h.tabIndex = -1; h.focus({ preventScroll: true }); $("#profile").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" }); }
  document.addEventListener("click", e => { const u = e.target.closest("[data-u]"); if (u) return select(u.dataset.u);
    const a = e.target.closest("#asp button"), m = e.target.closest("#mode button"), r = e.target.closest("#regs button"), h = e.target.closest("#full thead th button");
    if (a) { st.asp = a.dataset.k; drawKnown(); $(`#asp [data-k="${st.asp}"]`).focus(); }
    if (m) { st.mode = m.dataset.k; draw(); }
    if (r) { st.reg = r.dataset.r; $("#regs").querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", b === r)); draw(); }
    if (h) { const k = h.dataset.k; st.dir = st.sort === k ? -st.dir : k === "n" || k === "c" ? 1 : -1; st.sort = k; drawTable(); $(`#full th button[data-k="${k}"]`).focus(); } });
  $("#ax").onchange = e => { st.x = e.target.value; draw(); }; $("#ay").onchange = e => { st.y = e.target.value; draw(); };
  $("#ua").onchange = e => select(e.target.value, true); $("#ub").onchange = e => { st.b = +e.target.value === st.a ? -1 : +e.target.value; drawProfile(); draw(); address(); };
  // short names, no accents and any kind of apostrophe work too
  const fold = s => s.normalize("NFD").replace(/[\u0300-\u036f'’]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
  $("#find").oninput = e => { const q = fold(e.target.value), is = U.filter(x => fold(x.s) === q || fold(x.n) === q), L = is.length ? is : U.filter(x => fold(x.n + " " + x.s + " " + x.w).includes(q)); if (q.length > 2 && L.length === 1) select(L[0].i, true); };
  const hash = () => { const at = k => { const p = new RegExp(`[#&]${k}=([^&]+)`).exec(location.hash); return p ? BY[p[1]] : undefined; }, v = at("v"); if (v !== undefined && v !== at("p")) st.b = v; return at("p"); };
  addEventListener("hashchange", () => { const i = hash(); if (i !== undefined) select(i); });
  { const i = hash(); if (typeof i === "number") { st.a = i; requestAnimationFrame(() => $("#profile").scrollIntoView()); } }
  drawKnown(); drawProfile(); drawCheck(); drawTable(); draw(); Paint.redraw(() => { window.Kit.renew(); drawCheck(); draw(); }); let w = innerWidth; addEventListener("resize", () => { if (innerWidth !== w) { w = innerWidth; draw(); } });
})();
