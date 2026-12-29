/* An energy balance model with ice (Budyko, Sellers, North): turn the sun down a little and the ice takes everything; turning it back up is not enough. */
Lab.models["climate-modelling"] = (box, L) => {
  "use strict";
  // one hemisphere in bands of one degree; the other is its mirror. Sunlight in, minus what ice and cloud send back, minus heat to space (A + B·T), plus heat carried polewards (D)
  const N = 90, Q0 = 1365.2 / 4, A = 210, B = 2, D = .555, HEAT = 9.8, TF = -10, SOFT = 2, PER = 3.93, DT = .25, rad = Math.PI / 180;
  const w = [], sun = [], open = [], k = []; for (let i = 0; i < N; i++) { const a = Math.sin(i * rad), b = Math.sin((i + 1) * rad), x = (a + b) / 2, p = (3 * x * x - 1) / 2; w.push(b - a); sun.push(1 - .48 * p); open.push(.7 - .078 * p); k.push(i < N - 1 ? D * Math.cos((i + 1) * rad) / rad : 0); }
  const bare = t => (1 + Math.tanh((t - TF) / SOFT)) / 2, keep = (i, t) => .38 + (open[i] - .38) * bare(t); // the share of a band free of ice, and the share of sunlight it keeps
  const c1 = new Float64Array(N), d1 = new Float64Array(N);
  /* (c + B)·T − transport = r in every band: one equation per band, solved from the equator to the pole and back */
  function solve(c, r, T) {
    for (let i = 0; i < N; i++) { const lo = i ? k[i - 1] : 0, m = (c + B) * w[i] + lo + k[i] - (i ? lo * c1[i - 1] : 0); c1[i] = k[i] / m; d1[i] = (r[i] * w[i] + (i ? lo * d1[i - 1] : 0)) / m; }
    T[N - 1] = d1[N - 1]; for (let i = N - 2; i >= 0; i--) T[i] = d1[i] + c1[i] * T[i + 1]; return T;
  }
  let q = 1, air = 0, T = new Float64Array(N), year = 0, late = 0, trail = [], frozen = false, curve = null; const r = new Float64Array(N);
  const force = () => PER * air, step = () => { for (let i = 0; i < N; i++) r[i] = HEAT / DT * T[i] + q * Q0 * sun[i] * keep(i, T[i]) - A + force(); solve(HEAT / DT, r, T); year += DT; };
  const run = years => { for (let i = 0; i < years / DT; i++) step(); }, mean = () => T.reduce((s, t, i) => s + t * w[i], 0);
  const edge = () => { if (T[N - 1] > TF) return 90; if (T[0] <= TF) return 0; let j = 1; while (T[j] > TF) j++; return j - .5 + (T[j - 1] - TF) / (T[j - 1] - T[j]); };
  const born = () => { for (let i = 0; i < N; i++) T[i] = 28 - 45 * Math.sin((i + .5) * rad) ** 2; };
  /* Every climate that could last: for each place of the ice line, the sun that would hold it there. */
  function balance() {
    const g = (A - force()) / B, t = new Float64Array(N), u = new Float64Array(N), line = []; for (let i = 0; i < N; i++) t[i] = 28 - 45 * Math.sin((i + .5) * rad) ** 2;
    const hold = (j, at) => { let s = 0; for (let n = 0; n < 80; n++) { for (let i = 0; i < N; i++) r[i] = sun[i] * keep(i, t[i]); solve(0, r, u); s = (at + g) / u[j]; let d = 0; for (let i = 0; i < N; i++) { const v = s * u[i] - g; d = Math.max(d, Math.abs(v - t[i])); t[i] = v; } if (d < 1e-4) break; } return s / Q0; };
    for (let j = N - 1; j > 0; j--) line.push([hold(j, TF), j + .5]);
    let thaw = 0; for (let at = TF; at > -17; at -= .25) thaw = Math.max(thaw, hold(0, at)); let low = 0; line.forEach((p, i) => { if (p[0] < line[low][0]) low = i; });
    curve = { line, low, thaw, freeze: line[low][0], bare: line[0][0] };
  }

  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
  const M = 300, tilt = 18 * rad, pic = document.createElement("canvas"); pic.width = pic.height = M; const pg = pic.getContext("2d"), img = pg.createImageData(M, M), band = new Int16Array(M * M).fill(-1), shade = new Float32Array(M * M);
  for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) { const X = (x + .5) / M * 2 - 1, Y = 1 - (y + .5) / M * 2, z2 = 1 - X * X - Y * Y; if (z2 < -.03) continue; const Z = Math.sqrt(Math.max(0, z2)), s = L.clamp(Y * Math.cos(tilt) + Z * Math.sin(tilt), -1, 1); band[y * M + x] = Math.min(N - 1, Math.abs(Math.asin(s)) / rad | 0); shade[y * M + x] = .5 + .5 * L.clamp(.75 - .85 * X, 0, 1); }
  let sea, hot, ice; const tint = () => { sea = L.rgb(L.css("--g0")); hot = L.rgb(L.css("--l3")); ice = L.rgb(L.css("--dodo-white")); }; tint(); matchMedia("(prefers-color-scheme: dark)").addEventListener("change", tint);
  function globe() {
    const col = Array.from(T, t => { const b = bare(t), h = L.clamp((t - 31) / 40, 0, .75); return [0, 1, 2].map(i => (sea[i] + (hot[i] - sea[i]) * h) * b + ice[i] * (1 - b)); }), P = img.data;
    for (let i = 0; i < M * M; i++) { if (band[i] < 0) continue; const c = col[band[i]], s = shade[i], o = 4 * i; P[o] = c[0] * s; P[o + 1] = c[1] * s; P[o + 2] = c[2] * s; P[o + 3] = 255; } pg.putImageData(img, 0, 0);
  }
  const head = (g, x, y, a, s, col) => { g.fillStyle = col; g.beginPath(); g.moveTo(x + s * Math.cos(a), y + s * Math.sin(a)); g.lineTo(x + s * Math.cos(a + 2.3), y + s * Math.sin(a + 2.3)); g.lineTo(x + s * Math.cos(a - 2.3), y + s * Math.sin(a - 2.3)); g.fill(); };
  const arrow = (g, x, y, a, len, wide, col, kind) => { // kind 0: sunlight, 1: sent back (dashed), 2: heat (wavy)
    const p = []; for (let i = 0; i <= 24; i++) { const s = i / 24 * (len - 5), n = kind === 2 ? 3.2 * Math.sin(s * .5) : 0; p.push([x + s * Math.cos(a) - n * Math.sin(a), y + s * Math.sin(a) + n * Math.cos(a)]); }
    L.line(g, p, col, wide, kind === 1 ? [6, 4] : []); head(g, x + len * Math.cos(a), y + len * Math.sin(a), a, 4 + wide, col); };
  const S = L.canvas(stage, W => Math.min(430, W * .56 + 118), "The Earth from space, blue where the water is open and white where it is frozen, with arrows for sunlight, for light sent back and for heat", (g, W, h) => {
    const R = Math.min((h - 118) / 2, W * .28), cx = W * .53, cy = 40 + R, at = (la, lo) => [cx + R * Math.cos(la) * Math.sin(lo), cy - R * (Math.sin(la) * Math.cos(tilt) - Math.cos(la) * Math.cos(lo) * Math.sin(tilt)), Math.sin(la) * Math.sin(tilt) + Math.cos(la) * Math.cos(lo) * Math.cos(tilt)];
    const gold = L.css("--gold"), ink = L.css("--ink"), back = L.css("--ink-2"), warm = L.css("--neg"); let kept = 0; for (let i = 0; i < N; i++) kept += w[i] * sun[i] * keep(i, T[i]); const light = q * Q0, sent = light * (1 - kept), out = A - force() + B * mean();
    L.dot(g, -R * .28, cy, R * .5 * Math.sqrt(q), gold); const x0 = -R * .28 + R * .5 * Math.sqrt(q) + 6; [-.5, 0, .5].forEach(f => { const y = cy + f * R * .72; arrow(g, x0 - Math.abs(f) * 14, y, 0, cx - Math.sqrt(R * R - (y - cy) ** 2) - 8 - x0 + Math.abs(f) * 14, 4 * q ** 3, gold, 0); });
    globe(); g.save(); g.beginPath(); g.arc(cx, cy, R, 0, 7); g.clip(); g.imageSmoothingEnabled = true; g.drawImage(pic, cx - R, cy - R, 2 * R, 2 * R); g.restore(); g.strokeStyle = L.css("--ink-3"); g.lineWidth = Paint.on ? 2 : 1.2; g.beginPath(); g.arc(cx, cy, R, 0, 7); g.stroke();
    const e = edge(); if (e > 0 && e < 90) [1, -1].forEach(s => { let p = []; for (let l = 0; l <= 360; l += 3) { const a = at(s * e * rad, (l + 180) * rad); if (a[2] > 0) p.push(a); if ((a[2] <= 0 || l === 360) && p.length) { L.line(g, p, L.css("--dodo-line"), 1.5, [5, 4]); p = []; } } }); // the ice line
    const flow = D * Math.cos(35 * rad) * (T[34] - T[35]) / rad; [1, -1].forEach(s => { const p = []; for (let l = 8; l <= 48; l += 4) p.push(at(s * l * rad, .55)); const n = p.length, a = Math.atan2(p[n - 1][1] - p[n - 2][1], p[n - 1][0] - p[n - 2][0]), wide = L.clamp(flow / 6, .6, 7); L.line(g, p, L.css("--dodo-line"), wide + 2.5); L.line(g, p, gold, wide); const [ex, ey] = p[n - 1]; head(g, ex, ey, a, 7.5 + wide, L.css("--dodo-line")); head(g, ex, ey, a, 5 + wide, gold); });
    [-2.5, -2.2].forEach(a => arrow(g, cx + (R + 5) * Math.cos(a), cy + (R + 5) * Math.sin(a), a, Math.min(44, R * .4), Math.max(.8, sent / 32), back, 1)); [-.42, 0, .42].forEach(a => arrow(g, cx + (R + 6) * Math.cos(a), cy + (R + 6) * Math.sin(a), a, R * .36, Math.max(1, out / 90), warm, 2));
    [[light, "sunlight in", gold, 0], [sent, "sent back", back, 1], [out, "heat out", warm, 2]].forEach(([v, name, col, kind], i) => { const x = W * (i + .5) / 3, n = `${Math.round(v)} W`; g.font = `650 15px ${L.css("--font")}`; const wide = g.measureText(n).width, len = Math.min(24, W / 3 - wide - 18), left = x - (len + 12 + wide) / 2; arrow(g, left, h - 38, 0, len, 2.5, col, kind); L.text(g, n, left + len + 12, h - 33, { w: 650, s: 15, c: ink }); L.text(g, name, x, h - 15, { a: "center" }); });
  });
  const nums = L.add(stage, "div", "nums3", "<div><b></b>on average</div><div><b></b>the ice line</div><div><b></b>years</div>"), [nT, nE, nY] = nums.querySelectorAll("b");
  L.add(stage, "p", "fine", "Watts for each square metre of the planet. The curved arrows are the heat that air and sea carry towards the poles.");

  L.add(side, "p", "say", "<b>Turn the sun down, a little at a time, until the ice takes over. Then try to undo it.</b> Watch the ice line, and the point in the chart.");
  const change = () => { if (!time.on) settle(); show(); };
  const sunny = L.slider(side, { label: "Strength of the sun", min: 80, max: 140, step: .5, value: 100, fmt: v => `${v}%` }, v => { q = v / 100; change(); });
  const gas = L.slider(side, { label: "Carbon dioxide", min: -3, max: 11, step: .5, value: 0, fmt: v => `${v < 0 ? (2 ** v).toFixed(2) : v < 3 ? +(2 ** v).toFixed(1) : L.nf(+(2 ** v).toPrecision(2))} × today's` }, v => { air = v; balance(); change(); });
  const row = L.add(side, "div", "acts"), time = L.clock(box, s => { for (late += s * 12; late >= DT; late -= DT) step(); show(); }); // twelve years a second
  L.play(row, time); L.button(row, "Back to today's sun and air", () => { sunny.set(100, false); gas.set(0, false); q = 1; air = 0; balance(); change(); });
  L.button(row, "A fresh planet", () => { sunny.set(100, false); gas.set(0, false); q = 1; air = 0; balance(); fresh(); show(); });
  const say = L.voice(side), pc = v => `${Math.round(100 * v)}%`;
  const settle = () => { for (let i = 0; i < 40; i++) { const e = edge(); run(20); mark(); if (i > 4 && Math.abs(edge() - e) < .01) break; } };
  const mark = () => { const e = edge(), z = trail[trail.length - 1]; if (!z || Math.abs(z[0] - q) > .001 || Math.abs(z[1] - e) > .4) { trail.push([q, e]); if (trail.length > 900) trail.shift(); } };
  function show() {
    const e = edge(), m = mean(); mark(); if (!e) frozen = true;
    nT.textContent = `${m < 0 ? "−" : ""}${Math.abs(m).toFixed(0)} °C`; nE.textContent = e === 90 ? "none" : e ? `${Math.round(e)}°` : "equator"; nY.textContent = L.nf(year);
    say(!e ? `<b>Snowball Earth.</b> The ice sends 62% of the sunlight straight back, so the planet stays cold, so the ice stays. With this much carbon dioxide it freezes at a sun of about ${pc(curve.freeze)}, and melts only at ${pc(curve.thaw)}.`
      : q < curve.freeze - .001 && e < 60 ? "<b>It is running away.</b> Ice sends sunlight back, which makes cold, which makes ice. Nobody is turning the sun down any more."
      : e === 90 && m > 30 ? `<b>${frozen ? "Out, and into the oven." : "Far too hot."}</b> No ice is left to send sunlight back.${frozen ? " What it took to melt the snowball is still there." : ""}`
      : e === 90 ? "<b>No ice at all.</b> Without its white caps the planet keeps more of the light."
      : e < 58 ? `<b>${e < 45 ? "Close to the edge." : "The ice is on the move."}</b> With this much carbon dioxide, the ice wins when the sun falls below about ${(100 * curve.freeze).toFixed(1)}%.`
      : `<b>${frozen ? "Back to a planet with two white caps." : "A planet much like ours,"}</b> ${frozen ? "Well done: it took a detour." : "with ice at both ends and open water between them."}`);
    S.draw(); C.draw();
  }
  const mini = L.add(side, "div", "small"), C = L.canvas(mini, W => L.clamp(W * .64, 210, 250), "The latitude of the ice line against the strength of the sun. Between two limits, both a mild and a frozen planet are possible.", (g, W, h) => {
    if (!curve) return; const { X, Y } = L.axes(g, [50, 20, W - 10, h - 38], { x: [.8, 1.4], y: [-3, 93], xt: [.8, 1, 1.2, 1.4].map(v => [v, pc(v)]), yt: [[0, "equator"], [30, "30°"], [60, "60°"], [90, "no ice"]], xl: "strength of the sun →", yl: "where the ice begins ↑" });
    g.save(); g.beginPath(); g.rect(50, 14, W - 60, h - 46); g.clip(); const c = L.css("--ink-3"), p = curve.line.map(([s, e]) => [X(s), Y(e)]), one = X(1);
    L.line(g, [[one, Y(93)], [one, Y(-3)]], L.css("--line"), 1.5); L.line(g, [[X(1.5), Y(90)], ...p.slice(0, curve.low + 1)], c, 1.8); L.line(g, [...p.slice(curve.low), [X(curve.thaw), Y(0)]], c, 1.6, [4, 4]); L.line(g, [[X(.7), Y(0)], [X(curve.thaw), Y(0)]], c, 1.8);
    L.line(g, trail.map(([s, e]) => [X(s), Y(e)]), L.css("--link"), 3.6); g.restore(); Paint.dot(g, 3, X(q), Y(edge()), 6.5, L.css("--gold"), { w: 2 });
  });
  L.add(side, "p", "fine", "Thin lines: the climates that can last at this much carbon dioxide. The dashed ones cannot, since the slightest nudge sends them up or down. Thick line: where your planet has been.");
  const fresh = () => { born(); run(300); year = 0; frozen = false; trail = []; }; balance(); fresh(); show();
};
