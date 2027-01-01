/* A tumour of two states: cells that divide and die in the drug, and sleepers that do neither. No mutation, only switching. Which schedule leaves the fewest after 100 days? */
Lab.models["cancer-plasticity"] = (box, L) => {
  "use strict";
  // per day: how fast the fast cells grow without the drug, how fast they die in it. The schedule: at most ON days on, at most OFF days off
  const GROW = .07, KILL = .35, START = 1e9, DAYS = 100, Q = 4, ON = 30, OFF = 28, lg = Math.log10;
  let on = 14, off = 0, hide = 1 / 300, nap = 14, mode = "only", day = 0, open = false, run = [], bare = [], last = [], tried = new Set(), best = 0, low = 1;
  // The equations are linear, so they are solved exactly: one 2 × 2 matrix carries [fast, asleep] over a time h with the drug, another without
  const carry = (a, b, c, d, h) => { const m = (a + d) / 2, D = Math.sqrt(((a - d) / 2) ** 2 + b * c) || 1e-9, e = Math.exp(m * h), C = e * Math.cosh(D * h), S = e * Math.sinh(D * h) / D; return [C + S * (a - m), S * b, S * c, C + S * (d - m)]; };
  const pair = h => { const fall = KILL * hide / (1 - hide), wake = 1 / nap, w = mode === "any" ? wake : 0; return [carry(-KILL - fall, w, fall, -w, h), carry(GROW, wake, 0, -wake, h)]; };
  const go = (M, x, y, d, k, u, v) => { for (let i = 0; i < d * k; i++) { const m = M[(i / k | 0) % (u + v) < u ? 0 : 1], z = m[0] * x + m[1] * y; y = m[2] * x + m[3] * y; x = z; if (k > 1) run.push([x, y]); } return x + y; };
  const trace = (u, v) => { run = [[START, 0]]; go(pair(1 / Q), START, 0, DAYS, Q, u, v); return run; }, sum = p => p[0] + p[1], key = (u, v) => u * 100 + v;
  function atlas() { const M = pair(1); last = []; low = Infinity; for (let u = 1; u <= ON; u++) for (let v = 0; v <= OFF; v++) { const c = last[key(u, v)] = go(M, START, 0, DAYS, 1, u, v); if (c < low * .999) { low = c; best = key(u, v); } } tried.clear(); bare = trace(1, 0); }
  const count = c => c < 1 ? "less than one cell" : c < 1.5 ? "one cell" : `${c < 1e6 ? L.nf(+c.toPrecision(2)) : c < 1e9 ? +(c / 1e6).toPrecision(2) + " million" : +(c / 1e9).toPrecision(2) + " billion"} cells`;
  const times = r => r < 10 ? +r.toPrecision(2) : L.nf(+r.toPrecision(2));

  const stage = L.add(box, "div", "stage"), side = L.add(box, "div", "side");
  // 91 places in the magnifier, filled in a fixed, shuffled order: a place holds a sleeper when its number is below the share that is asleep
  const spots = []; for (let i = -5; i <= 5; i++) for (let j = -5; j <= 5; j++) if (Math.abs(i + j) <= 5) spots.push([(i + j / 2) / 5.75, j * .866 / 5.75, ((spots.length * 37) % 91 + .5) / 91]);
  const lens = w => L.clamp(w * .24, 62, 140), top = w => 2 * lens(w) + 44;
  const S = L.canvas(stage, w => top(w) + (w < 460 ? 230 : 330), "A tumour drawn to scale, a magnifier that shows which of its cells are awake and which asleep, and below them the number of cells over 100 days", (g, w, h) => {
    const slim = w < 460, ink = L.css("--ink"), gold = L.css("--gold"), blue = L.css("--link"), grey = L.css("--ink-3"), R = lens(w), T = top(w), i = Math.min(run.length - 1, Math.round(day * Q)), [x, y] = run[i], all = x + y, part = y / all, drug = Math.floor(Math.min(day, DAYS - .01)) % (on + off) < on;
    g.fillStyle = L.css("--bg"); g.fillRect(0, 0, w, T); g.save(); g.beginPath(); g.rect(0, 0, w, T); g.clip();
    // the tumour: a billion cells taken as one cubic centimetre, so its width goes with the cube root of their number
    const lx = w - R - 10, ly = T - R - 10, room = lx - R - 12, mm = Math.min(room * .42, R * .95) / 12.4, tx = room / 2 + 2, ty = ly - 2, r = Math.max(1.4, 6.2 * mm * Math.cbrt(all / START));
    g.globalAlpha = .9; L.dot(g, tx, ty, r, gold); g.globalAlpha = 1; if (r > 5) { g.fillStyle = blue; spots.forEach(([a, b, u]) => { if (u < part) { g.beginPath(); g.arc(tx + a * r, ty + b * r, Math.max(.8, r * .06), 0, 7); g.fill(); } }); } else if (part > .5) L.dot(g, tx, ty, r, blue);
    g.strokeStyle = grey; g.lineWidth = 1; g.setLineDash([3, 3]); g.beginPath(); g.arc(tx, ty, Math.max(6, r * .3), 0, 7); g.moveTo(tx, ty - Math.max(6, r * .3)); g.lineTo(lx, ly - R); g.moveTo(tx, ty + Math.max(6, r * .3)); g.lineTo(lx, ly + R); g.stroke(); g.setLineDash([]);
    L.line(g, [[10, T - 14], [10 + 10 * mm, T - 14]], ink, 2); L.text(g, "10 mm", 10, T - 20, { s: 11.5 });
    g.beginPath(); g.arc(lx, ly, R, 0, 7); g.fillStyle = L.css(drug ? "--chip" : "--card"); g.fill(); g.strokeStyle = ink; g.lineWidth = 2.5; g.stroke();
    spots.forEach(([a, b, u]) => { // awake: large, with a nucleus. Asleep: small and dense. In the drug the awake ones look ill
      const q = L.clamp((part - u) * 14 + .5, 0, 1), s = R / 5.75, X = lx + a * R * .97, Y = ly + b * R * .97, sleep = q > .5, c = s * (sleep ? .27 + .06 * (1 - q) * 2 : .5 - .3 * q);
      if (Paint.on) return Paint.dot(g, sleep ? 3 : 0, X, Y, c * (sleep ? 1 : .72), sleep ? blue : gold);
      if (sleep) return L.dot(g, X, Y, c, blue); g.beginPath(); g.arc(X, Y, c, 0, 7); g.globalAlpha = drug ? .3 : .85; g.fillStyle = gold; g.fill(); g.globalAlpha = 1; g.strokeStyle = gold; g.lineWidth = 1.2; g.setLineDash(drug ? [2, 2.5] : []); g.stroke(); g.setLineDash([]); L.dot(g, X, Y, c * .36, ink); });
    g.restore();
    L.text(g, `Day ${Math.floor(day)}`, 10, 22, { w: 700, s: 15, c: ink }); const tag = drug ? "drug" : "break", tw = 62; g.fillStyle = L.css(drug ? "--navy" : "--card"); g.beginPath(); g.roundRect(78, 8, tw, 20, 10); g.fill(); g.strokeStyle = L.css("--navy"); g.lineWidth = 1.2; g.stroke(); L.text(g, tag, 78 + tw / 2, 18.5, { a: "center", b: "middle", s: 12, w: 700, c: L.css(drug ? "--on-navy" : "--ink") });
    // the same story in numbers: cells against days, on a logarithmic scale
    const top10 = 11, B = [slim ? 62 : 70, T + 34, w - 10, h - 40], { X, Y } = L.axes(g, B, { x: [0, DAYS], y: [0, top10], xt: [0, 25, 50, 75, 100].map(v => [v, v]), yt: [[0, "1"], [3, "1,000"], [6, "1 million"], [9, "1 billion"]], xl: "days →", yl: "cells ↑" });
    g.fillStyle = L.css("--chip"); for (let d = 0; d < DAYS; d += on + off) { const e = off ? Math.min(DAYS, d + on) : DAYS; g.fillRect(X(d), B[1], X(e) - X(d), B[3] - B[1]); if (!off) break; }
    g.save(); g.beginPath(); g.rect(B[0], B[1], B[2] - B[0], B[3] - B[1]); g.clip(); const at = (c, k) => [X(k / Q), Y(L.clamp(lg(Math.max(c, .1)), -1, top10 + 1))];
    if (off) L.line(g, bare.map((p, k) => at(sum(p), k)), grey, 1.6, [1.5, 4]);
    const show = (a, b, fade) => { g.globalAlpha = fade; L.line(g, run.slice(a, b).map((p, k) => at(p[1], k + a)), blue, 2, [6, 4]); L.line(g, run.slice(a, b).map((p, k) => at(sum(p), k + a)), ink, 2.6); g.globalAlpha = 1; }; show(i, run.length, .22); show(0, i + 1, 1);
    g.restore(); g.save(); g.globalAlpha = 1; L.text(g, "shaded: drug", B[2] - 7, B[1] + 15, { a: "right", s: 11.5, w: 600, halo: L.css("--card") }); g.restore();
    Paint.dot(g, 0, X(i / Q), L.clamp(Y(lg(Math.max(all, 1))), B[1], B[3]), 5.5, gold, { w: 1.5, ring: ink });
  });
  const key1 = L.add(stage, "p", "fine"), legend = () => { key1.innerHTML = [`${Paint.icon(0, "var(--gold)")} awake: divides, and dies in the drug`, `${Paint.icon(3, "var(--link)")} asleep: does neither`].map(s => `<span style="white-space:nowrap;margin-right:14px">${s}</span>`).join(" ") + "<br>Solid: all cells. Dashed: the sleepers. Dotted: all cells if there were no breaks."; }; legend(); Paint.redraw(legend);

  L.add(side, "p", "say", "The drug kills cells that divide. A few fall asleep instead, without any mutation, and the drug does not touch sleepers. <b>Find the schedule that leaves the fewest cells on day 100.</b>");
  const pick = f => v => { f(v); change(false); }, cells = f => v => { f(v); change(true); }, d = v => v === 1 ? "1 day" : `${v} days`;
  L.slider(side, { label: "On the drug for", min: 1, max: ON, step: 1, value: on, fmt: d }, pick(v => { on = v; }));
  L.slider(side, { label: "Then a break of", min: 0, max: OFF, step: 1, value: off, fmt: v => v ? d(v) : "none" }, pick(v => { off = v; }));
  const say = L.voice(side), row = L.add(side, "div", "acts");
  L.add(side, "p", "say", "<b>The cells.</b> Sleepers wake up:");
  L.choice(side, "When sleepers wake up", [["only", "Only without the drug"], ["any", "Drug or no drug"]], mode, cells(v => { mode = v; }));
  L.slider(side, { label: "A sleeper wakes after about", min: 7, max: 60, step: 1, value: nap, fmt: d }, cells(v => { nap = v; }));
  L.slider(side, { label: "Fall asleep instead of dying", min: -3, max: -1, step: .05, value: lg(hide), fmt: v => `1 in ${L.nf(+(10 ** -v).toPrecision(2))}` }, cells(v => { hide = 10 ** v; }));
  function change(biology) { if (biology) atlas(); run = trace(on, off); if (off) tried.add(key(on, off)); else for (let u = 1; u <= ON; u++) tried.add(key(u, 0)); tell(); S.draw(); C.draw(); }
  function tell() {
    const c = sum(run[run.length - 1]), b = sum(bare[bare.length - 1]), left = count(c), Left = left[0].toUpperCase() + left.slice(1), rest = DAYS % (on + off), late = off > 3 && rest > on ? " Day 100 falls in a break, which costs you." : "", more = c / low;
    say(mode === "any" ? off === 0 ? `<b>${Left} left on day 100, and no schedule on the map does better.</b> Sleepers wake up by themselves, straight into the drug. A break would only help the ones that divide.` : `<b>${Left} left on day 100${c / b < 1.05 ? ", much as" : `, ${times(c / b)} times more than`} without breaks.</b> These sleepers wake up with or without the drug, so a break wins nothing. It only lets the fast ones grow.`
      : off === 0 ? `<b>${Left} left on day 100, and no fewer in a year.</b> The fast cells are gone within a month. The rest are asleep, and the drug keeps them asleep. What if it stopped for a while?`
      : c > START ? `<b>More cells than on day 0: ${left}.</b> The breaks are too long for so few days on the drug. What wakes up grows faster than it is killed.`
      : c > b ? `<b>${Left} left, ${times(c / b)} times more than without breaks.</b> Sleepers did wake up, but the fast cells had time to grow.${late}`
      : `<b>${Left} left, ${times(b / c)} times fewer than without breaks.</b> In the breaks sleepers wake up, and then the drug can kill them. ${more < 1.25 ? "Hardly any schedule here does better." : `The best one here does ${times(more)} times better still.`}${late}`);
  }
  // the map of all schedules; a square is coloured once it has been tried
  const mini = L.add(side, "div", "small"), C = L.canvas(mini, w => Math.min(250, w * .68), "A map of all schedules, days on the drug against days of break, coloured by the number of cells on day 100", (g, w, h) => {
    const B = [34, 24, w - 8, h - 38], { X, Y } = L.axes(g, B, { x: [-.5, OFF + .5], y: [.5, ON + .5], xt: [0, 7, 14, 21, 28].map(v => [v, v]), yt: [1, 10, 20, 30].map(v => [v, v]), xl: "days of break →", yl: w > 320 ? "days on the drug ↑" : "days on ↑" }), a = lg(Math.max(low, .5)), W = X(1) - X(0), H = Y(0) - Y(1), many = Math.max(9, a + 3);
    for (let u = 1; u <= ON; u++) for (let v = 0; v <= OFF; v++) { const k = key(u, v); g.fillStyle = open || tried.has(k) ? Paint.seq(L.clamp((lg(Math.max(last[k], .5)) - a) / (many - a), 0, 1)) : L.css("--chip"); const x = Math.round(X(v) - W / 2), y = Math.round(Y(u) - H / 2); g.fillRect(x, y, Math.round(X(v) + W / 2) - x, Math.round(Y(u) + H / 2) - y); }
    const n = 8, bw = Math.min(56, w * .2), bx = B[2] - bw - 34; for (let i = 0; i < n; i++) { g.fillStyle = Paint.seq(i / (n - 1)); g.fillRect(bx + i * bw / n, 7, bw / n + .5, 9); } L.text(g, "few", bx - 5, 16, { a: "right", s: 11.5 }); L.text(g, "many", B[2], 16, { a: "right", s: 11.5 });
    if (open) Paint.dot(g, 6, X(best % 100), Y(Math.floor(best / 100)), 7, L.css("--gold"), { w: 1.5, ring: L.css("--ink") });
    g.strokeStyle = L.css("--card"); g.lineWidth = 5; g.strokeRect(X(off) - W / 2 - 2, Y(on) - H / 2 - 2, W + 4, H + 4); g.strokeStyle = L.css("--ink"); g.lineWidth = 2; g.strokeRect(X(off) - W / 2 - 2, Y(on) - H / 2 - 2, W + 4, H + 4);
  });
  L.add(side, "p", "fine", "Each square is a schedule, coloured by the cells left on day 100. The frame is yours; the salmon mark, once you show them all, is the best. A toy, not advice: real treatment is for doctors and trials.");
  const time = L.clock(box, s => { if (day >= DAYS) return time.set(false); day = Math.min(DAYS, day + s * (off ? Math.min(9, 2.2 * (on + off)) : 9)); S.draw(); }); // slower for short cycles, so that the drug does not flicker
  time.heard.push(v => { if (v && day >= DAYS) day = 0; });
  L.play(row, time); const all = L.button(row, "Show all schedules", () => { open = !open; all.textContent = open ? "Hide them again" : "Show all schedules"; C.draw(); });
  atlas(); if (L.still.matches) day = DAYS; change(false);
};
