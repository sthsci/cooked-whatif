/* The halftone of the pictures on this site: the world map, the region cards and the dodo. A halftone is a screen of dots
   whose size carries the tone, as in newsprint; here the tone is a number, so more ink means more universities nearby.
   Charts keep plain marks. Hatching is kept for one meaning only, a figure that is estimated (--hatch in brand.css).

     Halftone.field(points, w, h, blur)      how many points are around each place: at(x, y), and the most anywhere
     Halftone.screen(g, { w, h, tone, ink })  the dots; tone and ink may be functions of the place
     Halftone.land(project, w, h, places)     a test for land, from the coastlines in window.COAST
     Halftone.inks(parts, w, h, blur, bare)   the colour most of the points around each place have
     Halftone.map(canvas, w, h, o)            a small map of points, in one ink or in several
     Halftone.bird(D, colours, xy, k)         the parts of the dodo that no university covers
     Halftone.cow(D, colours, xy, k)          the same for 牛牛, the cow of the unturned map; xy is the unturned map too

   Drawn by this site's own code, after the idea of the twenty printed textures that @profpicsou posted on X on 29 December 2026. */
window.Halftone = (() => {
  "use strict";
  const ANGLE = .5, CELL = 3;                                                  // the screen's turn, in radians; the field's grid, in pixels
  const clamp = v => v < 0 ? 0 : v > 1 ? 1 : v;

  /* points: [x, y, weight = 1] in pixels. A Gaussian sum: next to a single point it is 1, among ten close together about 10 */
  function field(points, w, h, blur) {
    const W = Math.ceil(w / CELL) + 2, H = Math.ceil(h / CELL) + 2, s = blur / CELL, R = Math.ceil(3 * s);
    const k = Array.from({ length: 2 * R + 1 }, (_, i) => Math.exp(-((i - R) ** 2) / (2 * s * s)));
    const row = new Float32Array(W * H), a = new Float32Array(W * H);
    for (const [x, y, v = 1] of points) {                                      // spread along the row now, down the column below
      const i = Math.round(x / CELL), j = Math.round(y / CELL); if (j < -R || j >= H + R || i < -R || i >= W + R) continue;
      if (j < 0 || j >= H) { for (let q = -R; q <= R; q++) { const J = j + q; if (J >= 0 && J < H) for (let p = -R; p <= R; p++) { const I = i + p; if (I >= 0 && I < W) a[J * W + I] += v * k[p + R] * k[q + R]; } } continue; }
      for (let p = -R; p <= R; p++) { const I = i + p; if (I >= 0 && I < W) row[j * W + I] += v * k[p + R]; }
    }
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const v = row[j * W + i]; if (v) for (let q = -R; q <= R; q++) { const J = j + q; if (J >= 0 && J < H) a[J * W + i] += v * k[q + R]; } }
    let most = 0; for (const v of a) if (v > most) most = v;
    const at = (x, y) => {
      const u = Math.max(0, Math.min(W - 1.001, x / CELL)), v = Math.max(0, Math.min(H - 1.001, y / CELL)), i = u | 0, j = v | 0, p = u - i, q = v - j, o = j * W + i;
      return a[o] * (1 - p) * (1 - q) + a[o + 1] * p * (1 - q) + a[o + W] * (1 - p) * q + a[o + W + 1] * p * q;
    };
    return { at, most };
  }

  /* o: w, h, tone(x, y) from 0 to 1, ink a colour or ink(x, y); cell the distance between dots; ox, oy a point the screen is
     pinned to, so that it moves with a map; mark(g, x, y, r) draws another shape than a disc */
  function screen(g, o) {
    const c = o.cell || 5.2, s = Math.sin(ANGLE), k = Math.cos(ANGLE), ox = o.ox || 0, oy = o.oy || 0, ink = typeof o.ink === "function" ? o.ink : null, by = new Map();
    let u0 = Infinity, u1 = -Infinity, v0 = Infinity, v1 = -Infinity;
    for (const [x, y] of [[0, 0], [o.w, 0], [0, o.h], [o.w, o.h]]) { const u = ((x - ox) * k + (y - oy) * s) / c, v = (-(x - ox) * s + (y - oy) * k) / c; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); }
    for (let v = Math.floor(v0); v <= v1; v++) for (let u = Math.floor(u0); u <= u1; u++) {
      const x = ox + (u * k - v * s) * c, y = oy + (u * s + v * k) * c; if (x < -c || y < -c || x > o.w + c || y > o.h + c) continue;
      const r = c * .66 * Math.sqrt(clamp(o.tone(x, y))); if (r < .3) continue;
      const col = ink ? ink(x, y) : o.ink; if (!col) continue;
      if (!by.has(col)) by.set(col, []); by.get(col).push(x, y, r);
    }
    for (const [col, d] of by) {
      g.fillStyle = col;
      if (o.mark) { for (let i = 0; i < d.length; i += 3) { o.mark(g, col, d[i], d[i + 1], d[i + 2]); g.fill(); } continue; }
      g.beginPath(); for (let i = 0; i < d.length; i += 3) { g.moveTo(d[i] + d[i + 2], d[i + 1]); g.arc(d[i], d[i + 1], d[i + 2], 0, 7); } g.fill();
    }
  }

  /* fills a mask with whatever trace(g) outlines and says which pixels it covers */
  function mask(w, h, trace, places = [], r = 4) {                            // places: small islands the coastlines leave out
    const m = document.createElement("canvas"); m.width = Math.ceil(w); m.height = Math.ceil(h);
    const g = m.getContext("2d", { willReadFrequently: true }); g.beginPath(); trace(g); g.fill("evenodd");
    g.beginPath(); for (const [x, y] of places) { g.moveTo(x + r, y); g.arc(x, y, r, 0, 7); } g.fill();
    const W = m.width, H = m.height, d = g.getImageData(0, 0, W, H).data;
    return (x, y) => { x |= 0; y |= 0; return x >= 0 && y >= 0 && x < W && y < H && d[(y * W + x) * 4 + 3] > 99; };
  }
  /* the coastlines, an outline across the 180th meridian drawn whole at both edges instead of straight across the map */
  const land = (project, w, h, places) => mask(w, h, g => {
    for (const ring of window.COAST.land) {
      let turn = 0; const x = ring.map((p, i) => { if (i) { const d = p[0] - ring[i - 1][0]; if (d > 1800) turn -= 3600; else if (d < -1800) turn += 3600; } return p[0] + turn; });
      const lo = Math.min(...x), hi = Math.max(...x), around = hi - lo > 3590;     // Antarctica goes all the way round
      for (const by of around || (lo >= -1800 && hi <= 1800) ? [0] : lo < -1800 ? [0, 3600] : [0, -3600]) {
        ring.forEach((p, i) => { const q = project(((around ? p[0] : x[i]) + by) / 10, p[1] / 10); i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); }); g.closePath();
      }
    }
  }, places);

  /* Mercator over a box [west, south, east, north], as large as fits into w x h with a margin */
  function fit([a, b, c, d], w, h, m = 10) {
    const Y = v => Math.log(Math.tan(Math.PI / 4 + v * Math.PI / 360)) * 180 / Math.PI, k = Math.min((w - 2 * m) / (c - a), (h - 2 * m) / (Y(d) - Y(b))), y1 = Y(d), y0 = Y(b);
    return (x, y) => [w / 2 + (x - (a + c) / 2) * k, h / 2 - (Y(Math.max(-84, Math.min(84, y))) - (y0 + y1) / 2) * k];
  }

  /* parts: [[colour, points], …]; the colour most of the points around have, or bare where there are none */
  function inks(parts, w, h, blur, bare) {
    const F = parts.filter(p => p[1].length).map(p => [p[0], field(p[1], w, h, blur)]);
    return (x, y) => { let c = bare, m = .04; for (const [col, f] of F) { const v = f.at(x, y); if (v > m) { m = v; c = col; } } return c; };
  }

  const BASE = .07;                                                            // the tone of land with no university near
  const tone = (F, on) => (x, y) => on(x, y) ? BASE + (1 - BASE) * Math.pow(F.at(x, y) / (F.most || 1), .6) : 0;

  /* o: project(lng, lat) -> [x, y], points [[lng, lat], …] in one ink, or parts [[ink, points], …] and bare, the ink of land alone; cell, blur */
  function map(cv, w, h, o) {
    const blur = o.blur || 10, put = q => q.map(p => o.project(p[0], p[1])), parts = o.parts && o.parts.map(p => [p[0], put(p[1])]), dpr = Math.max(2, Math.min(3, window.devicePixelRatio || 1)); cv.width = w * dpr; cv.height = h * dpr;
    const g = cv.getContext("2d"); g.scale(dpr, dpr);
    const at = parts ? parts.flatMap(p => p[1]) : put(o.points);
    screen(g, { w, h, cell: o.cell || 4.4, ink: parts ? inks(parts, w, h, blur, o.bare) : o.ink, tone: tone(field(at, w, h, blur), land(o.project, w, h, at)) });
  }

  /* An animal without its universities: a canvas over the drawing's own box, [left, top, width, height], at k pixels a unit. The
     skin gets ink only where no university is, darker towards the bottom, so no dot of the screen sits on a dot of the data.
     layers: [[part, colour, flat tone, screen(x, y, shade, free)], …], the first ones at the back; the skin is the part without an edge */
  function animal(parts, colour, xy, k, [bx, by, bw, bh], skin, layers) {
    const cv = document.createElement("canvas"), w = bw * k, h = bh * k; cv.width = Math.ceil(w); cv.height = Math.ceil(h);
    const g = cv.getContext("2d"), path = q => { const p = new Path2D(); p.addPath(new Path2D(parts[q]), new DOMMatrix([k, 0, 0, k, -bx * k, -by * k])); return p; };
    const pts = []; for (let i = 0; i < xy.length; i += 2) pts.push([(xy[i] - bx) * k, (xy[i + 1] - by) * k]);
    const F = field(pts, w, h, 1.15 * k), free = (x, y) => clamp(1 - F.at(x, y) / .55), cell = 1.12 * k;
    const shade = (x, y) => clamp(.34 + (.55 * y - .3 * x) / h);
    for (const [q, c, base, f] of layers) {
      const p = path(q); g.save(); g.clip(p); g.fillStyle = colour[c]; g.globalAlpha = base; g.fill(p); g.globalAlpha = q === skin ? .5 : 1;
      screen(g, { w, h, cell, tone: (x, y) => f(y / k, shade(x, y), () => free(x, y)), ink: colour[c] }); g.restore();
      if (q !== skin) { g.strokeStyle = colour[c]; g.lineWidth = .35 * k; g.stroke(p); }
    }
    return cv;
  }
  const BIRD = [-13, -3, 119, 104], COW = [-7, -4, 111, 94];
  const bird = (D, colour, xy, k) => animal(D.parts, colour, xy, k, BIRD, "body", [["body", "body", .1, (y, s, free) => (.12 + .62 * s) * free()], ["tail", "tail", .22, (y, s) => .5 + .45 * s],
    ["bill", "bill", .3, y => .5 + .5 * clamp((y - 24) / 24)], ["hook", "hook", .3, y => .55 + .45 * clamp((y - 28) / 22)]]);
  const cow = (D, colour, xy, k) => animal(D.niu.parts, colour, xy, k, COW, "head", [["horns", "wing", .35, y => .9 - .5 * clamp(y / 24)], ["ear", "body", .12, (y, s) => .3 + .4 * s],
    ["head", "body", .1, (y, s, free) => (.12 + .62 * s) * free()], ["muzzle", "bill", .5, () => 0], ["inner", "bill", .3, (y, s, free) => .6 * free()], ["tuft", "body", .5, () => .6]]);
  return { field, screen, mask, land, fit, inks, map, bird, cow, BIRD, COW };
})();
