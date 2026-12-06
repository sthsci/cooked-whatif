/* Engravings and newspaper furniture for the Gazette look.
   All artwork is original line art drawn for this project (no logos, crests or photographs).
   Every drawing uses currentColor, so it takes the page's ink colour. */
(function () {
  "use strict";
  const uid = (() => { let n = 0; return p => `${p}${++n}`; })();

  // shared hatch patterns (ids made unique per drawing)
  function hatchDefs(id, spacing = 3, angle = 0, width = 0.6) {
    return `<pattern id="${id}" width="${spacing}" height="${spacing}" patternUnits="userSpaceOnUse" patternTransform="rotate(${angle})"><line x1="0" y1="0" x2="${spacing}" y2="0" stroke="currentColor" stroke-width="${width}"/></pattern>`;
  }
  function skyHatch(w, h, top = 0) {
    // engraved sky: horizontal lines that thin out towards the horizon
    let s = "";
    for (let y = top + 2; y < h; y += 3.2) {
      const t = (y - top) / (h - top);
      const op = (0.55 - t * 0.45).toFixed(2);
      if (op <= 0.05) continue;
      s += `<line x1="0" x2="${w}" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}" stroke="currentColor" stroke-width="0.45" opacity="${op}"/>`;
    }
    return s;
  }
  function trees(x, base, w, h, hid) {
    // a clump of foliage drawn as bumpy outline + hatch
    let d = `M${x},${base}`;
    const n = Math.max(4, Math.round(w / 14));
    for (let i = 0; i <= n; i++) {
      const px = x + (w * i) / n, py = base - h * (0.55 + 0.45 * Math.sin((i / n) * Math.PI)) - (i % 2 ? 6 : 0);
      d += ` Q${(px - w / n / 2).toFixed(1)},${(py - 8).toFixed(1)} ${px.toFixed(1)},${py.toFixed(1)}`;
    }
    d += ` L${x + w},${base} Z`;
    return `<path d="${d}" fill="url(#${hid})" stroke="currentColor" stroke-width="0.9"/>`;
  }

  // ---------------------------------------------------------------- The Queen's Tower
  function queensTower(opts = {}) {
    const h1 = uid("qt-h"), h2 = uid("qt-d"), h3 = uid("qt-x"), h4 = uid("qt-t");
    const W = 240, H = 640, cx = 120;
    let s = `<svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Engraving of the Queen's Tower, South Kensington" style="color:inherit"><defs>
      ${hatchDefs(h1, 2.6, 0, 0.55)}${hatchDefs(h2, 2.2, 45, 0.6)}${hatchDefs(h3, 1.6, -45, 0.7)}${hatchDefs(h4, 3, 70, 0.6)}</defs>`;
    if (opts.sky !== false) s += `<g>${skyHatch(W, 600, 0)}</g>`;
    // clouds: leave white space in the sky by painting paper-coloured blobs
    s += `<g fill="var(--paper, #f3ecdc)" stroke="currentColor" stroke-width="0.5" opacity="0.95">
      <path d="M8,92 q14,-16 32,-6 q12,-14 30,-2 q16,-4 20,10 q-40,8 -82,-2z"/><path d="M160,160 q12,-12 28,-4 q12,-10 26,0 q14,0 16,10 q-36,6 -70,-6z"/></g>`;
    // plinth and steps
    s += `<g stroke="currentColor" stroke-width="1" fill="var(--paper, #f3ecdc)">
      <rect x="62" y="600" width="116" height="20"/><rect x="70" y="582" width="100" height="18"/><rect x="78" y="566" width="84" height="16"/></g>
      <g stroke="currentColor" stroke-width="0.5"><line x1="62" x2="178" y1="606" y2="606"/><line x1="70" x2="170" y1="588" y2="588"/></g>`;
    // shaft with brick hatching and stone bands
    s += `<rect x="84" y="252" width="72" height="314" fill="url(#${h1})" stroke="currentColor" stroke-width="1.1"/>`;
    s += `<rect x="134" y="252" width="22" height="314" fill="url(#${h2})" opacity="0.9"/>`;
    for (let y = 272; y < 560; y += 26) s += `<rect x="84" y="${y}" width="72" height="5" fill="var(--paper, #f3ecdc)" stroke="currentColor" stroke-width="0.6"/>`;
    s += `<g stroke="currentColor" stroke-width="0.8"><line x1="92" x2="92" y1="252" y2="566"/><line x1="148" x2="148" y1="252" y2="566"/></g>`;
    // slit windows
    [330, 408, 486].forEach(y => {
      s += `<path d="M114,${y + 34} V${y + 6} a6,6 0 0 1 12,0 V${y + 34} Z" fill="currentColor" opacity="0.85"/>`;
      s += `<path d="M110,${y + 38} h20" stroke="currentColor" stroke-width="1"/>`;
    });
    // paired tall windows under the belfry
    s += `<path d="M100,300 V268 a7,7 0 0 1 14,0 V300 Z M126,300 V268 a7,7 0 0 1 14,0 V300 Z" fill="currentColor" opacity="0.88"/>`;
    // cornice
    s += `<g stroke="currentColor" fill="var(--paper, #f3ecdc)"><rect x="76" y="244" width="88" height="9" stroke-width="1.1"/><rect x="80" y="238" width="80" height="6" stroke-width="0.8"/></g>`;
    // belfry stage with three arched openings
    s += `<rect x="80" y="170" width="80" height="68" fill="url(#${h1})" stroke="currentColor" stroke-width="1.1"/>`;
    [86, 111, 136].forEach(x => {
      s += `<path d="M${x},236 V193 a9,9 0 0 1 18,0 V236 Z" fill="var(--paper, #f3ecdc)" stroke="currentColor" stroke-width="0.9"/>`;
      s += `<path d="M${x + 2},236 V194 a7,7 0 0 1 14,0 V236 Z" fill="url(#${h3})"/>`;
      s += `<line x1="${x + 9}" x2="${x + 9}" y1="200" y2="236" stroke="var(--paper, #f3ecdc)" stroke-width="1.4"/>`;
    });
    // balustrade
    s += `<rect x="74" y="160" width="92" height="10" fill="var(--paper, #f3ecdc)" stroke="currentColor" stroke-width="1"/>`;
    for (let x = 78; x < 164; x += 5) s += `<line x1="${x}" x2="${x}" y1="161" y2="169" stroke="currentColor" stroke-width="0.9"/>`;
    // corner turrets with little domes
    [[70, 100], [150, 100]].forEach(([x]) => {
      s += `<rect x="${x}" y="118" width="20" height="42" fill="url(#${h1})" stroke="currentColor" stroke-width="1"/>`;
      s += `<path d="M${x + 7},150 V132 a3,3 0 0 1 6,0 V150 Z" fill="currentColor" opacity="0.85"/>`;
      s += `<path d="M${x - 2},118 h24" stroke="currentColor" stroke-width="1.2"/>`;
      s += `<path d="M${x},118 C${x},104 ${x + 6},98 ${x + 10},94 C${x + 14},98 ${x + 20},104 ${x + 20},118 Z" fill="url(#${h4})" stroke="currentColor" stroke-width="1"/>`;
      s += `<line x1="${x + 10}" x2="${x + 10}" y1="94" y2="82" stroke="currentColor" stroke-width="1"/><circle cx="${x + 10}" cy="81" r="1.6" fill="currentColor"/>`;
    });
    // central drum
    s += `<rect x="94" y="126" width="52" height="34" fill="url(#${h1})" stroke="currentColor" stroke-width="1.1"/>`;
    [104, 120, 136].forEach(x => { s += `<circle cx="${x}" cy="142" r="4.2" fill="currentColor" opacity="0.85"/>`; });
    s += `<rect x="90" y="122" width="60" height="5" fill="var(--paper, #f3ecdc)" stroke="currentColor" stroke-width="1"/>`;
    // copper ogee dome with ribs, shaded on the right
    const dome = `M92,122 C92,100 104,90 112,78 C115,73 116,68 117,62 L123,62 C124,68 125,73 128,78 C136,90 148,100 148,122 Z`;
    s += `<path d="${dome}" fill="var(--paper, #f3ecdc)" stroke="currentColor" stroke-width="1.2"/>`;
    s += `<clipPath id="${h4}c"><path d="${dome}"/></clipPath><g clip-path="url(#${h4}c)"><rect x="122" y="60" width="30" height="64" fill="url(#${h2})"/><rect x="92" y="60" width="56" height="64" fill="url(#${h1})" opacity="0.35"/></g>`;
    [[104, "C100,104 108,88 117,64"], [120, "C120,100 120,80 120,62"], [136, "C140,104 132,88 123,64"]].forEach(([x, c]) => {
      s += `<path d="M${x},122 ${c}" fill="none" stroke="currentColor" stroke-width="0.8"/>`;
    });
    // lantern, cap and finial
    s += `<rect x="112" y="46" width="16" height="17" fill="var(--paper, #f3ecdc)" stroke="currentColor" stroke-width="1"/>`;
    s += `<path d="M116,61 V52 a2,2 0 0 1 4,0 V61 Z M121,61 V52 a2,2 0 0 1 4,0 V61Z" fill="currentColor" opacity="0.85"/>`;
    s += `<path d="M109,46 h22 M111,46 C111,40 116,36 120,34 C124,36 129,40 129,46" fill="var(--paper, #f3ecdc)" stroke="currentColor" stroke-width="1"/>`;
    s += `<line x1="${cx}" x2="${cx}" y1="34" y2="12" stroke="currentColor" stroke-width="1.2"/><circle cx="${cx}" cy="22" r="2.4" fill="currentColor"/>`;
    s += `<path d="M${cx},12 l7,3 l-7,3" fill="currentColor"/>`;
    // foreground trees and ground
    if (opts.trees !== false) {
      s += trees(0, 622, 70, 60, h2) + trees(176, 622, 64, 52, h2);
      s += `<line x1="0" x2="${W}" y1="622" y2="622" stroke="currentColor" stroke-width="1.2"/>`;
      for (let y = 626; y < H; y += 3) s += `<line x1="0" x2="${W}" y1="${y}" y2="${y}" stroke="currentColor" stroke-width="0.4" opacity="0.5"/>`;
    }
    return s + `</svg>`;
  }

  // ---------------------------------------------------------------- The Imperial Institute, 1893 (panorama)
  function imperialInstitute() {
    const h1 = uid("ii-h"), h2 = uid("ii-d"), h3 = uid("ii-x");
    const W = 1000, H = 240, G = 214;
    let s = `<svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Engraving of the Imperial Institute, South Kensington, as opened in 1893"><defs>
      ${hatchDefs(h1, 2.6, 0, 0.5)}${hatchDefs(h2, 2.2, 45, 0.6)}${hatchDefs(h3, 1.7, -45, 0.7)}</defs>`;
    s += `<g>${skyHatch(W, 190, 0)}</g>`;
    const P = "var(--paper, #f3ecdc)";
    // long wings
    const wing = (x0, x1, top) => {
      let w = `<rect x="${x0}" y="${top}" width="${x1 - x0}" height="${G - top}" fill="url(#${h1})" stroke="currentColor" stroke-width="1"/>`;
      w += `<rect x="${x0 - 3}" y="${top - 6}" width="${x1 - x0 + 6}" height="6" fill="${P}" stroke="currentColor" stroke-width="0.9"/>`;
      for (let x = x0 + 8; x < x1 - 8; x += 16) {
        w += `<path d="M${x},${top + 34} V${top + 16} a4,4 0 0 1 8,0 V${top + 34} Z" fill="currentColor" opacity="0.8"/>`;
        w += `<path d="M${x},${G - 10} V${G - 34} a4,4 0 0 1 8,0 V${G - 10} Z" fill="currentColor" opacity="0.8"/>`;
      }
      w += `<line x1="${x0}" x2="${x1}" y1="${top + 44}" y2="${top + 44}" stroke="currentColor" stroke-width="0.8"/>`;
      // gables along the roofline
      for (let x = x0 + 20; x < x1 - 20; x += 64) w += `<path d="M${x},${top - 6} l10,-12 l10,12" fill="${P}" stroke="currentColor" stroke-width="0.8"/>`;
      return w;
    };
    s += wing(70, 452, 128) + wing(548, 930, 128);
    // end pavilions
    [[40, 100], [900, 960]].forEach(([a, b]) => {
      s += `<rect x="${a}" y="112" width="${b - a}" height="${G - 112}" fill="url(#${h1})" stroke="currentColor" stroke-width="1"/>`;
      s += `<path d="M${a - 4},112 h${b - a + 8} M${a},112 L${(a + b) / 2},86 L${b},112" fill="${P}" stroke="currentColor" stroke-width="1"/>`;
      s += `<rect x="${a + 22}" y="130" width="16" height="30" fill="currentColor" opacity="0.8"/><rect x="${a + 22}" y="170" width="16" height="34" fill="currentColor" opacity="0.8"/>`;
    });
    // two flanking towers with cupolas
    [[250, 70], [750, 70]].forEach(([cx, top]) => {
      s += `<rect x="${cx - 22}" y="${top}" width="44" height="${G - top}" fill="url(#${h1})" stroke="currentColor" stroke-width="1"/>`;
      s += `<rect x="${cx - 4}" y="${top}" width="26" height="${G - top}" fill="url(#${h2})" opacity="0.7"/>`;
      s += `<path d="M${cx - 9},${top + 40} V${top + 20} a9,9 0 0 1 18,0 V${top + 40} Z" fill="currentColor" opacity="0.85"/>`;
      s += `<rect x="${cx - 26}" y="${top - 6}" width="52" height="6" fill="${P}" stroke="currentColor"/>`;
      s += `<path d="M${cx - 20},${top - 6} C${cx - 20},${top - 26} ${cx - 6},${top - 32} ${cx},${top - 40} C${cx + 6},${top - 32} ${cx + 20},${top - 26} ${cx + 20},${top - 6} Z" fill="url(#${h3})" stroke="currentColor" stroke-width="1"/>`;
      s += `<line x1="${cx}" x2="${cx}" y1="${top - 40}" y2="${top - 52}" stroke="currentColor" stroke-width="1"/><circle cx="${cx}" cy="${top - 53}" r="2" fill="currentColor"/>`;
    });
    // central Queen's Tower (simplified)
    const cx = 500;
    s += `<rect x="452" y="150" width="96" height="${G - 150}" fill="url(#${h1})" stroke="currentColor" stroke-width="1"/>`;
    s += `<path d="M482,${G} V172 a18,18 0 0 1 36,0 V${G} Z" fill="currentColor" opacity="0.88"/>`;
    s += `<rect x="484" y="40" width="32" height="110" fill="url(#${h1})" stroke="currentColor" stroke-width="1"/>`;
    s += `<rect x="502" y="40" width="14" height="110" fill="url(#${h2})" opacity="0.8"/>`;
    for (let y = 56; y < 150; y += 14) s += `<rect x="484" y="${y}" width="32" height="2.5" fill="${P}" stroke="currentColor" stroke-width="0.4"/>`;
    s += `<rect x="480" y="22" width="40" height="18" fill="url(#${h1})" stroke="currentColor"/>`;
    [486, 497, 508].forEach(x => { s += `<path d="M${x},40 V28 a3,3 0 0 1 6,0 V40 Z" fill="currentColor" opacity="0.88"/>`; });
    s += `<path d="M476,22 h48 M482,22 C482,10 494,6 498,-2 L502,-2 C506,6 518,10 518,22 Z" fill="${P}" stroke="currentColor" stroke-width="1"/>`;
    s += `<path d="M500,-2 V-14" stroke="currentColor" stroke-width="1"/>`;
    s = s.replace(`viewBox="0 0 ${W} ${H}"`, `viewBox="0 -18 ${W} ${H + 18}"`);
    // ground, railings and lamp posts
    s += `<line x1="0" x2="${W}" y1="${G}" y2="${G}" stroke="currentColor" stroke-width="1.3"/>`;
    for (let x = 6; x < W; x += 7) s += `<line x1="${x}" x2="${x}" y1="${G + 2}" y2="${G + 12}" stroke="currentColor" stroke-width="0.6"/>`;
    s += `<line x1="0" x2="${W}" y1="${G + 4}" y2="${G + 4}" stroke="currentColor" stroke-width="0.6"/>`;
    [170, 360, 640, 830].forEach(x => { s += `<line x1="${x}" x2="${x}" y1="${G - 30}" y2="${G + 12}" stroke="currentColor" stroke-width="1.2"/><circle cx="${x}" cy="${G - 32}" r="3" fill="none" stroke="currentColor"/>`; });
    for (let y = G + 16; y < H; y += 3) s += `<line x1="0" x2="${W}" y1="${y}" y2="${y}" stroke="currentColor" stroke-width="0.4" opacity="0.45"/>`;
    return s + `</svg>`;
  }

  // ---------------------------------------------------------------- Royal School of Mines entrance
  function rsmArch() {
    const h1 = uid("rs-h"), h2 = uid("rs-d"), h3 = uid("rs-x");
    const W = 360, H = 300, P = "var(--paper, #f3ecdc)";
    let s = `<svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Engraving of the Royal School of Mines entrance, Prince Consort Road"><defs>
      ${hatchDefs(h1, 2.6, 0, 0.5)}${hatchDefs(h2, 2.2, 45, 0.6)}${hatchDefs(h3, 1.6, -45, 0.7)}</defs>`;
    s += `<g>${skyHatch(W, 60, 0)}</g>`;
    // facade
    s += `<rect x="10" y="40" width="340" height="236" fill="url(#${h1})" stroke="currentColor" stroke-width="1.1"/>`;
    for (let y = 196; y < 276; y += 10) s += `<line x1="10" x2="350" y1="${y}" y2="${y}" stroke="currentColor" stroke-width="0.7"/>`;
    // entablature and inscription
    s += `<rect x="90" y="56" width="180" height="34" fill="${P}" stroke="currentColor" stroke-width="1.1"/>`;
    s += `<text x="180" y="78" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-size="11.5" letter-spacing="2.2" fill="currentColor">ROYAL SCHOOL OF MINES</text>`;
    s += `<rect x="84" y="48" width="192" height="8" fill="${P}" stroke="currentColor"/>`;
    // the great arch
    s += `<path d="M132,276 V160 a48,48 0 0 1 96,0 V276 Z" fill="${P}" stroke="currentColor" stroke-width="1.2"/>`;
    s += `<path d="M140,276 V162 a40,40 0 0 1 80,0 V276 Z" fill="url(#${h3})"/>`;
    for (let a = 0; a <= 8; a++) { const t = Math.PI * (a / 8); s += `<line x1="${180 - 48 * Math.cos(t)}" y1="${160 - 48 * Math.sin(t)}" x2="${180 - 40 * Math.cos(t)}" y2="${160 - 40 * Math.sin(t)}" stroke="currentColor" stroke-width="0.8"/>`; }
    s += `<path d="M174,112 h12 v10 h-12 z" fill="${P}" stroke="currentColor"/>`;
    // paired columns
    [[104, 116], [244, 256]].forEach(([a, b]) => {
      [a, b].forEach(x => {
        s += `<rect x="${x - 5}" y="96" width="10" height="174" fill="${P}" stroke="currentColor" stroke-width="0.9"/>`;
        s += `<rect x="${x + 1}" y="96" width="4" height="174" fill="url(#${h2})"/>`;
        s += `<rect x="${x - 7}" y="90" width="14" height="6" fill="${P}" stroke="currentColor"/><rect x="${x - 7}" y="270" width="14" height="6" fill="${P}" stroke="currentColor"/>`;
      });
    });
    // statues on plinths
    [[52, 1], [308, -1]].forEach(([cx, dir]) => {
      s += `<rect x="${cx - 20}" y="196" width="40" height="80" fill="${P}" stroke="currentColor" stroke-width="1"/>`;
      s += `<rect x="${cx - 24}" y="190" width="48" height="7" fill="${P}" stroke="currentColor"/>`;
      s += `<line x1="${cx - 14}" x2="${cx + 14}" y1="230" y2="230" stroke="currentColor" stroke-width="0.6"/>`;
      // robed figure
      s += `<path d="M${cx - 13},190 C${cx - 14},160 ${cx - 12},140 ${cx - 8},128 C${cx - 10},120 ${cx - 6},114 ${cx},114 C${cx + 6},114 ${cx + 10},120 ${cx + 8},128 C${cx + 12},140 ${cx + 14},160 ${cx + 13},190 Z" fill="${P}" stroke="currentColor" stroke-width="1"/>`;
      s += `<path d="M${cx - 13},190 C${cx - 14},160 ${cx - 12},140 ${cx - 8},128 L${cx},128 L${cx},190 Z" transform="${dir < 0 ? `translate(${2 * cx},0) scale(-1,1)` : ""}" fill="url(#${h2})" opacity="0.9"/>`;
      s += `<circle cx="${cx}" cy="106" r="8" fill="${P}" stroke="currentColor" stroke-width="1"/>`;
      s += `<path d="M${cx + 6 * dir},140 q${10 * dir},6 ${8 * dir},20" fill="none" stroke="currentColor" stroke-width="1"/>`;
    });
    s += `<line x1="0" x2="${W}" y1="276" y2="276" stroke="currentColor" stroke-width="1.3"/>`;
    for (let y = 280; y < H; y += 3) s += `<line x1="0" x2="${W}" y1="${y}" y2="${y}" stroke="currentColor" stroke-width="0.4" opacity="0.45"/>`;
    return s + `</svg>`;
  }

  // a printer's ornament rule
  function rule() {
    return `<svg viewBox="0 0 300 14" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><line x1="0" x2="130" y1="7" y2="7" stroke="currentColor" stroke-width="1"/><line x1="170" x2="300" y1="7" y2="7" stroke="currentColor" stroke-width="1"/><path d="M150,1 L156,7 L150,13 L144,7 Z" fill="currentColor"/><circle cx="137" cy="7" r="2" fill="currentColor"/><circle cx="163" cy="7" r="2" fill="currentColor"/></svg>`;
  }

  window.ImperialArt = { queensTower, imperialInstitute, rsmArch, rule };

  // ---------------------------------------------------------------- masthead + archive, shared by both pages
  const fmtDate = d => d.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
  function masthead(el, page) {
    if (!el) return;
    el.innerHTML = `<div class="mh-top"><span>Est. MMXXVI</span><span>South Kensington Edition</span><span>Price: free to all</span></div>
      <div class="mh-row">
        <div class="mh-art">${queensTower({ trees: false })}</div>
        <div class="mh-title"><div class="mh-name">The Queen's Tower Gazette</div>
          <div class="mh-motto">Being a record of every Imperial degree, its prospects, and the machines</div></div>
        <div class="mh-art flip">${queensTower({ trees: false })}</div>
      </div>
      <div class="mh-bar"><span>No. 265</span><span>${fmtDate(new Date())}</span><span>${page === "explore" ? "Second edition · The analysis" : "First edition · The front page"}</span></div>
      <p class="mh-note">An unofficial broadsheet. Not a real newspaper, and not affiliated with Imperial College London, Felix or @Ananth7e.</p>`;
  }
  function archive(el) {
    if (!el) return;
    el.innerHTML = `<h2 class="arch-h">From the archive</h2>
      <div class="arch-grid">
        <figure class="clip wide tilt-l"><span class="tape"></span>${imperialInstitute()}
          <figcaption><b>The Imperial Institute, South Kensington.</b> Opened by Queen Victoria in 1893. Only its central tower survives today.</figcaption></figure>
        <figure class="clip tall tilt-r"><span class="tape"></span>${queensTower()}
          <figcaption><b>The Queen's Tower,</b> 287 feet of brick and Portland stone, with a copper cupola.</figcaption></figure>
        <div class="clip text tilt-r2"><span class="tape"></span>
          <h3>A short history, in six lines</h3>
          <p><b>1887.</b> The foundation stone of the Imperial Institute is laid for Queen Victoria's Golden Jubilee.</p>
          <p><b>1893.</b> The Institute opens. Its central tower rises 287 feet over South Kensington.</p>
          <p><b>1907.</b> A royal charter unites the Royal College of Science, the Royal School of Mines and the City and Guilds College as Imperial College.</p>
          <p><b>1950s–60s.</b> The Institute is pulled down for the growing college. After a public campaign, the tower is spared and left standing alone.</p>
          <p><b>Today.</b> Its ten bells, the Alexandra Peal (a gift from Australia), still ring on royal anniversaries.</p>
          <p><b>2007.</b> In its centenary year, Imperial leaves the University of London.</p></div>
        <figure class="clip mid tilt-l2"><span class="tape"></span>${rsmArch()}
          <figcaption><b>The Royal School of Mines,</b> Prince Consort Road, one of the three founding colleges.</figcaption></figure>
      </div>
      <p class="arch-note">Engravings drawn for this page as original line art. They are not historical prints.</p>`;
  }
  window.Gazette = { masthead, archive };
})();
