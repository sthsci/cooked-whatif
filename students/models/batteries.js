/* Lithium plating between two plates: ions wander by diffusion, the current decides how many may settle. Ask for more than the salt can bring, and needles grow. */
Lab.models["batteries"] = (box, L) => {
  "use strict";
  // the cell: 1 mol of LiPF6 per litre, a gap of 0.2 mm, a charge of 4 mAh for each cm². In C, cm, s and mol
  const FC = 96.485, GAP = .02, TA = .72, FULL = 4, LOW = .5; // Faraday's constant times the salt; the gap; the share of the current that the salt must bring by diffusion; the charge; see reset()
  const diff = t => 5.558e-3 * Math.exp(-2253 / (t + 273.15)), limit = t => 2000 * FC * diff(t) / (TA * GAP); // cm²/s and mA/cm²
  // the grid: G is 0 for free, 1 for lithium, 2 for the lithium plate below, 3 for the plate above, 4 and 5 for the sides, which are joined
  const W = box.clientWidth < 520 ? 110 : 150, H = 120, Q = W + 2, C0 = .045, N = Math.round(C0 * W * H), want = TA * FULL * 3.6 / (FC * GAP) * C0 * W * H, D4 = [-1, 1, Q, -Q], Z = 4;
  const G = new Uint8Array(Q * (H + 2)), stick = new Float32Array(G.length), from = new Int32Array(G.length), band = new Uint8Array(G.length), at = new Int32Array(N);
  let J = 100, T = 25, skin = 3, ratio = 1, n = 0, t = 0, credit = 0, top = 0, dry = false, end = "", hit = 0, glow = 0, self = false, best = null, seed = 1 + (Math.random() * 2 ** 31 | 0);
  const rnd = () => { seed ^= seed << 13; seed ^= seed >>> 17; seed ^= seed << 5; return (seed >>> 0) / 4294967296; };
  function reset() {
    G.fill(0); for (let x = 0; x < Q; x++) { G[x] = 2; G[(H + 1) * Q + x] = 3; stick[x] = 1 / skin; } for (let y = 1; y <= H; y++) { G[y * Q] = 4; G[y * Q + Q - 1] = 5; }
    const spots = Math.round(W / 75); for (let k = 0; k < spots; k++) { const x = 1 + ((k + .2 + .6 * rnd()) * W / spots | 0); for (let d = -1; d <= 1; d++) stick[x + d] = 1; } // thin places in the skin
    for (let i = 0; i < N; i++) at[i] = (1 + (rnd() * H | 0)) * Q + 1 + (rnd() * W | 0);
    ratio = Math.max(LOW, J / limit(T)); n = t = credit = top = hit = glow = 0; dry = false; end = ""; mg.clearRect(0, 0, metal.width, metal.height); // far below the limit only the clock differs, so no slower than LOW
  }
  const rare = () => { let k = 0; for (const p of at) if (p < 7 * Q) k++; return k < 3 * C0 * W; }; // fewer than half the usual ions in the six lowest rows
  // One step: every ion moves one square. It may settle when it bumps into lithium and the current has paid for it; then the other plate lets one go.
  function step(m) {
    const pay = ratio * 2 * C0 * .25 / H * W; let b = 0, left = 0;
    while (m-- > 0 && !end) {
      t++; credit += pay;
      for (let i = 0; i < N; i++) {
        if (!left) { rnd(); b = seed; left = 16; } const d = D4[b & 3]; b >>>= 2; left--;
        let p = at[i]; if (G[p] === 1) { while (G[p] === 1) p += Q; if (G[p]) p -= Q; at[i] = p; } // buried by a neighbour: up to the next free square
        let q = p + d, k = G[q]; if (k > 3) { q += k === 4 ? W : -W; k = G[q]; }
        if (!k) { at[i] = q; continue; } if (k === 3 || credit < 1 || (stick[q] < 1 && rnd() >= stick[q])) continue;
        credit--; n++; G[p] = 1; stick[p] = stick[q]; from[p] = q; band[p] = 10 * n / want; put(p); top = Math.max(top, p / Q | 0); at[i] = H * Q + 1 + (rnd() * W | 0);
        if (top === H && !end) { end = "short"; hit = p; }
      }
      if (!dry && credit > .02 * n + 6 && rare()) dry = true; if (n >= want && !end) end = "full";
    }
  }
  const secs = () => t * .25 / (H * H) * GAP * GAP / diff(T) * ratio * limit(T) / J, mmss = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`, mins = j => { const m = FULL * 60 / j; return m < 9.95 ? m.toFixed(1) : Math.round(m); };
  // the lithium is painted once, on a canvas of its own; every tenth of the charge has the other shade
  const metal = document.createElement("canvas"), mg = metal.getContext("2d"); metal.width = W * Z; metal.height = H * Z; let tone = [];
  const put = p => { mg.fillStyle = tone[band[p] & 1]; mg.beginPath(); mg.arc((p % Q - .5) * Z, (H - (p / Q | 0) + .5) * Z, Z * .68, 0, 7); mg.fill(); };
  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side"), BAR = 24;
  const S = L.canvas(stage, w => Math.round(w * H / W) + 2 * BAR, "Two plates with ions wandering between them. Lithium grows up from the lower plate, as an even layer or as needles.", (g, w, h) => {
    const a = w / W, ink = L.css("--ink"), gold = L.css("--gold"), X = p => (p % Q - .5) * a, Y = p => BAR + (H - (p / Q | 0) + .5) * a, r = Math.max(1.5, a * .48);
    if (tone[0] !== L.css("--navy")) { tone = [L.css("--navy"), L.css("--g0")]; mg.clearRect(0, 0, metal.width, metal.height); for (let y = 1; y <= H; y++) for (let x = 1; x <= W; x++) if (G[y * Q + x] === 1) put(y * Q + x); }
    g.fillStyle = L.css("--bg"); g.fillRect(0, 0, w, h); g.fillStyle = gold; g.beginPath();
    if (Paint.on) { g.fillStyle = L.css("--ink-2"); for (const p of at) { const x = X(p), y = Y(p); g.rect(x - 2.6, y - .7, 5.2, 1.4); g.rect(x - .7, y - 2.6, 1.4, 5.2); } } else for (const p of at) { const x = X(p), y = Y(p); g.moveTo(x + r, y); g.arc(x, y, r, 0, 7); } g.fill(); // in accessible mode the ions are plus signs
    g.imageSmoothingEnabled = true; g.imageSmoothingQuality = "high"; g.drawImage(metal, 0, BAR, w, H * a);
    g.fillStyle = L.css("--chip"); g.fillRect(0, 0, w, BAR); g.fillStyle = L.css("--navy"); g.fillRect(0, h - BAR, w, BAR);
    const away = end === "short" && X(hit) < 165; L.text(g, w < 460 ? "+ electrode" : "+ the other electrode", away ? w - 10 : 10, BAR / 2 + 1, { a: away ? "right" : "left", b: "middle", w: 650 }); L.text(g, "− lithium", 10, h - BAR / 2 + 1, { b: "middle", w: 650, c: L.css("--on-navy") });
    if (end === "short") { // the needle that did it, from its tip back to the plate
      const P = []; let p = hit, was = p; for (; G[p] === 1; p = from[p]) { if (Math.abs(p % Q - was % Q) > 2) break; P.push([X(p), Y(p)]); was = p; } L.line(g, P, ink, 5); L.line(g, P, gold, 2.4);
      if (glow > 0) { g.globalAlpha = glow * .5; L.dot(g, X(hit), Y(hit), 14 + 34 * (1 - glow), gold); g.globalAlpha = 1; } Paint.dot(g, 6, X(hit), Y(hit), 6, gold, { w: 2, ring: ink });
      const l = X(hit) < w / 2; L.text(g, "short circuit", X(hit) + (l ? 14 : -14), BAR + 19, { a: l ? "left" : "right", w: 700, s: 13, c: ink, halo: L.css("--bg") });
    }
    const s = secs(); num[0].textContent = mmss(s); num[1].textContent = `${Math.min(100, Math.floor(100 * n / want))}%`; num[2].textContent = best ? mmss(best) : "–";
  });
  const num = L.add(stage, "div", "nums3", "<div><b></b>minutes</div><div><b></b>charged</div><div><b></b>fastest full charge</div>").querySelectorAll("b");
  L.add(stage, "p", "fine", "The small marks are lithium ions, wandering. The metal changes shade with every tenth of the charge, so you can see where the latest part landed.");

  L.add(side, "p", "say", "<b>Fill the cell as fast as you can. If one needle reaches the other side, it is dead.</b> The salt can bring ions only as fast as they wander; warmth helps.");
  const change = f => v => { f(v); reset(); tell(); S.draw(); if (self && !time.on) time.set(true); }; self = !L.still.matches;
  L.slider(side, { label: "Full charge in", min: .7, max: 2.17, step: .01, value: Math.log10(J), fmt: v => `${mins(10 ** v)} min` }, change(v => { J = 10 ** v; }));
  L.slider(side, { label: "Temperature", min: -10, max: 50, step: 1, value: T, fmt: v => `${v < 0 ? "−" + -v : v} °C` }, change(v => { T = v; }));
  L.slider(side, { label: "Skin on the lithium", min: 0, max: 1.7, step: .05, value: Math.log10(skin), fmt: v => v < .03 ? "even" : `thin spots take ${(10 ** v).toFixed(10 ** v < 3 ? 1 : 0)}×` }, change(v => { skin = 10 ** v; }));
  const say = L.voice(side), mA = v => `${v < 9.95 ? v.toFixed(1) : Math.round(v)} mA/cm²`;
  function tell() {
    const l = limit(T), far = Math.round(100 * top / H), ask = `You ask for ${mA(J)}. At this temperature the salt can bring ${mA(l)}.`;
    say(end === "short" ? `<b>Short circuit at ${Math.floor(100 * n / want)}%.</b> ${ask} One needle got a head start and kept it.` : end === "full" ? (far > 60 ? `<b>Full, but it was close.</b> The tallest needle got ${far}% of the way. A real cell has to do this a thousand times.` : `<b>Full, and ${far < 40 ? "nearly flat" : "hilly"}.</b> ${ask} ${J < l * .8 ? "There is room to go faster." : "That is about as fast as it goes without needles."}`)
      : dry ? `<b>The ions have run out at the bottom.</b> ${ask} Now whatever sticks out meets them first, and so it sticks out more.` : J < l ? `<b>Below the limit.</b> ${ask} There are ions everywhere, so ${skin > 2.5 ? "thin spots make hills, not needles" : "the lithium grows everywhere"}.` : `<b>Above the limit.</b> ${ask} Watch the ions near the bottom get rare.`);
  }
  const row = L.add(side, "div", "acts"), done = () => { if (end === "full") best = Math.min(best || 1e9, secs()); tell(); };
  // a run lasts 6 to 20 seconds on screen, and longer when the charge is slower
  const time = L.clock(box, s => { if (end) { glow -= s * 1.4; S.draw(); if (glow <= 0) { self = true; time.set(false); } return; } step(Math.round(s * want / (C0 * W * .5 / H) / (13 * ratio ** .6))); if (end) { glow = end === "short" ? 1 : 0; done(); } else tell(); S.draw(); });
  L.play(row, time); time.heard.push(on => { if (on && end) { reset(); tell(); } else if (!on && !end) self = false; });
  const finish = () => { if (end) reset(); step(1e7); glow = 0; done(); S.draw(); if (time.on) { time.set(false); self = true; } }; L.button(row, "Skip to the end", finish);
  side.addEventListener("change", e => { if (L.still.matches && !time.on && e.target !== keep.el.querySelector("input")) finish(); }); // without motion: straight to the result

  // the other half of the story: what is lost in every cycle
  L.add(side, "p", "say", "<b>The slow way to go.</b> Even without needles, a little lithium is lost in every cycle. How much must come back?");
  const back = v => 1 - 10 ** -v; let e = 3;
  const keep = L.slider(side, { label: "Comes back each cycle", min: 2, max: 4, step: .02, value: e, fmt: v => `${(100 * back(v)).toFixed(2)}%` }, v => { e = v; C.draw(); lost(); });
  const C = L.canvas(L.add(side, "div", "small"), w => Math.min(210, w * .58), "The capacity left after up to 1,000 cycles. With 99% back each cycle it is gone after a few hundred, with 99.9% it falls to 37%, with 99.99% it stays above 90%.", (g, w, h) => {
    const { X, Y } = L.axes(g, [42, 20, w - 52, h - 38], { x: [0, 1000], y: [0, 1], xt: [0, 250, 500, 750, 1000].map(v => [v, L.nf(v)]), yt: [0, .5, 1].map(v => [v, `${100 * v}%`]), xl: "cycles →", yl: "capacity left ↑" });
    const curve = q => Array.from({ length: 101 }, (_, i) => [X(10 * i), Y(q ** (10 * i))]);
    [2, 3, 4].forEach(v => L.line(g, curve(back(v)), L.css("--ink-3"), 1.4, [4, 4])); L.line(g, curve(back(e)), L.css("--link"), 2.6);
    [["99%", .035], ["99.9%", .368], ["99.99%", .905]].forEach(([s, y]) => L.text(g, s, w - 46, Y(y), { b: "middle", s: 11.5, w: 650 }));
    const end80 = Math.log(.8) / Math.log(back(e)); if (end80 <= 1000) Paint.dot(g, 3, X(end80), Y(.8), 6.5, L.css("--gold"), { w: 2 });
  });
  const tail = L.voice(side), lost = () => { const q = back(e), c = Math.log(.8) / Math.log(q), k = 100 * q ** 1000; tail(`After 1,000 cycles <b>${k < 1 ? "nothing" : Math.round(k) + "%"}</b> is left. Down to 80%, the usual finishing line, it takes ${L.nf(c)} cycles${c > 1000 ? "" : " (the point)"}.`); };
  reset(); tell(); lost(); if (L.still.matches) finish();
};
