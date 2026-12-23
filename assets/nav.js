/* One navigation bar for every page of the site. Each page has
   <nav class="top" id="nav" data-current="..."></nav> and loads this script; links are relative to the site root.
   Every regional edition, the UK's included, sits under one "Regions" menu, with the UK programme pages after them. */
(function () {
  "use strict";
  const PAGES = [
    ["home", "", "Home"],
    ["universities", "universities/", "UK universities"],
    ["number-one", "universities/number-one.html", "Make it #1"],
    ["eu", "eu/", "EU universities"],
    ["us", "us/", "US universities"],
    ["world", "world/", "World #1"], ["atlas", "world/atlas.html", "All universities on one map"],
    ["canada", "canada/", "Canada"],
    ["anz", "anz/", "Australia & New Zealand"],
    ["east-asia", "east-asia/", "East Asia"],
    ["south-asia", "south-asia/", "South & Southeast Asia"],
    ["middle-east", "middle-east/", "Middle East"],
    ["research", "research/", "Research powerhouses"],
    ["students", "students/", "Students by subject"], ["cs", "students/cs/", "Computer science"], ["eee", "students/eee/", "Electrical & electronic engineering"],
    ["retractions", "retractions/", "Retractions"],
    ["careers", "careers/", "Career paths"],
    ["imperial", "imperial/", "Imperial"],
    ["imperial-explore", "imperial/explore.html", "Imperial explorer"],
    ["oxford", "oxford/", "Oxford"],
    ["cambridge", "cambridge/", "Cambridge"],
    ["london", "london/", "University of London"],
    ["visitors", "visitors/", "Visitors"],
  ];
  // Visits are counted with GoatCounter (goatcounter.com): no cookies, and it stores neither IP addresses nor browser
  // strings. Only on the live site, under each page's path; the visitors page reads the public counts back.
  // Empty: no counting, and no Visitors link.
  const GOATCOUNTER = "";  // the site's GoatCounter code: "abc" for abc.goatcounter.com
  // The strip under the bar on every page: when the site was last updated, and a button that asks for an update.
  // CHANGE THIS DATE WITH EVERY UPDATE: it is what the pages show, and the count of requests starts again from it.
  const UPDATED = "2026-12-23";
  // Presses are counted by Abacus (abacus.jasoncameron.dev), a free counter: one number per date, no sign-in, no names, no cookies.
  // Anywhere but on the live site the button uses a separate test number.
  const ASKS = `https://abacus.jasoncameron.dev/%/cooked-whatif${location.hostname === "sthsci.github.io" ? "" : "-test"}/update-${UPDATED}`;
  // The University of London is a federation, not one university: its entry opens into its member institutions,
  // each a view of the London page filtered to that member (london/#m=slug)
  const LONDON = [["ucl", "UCL"], ["kcl", "King's College London"], ["lse", "LSE"], ["qmul", "Queen Mary"],
    ["city-st-georges", "City St George's"], ["st-georges", "St George's"], ["royal-holloway", "Royal Holloway"],
    ["goldsmiths", "Goldsmiths"], ["birkbeck", "Birkbeck"], ["soas", "SOAS"], ["rvc", "Royal Veterinary College"],
    ["central", "Royal Central School of Speech and Drama"]];
  // the bar, in order: a page key, or a menu of page keys (a string entry inside a menu is a small heading,
  // an object an entry that expands into its own list)
  const BAR = [
    "home",
    { key: "regions", label: "Regions", items: [
      ["atlas", "All regions on one map"],
      "One region",
      "universities", ["eu", "EU universities"], ["us", "US universities"], "canada", "anz", "east-asia", "south-asia", "middle-east",
      "UK programmes by university",
      "imperial", "imperial-explore", "oxford", "cambridge",
      { key: "london", label: "University of London", hint: `${LONDON.length} members`, all: "All members", members: LONDON },
      "Beyond universities", "research"] },
    "number-one", "world",
    { key: "by-subject", label: "Students", items: [["students", "All subjects"], "One subject", "cs", "eee"] },
    "retractions", "careers", "visitors",
  ];
  // pages that exist on the live site (a menu lists only these); a page can override with window.SITE_PAGES
  const LIVE = ["home", "universities", "number-one", "eu", "us", "canada", "anz", "east-asia", "south-asia", "middle-east", "research", "students", "cs", "eee", "retractions", "careers", "world", "atlas", "imperial", "imperial-explore", "oxford", "cambridge", "london",
    ...(GOATCOUNTER ? ["visitors"] : [])];
  const BY = Object.fromEntries(PAGES.map(([key, href, label]) => [key, { href, label }]));

  const CSS = `
nav.top { flex-wrap: wrap; row-gap: 6px; }
nav.top .navmenu { position: relative; display: inline-flex; }
nav.top .navmenu > button { font: inherit; color: var(--ink-2); background: none; border: 0; padding: 0; cursor: pointer; display: inline-flex; align-items: center; gap: 4px; }
nav.top .navmenu > button::after { content: ""; width: 0; height: 0; border: 4px solid transparent; border-top: 5px solid currentColor; border-bottom: 0; margin-top: 1px; opacity: .7; transition: transform .15s; }
nav.top .navmenu.open > button::after { transform: rotate(180deg); }
nav.top .navmenu > button:hover, nav.top .navmenu.open > button { color: var(--ink); }
nav.top .navmenu > button.current { color: var(--ink); font-weight: 650; border-bottom: 2px solid var(--ink); }
nav.top .navmenu .menu { display: none; position: absolute; top: calc(100% + 6px); left: -12px; z-index: 50; min-width: 230px; max-height: calc(100vh - 70px); overflow-y: auto; padding: 6px; background: var(--card); border: 1px solid var(--line); border-radius: 10px; box-shadow: var(--shadow); }
nav.top .navmenu .menu::before { content: ""; position: absolute; left: 0; right: 0; top: -8px; height: 8px; }
nav.top .navmenu.open .menu { display: block; }
nav.top .navmenu .menu a { display: block; padding: 6px 10px; border-radius: 6px; border: 0; white-space: nowrap; color: var(--ink-2); }
nav.top .navmenu .menu a:hover, nav.top .navmenu .menu a:focus-visible { background: var(--chip); color: var(--ink); outline: none; }
nav.top .navmenu .menu a[aria-current] { color: var(--ink); font-weight: 650; border: 0; background: var(--chip); }
nav.top .navmenu .menu .sub { padding: 8px 10px 3px; margin-top: 4px; border-top: 1px solid var(--line); font-size: 10.5px; letter-spacing: .08em; text-transform: uppercase; color: var(--ink-3); white-space: nowrap; }
nav.top .navmenu .menu .sub ~ a, nav.top .navmenu .menu .subtoggle { padding-left: 16px; }
nav.top .navmenu .menu .subtoggle { display: flex; align-items: center; gap: 6px; width: 100%; padding-top: 6px; padding-bottom: 6px; padding-right: 10px; border: 0; border-radius: 6px; background: none; font: inherit; color: var(--ink-2); text-align: left; cursor: pointer; white-space: nowrap; }
nav.top .navmenu .menu .subtoggle::before { content: ""; border: 4px solid transparent; border-left: 5px solid currentColor; border-right: 0; opacity: .7; transition: transform .15s; }
nav.top .navmenu .menu .subtoggle[aria-expanded="true"]::before { transform: rotate(90deg); }
nav.top .navmenu .menu .subtoggle:hover, nav.top .navmenu .menu .subtoggle:focus-visible { background: var(--chip); color: var(--ink); outline: none; }
nav.top .navmenu .menu .subtoggle.current { color: var(--ink); font-weight: 650; }
nav.top .navmenu .menu .subtoggle .hint { margin-left: auto; padding-left: 10px; font-size: 11px; font-weight: 400; color: var(--ink-3); }
nav.top .navmenu .menu .subitems { margin: 0 0 4px 22px; padding-left: 6px; border-left: 1px solid var(--line); }
nav.top .navmenu .menu .subitems[hidden] { display: none; }
nav.top .navmenu .menu .subitems a { padding: 4px 10px; font-size: 12.5px; }
.updated { display: flex; flex-wrap: wrap; align-items: center; gap: 12px 22px; margin: 14px 0 4px; padding: 14px 18px; background: var(--card); color: var(--ink); border: 1px solid var(--line); border-left: 6px solid #1f66bd; border-radius: 12px; font-size: 14px; line-height: 1.35; }
.updated .when { flex: 1 1 230px; min-width: 0; }
.updated .when span { display: block; font-size: 12.5px; color: var(--ink-2); }
.updated .when b { display: block; font-size: 23px; line-height: 1.2; font-weight: 700; letter-spacing: -.01em; }
.updated .ask { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 16px; }
.updated .ask button { font-family: inherit; font-size: 16px; font-weight: 700; line-height: 1.2; color: #fff; background: #1f66bd; border: 0; border-radius: 10px; padding: 14px 22px; min-height: 50px; cursor: pointer; }
.updated .ask button:hover:not(:disabled) { background: #17529b; }
.updated .ask button:focus-visible { outline: 3px solid var(--ink); outline-offset: 2px; }
.updated .ask button:disabled { background: var(--chip); color: var(--ink); cursor: default; }
.updated .asked { max-width: 250px; font-size: 13px; color: var(--ink-2); }
.updated .asked b { color: var(--ink); font-size: 20px; font-variant-numeric: tabular-nums; }
.updated .asked a { color: var(--ink); }
@media (max-width: 560px) { .updated .ask, .updated .ask button { width: 100%; } .updated .asked { max-width: none; } }
@media print { .updated { display: none; } }
`;

  function render() {
    const nav = document.getElementById("nav");
    if (!nav) return;
    if (!document.getElementById("navmenu-css")) {
      const st = document.createElement("style"); st.id = "navmenu-css"; st.textContent = CSS; document.head.appendChild(st);
    }
    const base = nav.dataset.base || "";
    const cur = nav.dataset.current;
    const have = window.SITE_PAGES || LIVE;
    const link = (key, label, attrs = "") => `<a href="${base}${BY[key].href}"${key === cur ? ' aria-current="page"' : ""}${attrs}>${label || BY[key].label}</a>`;
    const member = (location.hash.match(/(?:^#|&)m=([^&]+)/) || [])[1] || "";
    // an entry that expands into its own list (the University of London's members); open on its own pages
    const expander = it => {
      const here = it.key === cur, at = (m, attrs = "") => here && member === m ? ' aria-current="page"' : "";
      return `<button type="button" class="subtoggle${here ? " current" : ""}" aria-expanded="${here}" aria-controls="navsub-${it.key}">${it.label}<span class="hint">${it.hint}</span></button>` +
        `<div class="subitems" id="navsub-${it.key}"${here ? "" : " hidden"}><a href="${base}${BY[it.key].href}"${at("")}>${it.all}</a>` +
        it.members.map(([m, name]) => `<a href="${base}${BY[it.key].href}#m=${m}"${at(m)}>${name}</a>`).join("") + `</div>`;
    };
    nav.innerHTML = BAR.map(entry => {
      if (typeof entry === "string") return have.includes(entry) ? link(entry) : "";
      const items = entry.items.map(it => typeof it === "string" && BY[it] ? [it, null] : it)
        .filter(it => typeof it === "string" || have.includes(Array.isArray(it) ? it[0] : it.key));
      const keys = items.filter(it => typeof it !== "string").map(it => Array.isArray(it) ? it[0] : it.key);
      if (!keys.length) return "";
      const id = `navmenu-${entry.key}`, here = keys.includes(cur);
      return `<span class="navmenu" data-menu="${entry.key}"><button type="button" aria-expanded="false" aria-controls="${id}"${here ? ' class="current"' : ""}>${entry.label}</button>` +
        `<span class="menu" id="${id}">${items.map(it => typeof it === "string" ? `<div class="sub">${it}</div>` : Array.isArray(it) ? link(it[0], it[1]) : expander(it)).join("")}</span></span>`;
    }).join("") + `<a href="https://github.com/sthsci/cooked-whatif">GitHub</a>`;
    nav.querySelectorAll(".navmenu").forEach(wire);
  }

  function wire(box) {
    const btn = box.querySelector(":scope > button");
    const links = () => [...box.querySelectorAll(".menu a, .menu .subtoggle")].filter(e => e.getClientRects().length);
    let shut = 0;
    const set = open => { clearTimeout(shut); box.classList.toggle("open", open); btn.setAttribute("aria-expanded", String(open)); };
    // with a mouse, hovering has already opened it, so a click keeps it open; touch and keyboard toggle
    btn.addEventListener("click", e => set(e.pointerType === "mouse" ? true : !box.classList.contains("open")));
    box.addEventListener("pointerenter", e => { if (e.pointerType === "mouse") set(true); });
    box.addEventListener("pointerleave", e => { if (e.pointerType === "mouse") { clearTimeout(shut); shut = setTimeout(() => set(false), 220); } });
    box.querySelectorAll(".subtoggle").forEach(t => t.addEventListener("click", () => {
      const open = t.getAttribute("aria-expanded") !== "true";
      t.setAttribute("aria-expanded", String(open)); document.getElementById(t.getAttribute("aria-controls")).hidden = !open;
    }));
    box.addEventListener("keydown", e => {
      if (e.key === "ArrowDown") set(true);
      const ls = links(), i = ls.indexOf(document.activeElement);
      if (e.key === "Escape") { set(false); btn.focus(); }
      else if (e.key === "ArrowDown") { e.preventDefault(); ls[Math.min(i + 1, ls.length - 1)].focus(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); if (i > 0) ls[i - 1].focus(); else { set(false); btn.focus(); } }
    });
    box.addEventListener("focusout", e => { if (e.relatedTarget && !box.contains(e.relatedTarget)) set(false); });
    box.close = () => set(false);
  }
  // a press anywhere else closes an open menu; a new #m= (a member picked on the London page) redraws the bar
  document.addEventListener("pointerdown", e => document.querySelectorAll("nav.top .navmenu.open").forEach(b => { if (!b.contains(e.target) && b.close) b.close(); }));
  window.addEventListener("hashchange", render);

  function updated() {
    const nav = document.getElementById("nav");
    if (!nav || document.getElementById("updated")) return;
    const day = new Date(UPDATED + "T12:00:00"), days = Math.max(0, Math.round((new Date().setHours(12, 0, 0, 0) - day) / 864e5));
    const ago = days === 0 ? "today" : days === 1 ? "yesterday" : days < 60 ? `${days} days ago` : `about ${Math.round(days / 30.4)} months ago`;
    const box = document.createElement("section");
    box.id = "updated"; box.className = "updated"; box.setAttribute("aria-label", "Last update of this site");
    box.innerHTML = `<div class="when"><span>This site was last updated</span><b><time datetime="${UPDATED}">${day.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" })}</time></b><span>${ago}</span></div>` +
      `<div class="ask"><button type="button">Ask for an update</button><div class="asked" role="status"></div></div>`;
    nav.insertAdjacentElement("afterend", box);
    const btn = box.querySelector("button"), out = box.querySelector(".asked"), KEY = "update-asked";
    let mine = false, n = null;
    try { mine = localStorage.getItem(KEY) === UPDATED; } catch (e) { /* storage is off: the button simply works again next time */ }
    const issue = "https://github.com/sthsci/cooked-whatif/issues/new?" + new URLSearchParams({ title: "Please update the site",
      body: `@sthsci, please update this page: ${location.origin}${location.pathname}\n\nWhat is out of date or missing:\n` });
    const show = failed => {
      btn.disabled = mine; btn.textContent = mine ? "\u2713 You asked for an update" : "Ask for an update";
      const tally = n === null ? "" : n === 0 ? "Nobody has asked since this update." : `<b>${n.toLocaleString("en-GB")}</b> ${n === 1 ? "request" : "requests"} since this update.`;
      out.innerHTML = (failed ? "The counter did not answer, so this was not counted. " : tally + " ") +
        (mine || failed ? `<a href="${issue}" target="_blank" rel="noopener">Say what needs updating</a> (GitHub)` : "");
    };
    const call = what => fetch(ASKS.replace("%", what), { referrerPolicy: "no-referrer", credentials: "omit", cache: "no-store" })
      .then(r => r.status === 404 ? { value: 0 } : r.ok ? r.json() : Promise.reject(r.status)).then(d => { n = Math.max(0, Number(d.value) || 0); });
    btn.addEventListener("click", () => {
      btn.disabled = true; btn.textContent = "Sending\u2026";
      call("hit").then(() => { mine = true; try { localStorage.setItem(KEY, UPDATED); } catch (e) { /* as above */ } show(); }, () => show(true));
    });
    show(); call("get").then(() => show(), () => {});
  }

  function count() {
    if (!GOATCOUNTER || location.hostname !== "sthsci.github.io" || document.getElementById("goatcounter-js")) return;
    const s = document.createElement("script");
    s.id = "goatcounter-js"; s.async = true; s.src = "https://gc.zgo.at/count.js";
    s.dataset.goatcounter = `https://${GOATCOUNTER}.goatcounter.com/count`;
    s.dataset.goatcounterSettings = JSON.stringify({ path: location.pathname || "/" });  // the hash is never sent
    document.head.appendChild(s);
  }
  count();

  window.SiteNav = { render, PAGES, LONDON, GOATCOUNTER, UPDATED };
  const start = () => { render(); updated(); };
  if (document.readyState !== "loading") start(); else document.addEventListener("DOMContentLoaded", start);
})();
