/* Soup or jelly: molecules with a few arms link up at random, until one cluster holds on to all four walls (Flory 1941, Stockmayer 1943). */
Lab.models["polymers"] = (box, L) => {
  "use strict";
  const W = 34, H = 28, N = W * H, END = .9, R = Math.random, x = new Float32Array(N), y = new Float32Array(N), dx = new Float32Array(N), dy = new Float32Array(N), ox = new Float32Array(N), oy = new Float32Array(N), fi = new Float32Array(N);
  let f = 4, reach = 1.6, links = [], big = [], gel = null, loops = 0, at = 0, p = 0, t = 0, hold = 0, best = null;
  const up = new Int16Array(N), size = new Int16Array(N), wall = new Uint8Array(N); let done = 0;
  const root = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
  const fresh = () => { for (let i = 0; i < N; i++) { up[i] = i; size[i] = 1; wall[i] = (x[i] < 1) | (x[i] > W - 1) << 1 | (y[i] < 1) << 2 | (y[i] > H - 1) << 3; } done = 0; };
  // joins two molecules; false if they were in the same cluster already: the link closes a loop
  const join = (i, j) => { let a = root(i), b = root(j); done++; if (a === b) return false; if (size[a] < size[b]) [a, b] = [b, a]; up[b] = a; size[a] += size[b]; wall[a] |= wall[b]; return a + 1; };
  const place = () => { for (let i = 0; i < N; i++) { x[i] = i % W + .5 + (R() - .5) * .8; y[i] = Math.floor(i / W) + .5 + (R() - .5) * .8; fi[i] = R() * 6.28; } };
  /* The whole reaction in advance: any two free arms within reach are equally likely to be next (Flory's assumption, plus the reach). No pair links twice. */
  function react() {
    const A = [], B = [], q = Math.ceil(reach + .8), free = new Int8Array(N).fill(f), all = Math.floor(END * N * f / 2); links = []; big = [1 / N]; gel = null; loops = 0; fresh();
    for (let i = 0; i < N; i++) for (let v = 0; v <= q; v++) for (let u = v ? -q : 1; u <= q; u++) { const c = i % W + u, j = i + v * W + u; if (c >= 0 && c < W && j < N && (x[i] - x[j]) ** 2 + (y[i] - y[j]) ** 2 <= reach * reach) { A.push(i); B.push(j); } }
    for (let m = A.length, top = 1; m && links.length < all;) {
      const k = R() * m | 0, i = A[k], j = B[k], full = !free[i] || !free[j]; if (!full && R() * f * f >= free[i] * free[j]) continue;
      A[k] = A[--m]; B[k] = B[m]; if (full) continue; free[i]--; free[j]--; links.push([i, j, (R() - .5) * .5]);
      const a = join(i, j); if (!a) loops += gel == null; else { top = Math.max(top, size[a - 1]); if (gel == null && wall[a - 1] === 15) gel = links.length; } big.push(top / N);
    }
    fresh();
  }
  const show = n => { at = L.clamp(n, 0, links.length); if (at < done) fresh(); while (done < at) join(links[done][0], links[done][1]); p = 2 * at / N / f; };
  const share = n => 2 * n / N / f, pc = v => `${Math.round(100 * v)}%`, near = () => Math.round(Math.PI * reach * reach - 1);
  // Flory and Stockmayer: Q is the chance that an arm leads nowhere; the jelly is every molecule with at least one arm that does lead on
  const theory = v => { let Q = 0; for (let i = 0; i < 400; i++) Q = 1 - v + v * Q ** (f - 1); return 1 - Q ** f; }; let curve = [];
  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
  // clusters by size: colour, shape in accessible mode, name
  const KIND = [["--ink-3", 0, "alone"], ["--link", 1, "2 to 9 together"], ["--g8", 2, "10 to 99"], ["--mres", 4, "100 or more"], ["--gold", 3, "wall to wall: jelly"]];
  const kind = i => { const r = root(i), s = size[r]; return wall[r] === 15 && f > 2 ? 4 : s > 99 ? 3 : s > 9 ? 2 : s > 1 ? 1 : 0; };
  let tint = ["", ""]; const body = () => { const a = L.css("--gold"), b = L.css("--bg"); if (tint[0] !== a + b) { const [u, v] = [L.rgb(a), L.rgb(b)]; tint = [a + b, `rgb(${u.map((c, i) => Math.round(.28 * c + .72 * v[i])).join(",")})`]; } return tint[1]; }; // the jelly between the strands
  const S = L.canvas(stage, w => w < 460 ? w * W / H : w * H / W, `A flat box with ${N} molecules. Links form between them until one cluster reaches all four walls.`, (g, w, h) => {
    const tall = h > w, k = w / (tall ? H : W), X = i => (tall ? y[i] + dy[i] : x[i] + dx[i]) * k, Y = i => (tall ? x[i] + dx[i] : y[i] + dy[i]) * k, K = new Uint8Array(N), ink = L.css("--ink"); for (let i = 0; i < N; i++) K[i] = kind(i);
    g.fillStyle = L.css("--bg"); g.fillRect(0, 0, w, h);
    // strands hang loose in the soup and are taut in the jelly. Straight lines, one by one, are also the quickest to paint
    const strands = n => { for (let e = 0; e < at; e++) { const [i, j, b] = links[e]; if (K[i] !== n) continue; const a = X(i), c = Y(i), d = X(j), u = Y(j); g.beginPath(); g.moveTo(a, c); if (n === 4) g.lineTo(d, u); else g.quadraticCurveTo((a + d) / 2 + (u - c) * b, (c + u) / 2 - (d - a) * b, d, u); g.stroke(); } };
    if (f > 2 && gel != null && at >= gel) { g.strokeStyle = body(); g.lineWidth = k * .62; strands(4); }
    KIND.forEach(([c, shape], n) => {
      const r = L.clamp(k * .19, 2, 3.4) * (n ? 1 : .85); g.strokeStyle = g.fillStyle = L.css(c); g.lineWidth = n === 4 ? 2 : 1.5; if (n) strands(n);
      if (Paint.on) { g.strokeStyle = ink; g.lineWidth = .8; for (let i = 0; i < N; i++) if (K[i] === n) { Paint.trace(g, shape, X(i), Y(i), Paint.size(r)); g.fill(); g.stroke(); } return; }
      g.beginPath(); for (let i = 0; i < N; i++) if (K[i] === n) { const a = X(i), b = Y(i); g.moveTo(a + r, b); g.arc(a, b, r, 0, 6.3); } g.fill();
    });
    g.strokeStyle = L.css(gel != null && at >= gel ? "--ink" : "--line"); g.lineWidth = 3; g.strokeRect(1.5, 1.5, w - 3, h - 3);
  });
  const key = L.add(stage, "p", "fine"), legend = () => { key.innerHTML = KIND.map(([c, s, name]) => `<span style="white-space:nowrap;margin-right:14px">${Paint.icon(s, `var(${c})`)} ${name}</span>`).join(" "); }; legend(); Paint.redraw(legend);
  const nums = L.add(stage, "div", "nums3", "<div><b></b>of the arms have linked</div><div><b></b>of all molecules in the largest cluster</div>").querySelectorAll("b");
  L.add(side, "p", "say", "Each dot is a molecule with a few sticky arms, and the arms link up at random. At some point one cluster holds on to all four walls, and the soup is a jelly. <b>Make jelly with as few of the arms linked as you can.</b>");
  const brew = () => { react(); curve = []; for (let v = 0; v < 1.0001; v += .01) curve.push([v, v <= 1 / (f - 1) ? 0 : theory(Math.min(1, v))]); };
  // new settings: a reaction that runs, or has run out, starts again; a paused one stays where it is
  const change = () => { const over = at >= links.length; brew(); done = 0; hold = 0; show(time.on || over ? L.still.matches ? gel || links.length : 0 : p * N * f / 2 + .5 | 0); if (over && !L.still.matches) time.set(true); all(); };
  L.slider(side, { label: "Arms on each molecule", min: 2, max: 6, step: 1, value: f }, v => { f = v; change(); });
  L.slider(side, { label: "Length of the arms", min: 1.6, max: 5, step: .2, value: reach, fmt: v => `about ${Math.round(Math.PI * v * v - 1)} in reach` }, v => { reach = v; change(); });
  const made = L.slider(side, { label: "Arms that have linked", min: 0, max: 90, step: 1, value: 0, fmt: v => `${v}%` }, v => { time.set(false); hold = 0; show(Math.round(v / 100 * N * f / 2)); all(true); });
  const say = L.voice(side), row = L.add(side, "div", "acts");
  function all(own) { // everything that follows from the number of links
    if (!own) made.set(Math.round(100 * p), false); nums[0].textContent = pc(p); nums[1].textContent = pc(big[at]);
    if (gel != null && f > 2 && at >= gel && (!best || share(gel) < best[0])) best = [share(gel), f, near()];
    say(f === 2 ? at < links.length * .6 ? "<b>Two arms make a chain.</b> Chains grow longer, but they never branch." : "<b>Still soup.</b> With two arms there are only chains and rings, however many links you make. Jelly needs a third arm." : gel == null || at < gel ? "<b>Soup.</b> Clusters grow, but each one drifts on its own. Nothing holds the walls together yet." :
      `<b>Jelly, at ${pc(share(gel))} of the arms.</b> The formula says ${pc(1 / (f - 1))}. ${Math.round(100 * share(gel)) > Math.round(100 / (f - 1)) ? `It knows no loops, but here ${loops ? `one link in ${Math.round(gel / loops)}` : "hardly a link"} had been spent on molecules that were already in the same cluster.` : "That is for an endless box. One as small as this can be lucky."} ${best[0] === share(gel) ? "That is your best so far." : `Your best so far: ${pc(best[0])}, with ${best[1]} arms and about ${best[2]} others in reach.`}`);
    S.draw(); C.draw();
  }
  const mini = L.add(side, "div", "small"), C = L.canvas(mini, w => Math.min(220, w * .62), "Share of all molecules in the largest cluster against the share of arms that have linked, with the prediction of the formula", (g, w, h) => {
    const { X, Y } = L.axes(g, [42, 20, w - 8, h - 38], { x: [0, 1], y: [0, 1.04], xt: [0, .25, .5, .75, 1].map(v => [v, pc(v)]), yt: [0, .5, 1].map(v => [v, pc(v)]), xl: "arms that have linked →", yl: "share in the largest cluster ↑" }), ink = L.css("--ink-2"), halo = L.css("--card"), q = 1 / (f - 1);
    L.line(g, curve.map(([a, b]) => [X(a), Y(b)]), ink, 1.6, [5, 4]); if (f > 2) { const m = Math.max(X(q), X(0) + 27); L.line(g, [[X(q), Y(0)], [X(q), Y(1.04) + 34]], ink, 1, [2, 3]); ["formula", pc(q)].forEach((s, i) => L.text(g, s, i ? X(q) : m, Y(1.04) + 15 + 14 * i, { a: "center", s: 11.5, w: 600, halo })); }
    const e = []; for (let n = 0; n <= at; n += 4) e.push([X(share(n)), Y(big[n])]); e.push([X(p), Y(big[at])]); L.line(g, e, L.css("--link"), 2.4);
    if (f > 2 && gel != null && at >= gel) { const a = X(share(gel)); L.line(g, [[a, Y(0)], [a, Y(big[gel])]], L.css("--link"), 1.4); ["here", pc(share(gel))].forEach((s, i) => L.text(g, s, a + 6, Y(0) - 20 + 14 * i, { s: 11.5, w: 650, c: L.css("--ink"), halo })); }
    Paint.dot(g, 3, X(p), Y(big[at]), 6.5, L.css("--gold"), { w: 2 });
  });
  L.add(side, "p", "fine", "Solid: this box. Dashed: the formula, which has no loops and no walls. Longer arms reach past their neighbours, close fewer loops and come closer to it.");
  const time = L.clock(box, s => {
    t += s; for (let i = 0; i < N; i++) if (up[i] === i) { const a = .5 / Math.sqrt(size[i]) * (wall[i] === 15 ? 0 : 1); ox[i] = a * Math.sin(t * .9 + fi[i]); oy[i] = a * Math.sin(t * 1.1 + 2.3 * fi[i]); }
    const c = Math.min(1, 4 * s); for (let i = 0; i < N; i++) { const r = root(i); dx[i] += (ox[r] - dx[i]) * c; dy[i] += (oy[r] - dy[i]) * c; } // a cluster drifts as one; the larger, the less
    if ((hold -= s) > 0) { S.draw(); return; } const was = at; p = Math.min(END, p + .07 * s); const keep = p, n = Math.min(links.length, Math.floor(p * N * f / 2)), hit = gel != null && f > 2 && was < gel && n >= gel; show(hit ? gel : n); if (hit) hold = 2.5; else p = keep; all(); if (at >= links.length) time.set(false); // on a hit, a moment to look at the new jelly
  });
  time.heard.push(on => { if (on && at >= links.length) { place(); brew(); show(0); all(); } });
  L.play(row, time); L.button(row, "New soup", () => { place(); brew(); done = 0; hold = 0; show(L.still.matches ? gel || 0 : 0); all(); });
  place(); brew(); show(L.still.matches ? gel || 0 : 0); all();
};
