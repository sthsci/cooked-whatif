/* Drawing helpers shared by the pages of the students channel and the retraction index. Colours and shapes come from assets/paint.js. */
window.Kit = (function () {
  "use strict";
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  // region: name, kind of mark (shape repeats the colour's message, and is the same on every page of the site). Three regions exist only here: Russia takes
  // the shape that is left, Latin America and South Africa share one with another region and have a dot in the middle in accessible mode
  const REG = { uk: ["UK", "uk"], us: ["US", "us"], ca: ["Canada", "ca"], eu: ["Continental Europe", "eu"], ea: ["East Asia", "ea"], sa: ["South & Southeast Asia", "sa"], me: ["Middle East & North Africa", "me"], ru: ["Russia, Belarus, Kazakhstan", "ru"], la: ["Latin America", "la"], anz: ["Australia & New Zealand", "anz"], af: ["South Africa", "af"] };
  const SHAPE = { ...Paint.REGION, ru: 8, la: 4, af: 6, c: 0 }, DOTTED = ["la", "af"];
  const med = a => { const b = [...a].sort((x, y) => x - y), n = b.length; return n % 2 ? b[(n - 1) / 2] : (b[n / 2 - 1] + b[n / 2]) / 2; };
  const regCol = r => `var(--${r})`;

  /* ---- marks. kind: a region, or a number for anything else (the shapes of Paint.NAMES) */
  const shape = (kind, x, y, r, attrs) => { const at = [x, y].map(v => v.toFixed(1)); return `<path transform="translate(${at})" d="${Paint.path(SHAPE[kind] ?? +kind, r, true)}" ${attrs}/>` + (Paint.on && DOTTED.includes(kind) ? `<circle cx="${at[0]}" cy="${at[1]}" r="${(r * .32).toFixed(1)}" fill="var(--ink)"/>` : ""); };
  // a place on a chart. on: chosen; low: hollow, Claude knows little about it; dim: another region is picked. Accessible mode: larger, with a dark outline
  const mark = (kind, x, y, r, col, { on, low, dim } = {}) => dim ? `<g opacity=".16">${shape(kind, x, y, Paint.size(r), 'fill="var(--ink-3)"')}</g>` : shape(kind, x, y, Paint.size(r), `fill="${low ? "var(--card)" : col}" ` +
    (Paint.on ? `stroke="var(--ink)" stroke-width="${on ? 2.6 : low ? 1.8 : .9}"` : low ? `stroke="${col}" stroke-width="1.8"` : `stroke="var(--${on ? "ink" : "card"})" stroke-width="${on ? 2 : 1}"`));
  // the same mark for legends and chips; pic: for tooltips, in accessible mode only; renew: after the switch, every legend on the page takes its new look
  const inner = (kind, col) => shape(kind, 0, 0, Paint.on ? 3.8 : 4.3, `fill="${col}"${Paint.on ? ' stroke="var(--ink)" stroke-width="1"' : ""}`);
  const swatch = (kind, col) => `<svg class="mk" width="13" height="13" viewBox="-7 -7 14 14" aria-hidden="true" data-kind="${kind}" data-col="${col}">${inner(kind, col)}</svg>`, pic = (kind, col) => Paint.on ? swatch(kind, col) + " " : "";
  const renew = () => document.querySelectorAll("svg[data-kind]").forEach(e => { e.innerHTML = inner(e.dataset.kind, e.dataset.col); });
  const ticks = (a, b, n = 6) => { const s0 = (b - a) / n, p = 10 ** Math.floor(Math.log10(s0)), s = [1, 2, 5, 10].map(m => m * p).find(v => v >= s0); const o = []; for (let v = Math.ceil(a / s) * s; v <= b + 1e-9; v += s) o.push(+v.toFixed(6)); return o; };

  // labels: most noticeable first, each tried on four sides, dropped if it would cover a mark or another label
  function labels(pts, box, first, max, name, picked, taken = []) {      // taken: boxes [x0, y0, x1, y1] of other text to keep clear
    const placed = [...taken], out = [], hit = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];
    const z = Paint.size(5), dots = pts.map(p => [p.x - z, p.y - z, p.x + z, p.y + z]);
    for (const p of [...pts].sort((a, b) => first(b) - first(a))) {
      if (out.length >= max && !picked(p.i)) continue;
      const on = picked(p.i), w = name(p.i).length * (on ? 7.3 : 6.1) + 4, h = on ? 15 : 13;
      const o = Paint.size(on ? 12 : 9);
      const sides = [[o, 0, "start"], [-o, 0, "end"], [0, -o - 5, "middle"], [0, o + 5, "middle"]];
      // the selected university is always named: beside a clear side if there is one, over a mark if not
      for (const [dx, dy, an, over] of on ? [...sides, ...sides.map(v => [...v, true])] : sides) {
        const x = p.x + dx, x0 = an === "start" ? x : an === "end" ? x - w : x - w / 2, b = [x0, p.y + dy - h / 2, x0 + w, p.y + dy + h / 2];
        if (b[0] < box[0] || b[2] > box[2] || b[1] < box[1] || b[3] > box[3]) continue;
        if (placed.some(q => hit(b, q)) || (!over && dots.some((d, j) => pts[j] !== p && hit(b, d)))) continue;
        placed.push(b); out.push(`<text class="lab${on ? " on" : ""}" x="${x.toFixed(1)}" y="${(p.y + dy + 4).toFixed(1)}" text-anchor="${an}">${esc(name(p.i))}</text>`); break;
      }
    }
    return out.join("");
  }
  function hover(plot, pts, html, pick) {
    const svg = plot.querySelector("svg"), tip = plot.querySelector(".tip");
    const near = e => { const r = svg.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let b = null, d = 22; for (const p of pts) { const q = Math.hypot(p.x - x, p.y - y); if (q < d) { d = q; b = p; } } return b; };
    svg.onpointermove = e => { const p = near(e); svg.style.cursor = p ? "pointer" : ""; if (!p) { tip.hidden = true; return; }
      tip.innerHTML = html(p.i); tip.hidden = false; const W = plot.clientWidth, H = plot.clientHeight, w = tip.offsetWidth, h = tip.offsetHeight;
      tip.style.left = Math.max(4, p.x + 14 + w > W ? p.x - w - 14 : p.x + 14) + "px"; tip.style.top = Math.min(Math.max(4, p.y - h / 2), H - h - 4) + "px"; };
    svg.onpointerleave = () => { tip.hidden = true; };
    svg.onclick = e => { const p = near(e); if (p) pick(p.i); };
  }

  return { esc, REG, med, regCol, shape, mark, swatch, pic, renew, ticks, labels, hover };
})();
