/* One mitosis after another. Chromosomes find the two poles at random; some are caught wrongly; the checkpoint waits for
   the ones that are not attached at all, and never sees the ones attached the wrong way. Time against mistakes. */
Lab.models["cell-cycle"] = (box, L) => {
  "use strict";
  const R = Math.random, KEEP = 40, OK = "ok", FREE = "free", BAD = "mero";
  let n = 12, speed = .12, err = .12, fix = .3, gate = "full", m = 0, phase = "mitosis", ap = 0, chr = [], runs = [];
  const ease = p => p < .5 ? 2 * p * p : 1 - 2 * (1 - p) * (1 - p), clip = p => Math.max(0, Math.min(1, p));
  function fresh() { chr = Array.from({ length: n }, (_, i) => ({ u: (i + .5) / n, st: FREE, side: R() < .5 ? -1 : 1, a: -1, b: 1, lag: false, bad: false }));
    m = 0; ap = 0; phase = "mitosis"; }
  /* one small step of a mitosis, dt in minutes: free chromosomes find the poles, wrong ones are undone by Aurora B */
  function sim(dt, hold) {
    chr.forEach(c => { if (c.st === FREE) { if (R() < speed * dt) c.st = R() < err ? BAD : OK; }
      else if (c.st === BAD && R() < fix * dt) c.st = FREE; });
    m += dt; if (hold) return;
    const free = chr.filter(c => c.st === FREE).length;
    if (gate === "none" ? m >= 8 : gate === "weak" ? (free === 0 || m >= 20) : free === 0) split();
  }
  function split() { // anaphase: where each half goes, and which daughter ends up with the wrong number
    phase = "ana"; ap = 0; let bad = 0;
    chr.forEach(c => { c.lag = c.st === BAD; c.bad = false;
      if (c.st === OK) { c.a = -1; c.b = 1; }
      else if (c.st === BAD && R() < .45) { c.a = c.b = R() < .5 ? -1 : 1; c.bad = true; }
      else if (c.st === FREE) { const s = R() < .5 ? -1 : 1; c.a = s; c.b = R() < .5 ? s : -s; c.bad = c.a === c.b; }
      else { c.a = -1; c.b = 1; }
      if (c.bad) bad++; });
    runs.push({ m, bad }); if (runs.length > KEEP) runs.shift();
  }
  function many(k, hold) { for (let i = 0; i < k; i++) { fresh(); let guard = 0; while (phase === "mitosis" && guard++ < 4000) sim(.25); } if (hold) { fresh(); for (let i = 0; i < 40; i++) sim(.25, true); } }
  const again = () => { runs = []; many(24, true); S.draw(); M.draw(); tell(); };
  const mean = k => runs.length ? runs.reduce((a, r) => a + r[k], 0) / runs.length : 0;
  const wrong = () => runs.filter(r => r.bad).length;

  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
  const S = L.canvas(stage, w => w < 460 ? 300 : 330, "A cell in mitosis: chromosomes at the middle, lines to the two poles of the spindle, and some not yet attached.", (g, w, h) => {
    const slim = w < 460, cx = w / 2, cy = (h - 34) / 2, rx = Math.min(w * .46, (h - 34) * .9), ry = (h - 34) * .42;
    const blue = L.css("--link"), gold = L.css("--gold"), grey = L.css("--ink-3"), px = s => cx + s * rx * .78;
    g.strokeStyle = L.css("--line"); g.lineWidth = 1.6; g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, 7); g.stroke();
    if (phase === "ana" && ap > .55) { g.strokeStyle = L.css("--line"); g.lineWidth = 1.2; g.setLineDash([4, 4]);
      g.beginPath(); g.moveTo(cx, cy - ry * clip((ap - .55) * 3)); g.lineTo(cx, cy + ry * clip((ap - .55) * 3)); g.stroke(); g.setLineDash([]); }
    [-1, 1].forEach(s => Paint.dot(g, 4, px(s), cy, 5, grey, { w: 1.2 }));
    const yOf = c => cy - ry * .66 + c.u * ry * 1.32;
    const tube = (x, y, s, col) => L.line(g, [[x, y], [px(s), cy]], col, 1, []);
    chr.forEach(c => { const y = yOf(c);
      if (phase === "mitosis") {
        const x = cx + (c.st === FREE ? 30 * c.side : c.st === BAD ? 4 * c.side : 0);
        if (c.st === OK) { tube(x - 7, y, -1, blue); tube(x + 7, y, 1, blue); }
        if (c.st === BAD) { tube(x + 7 * c.side, y, -1, gold); tube(x + 7 * c.side, y, 1, gold); tube(x - 7 * c.side, y, -c.side, gold); }
        Paint.dot(g, c.st === OK ? 0 : c.st === BAD ? 3 : 2, x, y, c.st === FREE ? 5.5 : 5, c.st === OK ? blue : c.st === BAD ? gold : grey, { w: 1.4 });
      } else {
        const p = ease(clip(c.lag ? (ap - .45) / .55 : ap)), col = c.bad ? gold : c.lag ? gold : blue;
        [[c.a, -7], [c.b, 7]].forEach(([s, off]) => { const x = cx + off + (px(s) - cx - off) * p * .82;
          Paint.dot(g, c.bad ? 3 : c.lag ? 3 : 0, x, y, 5, col, { w: 1.4 }); });
      }
    });
    const key = [[0, blue, "held by both poles"], [2, grey, "not attached yet"], [3, gold, "held wrongly"]];
    let x = 8; g.font = `500 11.5px ${L.css("--font")}`;
    key.forEach(([sh, col, name]) => { const lab = slim && sh === 0 ? "both poles" : slim && sh === 2 ? "not attached" : slim ? "wrongly" : name;
      Paint.dot(g, sh, x + 5, h - 13, 4.5, col, { w: 1.3 }); L.text(g, lab, x + 14, h - 9, { s: 11.5 }); x += 24 + g.measureText(lab).width; });
  });
  L.add(stage, "p", "fine", "The cell waits at the middle picture until the checkpoint lets it go. A chromosome held wrongly is one kinetochore pulled by both poles: the checkpoint counts it as attached, so it never holds the cell back, and at anaphase it lags behind.");

  L.add(side, "p", "say", "Every chromosome has to be caught by both poles before the cell can split. <b>Keep the wrong count under one division in twenty, and get the average mitosis under half an hour.</b>");
  const redo = () => { again(); };
  L.slider(side, { label: "Chromosomes", min: 4, max: 32, step: 2, value: n }, v => { n = v; redo(); });
  L.slider(side, { label: "How fast a chromosome is caught", min: .04, max: .4, step: .02, value: speed, fmt: v => `about ${Math.round(1 / v)} min each` }, v => { speed = v; redo(); });
  L.slider(side, { label: "How often it is caught wrongly", min: 0, max: .4, step: .02, value: err, fmt: v => v ? Math.round(100 * v) + "% of the time" : "never" }, v => { err = v; redo(); });
  L.slider(side, { label: "How fast Aurora B undoes that", min: 0, max: 1, step: .05, value: fix, fmt: v => v ? `about ${(1 / v).toFixed(1)} min` : "it does not" }, v => { fix = v; redo(); });
  L.choice(side, "The checkpoint", [["full", "Waits for all"], ["weak", "Gives up at 20 min"], ["none", "No checkpoint"]], "full", v => { gate = v; redo(); });
  const say = L.voice(side), row = L.add(side, "div", "acts");
  const time = L.clock(box, dt => {
    if (phase === "mitosis") { let left = 22 * dt; while (left > 0 && phase === "mitosis") { const d = Math.min(.25, left); sim(d); left -= d; } }
    else { ap += dt / 1.25; if (ap > 1.5) fresh(); }
    tell(); S.draw(); M.draw();
  });
  L.play(row, time); L.button(row, "Start the tally again", () => { runs = []; fresh(); tell(); M.draw(); });
  function tell() {
    const N = runs.length, w = wrong(), t = mean("m"), free = chr.filter(c => c.st === FREE).length, mis = chr.filter(c => c.st === BAD).length;
    const now = phase === "mitosis" ? `<b>${Math.round(m)} minutes in.</b> Waiting on ${free === 0 ? "nobody" : free === 1 ? "one chromosome" : free + " chromosomes"}${mis ? `, and ${mis === 1 ? "one is" : mis + " are"} held wrongly` : ""}.`
      : `<b>Splitting.</b> ${runs.length && runs[runs.length - 1].bad ? "A chromosome went to the wrong daughter." : "Both daughters get the full set."}`;
    if (N < 4) return say(now);
    const share = w / N, verdict = gate === "none" ? "Nothing waits: the cell splits at eight minutes with whatever is attached."
      : share > .25 ? (fix < .1 ? "Nothing undoes the wrong attachments, and the checkpoint cannot see them." : gate === "weak" ? "The checkpoint gives up before the slow chromosomes are ready." : "The mistakes are made faster than Aurora B undoes them.")
      : share > .05 ? "Most divisions are clean, but not enough of them." : t > 45 ? "Careful, and slow enough to notice." : "Fast and right: this is roughly what a healthy cell manages.";
    say(`${now}<br>Over ${N} divisions: ${t.toFixed(0)} minutes each on average, and ${w === 0 ? "none" : w} of ${N} gave a daughter the wrong number of chromosomes. ${verdict}`);
  }
  const mini = L.add(side, "div", "small"), M = L.canvas(mini, w => Math.min(190, w * .55), "How long each of the last divisions took, and which of them went wrong", (g, w, h) => {
    const top = Math.max(40, ...runs.map(r => r.m)) * 1.12, { X, Y } = L.axes(g, [30, 18, w - 10, h - 36], { x: [-.5, KEEP - .5], y: [0, top],
      xt: [[0, "oldest"], [KEEP - 1, "newest"]], yt: [0, 20, 40, 60, 80, 100].filter(v => v <= top).map(v => [v, String(v)]), xl: "the last 40 divisions →", yl: "minutes in mitosis ↑" });
    if (runs.length) L.line(g, [[X(-.5), Y(mean("m"))], [X(KEEP - .5), Y(mean("m"))]], L.css("--ink-3"), 1.5, [4, 4]);
    runs.forEach((r, i) => Paint.dot(g, r.bad ? 3 : 0, X(i + KEEP - runs.length), Y(Math.min(r.m, top)), r.bad ? 5 : 4, r.bad ? L.css("--gold") : L.css("--link"), { w: 1.3 }));
  });
  L.add(side, "p", "fine", "One mark for each division, newest on the right. The marked ones gave a daughter cell the wrong number of chromosomes. The dashed line is the average.");
  again(); if (time.on) { fresh(); tell(); }
};
