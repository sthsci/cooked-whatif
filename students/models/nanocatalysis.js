/* The Ziff–Gulari–Barshad surface: CO and oxygen fight for places on platinum, and the best mixture sits next to a cliff. */
Lab.models["nanocatalysis"] = (box, L) => {
  "use strict";
  const W = 200, H = 128, n = W * H, s = new Uint8Array(n), nb = new Int32Array(4 * n), luck = new Float32Array(n), glow = new Float32Array(3 * n); // s: 0 free, 1 CO, 2 oxygen, 3 blocked
  let share = .45, T = 400, blocked = 0, made = 0, rate = 0, best = 0, sum = 0, span = 0, was = -1, age = 0, frames = 0, seed = 1 + (Math.random() * 2 ** 31 | 0);
  const dots = []; let trail = [];
  const rnd = () => { seed ^= seed << 13; seed ^= seed >>> 17; seed ^= seed << 5; return (seed >>> 0) / 4294967296; };
  for (let i = 0; i < n; i++) { const x = i % W, r = i - x; nb.set([r + (x + 1) % W, r + (x + W - 1) % W, (i + W) % n, (i + n - W) % n], 4 * i); luck[i] = rnd(); }
  const leave = () => 2.7e13 * Math.exp(-31100 / (1.9872 * T)); // how often a CO molecule lets go of Pt(111), per second: Winicur and colleagues (1981)
  // a molecule that has just landed looks round for a partner of the other kind; both leave as CO2
  function meet(i, other) { const a = rnd() * 4 | 0; for (let k = 0; k < 4; k++) { const j = nb[4 * i + (a + k & 3)]; if (s[j] === other) { s[i] = s[j] = 0; made++; return; } } }
  // the gas knocks on every site once a second on average. CO needs one free site, O2 two free neighbours
  function run(secs) {
    const k = leave(), off = k / (1 + k), co = off + (1 - off) * share;
    for (let q = Math.round(n * secs * (1 + k)); q--;) { const r = rnd(), i = rnd() * n | 0;
      if (r < off) { if (s[i] === 1) s[i] = 0; } else if (s[i] === 0) {
        if (r < co) { s[i] = 1; meet(i, 2); } else { const j = nb[4 * i + (rnd() * 4 | 0)]; if (s[j] === 0) { s[i] = s[j] = 2; meet(i, 1); meet(j, 1); } } } }
  }
  function advance(secs) {
    made = 0; run(secs); rate += (made / n / secs - rate) * (1 - Math.exp(-secs / 20)); sum += made; span += secs;
    const p = trail[trail.length - 1]; if (!p || Math.abs(p[0] - share) > .002 || Math.abs(p[1] - rate) > .004) { trail.push([share, rate]); if (trail.length > 400) trail.shift(); }
    if (span < 60) return; const m = sum / n / span; sum = span = 0; // a point on the chart once two minutes in a row agree
    if (Math.abs(m - was) < .005) { const o = dots.findIndex(d => d[0] === share && d[2] === T && d[3] === blocked); if (o >= 0) dots.splice(o, 1); dots.push([share, m, T, blocked]); if (dots.length > 150) dots.shift(); best = Math.max(best, m); }
    was = m;
  }
  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side"), snap = new Uint8Array(n); let part = [1, 0, 0, 0];
  const photo = () => { snap.set(s); part = [0, 0, 0, 0]; for (let i = 0; i < n; i++) part[s[i]] += 1 / n; near.draw(); now.textContent = rate.toFixed(2); top.textContent = best ? best.toFixed(2) : "–"; };
  // the large picture is a long exposure, so that it shimmers instead of flickering; in accessible mode CO is striped as well
  const small = document.createElement("canvas"); small.width = W; small.height = H; const sg = small.getContext("2d"), img = sg.createImageData(W, H); img.data.fill(255);
  let look = "", tint = [], X0, Y0, cols; const ROWS = 5, place = w => { cols = Math.max(10, Math.floor(w / 25)); X0 = W - cols >> 1; Y0 = H - ROWS >> 1; };
  const S = L.canvas(stage, H / W, "A platinum surface seen from above, 25,600 sites, covered by patches of CO, oxygen and free sites", (g, w, h) => {
    const key = `${Paint.dark()}${Paint.on}`, D = img.data; let a = .16; if (key !== look) { look = key; a = 1; tint = ["--chip", "--link", "--gold", "--ink-2", "--ink"].map(c => L.rgb(L.css(c))); }
    for (let i = 0; i < n; i++) { const c = tint[Paint.on && s[i] === 1 && (i + (i / W | 0)) % 4 === 0 ? 4 : s[i]]; for (let k = 0; k < 3; k++) D[4 * i + k] = glow[3 * i + k] += (c[k] - glow[3 * i + k]) * a; }
    sg.putImageData(img, 0, 0); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = "high"; g.drawImage(small, 0, 0, w, h);
    place(w); const q = w / W; [["--card", 4], ["--ink", 2]].forEach(([c, b]) => { g.strokeStyle = L.css(c); g.lineWidth = b; g.strokeRect(X0 * q, Y0 * q, cols * q, ROWS * q); }); // the part seen close up
  });
  const nums = L.add(stage, "div", "nums3", "<div><b></b>CO₂ per site per second</div><div><b></b>best so far</div>"), [now, top] = nums.querySelectorAll("b");
  const strip = L.add(stage, "div", "small"), head = w => w < 440 ? 48 : 26;
  const near = L.canvas(strip, w => { place(w); return head(w) + ROWS * w / cols; }, "A close-up of the surface: each circle is a platinum atom, free or holding a CO molecule, an oxygen atom or dirt", (g, w) => {
    place(w); const c = w / cols, y0 = head(w);
    const put = (v, x, y, d) => { g.beginPath(); g.arc(x, y, d * .43, 0, 7); g.fillStyle = L.css(v === 3 ? "--ink-2" : "--card"); g.fill(); g.strokeStyle = L.css("--line"); g.lineWidth = 1; g.stroke();
      if (v === 1) Paint.dot(g, 0, x, y, d * .31, L.css("--link")); if (v === 2) Paint.dot(g, 3, x, y, d * .21, L.css("--gold"), { w: 1, ring: L.css("--ink-3") });
      if (v === 3) { const e = d * .17; L.line(g, [[x - e, y - e], [x + e, y + e]], L.css("--card"), 2); L.line(g, [[x - e, y + e], [x + e, y - e]], L.css("--card"), 2); } };
    [[1, "CO"], [2, "oxygen"], [0, "free"], [3, "blocked"]].forEach(([v, name], i) => { if (v === 3 && !blocked) return; const wide = w >= 440, x = wide ? i * w / 4 : i % 2 * w / 2, y = wide ? 10 : 10 + 22 * (i >> 1); put(v, x + 10, y, 20); L.text(g, `${name} ${Math.round(100 * part[v])}%`, x + 25, y + 1, { w: 600, b: "middle" }); });
    g.fillStyle = L.css("--chip"); g.fillRect(0, y0, w, ROWS * c); for (let y = 0; y < ROWS; y++) for (let x = 0; x < cols; x++) put(snap[(Y0 + y) * W + X0 + x], (x + .5) * c, y0 + (y + .5) * c, c);
  });
  L.add(stage, "p", "fine", "Above, a long exposure of the whole patch; two minutes pass in every second. Below, a snapshot of the framed part, about once a second.");
  L.add(side, "p", "say", "CO needs one free site. Oxygen arrives as a pair and needs two, side by side. Neighbours of different kind leave as CO₂. <b>Find the mixture that makes the most CO₂. Then find a way past 0.30.</b>");
  const turned = () => { was = -1; sum = span = 0; if (!time.on) show(); };
  const settle = secs => { for (let t = 0; t < secs; t += 10) advance(10); }, show = () => { for (let k = 0; k < 14; k++) { advance(2); S.draw(); } photo(); C.draw(); tell(true); };
  const slides = [L.slider(side, { label: "CO in the gas", min: 30, max: 80, step: .5, value: 45, fmt: v => v.toFixed(1) + "%" }, v => { share = v / 100; turned(); }),
    L.slider(side, { label: "Temperature", min: 400, max: 520, step: 1, value: T, fmt: v => `${v} K, ${Math.round(v - 273.15)} °C` }, v => { T = v; trail = []; turned(); }),
    L.slider(side, { label: "Blocked sites", min: 0, max: 30, step: 1, value: 0, fmt: v => v + "%" }, v => { blocked = v / 100; for (let i = 0; i < n; i++) if (luck[i] < blocked) s[i] = 3; else if (s[i] === 3) s[i] = 0; trail = []; turned(); })];
  slides.forEach(k => k.el.addEventListener("change", () => { if (!time.on) { settle(300); show(); } })); // when paused, letting go of a slider lets five minutes pass
  const mini = L.add(side, "div", "small"), C = L.canvas(mini, w => Math.min(230, w * .62), "The rate against the share of CO: nothing below 39 per cent, then a rise, then a sudden fall when the surface is cold", (g, w, h) => {
    const { X, Y } = L.axes(g, [34, 20, w - 8, h - 38], { x: [.3, .8], y: [0, .37], xt: [.3, .4, .5, .6, .7, .8].map(v => [v, Math.round(100 * v) + "%"]), yt: [0, .1, .2, .3].map(v => [v, v ? v.toFixed(1) : "0"]), xl: "CO in the gas →", yl: "CO₂ per site per second ↑" });
    L.line(g, trail.map(p => [X(p[0]), Y(p[1])]), L.css("--ink-3"), 1.2);
    dots.forEach(([a, b, t, d]) => { const mine = t === T && d === blocked; g.beginPath(); g.arc(X(a), Y(b), mine ? 3.2 : 2.4, 0, 7); g.lineWidth = 1.2; if (mine) { g.fillStyle = L.css("--link"); g.fill(); } else { g.strokeStyle = L.css("--ink-3"); g.stroke(); } });
    Paint.dot(g, 3, X(share), Y(rate), 6.5, L.css("--gold"), { w: 2 });
  });
  L.add(side, "p", "fine", "Each point is a steady rate that you have found. The hollow ones belong to other settings of the lower two sliders.");
  const row = L.add(side, "div", "acts"), say = L.voice(side); let mood = "", since = 0;
  const WORDS = {
    co: "<b>Poisoned by CO.</b> It sits everywhere, and oxygen no longer finds two free neighbours. Turn the CO down again: does the surface come back? If it does not, warm it.",
    full: "<b>Crowded with CO.</b> Heat shakes some of it off, so a little oxygen still gets in. Less CO in the gas would help.",
    ox: "<b>Smothered in oxygen.</b> Free pairs of sites are taken before CO can use them. A real metal is kinder: there CO still finds room between the oxygen atoms, and this end does not die.",
    half: "<b>Patches.</b> Islands of CO lie in a surface that still works. They grow or shrink at their shores, and a small push decides.",
    pins: "<b>Patches that stay put.</b> Dirt costs reactions, but it also holds up the islands of CO. The cliff has become a short, steep slope.",
    end: "<b>The end of the cliff.</b> Below this temperature the rate falls off a cliff, above it down a slope. Here patches of every size come and go, as in a magnet at its critical temperature.",
    win: "<b>Past 0.30.</b> Warm enough for CO to let go again, and enough CO in the gas for every oxygen atom to find a partner. A catalyst likes to hold things, but not too tightly.",
    edge: "<b>Near the edge.</b> A cold surface hardly gets better than this. A little more CO, and it falls.",
    slow: "<b>Too much CO for this temperature.</b> The rate goes down, but it does not fall off a cliff.",
    runs: "<b>It works.</b> Both gases find room. Try a little more CO.",
  };
  function tell(at) {
    const f = 1 - part[3], co = part[1] / f, ox = part[2] / f, k = leave(), warm = T >= 459;
    const m = blocked === 0 && Math.abs(T - 459) <= 5 && Math.abs(share - .5425) < .004 ? "end" : ox > .97 ? "ox" : co > .8 && rate < .04 ? (k < .02 ? "co" : "full") : rate >= .3 ? "win" : co > .2 || warm && co > .7 * ox ? (warm ? "slow" : blocked >= .08 ? "pins" : "half") : rate > .235 && !warm ? "edge" : "runs";
    if (m !== mood) { mood = m; since = 0; } if (at || since > .5) say(WORDS[m]);
  }
  const time = L.clock(box, t => { advance(120 * t); since += t; S.draw(); if (++frames % 2) C.draw(); if ((age += t) > .8) { age = 0; photo(); } tell(); });
  L.play(row, time); L.button(row, "Skip 5 minutes", () => { settle(300); show(); });
  L.button(row, "Fresh surface", () => { for (let i = 0; i < n; i++) if (s[i] !== 3) s[i] = 0; rate = 0; trail = []; turned(); if (!time.on) settle(300); show(); });
  settle(300); trail = []; show();
};
