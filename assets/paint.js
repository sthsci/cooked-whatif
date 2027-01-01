/* Colours and marks for every page. This script loads in the head, before anything is drawn.
   The hues are those of the journals of Nature Publishing Group, as listed in ggsci (https://nanx.me/ggsci/), moved a little so that
   colour-blind readers can tell them apart.
   The colours that belong to a name (regions, profile groups, tags) are variables in brand.css; the scales are here.
   Accessible mode, the button in the header, adds what colour alone cannot give: each kind of thing gets a shape of its own and
   a dark outline, marks are larger, text is darker, links are underlined. It is remembered in this browser, a link ending in
   ?accessible=1 switches it on, and it starts switched on for people whose system asks for more contrast. */
window.Paint = (function () {
  "use strict";
  const root = document.documentElement, KEY = "accessible", heard = [], asked = new URLSearchParams(location.search).get(KEY);
  let on = asked == null ? null : asked !== "0";
  try { if (on == null) { const s = localStorage.getItem(KEY); if (s != null) on = s === "1"; } else localStorage.setItem(KEY, on ? "1" : "0"); } catch (e) { /* no storage: ask again next time */ }
  if (on == null) on = matchMedia("(prefers-contrast: more)").matches;
  const show = () => { root.dataset.access = on ? "on" : "off"; };
  show();
  /* A page that can draw itself again says so with redraw(f). One that cannot is loaded again; the address keeps its state. */
  function set(v) {
    if (v === on) return;
    on = v; show();
    try { localStorage.setItem(KEY, on ? "1" : "0"); } catch (e) { /* as above */ }
    if (asked != null) { const u = new URL(location.href); u.searchParams.delete(KEY); history.replaceState(null, "", u); }
    document.querySelectorAll("[data-access-switch]").forEach(b => b.setAttribute("aria-pressed", String(on)));
    if (heard.length) heard.forEach(f => f(on)); else location.reload();
  }
  const night = matchMedia("(prefers-color-scheme: dark)"), dark = () => root.dataset.theme ? root.dataset.theme === "dark" : night.matches;
  const css = n => getComputedStyle(root).getPropertyValue(n).trim();

  // ---------------------------------------------------------------- scales, from the same hues; each gets steadily darker, so it also works in grey
  const S = s => s.split(" ").map(h => [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)));
  const SCALE = {
    blue: S("F4F9FD DEEEF9 BFDFF3 95CAEA 66B0DD 3C94CB 2C79B3 315F98 34497A 2C3A62 212A47"),            // more of something, the usual one
    coral: S("FEF4F0 FDE3DA FBCFC0 F8B7A2 F39B7F EC7A5E E0573F C23B25 942A1A 651C12"),                     // tuition, retractions
    lilac: S("F5F5FB E5E7F3 D0D5E8 B7BEDA 9CA5C8 8491B4 6E79A2 5B628E 494C77 37375C"),                     // a third, beside the other two
    split: S("1F3A6E 2F5C9E 4F8CC9 93BFE3 CFE3F3 F4F4F5 FBD9CE F6B09A EA7F62 D0452C 951F10"),              // two sides of a middle, neutral in the middle
  };
  const mix = (name, t) => { const L = SCALE[name], p = Math.max(0, Math.min(1, t)) * (L.length - 1), i = Math.min(L.length - 2, Math.floor(p)), f = p - i; return `rgb(${L[i].map((v, k) => Math.round(v + (L[i + 1][k] - v) * f)).join(",")})`; };
  /* More is darker on a light page and lighter on a dark one, so that the most always stands out. t runs from 0 to 1. */
  const seq = (t, name = "blue") => { const q = Math.max(0, Math.min(1, t)); return mix(name, dark() ? .9 * (1 - q) : .1 + q * .85); };
  /* Below and above a middle: t runs from -1 to 1. Without the darkest step at either end. */
  const div = (t, name = "split") => mix(name, .5 + .4 * Math.max(-1, Math.min(1, t)));
  const gradient = (f, a = 0, b = 1, n = 12) => `linear-gradient(90deg, ${Array.from({ length: n + 1 }, (_, i) => f(a + (b - a) * i / n)).join(", ")})`;
  const parts = c => { const m = c.trim().match(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i); if (m) { const h = m[1].length === 3 ? [...m[1]].map(x => x + x).join("") : m[1]; return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); } return (c.match(/[\d.]+/g) || [0, 0, 0]).slice(0, 3).map(Number); };
  const light = c => { const [r, g, b] = parts(c).map(v => { v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b; };
  /* The ink that can be read on a colour: black or white, whichever has more contrast. */
  const ink = c => light(c) > .179 ? "#000000" : "#ffffff";

  // ---------------------------------------------------------------- shapes, all with the area of a circle of radius r
  const P = (r, L) => "M" + L.map(([x, y]) => `${+(x * r).toFixed(2)},${+(y * r).toFixed(2)}`).join("L") + "Z";
  const star = Array.from({ length: 10 }, (_, i) => { const a = -Math.PI / 2 + i * Math.PI / 5, q = i % 2 ? .78 : 1.78; return [q * Math.cos(a), q * Math.sin(a)]; });
  const plus = [[-.42, -1.28], [.42, -1.28], [.42, -.42], [1.28, -.42], [1.28, .42], [.42, .42], [.42, 1.28], [-.42, 1.28], [-.42, .42], [-1.28, .42], [-1.28, -.42], [-.42, -.42]];
  const C = Math.SQRT1_2, POLY = [null, [[-.89, -.89], [.89, -.89], [.89, .89], [-.89, .89]], [[0, -1.5], [1.35, .84], [-1.35, .84]], [[0, -1.5], [1.08, 0], [0, 1.5], [-1.08, 0]], plus,
    [[0, 1.5], [1.35, -.84], [-1.35, -.84]], star, plus.map(([x, y]) => [(x - y) * C, (x + y) * C]), [[-1.4, -.56], [1.4, -.56], [1.4, .56], [-1.4, .56]]];
  const NAMES = ["circle", "square", "triangle", "diamond", "plus", "triangle pointing down", "star", "cross", "bar"];
  /* Which shape a region has. Regions whose colours are closest for a colour-blind reader have shapes that differ most. */
  const REGION = { eu: 0, af: 1, na: 2, sam: 3, sa: 4, ea: 5, anz: 6, me: 7, other: 8 };
  const which = i => typeof i === "string" ? REGION[i] ?? 0 : i % POLY.length, shaped = (i, force) => (on || force) && POLY[which(i)];
  const size = r => on ? r * 1.3 : r;
  /* The outline of a mark around 0,0 for an SVG path. A plain circle unless accessible mode is on. */
  const path = (i, r, force) => shaped(i, force) ? P(r, POLY[which(i)]) : `M${-r},0A${r},${r} 0 1 0 ${r},0A${r},${r} 0 1 0 ${-r},0Z`;
  /* The same on a canvas: starts a new path, so the caller only fills or strokes it. */
  const trace = (g, i, x, y, r, force) => { g.beginPath(); const L = shaped(i, force); if (!L) { g.arc(x, y, r, 0, 2 * Math.PI); return; } L.forEach(([a, b], k) => k ? g.lineTo(x + a * r, y + b * r) : g.moveTo(x + a * r, y + b * r)); g.closePath(); };
  /* A filled mark with its outline: the page's own surface normally, dark ink in accessible mode. */
  const dot = (g, i, x, y, r, fill, o = {}) => { trace(g, i, x, y, size(r)); g.fillStyle = fill; g.fill(); const w = on ? .9 : o.w ?? 0; if (w) { g.lineWidth = w; g.strokeStyle = on ? css("--ink") : o.ring || css("--card"); g.stroke(); } };
  /* For legends and chips: a small picture of the mark. */
  const icon = (i, colour, px = 12, force) => `<svg class="mk" width="${px}" height="${px}" viewBox="-7 -7 14 14" aria-hidden="true"><path d="${path(i, on || force ? 3.7 : 5.8, force)}" fill="${colour}"${on || force ? ' stroke="var(--ink)" stroke-width=".9"' : ""}/></svg>`;
  /* Stripes over a coloured bar, one pattern per kind; nothing in normal mode. For the style of an HTML element. */
  const STRIPE = ["", "45deg 6", "135deg 6", "0deg 5", "90deg 5", "45deg 3", "135deg 3", "0deg 3", "90deg 3"];
  const stripes = i => { const s = on && STRIPE[which(i)]; if (!s) return ""; const [a, w] = s.split(" "); return `background-image:repeating-linear-gradient(${a},rgba(255,255,255,.62) 0 1.5px,transparent 1.5px ${w}px)`; };
  return { get on() { return on; }, set, toggle: () => set(!on), redraw: f => heard.push(f), dark, css, SCALE, mix, seq, div, gradient, ink, light, REGION, NAMES, size, path, trace, dot, icon, stripes };
})();
