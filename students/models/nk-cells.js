/* Kill or spare? What a natural killer cell weighs up when it touches another cell. */
Lab.models["nk-cells"] = (box, L) => {
  "use strict";
  // molecules on the other cell: key, name, the NK cell's receptor for it, weight (minus = "leave it", plus = "go"), what it is
  const MOL = [["abc", "HLA-A, B, C", "KIR", -3, "the usual pass"], ["e", "HLA-E", "NKG2A", -2.5, "a second pass"], ["g", "HLA-G", "LILRB1", -1, "the placenta's own"], ["stress", "Stress signs (MICA, MICB…)", "NKG2D", 3, "a cell in trouble"], ["b7", "B7-H6", "NKp30", 1.5, "seen on tumours"], ["ab", "Antibodies", "CD16", 6, "marked by B cells"]];
  const CASE = [
    ["Healthy cell", ["abc", "e"], "It shows all its passes and no sign of trouble."],
    ["Cell with a virus", ["stress"], "The virus took the passes down to hide from T cells. That is the giveaway: missing self."],
    ["Cell with CMV", ["e"], "Cytomegalovirus hides the stress signs and keeps HLA-E up with a peptide of its own. It fools the NK cells that carry NKG2A, about half of them. Some people grow a special set, with the receptor NKG2C, that reads the same HLA-E as an alarm."],
    ["Tumour that hides from T cells", ["stress", "b7"], "It dropped its HLA, so T cells see nothing. The NK cell sees exactly that."],
    ["Tumour that kept its passes", ["abc", "e", "b7"], "Its passes outweigh the alarm. Drugs that block NKG2A or KIR try to tip this balance."],
    ["Lymphoma cell after rituximab", ["abc", "e", "ab"], "Antibodies on its surface pull CD16, the strongest trigger an NK cell has. It can kill even though the passes are there."],
    ["Red blood cell", [], "No passes at all, and still it is safe: it gives no “go” signal either. Missing self is not enough."],
    ["Cell of the placenta", ["e", "g"], "It carries half a stranger's genes, but hides HLA-A and B. It does show HLA-C (not drawn here), HLA-E and HLA-G. The womb's NK cells help to build its blood supply instead."],
    ["Leukaemia after a half-matched transplant", ["stress", "b7"], "It has HLA, but a kind that some donors' NK cells do not recognise as a pass. For them it is missing. With such a donor, NK cells can clear what is left of the leukaemia."],
  ];
  let i = 0, on = new Set(CASE[0][1]), known = false, right = 0, asked = 0, own = false, bite = 0, tilt = 0, tip = 0, order = [...CASE.keys()]; for (let k = order.length - 1; k > 1; k--) { const j = 1 + Math.floor(Math.random() * k); [order[k], order[j]] = [order[j], order[k]]; }
  const sum = () => MOL.reduce((t, m) => t + (on.has(m[0]) ? m[3] : 0), 0), kills = () => sum() > 0;
  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
  // a signal as a ball: one colour for go, another for leave it. In accessible mode it also carries its sign, + or −
  function ball(g, x, y, r, plus) {
    const c = L.css(plus ? "--gold" : "--link"), q = r * .56; L.dot(g, x, y, r, c); if (!Paint.on) return;
    g.strokeStyle = L.css("--ink"); g.lineWidth = 1.2; g.stroke(); g.strokeStyle = Paint.ink(c); g.lineWidth = Math.max(2, r * .26); g.beginPath(); g.moveTo(x - q, y); g.lineTo(x + q, y); if (plus) { g.moveTo(x, y - q); g.lineTo(x, y + q); } g.stroke();
  }
  const S = L.canvas(stage, w => w < 460 ? 400 : 390, "An NK cell touching another cell, with a balance between leave-it and go signals", (g, w, h) => {
    const go = L.css("--gold"), no = L.css("--link"), ink = L.css("--ink-2"), signs = Paint.on, slim = w < 460, r = slim ? w * .15 : Math.min(92, w * .2), y = slim ? 110 : 136, xn = slim ? r + 6 : w * .2, xt = w - xn, dead = known && kills() ? bite : 0;
    g.globalAlpha = .16; L.dot(g, xn, y, r, L.css("--navy")); g.globalAlpha = 1; g.strokeStyle = L.css("--navy"); g.lineWidth = 2.5; g.beginPath(); g.arc(xn, y, r, 0, 7); g.stroke(); g.globalAlpha = .4; L.dot(g, xn - r * .25, y, r * .5, L.css("--navy")); g.globalAlpha = 1; L.text(g, "NK cell", xn, y + r + 22, { a: "center", w: 700, s: 14, c: L.css("--ink") });
    for (let q = 0; q < 7; q++) { const a = q * 2.1, m = known && kills() ? bite : 0; L.dot(g, xn + r * (.35 + .5 * m) + Math.cos(a) * r * .2 * (1 - m), y + Math.sin(a) * r * .5 * (1 - m * .6), 4, go); if (signs) { g.strokeStyle = ink; g.lineWidth = 1; g.stroke(); } } // its granules move to the contact
    g.save(); g.globalAlpha = 1 - .55 * dead; g.strokeStyle = ink; g.lineWidth = 2.5; g.setLineDash(dead ? [10 - 5 * dead, 3 + 8 * dead] : []); g.beginPath(); for (let a = 0; a <= 6.3; a += .1) { const q = r * (1 + dead * .09 * Math.sin(a * 7)); g.lineTo(xt + Math.cos(a) * q, y + Math.sin(a) * q); } g.stroke(); g.setLineDash([]); g.globalAlpha *= .22; L.dot(g, xt, y, r * (1 - .1 * dead), ink); g.restore();
    const name = own ? "Your own cell" : CASE[order[i]][0], words = name.split(" "), rows = [""]; words.forEach(q => { if ((rows[rows.length - 1] + " " + q).length > (slim ? 12 : 22)) rows.push(q); else rows[rows.length - 1] = (rows[rows.length - 1] + " " + q).trim(); }); rows.forEach((q, k) => L.text(g, q, xt, y + r + 22 + 16 * k, { a: "center", w: 700, s: 14, c: L.css("--ink") }));
    const list = MOL.filter(m => on.has(m[0])), x0 = xn + r, x1 = xt - r; list.forEach((m, k) => { const yy = y + (k - (list.length - 1) / 2) * 34, c = signs ? ink : m[3] > 0 ? go : no, mid = (x0 + x1) / 2, cup = signs ? 11 : 7; g.strokeStyle = c; g.lineWidth = 3; g.beginPath(); g.moveTo(x0 - 4 + Math.abs(yy - y) * -.12, yy); g.lineTo(mid - cup, yy); g.stroke(); g.beginPath(); g.moveTo(x1 + 4 + Math.abs(yy - y) * .12, yy); g.lineTo(mid + 7, yy); g.stroke(); g.beginPath(); g.arc(mid, yy, cup, Math.PI / 2, -Math.PI / 2); g.stroke(); ball(g, mid + 2, yy, signs ? 7 : 4.5, m[3] > 0);
      L.text(g, m[2], x0 + 4, yy - 7, { s: 11, w: 650, halo: L.css("--card") }); L.text(g, m[1].replace(/ \(.*/, ""), x1 - 4, yy + 15, { s: 11, w: 650, a: "right", halo: L.css("--card") }); });
    if (!list.length) L.text(g, "nothing to hold on to", w / 2, y, { a: "center", c: L.css("--ink-3") });
    // the balance
    const cx = w / 2, cy = h - 74, a = tilt * .24, len = Math.min(150, w * .32), P = s => [cx + s * len * Math.cos(a), cy + s * len * Math.sin(a)]; g.strokeStyle = ink; g.lineWidth = 3; g.beginPath(); g.moveTo(...P(-1)); g.lineTo(...P(1)); g.moveTo(cx, cy); g.lineTo(cx, cy + 40); g.moveTo(cx - 24, cy + 40); g.lineTo(cx + 24, cy + 40); g.stroke(); L.dot(g, cx, cy, 5, ink);
    if (known || own) [-1, 1].forEach(s => { let [bx, by] = P(s); MOL.filter(m => on.has(m[0]) && Math.sign(m[3]) === s).forEach(m => { const q = 5 + Math.abs(m[3]) * 2.2; by -= q; ball(g, bx, by - 2, q, s > 0); by -= q + 1; }); });
    L.text(g, signs ? "− leave it" : "leave it", P(-1)[0], P(-1)[1] + 24, { a: "center", w: 650, c: no }); L.text(g, signs ? "+ go" : "go", P(1)[0], P(1)[1] + 24, { a: "center", w: 650, c: ink });
  });
  const goal = () => known || own ? L.clamp(sum() / 3.5, -1, 1) || -.25 : 0;
  const run = () => { if (L.still.matches) { tilt = goal(); bite = known ? 1 : 0; S.draw(); return; } cancelAnimationFrame(tip); let t0 = performance.now(); const f = t => { const s = Math.min(.05, (t - t0) / 1000); t0 = t; tilt += (goal() - tilt) * Math.min(1, s * 5); bite = known && kills() ? Math.min(1, bite + s * .9) : 0; S.draw(); if (Math.abs(goal() - tilt) > .004 || (known && kills() && bite < 1)) tip = requestAnimationFrame(f); }; tip = requestAnimationFrame(f); };
  const ask = L.add(side, "p", "say"), row = L.add(side, "div", "acts big"), say = L.add(side, "p", "say"); say.setAttribute("aria-live", "polite"); ask.setAttribute("aria-live", "polite");
  const kill = L.button(row, "Kill", () => guess(true)), spare = L.button(row, "Spare", () => guess(false)), next = L.button(row, "Next cell", () => { own = false; i = (i + 1) % order.length; show(); kill.focus({ preventScroll: true }); });
  function guess(k) { known = true; asked++; const ok = k === kills(); right += ok; say.innerHTML = `<b>${ok ? "Right" : "Not quite"}: it ${kills() ? "kills" : "spares"}.</b> ${CASE[order[i]][2]}`; score(); face(); next.focus({ preventScroll: true }); run(); }
  const face = () => { kill.hidden = spare.hidden = known || own; next.hidden = !(known || own); };
  const score = () => { tally.textContent = asked ? `${right} of ${asked} right${asked >= CASE.length ? right === asked ? ". You would make a fine NK cell." : ". That is every cell we have." : ""}` : `${CASE.length} cells to judge`; };
  function show() { known = false; bite = 0; on = new Set(CASE[order[i]][1]); ask.innerHTML = `You are the NK cell. This is a <b>${CASE[order[i]][0].replace(/^[A-Z](?=[a-z])/, c => c.toLowerCase())}</b>. Kill or spare?`; say.textContent = ""; sync(); face(); score(); run(); }
  const tally = L.add(side, "p", "fine");
  L.add(side, "p", "fine", "Or build a cell of your own:"); const tog = L.add(side, "div", "togs"), bs = MOL.map(m => { const b = L.button(tog, `<i ${m[3] > 0 ? 'data-sign="+" style="background:var(--gold);color:#111"' : 'data-sign="−" style="background:var(--link);color:var(--card)"'}></i>${m[1]} <small>${m[4]}</small>`, () => { if (!own) { own = true; known = false; ask.innerHTML = "Your own cell. The balance tips as you add and remove molecules."; } on.has(m[0]) ? on.delete(m[0]) : on.add(m[0]); say.innerHTML = `<b>The NK cell ${kills() ? "kills" : "spares"} it.</b> ${kills() ? "" : !MOL.some(m => m[3] > 0 && on.has(m[0])) ? "Nothing says go." : sum() ? "Its passes outweigh the alarm." : "The two sides balance, and a draw goes to the cell."}`; bite = 0; sync(); face(); run(); }, ""); return b; });
  const sync = () => MOL.forEach((m, k) => bs[k].setAttribute("aria-pressed", on.has(m[0])));
  show(); setTimeout(() => S.draw(), 50);
};
