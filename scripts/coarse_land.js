// A coarse land outline for the small map on the visitors page: the same public-domain Natural Earth 1:50m
// topology the world map uses (as packed in plotly.js), simplified much harder because this map is small.
//   node scripts/coarse_land.js <world_50m.json> <degrees of tolerance> <smallest shape kept> <output file>
const fs = require('fs'); const t = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const { scale: [sx, sy], translate: [tx, ty] } = t.transform;
const arcs = t.arcs.map(a => { let x = 0, y = 0; return a.map(([dx, dy]) => { x += dx; y += dy; return [x * sx + tx, y * sy + ty]; }); });
const get = i => i < 0 ? arcs[~i].slice().reverse() : arcs[i];
function ring(list) { const o = []; for (const i of list) { const a = get(i); for (let k = o.length ? 1 : 0; k < a.length; k++) o.push(a[k]); } return o; }
function dp(p, eps) { if (p.length < 3) return p; const keep = new Uint8Array(p.length); keep[0] = keep[p.length - 1] = 1; const st = [[0, p.length - 1]];
  while (st.length) { const [a, b] = st.pop(); let m = -1, mi = -1; const [x1, y1] = p[a], [x2, y2] = p[b]; const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1;
    for (let i = a + 1; i < b; i++) { const d = Math.abs((p[i][0] - x1) * dy - (p[i][1] - y1) * dx) / L; if (d > m) { m = d; mi = i; } }
    if (m > eps && mi > 0) { keep[mi] = 1; st.push([a, mi], [mi, b]); } }
  return p.filter((_, i) => keep[i]); }
function simp(p, eps) { const closed = p.length > 3 && p[0][0] === p[p.length - 1][0] && p[0][1] === p[p.length - 1][1]; if (!closed) return dp(p, eps);
  let f = 1, fd = -1; for (let i = 1; i < p.length - 1; i++) { const d = Math.hypot(p[i][0] - p[0][0], p[i][1] - p[0][1]); if (d > fd) { fd = d; f = i; } }
  const a = dp(p.slice(0, f + 1), eps), b = dp(p.slice(f), eps); return a.concat(b.slice(1)); }
const area = p => Math.abs(p.reduce((s, q, i) => { const r = p[(i + 1) % p.length]; return s + q[0] * r[1] - r[0] * q[1]; }, 0)) / 2;
const EPS = Number(process.argv[3] || 0.5), MIN = Number(process.argv[4] || 3);
// a shape that runs off one side of the map and back on at the other (Russia reaches past the date line) would be
// drawn as a stripe across the world: cut it where the longitude jumps, and keep each piece on its own
const cut = p => { const out = []; let run = [p[0]];
  for (let i = 1; i < p.length; i++) { if (Math.abs(p[i][0] - p[i - 1][0]) > 180) { out.push(run); run = []; } run.push(p[i]); }
  out.push(run); return out; };
const wide = p => { const xs = p.map(q => q[0]), ys = p.map(q => q[1]);
  return Math.max(...xs) - Math.min(...xs) > 350 || Math.max(...ys) - Math.min(...ys) < 1; };  // a stripe, not a coast
const land = [];
for (const g of t.objects.land.geometries) { const polys = g.type === 'Polygon' ? [g.arcs] : g.arcs;
  for (const poly of polys) for (const r of poly) for (const p of cut(simp(ring(r), EPS))) { if (p.length > 5 && area(p) > MIN && !wide(p)) land.push(p); } }
const q = p => p.map(([x, y]) => [Math.round(x * 10), Math.round(y * 10)]);   // degrees times 10: a tenth of a degree is finer than this map draws
const s = JSON.stringify({ land: land.map(q) });
fs.writeFileSync(process.argv[5], '/* Coastlines for the visitors map: Natural Earth 1:50m, public domain, simplified hard (Douglas-Peucker ' + EPS + ' degrees,\n   shapes under ' + MIN + ' square degrees dropped). Degrees times 10. Built by scripts/coarse_land.js. */\nwindow.COAST = ' + s + ';\n');
console.log('shapes', land.length, 'size', (s.length / 1024).toFixed(0) + ' kB');
