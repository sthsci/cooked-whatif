/* FigureKit: site look (Gazette / Modern), figure style settings, the style panel,
   and export of any chart as PNG, SVG or PDF.
   Load in <head> so the look is applied before the first paint. */
(function () {
  "use strict";
  const STYLE_KEY = "cw-figstyle-v1";  // one shared look (modern) for every page of the site
  const store = {
    get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode: settings just won't persist */ } },
  };
  const DEFAULTS = {
    typeface: "theme", textScale: 1, markScale: 1, markOpacity: 1, outline: true,
    labels: "auto", fullNames: false, grid: true, guides: true, texture: true, colours: "theme",
    aspect: "auto", title: "", subtitle: "", incTitle: true, incLegend: true, incSource: true,
    background: "theme", format: "png", pngScale: 3,
  };
  const look = "modern";
  // per-site wording for exported figures
  const SITE = { brand: "THE QUEEN'S TOWER GAZETTE", source: "Data: Microsoft Research, Working with AI (v1.1); ONS ASHE 2026; Imperial College London course finder. After “How cooked is your job?” by @Ananth7e. sthsci.github.io/imperial-cooked-whatif" };
  let style = Object.assign({}, DEFAULTS, store.get(STYLE_KEY) || {});
  const subs = new Set();
  const emit = () => subs.forEach(f => { try { f(style, look); } catch (e) { console.error(e); } });

  const FONTS = {
    serif: '"Old Standard TT", "Libre Caslon Text", Georgia, "Times New Roman", serif',
    sans: 'ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, "Helvetica Neue", Arial, sans-serif',
    typewriter: '"Special Elite", "Courier Prime", "Courier New", monospace',
    headline: '"Playfair Display", "Old Standard TT", Georgia, serif',
  };
  const DISPLAY = '"Iowan Old Style", "Palatino Linotype", Palatino, "Book Antiqua", "Noto Serif", Georgia, serif';  // the site's own headline type
  const chartFont = () => FONTS[style.typeface === "theme" ? (look === "gazette" ? "serif" : "sans") : style.typeface];
  const titleFont = () => look === "gazette" && style.typeface === "theme" ? FONTS.headline : chartFont();

  function applyRoot() {
    const r = document.documentElement;
    r.dataset.look = look;
    r.style.setProperty("--fig-font", chartFont());
  }
  applyRoot();

  function setLook() { /* single look on this site */ }
  function setStyle(patch) { Object.assign(style, patch); store.set(STYLE_KEY, style); applyRoot(); syncPanels(); emit(); }
  function resetStyle() { style = Object.assign({}, DEFAULTS); store.set(STYLE_KEY, style); applyRoot(); syncPanels(); emit(); }

  // ---------------------------------------------------------------- helpers charts use
  const fs = n => n * style.textScale;
  const mono = () => style.colours === "mono";
  const css = name => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  const resolveVars = v => v.replace(/var\((--[\w-]+)(?:,\s*([^)]+))?\)/g, (m, n, fb) => css(n) || (fb || "").trim() || m);
  // is the page dark? from how bright its background is, whatever the exact colour
  const dark = () => { const m = css("--bg").match(/^#(..)(..)(..)$/); return !!m && [1, 2, 3].reduce((a, k) => a + parseInt(m[k], 16) * [.3, .59, .11][k - 1], 0) < 110; };
  // a label inside a sentence: small first letter, except for names and abbreviations
  const lower = s => s.replace(/^(?!Erasmus|Bonsai|Wikipedia|Pell|Leiden|Carnegie|World|PCA|UMAP)[A-Z](?=[a-z-])/, m => m.toLowerCase());
  // The mark of a category by its number in the legend, as an SVG path of the given area: a d3 symbol, in accessible mode one of the nine shapes
  // of assets/paint.js. There a hollow mark, and a tenth category or later, has a hole in the middle (fill rule "evenodd").
  const access = () => !!window.Paint && Paint.on;
  const SYMBOLS = ["circle", "square", "triangle", "diamond", "cross", "star", "wye", "circle"];
  const glyph = (i, area, hollow) => {
    if (!access()) { const sym = a => window.d3 ? d3.symbol(d3["symbol" + SYMBOLS[i % 8].replace(/^./, c => c.toUpperCase())], a)() : ""; return sym(area) + (i > 7 ? sym(area * 0.15) : ""); }  // there are eight shapes: from the ninth category on they come back with a hole
    const r = Math.sqrt(area / Math.PI);
    return Paint.path(i, r, true) + (hollow || i > 8 ? Paint.path(i, r * 0.5, true) : "");
  };
  // the same as a small picture for legends, chips and cards
  const icon = (i, colour, hollow) => access()
    ? `<svg class="mk" width="14" height="14" viewBox="-7 -7 14 14" aria-hidden="true"><path d="${glyph(i, 44, hollow)}" fill="${colour}" fill-rule="evenodd" stroke="var(--ink)" stroke-width=".9"/></svg>`
    : `<svg width="12" height="12" viewBox="-6 -6 12 12" aria-hidden="true"><path d="${glyph(i, hollow ? 34 : 46)}" fill-rule="evenodd" fill="${hollow ? "none" : colour}"${hollow ? ` stroke="${colour}" stroke-width="1.6"` : ""}/></svg>`;
  // names on a chart, the most important first: one that runs into an earlier one moves up or down, by the smallest step that frees it
  const apart = texts => {
    const boxes = [];
    texts.forEach(t => {
      const b = t.getBBox(), y = +t.getAttribute("y"), h = b.height * 0.9;
      const free = [0, -1, 1, -2, 2, -3, 3, -4, 4].map(k => k * h * 0.55).find(d => !boxes.some(q => b.x < q.x + q.width + 3 && q.x < b.x + b.width + 3 && b.y + d < q.y + h && q.y < b.y + d + h)) || 0;
      if (free) t.setAttribute("y", y + free);
      boxes.push({ x: b.x, y: b.y + free, width: b.width });
    });
  };
  const aspectRatio = () => ({ auto: null, "4:3": 4 / 3, "3:2": 1.5, "16:9": 16 / 9, "1:1": 1, a4: Math.SQRT2, "4:5": 0.8 })[style.aspect] || null;

  // ---------------------------------------------------------------- look switch (in the nav)
  function mountLookSwitch(nav) {
    return;  // no look switch on this site
    if (!nav) return;
    const box = document.createElement("span");
    box.className = "lookswitch";
    box.innerHTML = `<span>Look:</span><button type="button" data-look="gazette">Gazette</button><button type="button" data-look="modern">Modern</button>`;
    box.querySelectorAll("button").forEach(b => b.onclick = () => setLook(b.dataset.look));
    nav.appendChild(box);
    syncPanels();
  }

  // ---------------------------------------------------------------- the style & export panel
  const panels = [];
  function mountPanel(el, opts) {
    const o = Object.assign({ figures: [] }, opts);
    el.classList.add("figpanel");
    el.innerHTML = `
      <summary><span class="fp-ico" aria-hidden="true">✎</span> Figure style &amp; export <span class="fp-hint">PNG · SVG · PDF</span></summary>
      <div class="fp-grid">
        <fieldset><legend>Text</legend>
          <label>Typeface <select data-k="typeface"><option value="theme">Match the look</option><option value="serif">Newspaper serif</option><option value="sans">Clean sans</option><option value="typewriter">Typewriter</option></select></label>
          <label>Text size <span class="fp-val" data-v="textScale"></span><input type="range" min="0.7" max="1.8" step="0.05" data-k="textScale"></label>
          <label>Labels <select data-k="labels"><option value="none">None</option><option value="few">A few</option><option value="auto">As many as fit</option><option value="many">Many (allow crowding)</option></select></label>
          <label class="cb"><input type="checkbox" data-k="fullNames"> Full programme names</label>
        </fieldset>
        <fieldset><legend>Marks</legend>
          <label>Size <span class="fp-val" data-v="markScale"></span><input type="range" min="0.5" max="2.5" step="0.05" data-k="markScale"></label>
          <label>Opacity <span class="fp-val" data-v="markOpacity"></span><input type="range" min="0.25" max="1" step="0.05" data-k="markOpacity"></label>
          <label>Colours <select data-k="colours"><option value="theme">Colour</option><option value="mono">Black &amp; white (shapes only)</option></select></label>
          <label class="cb"><input type="checkbox" data-k="outline"> Outline each mark</label>
        </fieldset>
        <fieldset><legend>Canvas</legend>
          <label>Shape <select data-k="aspect"><option value="auto">Fit the screen</option><option value="4:3">4 : 3</option><option value="3:2">3 : 2</option><option value="16:9">16 : 9 (slides)</option><option value="1:1">1 : 1 (square)</option><option value="4:5">4 : 5 (portrait)</option><option value="a4">A4 landscape</option></select></label>
          <label>Background <select data-k="background"><option value="theme">Match the look</option><option value="white">White</option><option value="transparent">Transparent (PNG, SVG)</option></select></label>
          <label class="cb"><input type="checkbox" data-k="grid"> Gridlines</label>
          <label class="cb"><input type="checkbox" data-k="guides"> Reference lines and notes</label>
          <label class="cb"><input type="checkbox" data-k="texture"> Paper and dot texture</label>
        </fieldset>
        <fieldset class="fp-export"><legend>Export</legend>
          <label>Title <input type="text" data-k="title" placeholder="Automatic"></label>
          <label>Subtitle <input type="text" data-k="subtitle" placeholder="Automatic"></label>
          <div class="fp-row"><label class="cb"><input type="checkbox" data-k="incTitle"> Title</label><label class="cb"><input type="checkbox" data-k="incLegend"> Legend</label><label class="cb"><input type="checkbox" data-k="incSource"> Source line</label></div>
          <div class="fp-row">
            <label>Format <select data-k="format"><option value="png">PNG image</option><option value="svg">SVG (vector, editable)</option><option value="pdf">PDF (print quality)</option></select></label>
            <label>Resolution <select data-k="pngScale"><option value="1">1× screen</option><option value="2">2×</option><option value="3">3× (300 dpi-ish)</option><option value="4">4×</option></select></label>
          </div>
          <label>Figure <select class="fp-fig"></select></label>
          <div class="fp-row fp-btns"><button type="button" class="fp-go">Download</button><button type="button" class="fp-copy">Copy image</button><button type="button" class="fp-reset">Reset style</button></div>
          <p class="fp-msg" role="status"></p>
        </fieldset>
      </div>`;
    const figSel = el.querySelector(".fp-fig");
    const setFigures = list => { o.figures = list; figSel.innerHTML = list.map((f, i) => `<option value="${i}">${f.label}</option>`).join(""); };
    setFigures(o.figures);
    el.querySelectorAll("[data-k]").forEach(inp => {
      const k = inp.dataset.k;
      const ev = inp.type === "text" ? "input" : "change";
      inp.addEventListener(inp.type === "range" ? "input" : ev, () => {
        let v = inp.type === "checkbox" ? inp.checked : inp.value;
        if (inp.type === "range" || k === "pngScale") v = +v;
        setStyle({ [k]: v });
      });
    });
    const msg = el.querySelector(".fp-msg");
    const say = t => { msg.textContent = t; };
    el.querySelector(".fp-reset").onclick = () => { resetStyle(); say("Style reset."); };
    el.querySelector(".fp-go").onclick = async () => {
      const f = o.figures[+figSel.value || 0]; if (!f) return;
      say("Preparing…");
      try { const name = await take(f.get, fig => exportFigure(fig, style.format)); say(`Saved ${name}`); }
      catch (e) { console.error(e); say("Export failed: " + e.message); }
    };
    el.querySelector(".fp-copy").onclick = async () => {
      const f = o.figures[+figSel.value || 0]; if (!f) return;
      try {
        const blob = await take(f.get, renderPNG);
        await navigator.clipboard.write([new ClipboardItem({ "image/png": blob })]);
        say("Copied as PNG.");
      } catch (e) { say("Copy isn't available here. Use Download instead."); }
    };
    const p = { el, setFigures, figure: i => o.figures[i].get(), refreshPlaceholders: () => {
      el.querySelector('[data-k="title"]').placeholder = (o.autoTitle && o.autoTitle()) || "Automatic";
      el.querySelector('[data-k="subtitle"]').placeholder = (o.autoSubtitle && o.autoSubtitle()) || "Automatic";
    } };
    panels.push(p);
    syncPanels();
    return p;
  }
  function syncPanels() {
    document.querySelectorAll(".lookswitch button").forEach(b => b.setAttribute("aria-pressed", b.dataset.look === look));
    panels.forEach(({ el, refreshPlaceholders }) => {
      el.querySelectorAll("[data-k]").forEach(inp => {
        const v = style[inp.dataset.k];
        if (inp.type === "checkbox") inp.checked = !!v; else if (document.activeElement !== inp) inp.value = v;
      });
      el.querySelectorAll("[data-v]").forEach(s => { s.textContent = Math.round(style[s.dataset.v] * 100) + "%"; });
      el.querySelector('[data-k="pngScale"]').closest("label").style.display = style.format === "svg" ? "none" : "";
      refreshPlaceholders();
    });
  }

  // ---------------------------------------------------------------- export
  // fig = { chart: SVGElement | {svg: string}, width, height, legend: [groups], title, subtitle, source, name }
  //   legend group: { title, items: [{ shape, color, label, hollow }] }, shape being a number as in glyph() or a name in SYMBOLS, or { title, ramp: [colours], min, max }
  // On a white page the figure needs the light colours, so in dark mode the page turns light while the figure is taken.
  async function take(get, use) {
    const r = document.documentElement, was = r.dataset.theme, flip = style.background === "white" && dark();
    if (flip) { r.dataset.theme = "light"; emit(); }
    try { if (window.SiteNav && window.SiteNav.fitLabels) window.SiteNav.fitLabels(); return await use(get()); }
    finally { if (flip) { if (was) r.dataset.theme = was; else delete r.dataset.theme; emit(); } }
  }

  let fontCSSPromise = null;
  function embeddedFonts() {
    if (fontCSSPromise) return fontCSSPromise;
    const url = "https://fonts.googleapis.com/css2?family=Old+Standard+TT:ital,wght@0,400;0,700;1,400&family=Playfair+Display:wght@700;900&family=Special+Elite&display=swap";
    fontCSSPromise = fetch(url).then(r => r.text()).then(async cssText => {
      const blocks = cssText.split("@font-face").slice(1).map(b => "@font-face" + b);
      const keep = blocks.filter((b, i) => /\/\*\s*latin\s*\*\//.test(cssText.split("@font-face")[i]));
      const out = [];
      for (const b of (keep.length ? keep : blocks)) {
        const m = b.match(/url\((https:[^)]+)\)/);
        if (!m) continue;
        const buf = await fetch(m[1]).then(r => r.arrayBuffer());
        let bin = ""; const bytes = new Uint8Array(buf);
        for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
        out.push(b.replace(m[1], "data:font/woff2;base64," + btoa(bin)).replace(/\}\s*$/, "}"));
      }
      return out.join("\n");
    }).catch(() => "");
    return fontCSSPromise;
  }

  function serialiseChart(chart) {
    if (chart.svg) return chart.svg;  // already a self-contained string (e.g. the 3D view)
    const clone = chart.cloneNode(true);
    const all = [clone, ...clone.querySelectorAll("*")];
    const origs = [chart, ...chart.querySelectorAll("*")];
    all.forEach((c, i) => {
      const o = origs[i];
      if (c.tagName === "desc" || c.tagName === "title") { c.remove(); return; }
      for (const a of Array.from(c.attributes)) if (a.value.includes("var(")) c.setAttribute(a.name, resolveVars(a.value));
      if (o && (o.tagName === "text" || o.tagName === "tspan")) {
        const cs = getComputedStyle(o);
        c.setAttribute("font-family", cs.fontFamily);
        if (!c.getAttribute("font-size")) c.setAttribute("font-size", cs.fontSize);
      }
    });
    ["hidden", "style", "class", "role", "aria-labelledby", "id", "width", "height"].forEach(a => clone.removeAttribute(a));
    return clone.innerHTML;
  }

  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const measureCtx = document.createElement("canvas").getContext("2d");
  const textW = (t, font) => { measureCtx.font = font; return measureCtx.measureText(t).width; };
  function wrap(text, font, maxW) {
    const words = String(text).split(/\s+/), lines = []; let cur = "";
    for (const w of words) { const t = cur ? cur + " " + w : w; if (textW(t, font) > maxW && cur) { lines.push(cur); cur = w; } else cur = t; }
    if (cur) lines.push(cur);
    return lines;
  }

  async function composeSVG(fig) {
    const W = Math.round(fig.width), H = Math.round(fig.height);
    const ts = style.textScale, gaz = look === "gazette";
    const ink = css("--ink") || "#111", ink2 = css("--ink-2") || "#555", ink3 = css("--ink-3") || "#888";
    const bgTheme = css("--bg") || "#fff";
    const bg = style.background === "white" ? "#ffffff" : style.background === "transparent" ? null : bgTheme;
    const pad = Math.round(22 * Math.min(1.4, ts));
    const tf = titleFont(), cf = chartFont();
    const title = style.title || fig.title || "", subtitle = style.subtitle || fig.subtitle || "";
    const parts = []; let y = pad;
    if (style.incTitle && (title || subtitle)) {
      if (gaz) {
        parts.push(`<text x="${pad}" y="${y + 10 * ts}" font-family='${esc(cf)}' font-size="${10 * ts}" letter-spacing="2.2" fill="${ink2}">${esc(SITE.brand)} · ${esc((fig.kicker || "FIGURE").toUpperCase())}</text>`);
        y += 16 * ts + 2;
        parts.push(`<line x1="${pad}" x2="${W + pad}" y1="${y}" y2="${y}" stroke="${ink}" stroke-width="2.2"/><line x1="${pad}" x2="${W + pad}" y1="${y + 3.5}" y2="${y + 3.5}" stroke="${ink}" stroke-width="0.7"/>`);
        y += 10;
      }
      if (title) {
        const size = (gaz ? 28 : 22) * ts, font = `${gaz ? 900 : 700} ${size}px ${tf}`;
        wrap(title, font, W).forEach(line => { y += size * 1.08; parts.push(`<text x="${pad}" y="${y}" font-family='${esc(tf)}' font-size="${size}" font-weight="${gaz ? 900 : 700}" fill="${ink}">${esc(line)}</text>`); });
        y += 6 * ts;
      }
      if (subtitle) {
        const size = 14 * ts, font = `italic ${size}px ${cf}`;
        wrap(subtitle, font, W).forEach(line => { y += size * 1.3; parts.push(`<text x="${pad}" y="${y}" font-family='${esc(cf)}' font-size="${size}" font-style="italic" fill="${ink2}">${esc(line)}</text>`); });
      }
      y += 12 * ts;
    }
    const chartY = y;
    parts.push(`<svg x="${pad}" y="${chartY}" width="${W}" height="${H}" viewBox="${fig.viewBox || `0 0 ${W} ${H}`}" overflow="hidden">${serialiseChart(fig.chart)}</svg>`);
    y += H + 10 * ts;
    if (style.incLegend && fig.legend && fig.legend.length) {
      const size = 12 * ts, font = `${size}px ${cf}`, row = size * 1.9;
      let x = pad; y += size;
      const nl = () => { x = pad; y += row; };
      fig.legend.forEach(g => {
        const tw = textW(g.title.toUpperCase(), `${size * 0.85}px ${cf}`) + g.title.length + 10;
        if (x + tw > W + pad - 60) nl();
        parts.push(`<text x="${x}" y="${y}" font-family='${esc(cf)}' font-size="${size * 0.85}" letter-spacing="1" fill="${ink3}">${esc(g.title.toUpperCase())}</text>`);
        x += tw;
        if (g.ramp) {
          const rw = 150 * ts, minW = textW(g.min, font) + 6;
          if (x + minW + rw + textW(g.max, font) + 30 > W + pad) nl();
          parts.push(`<text x="${x}" y="${y}" font-family='${esc(cf)}' font-size="${size}" fill="${ink2}">${esc(g.min)}</text>`); x += minW;
          const gid = "lg" + Math.random().toString(36).slice(2, 8);
          parts.push(`<defs><linearGradient id="${gid}">${g.ramp.map((c, i) => `<stop offset="${i / (g.ramp.length - 1)}" stop-color="${c}"/>`).join("")}</linearGradient></defs><rect x="${x}" y="${y - size * 0.8}" width="${rw}" height="${size * 0.85}" rx="2" fill="url(#${gid})"/>`);
          x += rw + 6;
          parts.push(`<text x="${x}" y="${y}" font-family='${esc(cf)}' font-size="${size}" fill="${ink2}">${esc(g.max)}</text>`); x += textW(g.max, font) + 24;
        } else {
          g.items.forEach(it => {
            const iw = 16 + textW(it.label, font) + 18;
            if (x + iw > W + pad) nl();
            const no = typeof it.shape === "number" ? it.shape : Math.max(0, SYMBOLS.indexOf(it.shape));
            parts.push(`<path transform="translate(${x + 6},${y - size * 0.35})" d="${glyph(no, 60 * ts, it.hollow)}" fill="${it.hollow && !access() ? "none" : it.color}" fill-rule="evenodd"${it.hollow && !access() ? ` stroke="${it.color}" stroke-width="1.6"` : access() && it.color !== ink ? ` stroke="${ink}" stroke-width="0.9"` : ""}/>`);
            parts.push(`<text x="${x + 16}" y="${y}" font-family='${esc(cf)}' font-size="${size}" fill="${ink2}">${esc(it.label)}</text>`);
            x += iw;
          });
          x += 12;
        }
      });
      y += 8 * ts;
    }
    if (style.incSource) {
      const size = 10.5 * ts, font = `${size}px ${cf}`;
      const src = fig.source || SITE.source;
      y += 4;
      if (gaz) { parts.push(`<line x1="${pad}" x2="${W + pad}" y1="${y}" y2="${y}" stroke="${ink}" stroke-width="0.7"/>`); y += 2; }
      // the site's mark and name at the right, level with the sources
      const M = window.SiteNav && window.SiteNav.MARK, name = "High-Dimensional Universities", ms = 13 * ts, mh = 30 * ts, mw = mh * 119 / 104, nw = M ? textW(name, `700 ${ms}px ${DISPLAY}`) : 0, own = M && W > 460 ? mw + 9 * ts + nw : 0, y1 = y;
      if (own) {
        const x = pad + W - own;
        parts.push(`<svg x="${x}" y="${y + 5 * ts}" width="${mw}" height="${mh}" viewBox="-13 -3 119 104">${resolveVars(M.replace(/^<svg[^>]*>|<\/svg>$/g, ""))}</svg>`,
          `<text x="${x + mw + 9 * ts}" y="${y + 5 * ts + mh * .62}" font-family='${esc(DISPLAY)}' font-size="${ms}" font-weight="700" fill="${ink2}">${esc(name)}</text>`);
      }
      wrap(src, font, W - (own ? own + 28 * ts : 0)).forEach(line => { y += size * 1.45; parts.push(`<text x="${pad}" y="${y}" font-family='${esc(cf)}' font-size="${size}" fill="${ink3}">${esc(line)}</text>`); });
      if (own) y = Math.max(y, y1 + 7 * ts + mh);
    }
    y += pad;
    const TW = W + 2 * pad, TH = Math.ceil(y);
    const fonts = await embeddedFonts();
    let bgEl = "";
    if (bg) {
      // flat paper colour: a noise grain would make PNGs ten times larger for little gain
      bgEl = `<rect width="${TW}" height="${TH}" fill="${bg}"/>`;
    }
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${TW}" height="${TH}" viewBox="0 0 ${TW} ${TH}">` +
      (fonts ? `<defs><style>${fonts}</style></defs>` : "") + bgEl + parts.join("") + `</svg>`;
    return { svg, width: TW, height: TH };
  }

  async function rasterise(fig, scale, opaque) {
    const { svg, width, height } = await composeSVG(fig);
    const url = URL.createObjectURL(new Blob([svg], { type: "image/svg+xml;charset=utf-8" }));
    try {
      const img = new Image();
      img.src = url;
      await img.decode();
      await new Promise(r => setTimeout(r, 80));  // let embedded fonts settle before drawing
      const c = document.createElement("canvas");
      c.width = Math.round(width * scale); c.height = Math.round(height * scale);
      const g = c.getContext("2d");
      if (opaque) { g.fillStyle = "#ffffff"; g.fillRect(0, 0, c.width, c.height); }
      g.drawImage(img, 0, 0, c.width, c.height);
      return { canvas: c, width, height };
    } finally { URL.revokeObjectURL(url); }
  }
  async function renderPNG(fig) {
    const { canvas } = await rasterise(fig, style.pngScale || 2, false);
    return await new Promise((res, rej) => canvas.toBlob(b => b ? res(b) : rej(new Error("PNG encoding failed")), "image/png"));
  }
  // A one-image PDF written by hand: the figure as a high-resolution JPEG on a page of the figure's size.
  async function renderPDF(fig) {
    const scale = Math.max(2, style.pngScale || 3);
    const { canvas, width, height } = await rasterise(fig, scale, true);
    const jpg = await new Promise(res => canvas.toBlob(res, "image/jpeg", 0.94));
    const bytes = new Uint8Array(await jpg.arrayBuffer());
    const pw = (width * 0.75).toFixed(2), ph = (height * 0.75).toFixed(2);  // CSS px -> PDF points
    const enc = new TextEncoder();
    const chunks = [], offsets = []; let pos = 0;
    const push = b => { const u = typeof b === "string" ? enc.encode(b) : b; chunks.push(u); pos += u.length; };
    push("%PDF-1.4\n%\xE2\xE3\xCF\xD3\n");
    const obj = (n, body) => { offsets[n] = pos; push(`${n} 0 obj\n`); body(); push("\nendobj\n"); };
    obj(1, () => push("<< /Type /Catalog /Pages 2 0 R >>"));
    obj(2, () => push("<< /Type /Pages /Kids [3 0 R] /Count 1 >>"));
    obj(3, () => push(`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${pw} ${ph}] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>`));
    obj(4, () => { push(`<< /Type /XObject /Subtype /Image /Width ${canvas.width} /Height ${canvas.height} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${bytes.length} >>\nstream\n`); push(bytes); push("\nendstream"); });
    const content = `q ${pw} 0 0 ${ph} 0 0 cm /Im0 Do Q`;
    obj(5, () => push(`<< /Length ${content.length} >>\nstream\n${content}\nendstream`));
    obj(6, () => push(`<< /Producer (High-Dimensional Universities) /Title (${(style.title || fig.title || "Figure").replace(/[^\x20-\x7E]/g, "").replace(/[()\\]/g, "")}) >>`));
    const xref = pos;
    let x = `xref\n0 7\n0000000000 65535 f \n`;
    for (let i = 1; i <= 6; i++) x += String(offsets[i]).padStart(10, "0") + " 00000 n \n";
    push(x + `trailer\n<< /Size 7 /Root 1 0 R /Info 6 0 R >>\nstartxref\n${xref}\n%%EOF\n`);
    return new Blob(chunks, { type: "application/pdf" });
  }
  function download(blob, name) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }
  async function exportFigure(fig, format) {
    const base = (fig.name || "high-dimensional-universities").replace(/[^\w-]+/g, "-");
    let blob, name;
    if (format === "svg") { const { svg } = await composeSVG(fig); blob = new Blob([svg], { type: "image/svg+xml" }); name = base + ".svg"; }
    else if (format === "pdf") { blob = await renderPDF(fig); name = base + ".pdf"; }
    else { blob = await renderPNG(fig); name = base + ".png"; }
    download(blob, name);
    return name;
  }

  window.FigureKit = {
    get style() { return style; }, get look() { return look; },
    setStyle, setLook, resetStyle, onChange: f => subs.add(f), configure: o => Object.assign(SITE, o),
    fs, mono, chartFont, titleFont, aspectRatio, css, resolveVars, dark, lower, glyph, icon, apart,
    mountLookSwitch, mountPanel, exportFigure, composeSVG, renderPNG, renderPDF, panels,
  };
})();
