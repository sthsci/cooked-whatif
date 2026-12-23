/* Drawing helpers shared by the pages of the students channel. */
window.Kit = (function () {
  "use strict";
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  // region: name, colour, marker shape (shape repeats the colour's message)
  const REG = { uk: ["UK", "c"], us: ["US", "c"], ca: ["Canada", "t"], eu: ["Continental Europe", "s"], ea: ["East Asia", "c"], sa: ["South & Southeast Asia", "d"], me: ["Middle East & North Africa", "s"], ru: ["Russia, Belarus, Kazakhstan", "s"], la: ["Latin America", "d"], anz: ["Australia & New Zealand", "t"], af: ["South Africa", "d"] };
  const med = a => { const b = [...a].sort((x, y) => x - y), n = b.length; return n % 2 ? b[(n - 1) / 2] : (b[n / 2 - 1] + b[n / 2]) / 2; };
  const regCol = r => `var(--${r})`;

  /* ---- marks */
  function shape(kind, x, y, r, attrs) {
    if (kind === "c") return `<circle cx="${x}" cy="${y}" r="${r}" ${attrs}/>`;
    const p = kind === "s" ? [[-.9, -.9], [.9, -.9], [.9, .9], [-.9, .9]] : kind === "d" ? [[0, -1.25], [1.25, 0], [0, 1.25], [-1.25, 0]] : [[0, -1.2], [1.15, .85], [-1.15, .85]];
    return `<path d="M${p.map(([a, b]) => (x + a * r).toFixed(1) + " " + (y + b * r).toFixed(1)).join("L")}Z" ${attrs}/>`;
  }
  const swatch = (kind, col) => `<svg viewBox="-7 -7 14 14" aria-hidden="true">${shape(kind, 0, 0, 4.6, `fill="${col}"`)}</svg>`;
  const ticks = (a, b, n = 6) => { const s0 = (b - a) / n, p = 10 ** Math.floor(Math.log10(s0)), s = [1, 2, 5, 10].map(m => m * p).find(v => v >= s0); const o = []; for (let v = Math.ceil(a / s) * s; v <= b + 1e-9; v += s) o.push(+v.toFixed(6)); return o; };

  // labels: most noticeable first, each tried on four sides, dropped if it would cover a mark or another label
  function labels(pts, box, first, max, name, picked, taken = []) {      // taken: boxes [x0, y0, x1, y1] of other text to keep clear
    const placed = [...taken], out = [], hit = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];
    const dots = pts.map(p => [p.x - 5, p.y - 5, p.x + 5, p.y + 5]);
    for (const p of [...pts].sort((a, b) => first(b) - first(a))) {
      if (out.length >= max && !picked(p.i)) continue;
      const on = picked(p.i), w = name(p.i).length * (on ? 7.3 : 6.1) + 4, h = on ? 15 : 13;
      const o = on ? 12 : 9;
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

  return { esc, REG, med, regCol, shape, swatch, ticks, labels, hover };
})();
