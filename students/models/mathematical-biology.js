/* Gray–Scott: two chemicals, one that spreads faster than the other, and patterns nobody drew. */
Lab.models["mathematical-biology"] = (box, L) => {
  "use strict";
  const W = 200, H = 120, n = W * H, SET = [["spots", "Spots that divide", .0367, .0649], ["coral", "Coral", .0545, .062], ["maze", "Maze", .029, .057], ["holes", "Holes", .039, .058], ["restless", "Never at rest", .014, .054], ["lone", "Lone spots", .045, .068]];
  let u = new Float32Array(n), v = new Float32Array(n), a = new Float32Array(n), b = new Float32Array(n), F = .0367, k = .0649, dead = 0, brush = false, last = null;
  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
  const small = document.createElement("canvas"); small.width = W; small.height = H; const sg = small.getContext("2d"), img = sg.createImageData(W, H);
  // the more of the second chemical, the darker (on a dark page: the lighter). The whole scale, so that an empty dish is quiet
  let ramp; const tint = () => { const night = Paint.dark(); ramp = Array.from({ length: 256 }, (_, i) => Paint.mix("iridescent", night ? 1 - i / 255 : i / 255).match(/\d+/g).map(Number)); };
  tint(); matchMedia("(prefers-color-scheme: dark)").addEventListener("change", tint);
  const drop = (x, y, r = 4) => { for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) if (i * i + j * j <= r * r) { const c = ((y + i + H) % H) * W + (x + j + W) % W; u[c] = .5; v[c] = .5; } };
  const seed = () => { u.fill(1); v.fill(0); for (let i = 0; i < 12; i++) drop(12 + Math.random() * (W - 24) | 0, 12 + Math.random() * (H - 24) | 0); dead = 0; };
  function step() {
    for (let y = 0; y < H; y++) { const m = (y ? y - 1 : H - 1) * W, c = y * W, p = (y < H - 1 ? y + 1 : 0) * W;
      for (let x = 0; x < W; x++) { const l = x ? x - 1 : W - 1, r = x < W - 1 ? x + 1 : 0, i = c + x, U = u[i], V = v[i], q = Math.min(U, U * V * V);
        a[i] = U + .2 * (u[c + l] + u[c + r] + u[m + x] + u[p + x]) + .05 * (u[m + l] + u[m + r] + u[p + l] + u[p + r]) - U - q + F * (1 - U);
        b[i] = V + .5 * (.2 * (v[c + l] + v[c + r] + v[m + x] + v[p + x]) + .05 * (v[m + l] + v[m + r] + v[p + l] + v[p + r]) - V) + q - (F + k) * V; } }
    [u, a] = [a, u]; [v, b] = [b, v];
  }
  const S = L.canvas(stage, H / W, "A dish in which two chemicals react and spread into a pattern", (g, w, h) => {
    let c = 0; const D = img.data; for (let i = 0; i < n; i++) { const t = ramp[Math.min(255, v[i] / .42 * 255 | 0)], o = 4 * i; D[o] = t[0]; D[o + 1] = t[1]; D[o + 2] = t[2]; D[o + 3] = 255; c += v[i] > .15; }
    sg.putImageData(img, 0, 0); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = "high"; g.drawImage(small, 0, 0, w, h);
    cover.textContent = `${Math.round(100 * c / n)}%`; dead = c ? 0 : dead + 1; say(dead > 20 ? "Nothing left. Draw in the dish to start again." : note[pick] || `Your own mixture: fed ${F.toFixed(3)}, removed ${k.toFixed(4)}. Move the point to explore.`);
  });
  const at = e => { const r = S.c.getBoundingClientRect(); return [L.clamp((e.clientX - r.left) / r.width * W | 0, 0, W - 1), L.clamp((e.clientY - r.top) / r.height * H | 0, 0, H - 1)]; };
  S.c.style.cursor = "crosshair"; S.c.style.touchAction = "pan-y";
  // one seed where you press, then another every 22 cells: closer together they starve each other
  const paint = p => { if (!last) drop(...(last = p)); for (let d; (d = Math.hypot(p[0] - last[0], p[1] - last[1])) >= 22;) { last = last.map((q, i) => q + (p[i] - q) * 22 / d); drop(Math.round(last[0]), Math.round(last[1])); } S.draw(); };
  S.c.addEventListener("pointerdown", e => { brush = true; last = null; S.c.setPointerCapture(e.pointerId); paint(at(e)); });
  S.c.addEventListener("pointermove", e => { if (brush) paint(at(e)); });
  ["pointerup", "pointercancel"].forEach(t => S.c.addEventListener(t, () => { brush = false; }));

  const grow = m => { for (let i = 0; i < 100 && m-- > 0; i++) step(); if (m > 0) setTimeout(() => grow(m)); else S.draw(); }; // in slices, so that the page stays alive
  let pick = "spots"; const note = { spots: "Each spot starves its own middle, pinches and becomes two, like dividing cells.", coral: "Each seed opens into a ring. The rings buckle, branch and join until a coral fills the dish.", maze: "Stripes everywhere at once. Zebras and angelfish are thought to do something like it.", holes: "Spots turned inside out: here the pattern is what is missing.", restless: "Spots that chase the food they have not eaten yet, and never settle.", lone: "Fed enough to stay alive, but removed too fast to divide. Add some more: they push each other apart, or starve if they start too close." };
  L.add(side, "p", "say", "Pick a mixture, or <b>draw in the dish</b> to add seeds.");
  const sets = L.choice(side, "Mixture", SET.map(s => [s[0], s[1]]), pick, key => { pick = key; [, , F, k] = SET.find(s => s[0] === key); seed(); M.draw(); if (L.still.matches) grow(3000); });
  const plane = L.add(side, "div", "small");
  const K = [.044, .071], FF = [.006, .064];
  let XY; const M = L.canvas(plane, w => Math.min(230, w * .62), "The two settings: how fast the second chemical is removed, and how fast the first is fed. Patterns live near one curve. Use the arrow keys to move the point.", (g, w, h) => {
    XY = L.axes(g, [38, 20, w - 8, h - 38], { x: K, y: FF, xt: [.05, .06, .07].map(t => [t, t.toFixed(2)]), yt: [.02, .04, .06].map(t => [t, t.toFixed(2)]), xl: "removed faster →", yl: "fed faster ↑" });
    const edge = []; for (let f = FF[0]; f <= FF[1]; f += .0005) { const q = Math.sqrt(f) / 2 - f; if (q >= K[0] && q <= K[1]) edge.push([XY.X(q), XY.Y(f)]); } L.line(g, edge, L.css("--ink-3"), 1.5, [4, 4]);
    SET.forEach(s => L.dot(g, XY.X(s[3]), XY.Y(s[2]), 3.5, L.css("--link"))); Paint.dot(g, 3, XY.X(k), XY.Y(F), 7, L.css("--gold"), { w: 2 });
  });
  let drag = false; const move = e => { const r = M.c.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; k = L.clamp(K[0] + (x - XY.X(K[0])) / (XY.X(K[1]) - XY.X(K[0])) * (K[1] - K[0]), ...K); F = L.clamp(FF[0] + (y - XY.Y(FF[0])) / (XY.Y(FF[1]) - XY.Y(FF[0])) * (FF[1] - FF[0]), ...FF); own(); };
  const own = () => { pick = ""; sets.set(""); M.draw(); S.draw(); };
  M.c.tabIndex = 0; M.c.setAttribute("role", "application"); M.c.addEventListener("keydown", e => { const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.key]; if (!d) return; e.preventDefault(); k = L.clamp(k + d[0] * .0005, ...K); F = L.clamp(F + d[1] * .001, ...FF); own(); });
  M.c.style.touchAction = "pan-y"; M.c.style.cursor = "pointer"; M.c.addEventListener("pointerdown", e => { drag = true; M.c.setPointerCapture(e.pointerId); move(e); }); M.c.addEventListener("pointermove", e => { if (drag) move(e); }); ["pointerup", "pointercancel"].forEach(t => M.c.addEventListener(t, () => { drag = false; }));
  L.add(side, "p", "fine", "Right of the dashed curve an evenly mixed dish always dies out. Spots can still live there, by eating from their surroundings.");
  const row = L.add(side, "div", "acts"), time = L.clock(box, () => { for (let i = 0; i < 14; i++) step(); S.draw(); });
  L.play(row, time); L.button(row, "Fresh dish", () => { seed(); S.draw(); });
  const r = L.add(stage, "div", "nums3", `<div><b></b>of the dish covered</div>`), cover = r.querySelector("b"), say = L.voice(stage);
  seed(); grow(L.still.matches ? 4000 : 700);
};
