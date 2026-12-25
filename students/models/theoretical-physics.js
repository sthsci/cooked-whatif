/* The two-dimensional Ising model: a magnet of tiny arrows, and the one temperature at which it looks the same from every distance. */
Lab.models["theoretical-physics"] = (box, L) => {
  "use strict";
  const N = 486, n = N * N, TC = 2 / Math.log(1 + Math.SQRT2), s = new Int8Array(n), Z = N / 9;
  let T = TC, up = 1, mean = 0, count = 0, hurry = 0, shown = 0, rest = 0, level = 0, seed = 1 + (Math.random() * 2 ** 31 | 0); const got = [];
  const rnd = () => { seed ^= seed << 13; seed ^= seed >>> 17; seed ^= seed << 5; return (seed >>> 0) / 4294967296; };
  const exact = t => t >= TC ? 0 : (1 - Math.sinh(2 / t) ** -4) ** .125;
  const P = new Float64Array(5), table = () => { for (let k = 0; k < 5; k++) P[k] = 1 / (1 + Math.exp(-2 * (2 * k - 4) / T)); };
  // one sweep: every arrow in turn looks at its four neighbours and picks a side (heat bath)
  function sweep() { for (let y = 0; y < N; y++) { const c = y * N, a = (y ? y - 1 : N - 1) * N, b = (y < N - 1 ? y + 1 : 0) * N; for (let x = 0; x < N; x++) { const h = s[c + (x ? x - 1 : N - 1)] + s[c + (x < N - 1 ? x + 1 : 0)] + s[a + x] + s[b + x]; s[c + x] = rnd() < P[(h + 4) >> 1] ? 1 : -1; } } }
  // turning whole patches at once (Wolff's method) brings the picture to its new temperature quickly
  const stack = new Int32Array(n);
  function patch() { const p = 1 - Math.exp(-2 / T), i0 = rnd() * n | 0, v = s[i0]; let top = 0; stack[top++] = i0; s[i0] = -v; while (top) { const i = stack[--top], x = i % N, y = i - x; for (const j of [y + (x ? x - 1 : N - 1), y + (x < N - 1 ? x + 1 : 0), (y ? y - N : n - N) + x, (y < n - N ? y + N : 0) + x]) if (s[j] === v && rnd() < p) { s[j] = -v; stack[top++] = j; } } }
  const settle = ms => { const t = performance.now(); while (performance.now() - t < ms) patch(); };
  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
  const px = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); return { c, g, d: g.createImageData(w, h) }; };
  const big = px(N, N), zoom = [0, 1, 2].map(() => px(Z, Z)); let A, B; const tint = () => { A = L.rgb(L.css("--navy")); B = L.rgb(L.css("--card")); if (A[0] > 128) [A, B] = [L.rgb(L.css("--g0")), L.rgb(L.css("--bg"))]; }; tint(); matchMedia("(prefers-color-scheme: dark)").addEventListener("change", tint);
  const paint = (p, f) => { const D = p.d.data; for (let i = 0, m = D.length / 4; i < m; i++) { const c = f(i) * up > 0 ? A : B; D[4 * i] = c[0]; D[4 * i + 1] = c[1]; D[4 * i + 2] = c[2]; D[4 * i + 3] = 255; } p.g.putImageData(p.d, 0, 0); };
  const major = (q, w) => { const m = w / 3, o = new Int8Array(m * m); for (let y = 0; y < m; y++) for (let x = 0; x < m; x++) { let t = 0; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) t += q[(3 * y + i) * w + 3 * x + j]; o[y * m + x] = t > 0 ? 1 : -1; } return o; };
  const frame = (g, x, q) => { const on = Paint.on, i = on ? 2 : 0; for (const [c, w] of on ? [["--ink", 6], ["--gold", 3]] : [["--gold", 2]]) { g.strokeStyle = L.css(c); g.lineWidth = w; g.strokeRect(x + i, x + i, q - 2 * i, q - 2 * i); } }; // round the part seen close up
  const S = L.canvas(stage, 1, "A square of 236,196 tiny magnets, each dark or light", (g, w, h) => {
    let t = 0; for (let i = 0; i < n; i++) t += s[i]; if (Math.abs(t) > n / 5) up = t < 0 ? -1 : 1; mean += Math.abs(t) / n; count++;
    paint(big, i => s[i]); g.imageSmoothingEnabled = w < N; g.drawImage(big.c, 0, 0, w, h); frame(g, 1, w / 9); far.draw(); if (count % 6 === 1) C.draw();
  });
  L.add(stage, "p", "fine", "The same magnet from three distances. Each step back lets nine arrows vote for one.");
  const strip = L.add(stage, "div", "strip"), far = L.canvas(strip, w => (w - 16) / 3 + 18, "Three views of the magnet: close up, three times further away, nine times further away", (g, w) => {
    const q = (w - 16) / 3, one = major(s, N), twoo = major(one, N / 3), V = [[i => s[Math.floor(i / Z) * N + i % Z], "close up"], [i => one[Math.floor(i / Z) * (N / 3) + i % Z], "3 times further"], [i => twoo[i], "9 times further"]];
    V.forEach(([f, name], k) => { paint(zoom[k], f); g.imageSmoothingEnabled = false; g.drawImage(zoom[k].c, k * (q + 8), 0, q, q); if (k) { g.strokeStyle = L.css("--line"); g.lineWidth = 1; g.strokeRect(k * (q + 8) + .5, .5, q - 1, q - 1); } else frame(g, .5, q - 1); L.text(g, name, k * (q + 8) + q / 2, q + 14, { a: "center", s: 11.5 }); });
  });
  L.add(side, "p", "say", "Each dot is an arrow that points up or down and likes to agree with its neighbours. Heat makes it change its mind.");
  const warm = v => { T = v; table(); mean = count = 0; hurry = 45; sets.set(Math.abs(T - TC) < .002 ? "c" : ""); tell(); C.draw(); if (!time.on) { clearTimeout(rest); rest = setTimeout(() => { settle(250); S.draw(); }, 200); } };
  const temp = L.slider(side, { label: "Temperature", min: 1.6, max: 3.4, step: .001, value: TC, fmt: v => v.toFixed(3) }, warm);
  const sets = L.choice(side, "Temperature", [["cold", "Cold: 1.8"], ["c", "Critical: 2.269"], ["hot", "Hot: 3.2"]], "c", k => { temp.set(k === "cold" ? 1.8 : k === "hot" ? 3.2 : TC); sets.set(k); });
  const mini = L.add(side, "div", "small"), C = L.canvas(mini, w => Math.min(220, w * .6), "How strongly the arrows agree at each temperature: strong when cold, none above 2.269", (g, w, h) => {
    const { X, Y } = L.axes(g, [34, 20, w - 8, h - 38], { x: [1.6, 3.4], y: [0, 1.04], xt: [2, 2.5, 3].map(t => [t, t]), yt: [0, .5, 1].map(t => [t, t]), xl: "temperature →", yl: "how much the arrows agree ↑" });
    const e = []; for (let t = 1.6; t <= 3.4; t += .004) e.push([X(t), Y(exact(t))]); L.line(g, e, L.css("--ink-3"), 1.8); got.forEach(([t, m]) => L.dot(g, X(t), Y(m), 3, L.css("--link"))); if (count) level = mean / count; Paint.dot(g, 3, X(T), Y(level), 6.5, L.css("--gold"), { w: 2 });
  });
  L.add(side, "p", "fine", "The line is Onsager's exact answer for an endless magnet; one this small sits above it close to 2.269. The large point is this magnet, and the small ones are where it has been.");
  const say = L.voice(side), tell = () => { const d = T - TC; say(Math.abs(d) < .012 ? "<b>Critical.</b> Patches of every size. Step back, and the picture still looks the same: that is what physicists mean by scale invariance." : d < 0 ? "<b>Magnetic.</b> One side has won. Step back far enough, and the last rebels vanish." : "<b>Not magnetic.</b> Patches only up to a certain size. Step back far enough, and it all turns to noise."); };
  const row = L.add(side, "div", "acts"), time = L.clock(box, () => { if (hurry > 0) { settle(5); if (!--hurry) mean = count = 0; } sweep(); if (hurry && performance.now() - shown < 400) return; shown = performance.now(); S.draw(); if (!hurry && count === 90) { got.push([T, mean / count]); if (got.length > 60) got.shift(); } });
  L.play(row, time); table(); tell();
  s.fill(1); for (let i = 0; i < 40; i++) patch(); for (let i = 0; i < 3; i++) sweep(); S.draw();
};
