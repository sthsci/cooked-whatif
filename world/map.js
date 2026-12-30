/* The world map of every university (world/map.html): draws the land from world/data/land.js and a dot for each university
   from world/data/map.js, on the Equal Earth projection, and lets you drag, zoom, colour, filter and pick one. Seen whole, the
   crowds are a halftone (assets/halftone.js): bigger dots where there are more universities, in the colour of those around.
   Colours and shapes come from assets/paint.js, so the accessible mode works here too. */
(function () {
  "use strict";
  const M = window.MAP, LAND = window.LAND, F = M.fields, U = M.unis;
  const I = {}; F.forEach((k, i) => I[k] = i);
  const $ = id => document.getElementById(id);
  const cv = $("map"), g = cv.getContext("2d"), wrap = $("mapwrap");
  const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const nf = n => n == null ? "–" : n.toLocaleString("en-GB");
  const REGIONS = { eu: "Europe", na: "North America", sam: "South America", anz: "Australia & NZ", ea: "East Asia", sa: "South & Southeast Asia", me: "Middle East", af: "Africa" };
  const EDS = ["eu", "na", "sam", "sa", "ea", "anz", "me", "af"];   // the order of the key; the shape of each is Paint's

  // ---------------------------------------------------------------- the measures that can be coloured
  const MEAS = {
    ed: { label: "Region", kind: "cat" },
    group: { label: "Profile group", kind: "cat" },
    papers: { label: "Papers 2021–2024", kind: "num", log: true, fmt: nf },
    top10: { label: "Highly cited papers", kind: "num", fmt: v => v.toFixed(1) + "%" },
    profile: { label: "Wikipedia languages", kind: "num", log: true, fmt: nf },
    ai: { label: "AI exposure", kind: "num", fmt: v => v.toFixed(3) },
    retractions: { label: "Retractions per 10,000", kind: "num", log: true, fmt: v => v.toFixed(1) },
    tuition: { label: "Tuition a year", kind: "num", log: true, fmt: v => "$" + nf(v) },
    age: { label: "Years since founded", kind: "num", fmt: nf },
    near: { label: "Papers within 25 km", kind: "num", log: true, fmt: nf },
    stations: { label: "Stations within 2 km", kind: "num", fmt: nf },
    pax: { label: "Air passengers within 100 km", kind: "num", log: true, fmt: nf },
    conf: { label: "Conferences 2016–2025 in its town", kind: "num", log: true, fmt: nf },
  };

  // ---------------------------------------------------------------- Equal Earth (Šavrič, Patterson & Jenny 2018): equal areas, so a crowd is a real crowd
  const A1 = 1.340264, A2 = -0.081106, A3 = 0.000893, A4 = 0.003796, R3 = Math.sqrt(3);
  function project(lat, lng) {
    const p = lat * Math.PI / 180, l = lng * Math.PI / 180, t = Math.asin(R3 / 2 * Math.sin(p)), t2 = t * t;
    return [2 * R3 * l * Math.cos(t) / (3 * (9 * A4 * t2 * t2 * t2 * t2 + 7 * A3 * t2 * t2 * t2 + 3 * A2 * t2 + A1)),
            -(A1 * t + A2 * t2 * t + A3 * t2 * t2 * t2 * t2 * t + A4 * t2 * t2 * t2 * t2 * t2 * t)];
  }
  const X0 = project(0, 180)[0], Y0 = -project(90, 0)[1];                      // half the width and height of the whole world
  const EDGE = [];                                                             // the outline of the whole world: the two meridians at 180 degrees
  for (let lat = 90; lat >= -90; lat -= 1.5) EDGE.push(project(lat, -180));
  for (let lat = -90; lat <= 90; lat += 1.5) EDGE.push(project(lat, 180));

  /* The land, projected once. An outline across the 180th meridian (Chukotka, Fiji) jumps from one edge of the map to the other;
     it is drawn whole at both edges instead, and the map's own edge cuts off what sticks out. */
  const RINGS = [];
  for (const ring of LAND.land) {
    let turn = 0; const lng = ring.map((p, i) => { if (i) { const d = p[0] - ring[i - 1][0]; if (d > 180000) turn -= 360000; else if (d < -180000) turn += 360000; } return p[0] + turn; });
    const lo = Math.min(...lng), hi = Math.max(...lng), around = hi - lo > 359000;                                           // Antarctica goes all the way round
    for (const by of around || (lo >= -180000 && hi <= 180000) ? [0] : lo < -180000 ? [0, 360000] : [0, -360000]) RINGS.push(ring.map((p, i) => project(p[1] / 1000, ((around ? p[0] : lng[i]) + by) / 1000)));
  }

  // ---------------------------------------------------------------- what is on screen
  const view = { k: 1, x: 0, y: 0 };                                           // k: how far in; x, y: the middle, in projected units
  let W = 900, H = 500, dpr = 1, scale = 1;
  const sx = p => W / 2 + (p[0] - view.x) * scale * view.k;
  const sy = p => H / 2 + (p[1] - view.y) * scale * view.k;

  function size() {
    const box = wrap.getBoundingClientRect(); W = Math.max(320, Math.round(box.width)); H = Math.round(Math.min(620, Math.max(360, W * .52)));
    dpr = Math.min(2, window.devicePixelRatio || 1); cv.width = W * dpr; cv.height = H * dpr; cv.style.height = H + "px";
    g.setTransform(dpr, 0, 0, dpr, 0, 0); scale = Math.min(W / (2 * X0), H / (2 * Y0)) * .98; draw();
  }

  // ---------------------------------------------------------------- which universities are drawn
  const state = { as: "halftone", by: "ed", size: "papers", country: "", q: "", sort: "papers", off: new Set(), pick: null };
  const has = u => u[I.lat] != null;
  function keys() {                                                            // the groups of the colour, in order
    if (state.by === "ed") return EDS.map(e => ({ id: e, name: REGIONS[e], shape: Paint.REGION[e] }));
    if (state.by === "group") return M.groups.map((n, i) => ({ id: i, name: n, shape: i }));
    return [];
  }
  const keyOf = u => state.by === "ed" ? u[I.ed] : u[I.group];
  function shown(u) {
    if (!has(u)) return false;
    if (state.country && u[I.country] !== state.country) return false;
    if (MEAS[state.by].kind === "cat" && state.off.has(String(keyOf(u)))) return false;
    if (state.q) { const s = (u[I.name] + " " + u[I.short] + " " + u[I.where] + " " + u[I.country]).toLowerCase(); if (!s.includes(state.q)) return false; }
    return true;
  }

  // ---------------------------------------------------------------- colours
  const CAT = i => css("--" + (state.by === "ed" ? EDS[i] : ["eu", "ea", "af", "na", "sa", "me", "anz", "sam"][i % 8]));
  let lo = 0, hi = 1, logged = false;
  function range() {
    const k = state.by; if (MEAS[k].kind !== "num") return;
    const v = U.filter(u => has(u) && u[I[k]] != null).map(u => u[I[k]]).sort((a, b) => a - b);
    if (!v.length) { lo = 0; hi = 1; return; }
    logged = !!MEAS[k].log && v[0] > 0;
    const q = p => v[Math.min(v.length - 1, Math.floor(p * (v.length - 1)))];
    lo = q(.02); hi = q(.98); if (hi <= lo) hi = lo + 1;
  }
  const norm = v => { const f = logged ? Math.log : (x => x); return Math.max(0, Math.min(1, (f(Math.max(v, 1e-9)) - f(Math.max(lo, 1e-9))) / (f(Math.max(hi, 1e-9)) - f(Math.max(lo, 1e-9))))); };
  const RAMP = { retractions: "incandescent", tuition: "ylorbr", ai: "sunset" };
  function colour(u) {
    const k = state.by;
    if (MEAS[k].kind === "cat") { const i = k === "ed" ? EDS.indexOf(u[I.ed]) : u[I.group]; return i < 0 ? css("--ink-3") : CAT(i); }
    const v = u[I[k]]; if (v == null) return "";
    return k === "ai" ? Paint.div((norm(v) - .5) * 2, "sunset") : Paint.seq(norm(v), RAMP[k] || "iridescent");
  }
  const shapeOf = u => MEAS[state.by].kind !== "cat" ? 0 : state.by === "ed" ? (Paint.REGION[u[I.ed]] ?? 8) : u[I.group] % 9;

  // ---------------------------------------------------------------- how big each dot is
  function radius(u) {
    const z = Math.min(2.2, .75 + .45 * Math.sqrt(view.k));
    if (state.size === "same") return 2.6 * z;
    const v = u[I[state.size === "papers" ? "papers" : "profile"]];
    if (v == null) return 2.1 * z;
    const m = state.size === "papers" ? 40000 : 320;
    return z * (1.8 + 5.2 * Math.sqrt(Math.min(1, v / m)));
  }

  // ---------------------------------------------------------------- the halftone
  const NEAR = 5, FEW = 40;                                                    // from this zoom, for this few, or in one country, each university has its own dot
  let order = [], lone = { key: "", most: 1 };
  const crowd = () => state.as === "halftone" && view.k < NEAR && order.length > FEW && !state.country;
  function landPath(c) { for (const ring of RINGS) { for (let i = 0; i < ring.length; i++) { const x = sx(ring[i]), y = sy(ring[i]); i ? c.lineTo(x, y) : c.moveTo(x, y); } c.closePath(); } }
  function edgePath(c) { c.beginPath(); EDGE.forEach((q, i) => { const x = sx(q), y = sy(q); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.closePath(); }
  function halftone() {
    const at = order.map(u => { const q = project(u[I.lat], u[I.lng]); return [sx(q), sy(q)]; }), wide = Math.max(4.6, Math.min(12, W / 112)), blur = wide * Math.sqrt(view.k);
    const key = [W, order.length, state.country, state.q, state.by, [...state.off]].join("|");
    if (lone.key !== key) {                                                    // the densest place of the whole world sets full ink, so that dragging changes nothing
      const s0 = scale; lone = { key, most: Halftone.field(order.map(u => { const q = project(u[I.lat], u[I.lng]); return [W / 2 + q[0] * s0, H / 2 + q[1] * s0]; }), W, H, wide).most };
    }
    const full = Math.max(1, lone.most / Math.pow(view.k, 1.3)), all = Halftone.field(at, W, H, blur), on = Halftone.mask(W, H, landPath, at), bare = css("--ink-3"), shape = new Map();
    let ink;
    if (MEAS[state.by].kind === "cat") {                                       // the region, or group, most of the universities around belong to
      ink = Halftone.inks(keys().map((key, i) => { shape.set(CAT(i), key.shape); return [CAT(i), at.filter((_, j) => String(keyOf(order[j])) === String(key.id))]; }), W, H, blur, bare);
    } else {                                                                   // the average of the universities around that have a figure
      const some = at.map((p, j) => [p[0], p[1], order[j][I[state.by]]]).filter(p => p[2] != null).map(p => [p[0], p[1], norm(p[2])]);
      const n = Halftone.field(some.map(p => [p[0], p[1]]), W, H, blur), sum = Halftone.field(some, W, H, blur), ramp = d => state.by === "ai" ? Paint.div((d - .5) * 2, "sunset") : Paint.seq(d, RAMP[state.by] || "iridescent"), hues = Array.from({ length: 33 }, (_, i) => ramp(i / 32));
      ink = (x, y) => { const v = n.at(x, y); return v < .04 ? bare : hues[Math.round(Math.max(0, Math.min(1, sum.at(x, y) / v)) * 32)]; };
    }
    Halftone.screen(g, { w: W, h: H, cell: W < 560 ? 3.6 : 5.6, ox: sx([0, 0]), oy: sy([0, 0]), ink, tone: (x, y) => on(x, y) ? .06 + .94 * Math.min(1, Math.pow(all.at(x, y) / full, .6)) : 0,
      mark: Paint.on ? (c, col, x, y, r) => Paint.trace(c, shape.get(col) || 0, x, y, r) : null });
  }

  // ---------------------------------------------------------------- drawing
  function draw() {
    const ink = css("--ink"), line = css("--line"), card = css("--card");
    g.clearRect(0, 0, W, H);
    edgePath(g);                                                               // the world is an oval, not a rectangle: the sea stops at its edge
    g.save(); g.clip(); g.fillStyle = css("--chip"); g.fillRect(0, 0, W, H);
    // land
    g.beginPath(); landPath(g);
    g.fillStyle = css("--card"); g.fill("evenodd");
    g.strokeStyle = line; g.lineWidth = 1; g.beginPath();
    for (const ring of LAND.lines) { for (let i = 0; i < ring.length; i++) { const p = [ring[i][0] / 1000, ring[i][1] / 1000], q = project(p[1], p[0]), x = sx(q), y = sy(q); i && Math.abs(ring[i][0] - ring[i - 1][0]) < 180000 ? g.lineTo(x, y) : g.moveTo(x, y); } }   // a border across the 180th meridian starts again on the other side
    g.stroke();
    order = U.filter(shown); order.sort((a, b) => radius(a) - radius(b));      // the biggest last, so they sit on top
    const many = crowd(); if (many) halftone();
    g.restore();
    edgePath(g);
    g.strokeStyle = line; g.lineWidth = 1; g.stroke();
    // the universities
    let seen = 0;
    for (const u of order) {
      const q = project(u[I.lat], u[I.lng]), x = sx(q), y = sy(q); if (x < -20 || x > W + 20 || y < -20 || y > H + 20) continue;
      seen++; if (many) continue; const c = colour(u), r = radius(u);
      if (!c) { g.beginPath(); g.arc(x, y, r, 0, 7); g.strokeStyle = css("--ink-3"); g.lineWidth = 1.2; g.stroke(); continue; }
      Paint.dot(g, shapeOf(u), x, y, r, c, { w: r > 3 ? .8 : 0, ring: card });
    }
    if (state.pick && shown(state.pick)) {                                     // the one that is picked: a ring around it
      const q = project(state.pick[I.lat], state.pick[I.lng]), x = sx(q), y = sy(q);
      g.beginPath(); g.arc(x, y, radius(state.pick) + 6, 0, 7); g.strokeStyle = ink; g.lineWidth = 2; g.stroke();
    }
    $("shown").textContent = `${nf(seen)} of ${nf(M.n)} universities on the map${state.country ? ` in ${state.country}` : ""}${state.q ? `, matching “${state.q}”` : ""}. ${M.no_place} have no campus to place: they teach only online.` +
      (many ? ` More ink means more universities around, ${MEAS[state.by].kind === "cat" ? "in the colour most of them have" : "in the colour of their average"}; the faintest dots are only land. Zoom in, or pick a country, and each university gets its own dot.` : "");
    $("size").disabled = many; cv.setAttribute("aria-label", many ? `A world map in halftone: more ink where there are more of the ${nf(M.n)} universities` : `A world map with a dot for each of the ${nf(M.n)} universities`);
  }

  // ---------------------------------------------------------------- the key under the controls
  function drawKeys() {
    const box = $("keys"), k = state.by, m = MEAS[k]; box.innerHTML = "";
    const add = (h) => box.insertAdjacentHTML("beforeend", h);
    add(`<span class="lt">${m.label}</span>`);
    if (m.kind === "cat") {
      const count = {}; U.forEach(u => { if (has(u) && (!state.country || u[I.country] === state.country)) { const key = String(keyOf(u)); count[key] = (count[key] || 0) + 1; } });
      keys().forEach((key, i) => {
        const on = !state.off.has(String(key.id));
        add(`<button type="button" data-key="${key.id}" aria-pressed="${on}">${Paint.icon(key.shape, CAT(i), 12)} ${key.name} <small>${nf(count[String(key.id)] || 0)}</small></button>`);
      });
      box.querySelectorAll("button").forEach(b => b.onclick = () => { const id = b.dataset.key; state.off.has(id) ? state.off.delete(id) : state.off.add(id); drawKeys(); draw(); });
    } else {
      range();
      const f = v => k === "ai" ? Paint.div((norm(v) - .5) * 2, "sunset") : Paint.seq(norm(v), RAMP[k] || "iridescent");
      add(`<span class="ramp">${m.fmt(lo)} <i style="background:${Paint.gradient(t => f(lo + (hi - lo) * t))}"></i> ${m.fmt(hi)}${hi < Math.max(...U.map(u => u[I[k]] ?? 0)) ? " and more" : ""}</span>`);
      add(`<span class="ramp"><svg class="mk" width="12" height="12" viewBox="-7 -7 14 14" aria-hidden="true"><circle r="5" fill="none" stroke="${css("--ink-3")}" stroke-width="1.6"/></svg> no figure</span>`);
    }
  }

  // ---------------------------------------------------------------- what the tooltip and the card say
  function near(ex, ey, most = 16) {
    let best = null, bd = most * most;
    for (const u of order) { const q = project(u[I.lat], u[I.lng]), dx = sx(q) - ex, dy = sy(q) - ey, d = dx * dx + dy * dy; if (d < bd) { bd = d; best = u; } }
    return best;
  }
  const place = u => [...new Set([u[I.town], u[I.where], u[I.country]].filter(Boolean))].join(", ");
  let tip = null;
  function show(u, ex, ey) {
    if (!u) { if (tip) { tip.remove(); tip = null; } return; }
    if (!tip) { tip = document.createElement("div"); tip.className = "tip"; wrap.appendChild(tip); }
    const k = state.by, v = MEAS[k].kind === "num" ? u[I[k]] : null;
    tip.innerHTML = `<b>${u[I.name]}</b><span class="m">${place(u)}</span>` +
      (MEAS[k].kind === "num" ? `<span class="m">${MEAS[k].label}: ${v == null ? "no figure" : MEAS[k].fmt(v)}</span>` : "");
    tip.style.left = Math.min(W - 280, Math.max(6, ex + 14)) + "px"; tip.style.top = Math.max(6, ey - 10) + "px";
  }
  function card(u) {
    const box = $("one"); if (!u) return;
    const row = (name, v) => v == null ? "" : `<dt>${name}</dt><dd>${v}</dd>`;
    const site = u[I.site] ? `<a class="main" href="${u[I.site]}" rel="noopener">Its own website</a>` : "";
    box.innerHTML = `<h3>${u[I.name]}</h3><p class="m">${place(u)}${u[I.age] ? ` · founded ${new Date().getFullYear() - u[I.age]}` : ""}${u[I.group] >= 0 ? ` · ${M.groups[u[I.group]]}` : ""}</p>` +
      `<dl>${row("Papers 2021–2024", u[I.papers] == null ? null : nf(u[I.papers]))}${row("Highly cited", u[I.top10] == null ? null : u[I.top10].toFixed(1) + "%")}` +
      `${row("Wikipedia languages", u[I.profile] == null ? null : nf(u[I.profile]))}${row("AI exposure", u[I.ai] == null ? null : u[I.ai].toFixed(3))}` +
      `${row("Retractions per 10,000", u[I.retractions] == null ? null : u[I.retractions].toFixed(1))}${row("Tuition a year", u[I.tuition] == null ? null : "$" + nf(u[I.tuition]))}` +
      `${row("Papers within 25 km", u[I.near] == null ? null : nf(u[I.near]))}${row("Stations within 2 km", u[I.stations] == null ? null : nf(u[I.stations]))}` +
      `${row("Air passengers within 100 km", u[I.pax] == null || !u[I.pax] ? null : nf(u[I.pax]))}${row("Conferences in its town", u[I.conf] == null ? null : nf(u[I.conf]))}</dl>` +
      `<div class="go">${site}<a href="../university/?u=${encodeURIComponent(u[I.id])}">Its profile here</a></div>`;
  }
  function pick(u) { state.pick = u; card(u); draw(); if (u) location.replace("#u=" + encodeURIComponent(u[I.id])); }

  // ---------------------------------------------------------------- the places table: what each city has within reach
  const PL = (window.PROX && window.PROX.places) || [];
  const SORT = { papers: "papers", reach: "reach", conf: "conferences_2016_2025", stations: "stations_2km", pax: "air_pax_100km" };
  function places() {
    const body = $("cities").tBodies[0], key = SORT[state.sort] || "papers";
    const rows = PL.slice().sort((a, b) => b[key] - a[key]).slice(0, 15);
    body.innerHTML = rows.map(c => `<tr><td><button type="button" data-lat="${c.lat}" data-lng="${c.lng}">${c.place}</button><span class="m">, ${c.country}</span></td>` +
      `<td>${nf(c.unis)}</td><td>${nf(c.papers)}</td><td>${nf(c.stations_2km)}</td><td>${c.air_pax_100km ? nf(Math.round(c.air_pax_100km / 1e6)) + "m" : "–"}</td>` +
      `<td>${nf(c.conferences_2016_2025)}</td><td>${c.reach.toFixed(2)}</td></tr>`).join("");
    body.querySelectorAll("button").forEach(b => b.onclick = () => { const q = project(+b.dataset.lat, +b.dataset.lng); view.x = q[0]; view.y = q[1]; view.k = 14; draw(); });
  }

  // ---------------------------------------------------------------- whether strong universities sit together
  function stats() {
    const box = $("stats"), S = (window.PROX && window.PROX.stats) || {};
    if (!box || !Object.keys(S).length) return;
    const pp = v => v < .001 ? "p &lt; 0.001" : "p = " + v.toFixed(3);
    box.innerHTML = Object.keys(S).map(ed => {
      const s = S[ed], I = s.morans_i, clustered = s.p <= .05, spread = s.p >= .95;
      const verdict = clustered ? "Research clusters" : spread ? "Research is spread out" : "No pattern either way";
      const sense = clustered ? "A university with a lot of papers tends to have neighbours with a lot of papers."
        : spread ? "A university with a lot of papers tends to have quieter neighbours: the strong ones keep their distance."
        : "Strong and quiet universities sit next to each other about as often as chance would put them there.";
      let near = "";
      for (let j = 0; j < s.pcf.length; j++) if (s.pcf_p[j] <= .05 && s.pcf[j] > 1) {
        near = `${clustered ? "" : "Even so, w"}${clustered ? "W" : ""}ithin ${s.pcf_edges[j + 1]} km the strongest tenth have ${s.pcf[j].toFixed(2)} times as many neighbours as the shuffle gives them.`; break;
      }
      const hot = clustered ? `<ol>${s.hot.slice(0, 3).map(h => `<li>${h.town || h.name} <span class="m">${h.z.toFixed(1)}</span></li>`).join("")}</ol>` : "";
      return `<div class="stat"><h3>${s.label}</h3><div class="big">${I > 0 ? "+" : ""}${I.toFixed(3)}</div>` +
        `<p><b>${verdict}.</b> Moran's I over ${nf(s.n)} universities, ${pp(s.p)}. ${sense} ${near}</p>` +
        `${hot ? "<p class=\"m\">The hottest neighbourhoods, by Getis-Ord G*:</p>" + hot : ""}</div>`;
    }).join("");
    const c = (window.PROX && window.PROX.counts) || {};
    $("statnote").innerHTML = `${nf(c.universities || 0)} universities have a place on the map; ${nf(c.with_station || 0)} have a station within 2 km, ${nf(c.with_airport || 0)} an airport within 100 km, ` +
      `and ${nf(c.with_conference || 0)} sit in a town that has held a conference. Written by <a href="scripts/proximity.py">world/scripts/proximity.py</a>, with ` +
      `<a href="https://www.muspan.co.uk/">MuSpAn</a>.`;
  }

  // ---------------------------------------------------------------- moving about
  let drag = null;
  cv.addEventListener("pointerdown", e => { cv.setPointerCapture(e.pointerId); drag = { x: e.offsetX, y: e.offsetY, moved: 0 }; });
  cv.addEventListener("pointermove", e => {
    if (drag) { const dx = e.offsetX - drag.x, dy = e.offsetY - drag.y; drag.moved += Math.abs(dx) + Math.abs(dy); view.x -= dx / (scale * view.k); view.y -= dy / (scale * view.k); drag.x = e.offsetX; drag.y = e.offsetY; clamp(); draw(); show(null); return; }
    const u = near(e.offsetX, e.offsetY); show(u, e.offsetX, e.offsetY);
  });
  cv.addEventListener("pointerup", e => { const d = drag; drag = null; if (d && d.moved < 5) { const u = near(e.offsetX, e.offsetY); if (u) pick(u); } });
  cv.addEventListener("pointerleave", () => show(null));
  cv.addEventListener("wheel", e => { e.preventDefault(); zoom(Math.exp(-e.deltaY * .002), e.offsetX, e.offsetY); }, { passive: false });
  cv.addEventListener("dblclick", e => zoom(2, e.offsetX, e.offsetY));
  cv.addEventListener("keydown", e => {
    const step = 40 / (scale * view.k), K = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
    if (K) { view.x += K[0] * step; view.y += K[1] * step; clamp(); draw(); e.preventDefault(); }
    else if (e.key === "+" || e.key === "=") { zoom(1.4); e.preventDefault(); }
    else if (e.key === "-") { zoom(1 / 1.4); e.preventDefault(); }
  });
  function zoom(f, ex = W / 2, ey = H / 2) {
    const k0 = view.k; view.k = Math.max(1, Math.min(60, view.k * f));
    const r = 1 / (scale * k0) - 1 / (scale * view.k);
    view.x += (ex - W / 2) * r; view.y += (ey - H / 2) * r; clamp(); draw();
  }
  function clamp() {
    const halfW = W / (2 * scale * view.k), halfH = H / (2 * scale * view.k);
    view.x = Math.max(-X0 + Math.min(halfW, X0), Math.min(X0 - Math.min(halfW, X0), view.x));
    view.y = Math.max(-Y0 + Math.min(halfH, Y0), Math.min(Y0 - Math.min(halfH, Y0), view.y));
  }
  $("zin").onclick = () => zoom(1.5); $("zout").onclick = () => zoom(1 / 1.5);
  $("zhome").onclick = () => { view.k = 1; view.x = 0; view.y = 0; draw(); };

  // ---------------------------------------------------------------- the controls
  $("as").onchange = e => { state.as = e.target.value; draw(); };
  $("by").onchange = e => { state.by = e.target.value; state.off.clear(); range(); drawKeys(); draw(); };
  $("size").onchange = e => { state.size = e.target.value; draw(); };
  $("country").onchange = e => { state.country = e.target.value; drawKeys(); draw(); };
  let typing = 0;
  $("q").oninput = e => { clearTimeout(typing); typing = setTimeout(() => { state.q = e.target.value.trim().toLowerCase(); draw(); if (state.q) { const hit = U.filter(shown); if (hit.length === 1) { const q = project(hit[0][I.lat], hit[0][I.lng]); view.x = q[0]; view.y = q[1]; view.k = Math.max(view.k, 20); pick(hit[0]); } } }, 180); };

  const C = [...new Set(U.map(u => u[I.country]))].sort();
  $("country").insertAdjacentHTML("beforeend", C.map(c => `<option value="${c}">${c}</option>`).join(""));
  $("country").options[0].textContent = `All ${C.length} countries`;

  // ---------------------------------------------------------------- start
  window.addEventListener("resize", () => { clearTimeout(window._mz); window._mz = setTimeout(size, 150); });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", draw);
  if (window.Paint && Paint.redraw) Paint.redraw(() => { drawKeys(); draw(); });
  const hash = new URLSearchParams(location.hash.slice(1));
  const wantCountry = hash.get("country");   // world/map.html#country=Japan opens on one country
  if (wantCountry && U.some(u => u[I.country] === wantCountry)) { state.country = wantCountry; $("country").value = wantCountry; }
  range(); drawKeys(); size(); places(); stats(); if ($("sort")) $("sort").onchange = e => { state.sort = e.target.value; places(); };
  const want = hash.get("u");
  const first = want && U.find(u => u[I.id] === want);
  if (first && has(first)) { const q = project(first[I.lat], first[I.lng]); view.x = q[0]; view.y = q[1]; view.k = 18; pick(first); }
})();
