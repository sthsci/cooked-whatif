/* Colours and marks for every page. This script loads in the head, before anything is drawn.
   The colours are Paul Tol's schemes (https://sronpersonalpages.nl/~pault/), chosen to stay distinct for colour-blind readers.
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

  // ---------------------------------------------------------------- scales, as given on his page
  const S = s => s.split(" ").map(h => [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)));
  const SCALE = {
    iridescent: S("FEFBE9 FCF7D5 F5F3C1 EAF0B5 DDECBF D0E7CA C2E3D2 B5DDD8 A8D8DC 9BD2E1 8DCBE4 81C4E7 7BBCE7 7EB2E4 88A5DD 9398D2 9B8AC4 9D7DB2 9A709E 906388 805770 684957 46353A"),
    ylorbr: S("FFFFE5 FFF7BC FEE391 FEC44F FB9A29 EC7014 CC4C02 993404 662506"),
    incandescent: S("CEFFFF C6F7D6 A2F49B BBE453 D5CE04 E7B503 F19903 F6790B F94902 E40515 A80003"),
    sunset: S("364B9A 4A7BB7 6EA6CD 98CAE1 C2E4EF EAECCC FEDA8B FDB366 F67E4B DD3D2D A50026"),
    burd: S("2166AC 4393C3 92C5DE D1E5F0 F7F7F7 FDDBC7 F4A582 D6604D B2182B"),
    prgn: S("762A83 9970AB C2A5CF E7D4E8 F7F7F7 D9F0D3 ACD39E 5AAE61 1B7837"),
  };
  const mix = (name, t) => { const L = SCALE[name], p = Math.max(0, Math.min(1, t)) * (L.length - 1), i = Math.min(L.length - 2, Math.floor(p)), f = p - i; return `rgb(${L[i].map((v, k) => Math.round(v + (L[i + 1][k] - v) * f)).join(",")})`; };
  /* More is darker on a light page and lighter on a dark one, so that the most always stands out. t runs from 0 to 1. */
  const seq = (t, name = "iridescent") => { const q = Math.max(0, Math.min(1, t)), [a, b] = name === "iridescent" ? [.12, .95] : name === "ylorbr" ? [.18, .95] : [.1, .95]; return mix(name, dark() ? (name === "incandescent" ? b - q * (b - .02) : .9 * (1 - q)) : a + q * (b - a)); };
  /* Below and above a middle: t runs from -1 to 1. Sunset without its darkest step at either end. */
  const div = (t, name = "sunset") => mix(name, .5 + .4 * Math.max(-1, Math.min(1, t)));
  const gradient = (f, a = 0, b = 1, n = 12) => `linear-gradient(90deg, ${Array.from({ length: n + 1 }, (_, i) => f(a + (b - a) * i / n)).join(", ")})`;
  const parts = c => { const m = c.trim().match(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i); if (m) { const h = m[1].length === 3 ? [...m[1]].map(x => x + x).join("") : m[1]; return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); } return (c.match(/[\d.]+/g) || [0, 0, 0]).slice(0, 3).map(Number); };
  const light = c => { const [r, g, b] = parts(c).map(v => { v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b; };
  /* The ink that can be read on a colour: black or white, whichever has more contrast. */
  const ink = c => light(c) > .179 ? "#000000" : "#ffffff";

  // ---------------------------------------------------------------- shapes, all with the area of a circle of radius r
  const P = (r, L) => "M" + L.map(([x, y]) => `${+(x * r).toFixed(2)},${+(y * r).toFixed(2)}`).join("L") + "Z";
  const star = Array.from({ length: 10 }, (_, i) => { const a = -Math.PI / 2 + i * Math.PI / 5, q = i % 2 ? .78 : 1.78; return [q * Math.cos(a), q * Math.sin(a)]; });
  const plus = [[-.42, -1.28], [.42, -1.28], [.42, -.42], [1.28, -.42], [1.28, .42], [.42, .42], [.42, 1.28], [-.42, 1.28], [-.42, .42], [-1.28, .42], [-1.28, -.42], [-.42, -.42]];
  const ngon = n => { const R = Math.sqrt(2 * Math.PI / (n * Math.sin(2 * Math.PI / n))); return Array.from({ length: n }, (_, k) => { const a = -Math.PI / 2 + 2 * Math.PI * k / n; return [+(R * Math.cos(a)).toFixed(2), +(R * Math.sin(a)).toFixed(2)]; }); };
  const C = Math.SQRT1_2, POLY = [null, [[-.89, -.89], [.89, -.89], [.89, .89], [-.89, .89]], [[0, -1.5], [1.35, .84], [-1.35, .84]], [[0, -1.5], [1.08, 0], [0, 1.5], [-1.08, 0]], plus,
    [[0, 1.5], [1.35, -.84], [-1.35, -.84]], star, plus.map(([x, y]) => [(x - y) * C, (x + y) * C]), [[-1.4, -.56], [1.4, -.56], [1.4, .56], [-1.4, .56]], ngon(6), ngon(5)];
  const NAMES = ["circle", "square", "triangle", "diamond", "plus", "triangle pointing down", "star", "cross", "bar", "hexagon", "pentagon"];
  /* Which shape a region has. Regions whose colours are closest for a colour-blind reader have shapes that differ most. */
  const REGION = { uk: 0, eu: 1, us: 2, ca: 3, sa: 4, ea: 5, anz: 6, me: 7, other: 8, ch: 9, jp: 10 };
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
