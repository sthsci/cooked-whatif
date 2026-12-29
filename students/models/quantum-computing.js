/* The surface code with bit flips only: many poor qubits guard one good bit, and below one error rate a bigger code is a safer code. */
Lab.models["quantum-computing"] = (box, L) => {
  "use strict";
  const R = Math.random, SIZES = [3, 5, 9, 15], RATES = 32; // error rates in steps of half a per cent
  /* A code of size d. The checks sit on a grid of d rows and d - 1 columns; every line between two checks, or from a check to the left or right side, is a qubit.
     A flipped qubit sets off the checks at its two ends, so a chain of flips shows only where it stops. The bit is lost when flips and repairs together join the two sides. */
  function code(d) {
    const w = d - 1, n = d * w, V = n + 2 * d, A = [], B = [], X = [], Y = [], near = Array.from({ length: V }, () => []);
    const put = (a, b, x, y) => { near[a].push(A.length); near[b].push(A.length); A.push(a); B.push(b); X.push(x); Y.push(y); };
    for (let r = 0; r < d; r++) for (let c = 0; c < d; c++) put(c ? r * w + c - 1 : n + r, c < w ? r * w + c : n + d + r, c + .5, r);
    for (let r = 0; r < w; r++) for (let c = 0; c < w; c++) put(r * w + c, (r + 1) * w + c, c + 1, r + .5);
    const E = A.length, bytes = k => new Uint8Array(k), err = bytes(E), fix = bytes(E), ga = bytes(E), gb = bytes(E), alarm = bytes(V), left = bytes(V), odd = bytes(V), side = bytes(V), seen = bytes(V), up = new Int32Array(V), from = new Int32Array(V), order = new Int32Array(V);
    const top = v => { while (up[v] !== v) v = up[v] = up[up[v]]; return v; }, live = v => odd[v] && !side[v] ? 1 : 0;
    // union-find (Delfosse and Nickerson): a stain grows round every alarm, half a step at a time, until it holds an even number of alarms or touches a side. The repair is then found inside the stains
    function decode(film) {
      alarm.fill(0); fix.fill(0); ga.fill(0); gb.fill(0); seen.fill(0); let open = 0, k = 0, q = 0, lost = 0;
      for (let e = 0; e < E; e++) if (err[e]) { alarm[A[e]] ^= 1; alarm[B[e]] ^= 1; }
      for (let v = 0; v < V; v++) { up[v] = v; side[v] = v >= n ? 1 : 0; if (side[v]) alarm[v] = 0; left[v] = odd[v] = alarm[v]; open += odd[v]; }
      while (open > 0) {
        const full = []; for (let e = 0; e < E; e++) if (ga[e] + gb[e] < 2) { const a = live(top(A[e])), b = live(top(B[e])); if (a || b) { ga[e] += a; gb[e] += b; if (ga[e] + gb[e] > 1) full.push(e); } }
        for (const e of full) { const a = top(A[e]), b = top(B[e]); if (a !== b) { const was = live(a) + live(b); up[b] = a; odd[a] ^= odd[b]; side[a] |= side[b]; open += live(a) - was; } }
        if (film) film.push([ga.slice(), gb.slice()]);
      }
      const spread = () => { while (q < k) { const v = order[q++]; for (const e of near[v]) if (ga[e] + gb[e] > 1) { const u = A[e] === v ? B[e] : A[e]; if (!seen[u]) { seen[u] = 1; from[u] = e; order[k++] = u; } } } }, root = v => { seen[v] = 1; from[v] = -1; order[k++] = v; };
      for (let v = n; v < V; v++) root(v); spread(); for (let v = 0; v < n; v++) if (alarm[v] && !seen[v]) { root(v); spread(); }
      while (k--) { const v = order[k], e = from[v]; if (left[v] && e >= 0) { fix[e] = 1; left[v] = 0; left[A[e] === v ? B[e] : A[e]] ^= 1; } }
      for (let r = 0; r < d; r++) lost ^= err[r * d] ^ fix[r * d]; return lost; // an odd number of crossings of the left side
    }
    const roll = p => { for (let e = 0; e < E; e++) err[e] = R() < p ? 1 : 0; };
    // the line from side to side that lost the bit, for the picture
    function bridge() { const back = new Int32Array(V).fill(-2), list = []; for (let r = 0; r < d; r++) { back[n + r] = -1; list.push(n + r); } for (const v of list) { if (v >= n + d) { const path = []; for (let u = v; back[u] >= 0;) { const e = back[u]; path.push(e); u = A[e] === u ? B[e] : A[e]; } return path; } for (const e of near[v]) if (err[e] ^ fix[e]) { const u = A[e] === v ? B[e] : A[e]; if (back[u] === -2) { back[u] = e; list.push(u); } } } return []; }
    return { d, w, n, E, A, B, X, Y, err, fix, alarm, decode, roll, bridge, tally: Array.from({ length: RATES + 1 }, () => [0, 0]) };
  }
  const codes = SIZES.map(code); let C = codes[1], rate = 12, film = [], step = 0, wait = 0, lost = 0, path = [], hand = false, cur = -1, sweep = 0, told = "", since = 0;
  // the picture shows one round slowly; these are the thousands behind it
  const count = (c, i, times) => { const t = c.tally[i], p = i / 200; for (let j = 0; j < times; j++) { c.roll(p); t[1] += c.decode(); } t[0] += times; };
  const twin = SIZES.map(code), work = (i, ms) => { const t = performance.now(); do twin.forEach((c, j) => count(c, i, [80, 40, 10, 4][j])); while (performance.now() - t < ms); }, few = i => twin[3].tally[i][0];
  const measure = ms => { if (few(rate) < 6000 || !sweep) { if (few(rate) < 2e5) work(rate, ms); return; } let best = 1; for (let i = 1; i <= RATES; i++) if (few(i) < few(best)) best = i; if (few(best) < 1e4) work(best, ms); else sweep = 0; };
  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side"), END = () => film.length + 4;
  const place = (w, h) => { const u = Math.min((w - 40) / C.d, (h - 58) / (C.d - .4)), x0 = (w - u * C.d) / 2, y0 = 30 + (h - 56 - u * (C.d - 1)) / 2; return { u, X: x => x0 + u * x, Y: y => y0 + u * y }; };
  const S = L.canvas(stage, w => w < 460 ? w + 50 : Math.round(w * .84), "", (g, w, h) => {
    const { u, X, Y } = place(w, h), c = C, [ink, soft, line, rose, blue, gold, card] = ["--ink", "--ink-3", "--line", "--g1", "--link", "--gold", "--card"].map(L.css), end = step >= END(), vx = v => v < c.n ? v % c.w + 1 : v < c.n + c.d ? 0 : c.d, vy = v => v < c.n ? v / c.w | 0 : (v - c.n) % c.d;
    const seg = (e, f = 0, t = 1) => { const ax = X(vx(c.A[e])), ay = Y(vy(c.A[e])), bx = X(vx(c.B[e])), by = Y(vy(c.B[e])); return [[ax + (bx - ax) * f, ay + (by - ay) * f], [ax + (bx - ax) * t, ay + (by - ay) * t]]; };
    g.lineCap = "round"; const grown = step > 2 && film.length ? film[Math.min(film.length, step - 2) - 1] : null;
    if (grown) { g.globalAlpha = .3; for (let e = 0; e < c.E; e++) { if (grown[0][e]) L.line(g, seg(e, 0, grown[0][e] / 2), gold, u * .5); if (grown[1][e]) L.line(g, seg(e, 1 - grown[1][e] / 2, 1), gold, u * .5); } g.globalAlpha = 1; }
    if (end && lost) path.forEach(e => L.line(g, seg(e), ink, Math.min(13, u * .5)));
    for (let e = 0; e < c.E; e++) L.line(g, seg(e), line, 1);
    [0, c.d].forEach(x => L.line(g, [[X(x), Y(-.35)], [X(x), Y(c.d - .65)]], soft, 4)); // the two sides
    const thick = L.clamp(u * .16, 2.5, 6); for (let e = 0; e < c.E; e++) { if (c.err[e]) L.line(g, seg(e), rose, thick); if (step > film.length + 2 && c.fix[e]) L.line(g, seg(e, .1, .9), c.err[e] ? card : blue, c.err[e] ? thick * .45 : thick, c.err[e] ? [] : [thick * 1.2, thick * 1.5]); if (step > film.length + 2 && c.fix[e] && c.err[e]) L.line(g, seg(e, .1, .9), blue, thick * .45); }
    const q = L.clamp(u * .1, 1.7, 6); for (let e = 0; e < c.E; e++) { const x = X(c.X[e]), y = Y(c.Y[e]); if (c.err[e]) Paint.dot(g, 2, x, y, q * 1.5, rose, { w: 1 }); else L.dot(g, x, y, q, soft); }
    const s = L.clamp(u * .15, 2.6, 9); for (let v = 0; v < c.n; v++) { const x = X(vx(v)), y = Y(vy(v)), on = step > 1 && c.alarm[v]; g.fillStyle = on ? gold : card; g.strokeStyle = on ? ink : soft; g.lineWidth = on ? 1.4 : 1; const z = on ? s * 1.35 : s * .8; g.fillRect(x - z, y - z, 2 * z, 2 * z); g.strokeRect(x - z, y - z, 2 * z, 2 * z); if (on && s > 6) L.text(g, "!", x, y + .5, { a: "center", b: "middle", w: 800, s: Math.max(11.5, z * 1.6), c: Paint.ink(gold) }); }
    if (cur >= 0 && document.activeElement === S.c) { g.strokeStyle = ink; g.lineWidth = 2; g.beginPath(); g.arc(X(c.X[cur]), Y(c.Y[cur]), Math.max(8, u * .26), 0, 7); g.stroke(); }
    const flips = c.err.reduce((a, b) => a + b), alarms = c.alarm.reduce((a, b) => a + b), many = (k, s) => `${k} ${s}${k === 1 ? "" : "s"}`;
    L.text(g, end ? lost ? "The bit is lost." : flips ? "The bit survives." : "All quiet." : step < 2 ? many(flips, "qubit") + (flips === 1 ? " flips." : " flip.") : step === 2 ? `${many(alarms, "alarm")}. That is all the decoder sees.` : step <= film.length + 2 ? "Stains grow round the alarms." : "The repair, a guess.", 10, 18, { w: 650, s: 13, c: ink });
    L.text(g, `size ${c.d}: ${c.E} qubits for one bit`, w - 10, h - 8, { a: "right" });
  });
  const key = L.add(stage, "p", "fine"), legend = () => { key.innerHTML = `${Paint.icon(2, "var(--g1)", 13)} flipped qubit &nbsp; ${Paint.icon(1, "var(--gold)", 13, true)} alarm &nbsp; <span style="color:var(--link)" aria-hidden="true">╍</span> repair. The grey bars are the two sides: a line of flips and repairs from one to the other loses the bit. Closed loops do no harm.`; }; legend(); Paint.redraw(legend);
  const [now, seenBox, bare] = L.add(stage, "div", "nums3", ["", "", ""].map(() => "<div><b></b><span></span></div>").join("")).children, put = (o, a, b) => { o.firstChild.textContent = a; o.lastChild.textContent = b; };

  L.add(side, "p", "say", "One bit, spread over many qubits that flip by themselves. A bigger code can take more flips, but it also has more qubits to go wrong. <b>Find the error rate at which bigger stops being safer.</b> Then tap the qubits and try to fool the decoder yourself.");
  L.choice(side, "Size of the code", SIZES.map(d => [d, "Size " + d]), C.d, v => { C = codes[SIZES.indexOf(+v)]; cur = -1; hand ? clean() : fresh(); all(); });
  const pc = i => `${(i / 2).toFixed(1)}%`;
  L.slider(side, { label: "Chance that a qubit flips", min: 1, max: RATES, step: 1, value: rate, fmt: pc }, v => { rate = v; if (hand) { hand = false; } fresh(); told = ""; if (!time.on) work(rate, 60); all(); });
  const say = L.voice(side);
  const G = L.canvas(L.add(side, "div", "small"), w => Math.min(270, w * .74), "How often the bit is lost against the error rate, one line for each size of code. The lines cross near 9.7 per cent: to the left the biggest code is best, to the right it is worst.", (g, w, h) => {
    const lg = Math.log10, { X, Y } = L.axes(g, [46, 20, w - 10, h - 38], { x: [0, 16], y: [-5, -.2], xt: [0, 4, 8, 12, 16].map(v => [v, v + "%"]), yt: [[-5, "0.001%"], [-4, "0.01%"], [-3, "0.1%"], [-2, "1%"], [-1, "10%"]], xl: "chance that a qubit flips →", yl: "bit lost, per round ↑" }), halo = L.css("--card"), ink = L.css("--ink");
    L.line(g, [[X(rate / 2), 20], [X(rate / 2), h - 38]], L.css("--ink-3"), 1, [2, 3]); g.save(); g.beginPath(); g.rect(46, 14, w - 56, h - 50); g.clip();
    const bareLine = []; for (let p = .05; p <= 16; p += .25) bareLine.push([X(p), Y(lg(p / 100))]); L.line(g, bareLine, L.css("--ink-3"), 1.5, [6, 4]);
    const tags = []; twin.forEach((c, k) => { const mine = c.d === C.d, col = Paint.seq([.45, .62, .8, 1][k]), pts = []; c.tally.forEach(([n, f], i) => { if (n > 150) pts.push([X(i / 2), f ? Y(lg(f / n)) : h - 42, f]); }); const up = pts.filter(p => p[2]);
      L.line(g, up, col, mine ? 3 : 1.6); up.forEach(p => Paint.dot(g, [0, 1, 3, 4][k], p[0], p[1], (mine ? 3.6 : 2.6) - Paint.on, col)); const here = c.tally[rate]; if (here[0] > 150 && here[1]) Paint.dot(g, [0, 1, 3, 4][k], X(rate / 2), Y(lg(here[1] / here[0])), 5, col, { w: 1.5 });
      const low = up.find(p => p[1] < h - 44 && p[2] > 3) || up[0]; if (low) tags.push([low[0], low[1], c.d, mine]); });
    tags.sort((a, b) => a[1] - b[1]).forEach((t, i) => { t[3 + 1] = t[1] + 4; for (let j = 0; j < i; j++) if (Math.abs(tags[j][0] - t[0]) < 50 && t[4] - tags[j][4] < 13) t[4] = tags[j][4] + 13; }); const over = Math.max(0, ...tags.map(t => t[4] - (h - 44))); // names next to the lowest point of each line, never on top of each other
    tags.forEach(t => L.text(g, t[2], Math.min(t[0] + 9, w - 26), t[4] - over, { w: t[3] ? 800 : 600, c: ink, halo })); g.restore(); L.text(g, "one bare qubit", X(15.8), Y(lg(.16)) + (w < 300 ? 27 : 24), { a: "right", s: 11.5, halo });
  });
  L.add(side, "p", "fine", "Each point is a great many rounds, played here while you watch; where losses are rare it still wobbles. Dashed: a single qubit without any code.");

  const odds = ([n, f]) => f < 10 ? `in ${f || "none"} of ${L.nf(n)} rounds` : f / n > .095 ? `in ${Math.round(100 * f / n)} of 100 rounds` : `in 1 of ${L.nf(+(n / f).toPrecision(2))} rounds`;
  function tell() {
    const t = twin[SIZES.indexOf(C.d)].tally[rate]; put(now, t[0] ? (100 * t[1] / t[0]).toPrecision(t[1] / t[0] < .1 ? 2 : 3).replace(/^0\.0+$/, "0") + "%" : "–", `lost, size ${C.d}`); put(seenBox, L.nf(t[0]), "rounds played"); put(bare, pc(rate), "lost without a code");
    if (hand) { const k = C.err.reduce((a, b) => a + b), need = (C.d + 1) / 2, s = `h${C.d},${k},${lost}`; if (s !== told) { told = s; say(!k ? `Your turn. <b>Tap qubits to flip them</b>, or use the arrow keys and the space bar. ${need} well-placed flips can fool this code.` : lost ? `<b>Fooled, with ${k} ${k === 1 ? "flip" : "flips"}.</b> The decoder took the short way round and finished your line for you. ${k > need ? `It can be done with ${need}.` : "Fewer cannot do it at this size."}` : `<b>${k} ${k === 1 ? "flip" : "flips"}, and the bit survives.</b> ${k < need ? need > 2 ? `Up to ${need - 1} are always put right.` : "A single one is always put right." : "Try them in a row."}`); } return; }
    const a = twin[0].tally[rate], b = twin[3].tally[rate], done = b[0] >= 5000 || (!time.on && b[0] > 150); if (!done) { if (told !== "wait") say("Counting…"); told = "wait"; return; }
    if (told === "p" + rate) return; told = "p" + rate; const x = b[1] / b[0] / (a[1] / a[0]), both = `Size 3 loses the bit ${odds(a)}, size 15 ${odds(b)}.`;
    say(x < .87 ? `<b>Bigger is safer here.</b> ${both}` : x > 1.13 ? `<b>Bigger is worse here.</b> ${both} Every extra qubit brings more trouble than help.` : `<b>This is the threshold.</b> Size hardly matters: ${both[0].toLowerCase() + both.slice(1)} A little less noise, and size begins to pay.`);
  }
  const all = () => { tell(); S.draw(); G.draw(); };
  const judge = () => { film = []; lost = C.decode(film); path = lost ? C.bridge() : []; }, fresh = () => { C.roll(rate / 200); judge(); step = time.on ? 1 : END(); wait = 0; };
  const clean = () => { hand = true; C.err.fill(0); judge(); step = END(); told = ""; };
  const flip = e => { if (!hand) { time.set(false); clean(); } C.err[e] ^= 1; judge(); step = END(); all(); };
  S.c.tabIndex = 0; S.c.setAttribute("role", "application"); S.c.setAttribute("aria-label", "The code: a grid of qubits between two sides, with checks where the lines meet. Arrow keys move from qubit to qubit, the space bar flips one."); S.c.style.cursor = "pointer"; S.c.style.touchAction = "manipulation";
  const closest = (x, y, ok = () => true) => { let best = -1, m = 1e9; for (let e = 0; e < C.E; e++) { const d = Math.hypot(C.X[e] - x, C.Y[e] - y); if (d < m && ok(e)) { m = d; best = e; } } return [best, m]; };
  S.c.addEventListener("click", ev => { const r = S.c.getBoundingClientRect(), p = place(S.w, S.h), [e, m] = closest((ev.clientX - r.left - p.X(0)) / p.u, (ev.clientY - r.top - p.Y(0)) / p.u); if (m < .75) { cur = -1; flip(e); } });
  S.c.addEventListener("keydown", ev => { const m = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[ev.key]; if (!m && ev.key !== " " && ev.key !== "Enter") return; ev.preventDefault(); if (cur < 0) cur = closest(C.d / 2, (C.d - 1) / 2)[0]; else if (m) { const x = C.X[cur], y = C.Y[cur], [e] = closest(x + m[0] * .8, y + m[1] * .8, e => (C.X[e] - x) * m[0] + (C.Y[e] - y) * m[1] > .1); if (e >= 0) cur = e; } else return flip(cur); S.draw(); });
  ["focus", "blur"].forEach(t => S.c.addEventListener(t, () => S.draw()));
  const row = L.add(side, "div", "acts"), time = L.clock(box, s => {
    measure(4.5); wait += s; since += s; const pause = step === END() ? 1.7 : step > 2 && step <= film.length + 2 ? .38 : 1;
    if (wait > pause) { wait = 0; if (step >= END()) fresh(); else step++; S.draw(); } if (since > .25) { since = 0; tell(); G.draw(); } });
  time.heard.push(on => { if (on && hand) { hand = false; fresh(); told = ""; all(); } });
  L.play(row, time); L.button(row, "Measure every error rate", () => { if (time.on) { sweep = 1; return; } for (let i = 1; i <= RATES; i++) work(i, 14); all(); }); L.button(row, "Fool the decoder", () => { time.set(false); clean(); all(); });
  fresh(); if (L.still.matches) for (let i = 1; i <= RATES; i++) work(i, i === rate ? 150 : 12); all();
};
