/* Movement for every page: cards that tilt towards the pointer, a ripple on buttons, numbers that roll, tabs whose
   marker slides. Each starts on something the reader does (or on the page opening), and stops: a card is flat again
   250 ms after the pointer leaves, a number rolls once. The dodo of drifting dots shown while a big map loads is in
   brand.css (.mload), because it has to move before any script has arrived.
   Nothing here is needed to read or use a page, and with "reduce motion" on, none of it moves.
   Written for this site; the ideas come from Aceternity UI (3D card), Animate UI (ripple), Motion Primitives (sliding
   numbers, animated tabs), React Bits (dots that avoid the pointer) and Libraries.dev (loaders, orbs). */
(function () {
  "use strict";
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const TILT = 4;  // degrees, at most

  // ---- cards that tilt: a mouse only, so touch and keyboard get a card that simply holds still
  const CARDS = ".editions > .ed, [data-tilt]";
  let cur = null, frame = 0;
  const flat = c => { if (!c) return; cancelAnimationFrame(frame); c.classList.remove("live"); c.style.transform = ""; };
  document.addEventListener("pointermove", e => {
    if (e.pointerType !== "mouse" || still.matches) return;
    const c = e.target.closest ? e.target.closest(CARDS) : null;
    if (c !== cur) { flat(cur); cur = c; if (c) c.classList.add("tilt"); }
    if (!c) return;
    const { clientX, clientY } = e;
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => {
      const b = c.getBoundingClientRect(), x = Math.min(1, Math.max(0, (clientX - b.left) / b.width)), y = Math.min(1, Math.max(0, (clientY - b.top) / b.height));
      c.classList.add("live");
      c.style.transform = `perspective(900px) rotateX(${((.5 - y) * 2 * TILT).toFixed(2)}deg) rotateY(${((x - .5) * 2 * TILT).toFixed(2)}deg)`;
    });
  }, { passive: true });
  document.addEventListener("pointerleave", () => { flat(cur); cur = null; });
  addEventListener("blur", () => { flat(cur); cur = null; });

  // ---- a ripple from where a button was pressed
  document.addEventListener("pointerdown", e => {
    const b = e.target.closest ? e.target.closest(".bigbtn, .btn, .copy, .cta a, .links a.go") : null;
    if (!b || b.disabled) return;
    const r = b.getBoundingClientRect(), s = document.createElement("i");
    s.className = "ripple"; s.style.left = `${e.clientX - r.left}px`; s.style.top = `${e.clientY - r.top}px`;
    const p = getComputedStyle(b); if (p.position === "static") b.style.position = "relative"; b.style.overflow = "hidden";
    b.appendChild(s); setTimeout(() => s.remove(), 650);
  });

  // ---- a number whose digits roll to their place, once. The text stays readable to screen readers as one number.
  function digits(el, n, fmt) {
    const text = fmt ? fmt(n) : Number(n).toLocaleString("en-GB");
    if (still.matches || !el) { if (el) el.textContent = text; return; }
    el.innerHTML = `<span class="digits" aria-hidden="true">${[...text].map(ch => /\d/.test(ch)
      ? `<i><span data-d="${ch}">${"0123456789".split("").map(d => `<em>${d}</em>`).join("")}</span></i>` : `<i>${ch}</i>`).join("")}</span><span class="sr">${text}</span>`;
    const cols = el.querySelectorAll("[data-d]");
    // a timer, not an animation frame: frames stand still in a tab that is not in front, and the number must be right there too
    setTimeout(() => cols.forEach((c, i) => { c.style.transitionDelay = `${i * 45}ms`; c.style.transform = `translateY(-${+c.dataset.d * 1.2}em)`; }), 40);
  }
  // roll every [data-count] when it first comes into view
  function counts(root = document) {
    const els = [...root.querySelectorAll("[data-count]")];
    if (!els.length) return;
    const go = el => { const nd = +(el.dataset.nd || 0); digits(el, +el.dataset.count, v => v.toLocaleString("en-GB", { minimumFractionDigits: nd, maximumFractionDigits: nd }) + (el.dataset.after || "")); };
    if (still.matches || !("IntersectionObserver" in window)) return els.forEach(go);
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { io.unobserve(e.target); go(e.target); } }), { threshold: .4 });
    els.forEach(el => io.observe(el));
  }

  // ---- tabs: buttons in a role="tablist", with a marker that slides under the chosen one. Arrow keys move between them.
  function tabs(box, pick) {
    const bs = [...box.querySelectorAll('[role="tab"]')];
    let mark = box.querySelector(".mark");
    if (!mark) { mark = document.createElement("i"); mark.className = "mark"; box.prepend(mark); }
    const place = () => { const b = bs.find(x => x.getAttribute("aria-selected") === "true"); if (b) { mark.style.width = `${b.offsetWidth}px`; mark.style.height = `${b.offsetHeight}px`; mark.style.transform = `translate(${b.offsetLeft}px, ${b.offsetTop}px)`; } };
    const set = b => { bs.forEach(x => { const on = x === b; x.setAttribute("aria-selected", String(on)); x.tabIndex = on ? 0 : -1; }); place(); pick(b.dataset.k); };
    bs.forEach((b, i) => {
      b.addEventListener("click", () => set(b));
      b.addEventListener("keydown", e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); const t = bs[(i + d + bs.length) % bs.length]; t.focus(); set(t); } });
    });
    new ResizeObserver(place).observe(box);
    place();
    return { set: k => { const b = bs.find(x => x.dataset.k === k); if (b) set(b); }, place };
  }

  window.Motion = { still: () => still.matches, digits, counts, tabs };
  const start = () => counts();
  if (document.readyState !== "loading") start(); else document.addEventListener("DOMContentLoaded", start);
})();
