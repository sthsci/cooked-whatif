/* Save a chart: a small button on each chart that writes it out as a PNG or an SVG file.
   It works on any <svg> drawn by the page and on the world map's <canvas>. Nothing is sent anywhere:
   the file is made in the browser and handed to the download the browser already offers.
   The site uses only fonts that are already on the reader's machine, so the picture keeps its lettering. */
(function () {
  "use strict";
  const FONT = ["--font", "--display", "--mono"];
  const VARS = ["--ink", "--ink-2", "--ink-3", "--line", "--grid", "--card", "--bg", "--surface", "--navy", "--on-navy", "--chip", "--outcome"];

  function css(n, el) { return getComputedStyle(el || document.documentElement).getPropertyValue(n).trim(); }
  const stamp = () => (document.querySelector('meta[name="citation_title"]') || {}).content || document.title;

  function download(blob, name) {
    const u = URL.createObjectURL(blob), a = document.createElement("a");
    a.href = u; a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(u), 4000);
  }

  const PAINT = ["fill", "fill-opacity", "stroke", "stroke-width", "stroke-opacity", "stroke-dasharray", "stroke-linecap",
                 "opacity", "font-family", "font-size", "font-weight", "font-style", "letter-spacing", "text-anchor",
                 "dominant-baseline", "paint-order", "mix-blend-mode", "visibility", "display"];

  function dressed(svg, w, h) {                                            // a copy that stands on its own, away from the page's stylesheet
    const c = svg.cloneNode(true);
    c.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    c.setAttribute("width", w); c.setAttribute("height", h);
    if (!c.getAttribute("viewBox")) c.setAttribute("viewBox", `0 0 ${w} ${h}`);
    const from = [svg, ...svg.querySelectorAll("*")], to = [c, ...c.querySelectorAll("*")];
    for (let i = 0; i < from.length && i < to.length; i++) {                // the page's stylesheet does not travel, so each mark carries its own paint
      if (to[i].nodeName === "style") continue;
      const g = getComputedStyle(from[i]);
      let css = "";
      for (const k of PAINT) { const v = g.getPropertyValue(k); if (v && v !== "none" || k === "fill" || k === "stroke") css += `${k}:${v};`; }
      to[i].setAttribute("style", css);
    }
    to.forEach(e => { if (e.hasAttribute && e.hasAttribute("data-nosave")) e.remove(); });
    const bg = document.createElementNS("http://www.w3.org/2000/svg", "rect");
    bg.setAttribute("x", 0); bg.setAttribute("y", 0); bg.setAttribute("width", "100%"); bg.setAttribute("height", "100%");
    bg.setAttribute("fill", css("--card") || "#ffffff");
    c.insertBefore(bg, c.firstChild);
    return new XMLSerializer().serializeToString(c);
  }

  function foot(text) {                                                     // one line of credit under the picture
    return `<text x="10" y="${0}" font-size="11" fill="${css("--ink-3")}">${text}</text>`;
  }

  async function png(svg, w, h, name) {
    const text = dressed(svg, w, h), url = URL.createObjectURL(new Blob([text], { type: "image/svg+xml;charset=utf-8" }));
    const img = new Image();
    await new Promise((ok, no) => { img.onload = ok; img.onerror = no; img.src = url; });
    const k = 2, pad = 34, cv = document.createElement("canvas");
    cv.width = w * k; cv.height = (h + pad) * k;
    const g = cv.getContext("2d"); g.scale(k, k);
    g.fillStyle = css("--card"); g.fillRect(0, 0, w, h + pad);
    g.drawImage(img, 0, 0, w, h);
    g.fillStyle = css("--ink-3"); g.font = `11px ${css("--font")}`;
    g.fillText(stamp() + " · High-Dimensional Universities · sthsci.github.io/cooked-whatif", 8, h + 20);
    URL.revokeObjectURL(url);
    return new Promise(ok => cv.toBlob(b => { if (name) download(b, name + ".png"); ok(b); }, "image/png"));
  }

  function svgFile(svg, w, h, name) {
    download(new Blob([dressed(svg, w, h)], { type: "image/svg+xml;charset=utf-8" }), name + ".svg");
  }

  async function canvasPNG(cv, name) {
    const out = document.createElement("canvas"), pad = 30;
    out.width = cv.width; out.height = cv.height + pad * (cv.width / cv.clientWidth || 1);
    const g = out.getContext("2d"), k = cv.width / cv.clientWidth || 1;
    g.fillStyle = css("--card"); g.fillRect(0, 0, out.width, out.height);
    g.drawImage(cv, 0, 0);
    g.fillStyle = css("--ink-3"); g.font = `${11 * k}px ${css("--font")}`;
    g.fillText(stamp() + " · High-Dimensional Universities · sthsci.github.io/cooked-whatif", 8 * k, cv.height + 19 * k);
    await new Promise(ok => out.toBlob(b => { download(b, name + ".png"); ok(); }, "image/png"));
  }

  const slug = s => (s || "chart").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 60);

  function mount(el, name) {
    const box = el.closest(".plot, .mapwrap, .figwrap, figure") || el.parentElement;
    if (!box || box.querySelector(":scope > .savechart")) return;
    if (getComputedStyle(box).position === "static") box.style.position = "relative";
    const wrap = document.createElement("div");
    wrap.className = "savechart";
    wrap.innerHTML = '<button type="button" aria-expanded="false" title="Save this chart as a picture">Save</button>' +
      '<div class="menu" hidden><button type="button" data-f="png">As a PNG picture</button><button type="button" data-f="svg">As an SVG drawing</button></div>';
    const [btn, menu] = [wrap.firstChild, wrap.lastChild];
    btn.onclick = () => { const open = !menu.hidden; menu.hidden = open; btn.setAttribute("aria-expanded", String(!open)); };
    menu.onclick = async e => {
      const f = e.target.dataset && e.target.dataset.f; if (!f) return;
      menu.hidden = true; btn.setAttribute("aria-expanded", "false"); btn.disabled = true;
      try {
        const r = el.getBoundingClientRect(), w = Math.round(r.width), h = Math.round(r.height);
        if (el.tagName.toLowerCase() === "canvas") await canvasPNG(el, name);
        else if (f === "svg") svgFile(el, w, h, name);
        else await png(el, w, h, name);
      } catch (err) { btn.textContent = "Could not save"; setTimeout(() => (btn.textContent = "Save"), 2500); }
      btn.disabled = false;
    };
    document.addEventListener("click", e => { if (!wrap.contains(e.target)) { menu.hidden = true; btn.setAttribute("aria-expanded", "false"); } });
    box.appendChild(wrap);
  }

  function start() {
    const title = slug(document.title.split(":")[0]);
    let n = 0;
    document.querySelectorAll("svg.c, svg#plot, .plot > svg, canvas#map").forEach(el => {
      if (el.closest(".site-head, footer, .savechart")) return;
      const r = el.getBoundingClientRect();
      if (r.width < 220 || r.height < 140) return;                          // icons and small marks are not charts
      mount(el, title + (++n > 1 ? "-" + n : ""));
    });
  }
  function watch() {                                                        // charts that are drawn later, or only once scrolled to, get a button too
    [400, 1200, 3000].forEach(t => setTimeout(start, t));
    if (window.IntersectionObserver) {
      const io = new IntersectionObserver(e => { if (e.some(x => x.isIntersecting)) start(); }, { rootMargin: "200px" });
      document.querySelectorAll(".plot, .mapwrap, figure").forEach(b => io.observe(b));
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", watch);
  else watch();
  window.SaveChart = { mount, png, svgFile, canvasPNG };
})();
