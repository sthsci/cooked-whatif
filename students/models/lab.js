/* The small kit behind the interactive models on the research-field pages: canvases, a clock that only runs while the
   model is on screen, sliders and buttons. Each model registers itself: Lab.models["t-cells"] = (box, L) => { … }.
   Colours and shapes come from assets/paint.js. In accessible mode the kinds of cell and molecule differ by shape or sign as well. */
window.Lab = (function () {
  "use strict";
  if (!CanvasRenderingContext2D.prototype.roundRect) CanvasRenderingContext2D.prototype.roundRect = function (x, y, w, h) { this.rect(x, y, w, h); }; // Safari before 16, Firefox before 112
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
  const add = (box, ...a) => { const e = el(...a); box.append(e); return e; };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), nf = v => Math.round(v).toLocaleString("en-GB");

  /* A canvas as wide as its box, sharp on any screen. ratio: height for a width, a number or a function of the width. */
  function canvas(box, ratio, label, draw) {
    const c = add(box, "canvas"), g = c.getContext("2d"), S = { c, g, w: 0, h: 0 };
    c.setAttribute("role", "img"); c.setAttribute("aria-label", label);
    S.draw = () => { if (!S.w) return; const d = devicePixelRatio || 1, W = Math.round(S.w * d), H = Math.round(S.h * d); if (c.width !== W || c.height !== H) { c.width = W; c.height = H; } g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, S.w, S.h); draw(g, S.w, S.h); };
    const fit = () => { const w = Math.round(c.parentElement.clientWidth); if (!w || w === S.w) return; S.w = w; S.h = Math.round(typeof ratio === "function" ? ratio(w) : w * ratio);
      c.style.height = S.h + "px"; S.draw(); };
    new ResizeObserver(fit).observe(box); setTimeout(fit);
    matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => S.draw()); Paint.redraw(() => S.draw());
    // zooming, or moving the window to another screen, changes how many pixels a drawing needs
    const sharp = () => matchMedia(`(resolution: ${devicePixelRatio}dppx)`).addEventListener("change", () => { S.draw(); sharp(); }, { once: true }); sharp();
    return S;
  }
  /* tick(seconds) on every frame while the model is running and on screen. Starts paused for people who ask for less motion. */
  function clock(box, tick) {
    let on = !still.matches, seen = false, id = 0, last = 0; const heard = [];
    const step = t => { id = 0; if (!on || !seen || document.hidden) return; if (t - last > 12) { tick(Math.min(.05, (t - last) / 1000)); last = t; } id = requestAnimationFrame(step); };
    const kick = () => { if (!id && on && seen && !document.hidden) { last = performance.now(); id = requestAnimationFrame(step); } };
    new IntersectionObserver(es => { seen = es[es.length - 1].isIntersecting; kick(); }).observe(box);
    document.addEventListener("visibilitychange", kick);
    const T = { get on() { return on; }, set(v) { on = v; heard.forEach(f => f(on)); kick(); }, heard }; still.addEventListener("change", () => { if (still.matches) T.set(false); }); return T;
  }
  function slider(box, o, input) {
    const l = add(box, "label", "slide", `<span>${o.label}</span><output aria-hidden="true"></output>`), r = add(l, "input"), out = l.querySelector("output");
    Object.assign(r, { type: "range", min: o.min, max: o.max, step: o.step, id: "lab-s" + document.querySelectorAll("#lab .slide").length }); r.value = o.value; r.setAttribute("aria-label", o.label); l.htmlFor = r.id; // <output> can be labelled too, so say which one is meant
    const show = () => { const t = o.fmt ? o.fmt(+r.value) : r.value; out.textContent = t; r.setAttribute("aria-valuetext", t); };
    show(); r.addEventListener("input", () => { show(); input(+r.value); });
    return { get v() { return +r.value; }, set(v, tell = true) { r.value = v; show(); if (tell) input(+r.value); }, el: l, show };
  }
  /* A line that screen readers read out when it changes. Written only when it really does: models call this on every frame. */
  function voice(box) { const p = add(box, "p", "say"); let was = null; p.setAttribute("aria-live", "polite"); return html => { if (html !== was) p.innerHTML = was = html; }; }
  const button = (box, text, click, cls = "btn") => { const b = add(box, "button", cls, text); b.type = "button"; b.addEventListener("click", click); return b; };
  /* One of several: [[key, name], …] */
  function choice(box, label, list, value, pick) {
    const s = add(box, "div", "pick"); s.setAttribute("role", "group"); s.setAttribute("aria-label", label); const bs = {};
    const set = v => { for (const k in bs) bs[k].setAttribute("aria-pressed", k === String(v)); };
    list.forEach(([k, name]) => { bs[k] = button(s, name, () => { set(k); pick(k); }, ""); });
    set(value); return { set, el: s };
  }
  function play(box, time) { const b = button(box, "", () => time.set(!time.on)); const show = on => { b.textContent = on ? "Pause" : "Run"; }; time.heard.push(show); show(time.on); return b; }
  /* the usual frame of a small chart: X and Y turn values into pixels */
  function axes(g, box, o) {
    const [l, t, r, b] = box, X = v => l + (v - o.x[0]) / (o.x[1] - o.x[0]) * (r - l), Y = v => b - (v - o.y[0]) / (o.y[1] - o.y[0]) * (b - t);
    g.font = `11.5px ${css("--font")}`; g.lineWidth = 1; g.strokeStyle = css("--grid"); g.fillStyle = css("--ink-3"); g.textAlign = "center"; g.textBaseline = "top";
    (o.xt || []).forEach(([v, s]) => { g.beginPath(); g.moveTo(X(v), t); g.lineTo(X(v), b); g.stroke(); g.fillText(s, Math.min(X(v), g.canvas.clientWidth - g.measureText(s).width / 2 - 1), b + 6); });
    g.textAlign = "right"; g.textBaseline = "middle"; (o.yt || []).forEach(([v, s]) => { g.beginPath(); g.moveTo(l, Y(v)); g.lineTo(r, Y(v)); g.stroke(); g.fillText(s, l - 6, Y(v)); });
    g.strokeStyle = css("--line"); g.strokeRect(l, t, r - l, b - t); g.fillStyle = css("--ink-2"); g.font = `600 12px ${css("--font")}`;
    if (o.xl) { g.textBaseline = "top"; g.textAlign = "right"; g.fillText(o.xl, r, b + 21); }
    if (o.yl) { g.textAlign = "left"; g.textBaseline = "alphabetic"; g.fillText(o.yl, l, t - 7); }
    return { X, Y };
  }
  const line = (g, pts, col, w = 2, dash = []) => { g.save(); g.strokeStyle = col; g.lineWidth = w; g.lineJoin = "round"; g.setLineDash(dash); g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); g.restore(); };
  const dot = (g, x, y, r, col, ring) => { g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = col; g.fill(); if (ring) { g.strokeStyle = ring; g.lineWidth = 2; g.stroke(); } };
  const text = (g, s, x, y, o = {}) => { g.font = `${o.w || 500} ${o.s || 12}px ${css("--font")}`; g.textAlign = o.a || "left"; g.textBaseline = o.b || "alphabetic"; if (o.halo) { g.lineWidth = 3.5; g.lineJoin = "round"; g.strokeStyle = o.halo; g.strokeText(s, x, y); } g.fillStyle = o.c || css("--ink-2"); g.fillText(s, x, y); };
  const rgb = c => { const g = document.createElement("canvas").getContext("2d", { willReadFrequently: true }); g.fillStyle = c; g.fillRect(0, 0, 1, 1); return [...g.getImageData(0, 0, 1, 1).data].slice(0, 3); };
  return { models: {}, still, css, el, add, clamp, nf, canvas, clock, slider, voice, button, choice, play, axes, line, dot, text, rgb };
})();
