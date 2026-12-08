/* One navigation bar for every page of the site. Each page has
   <nav class="top" id="nav" data-current="..."></nav> and loads this script; links are relative to the site root. */
(function () {
  "use strict";
  const PAGES = [
    ["home", "", "Home"],
    ["universities", "universities/", "UK universities"],
    ["number-one", "universities/number-one.html", "Make it #1"],
    ["eu", "eu/", "EU universities"],
    ["us", "us/", "US universities"],
    ["world", "world/", "World #1"],
    ["imperial", "imperial/", "Imperial"],
    ["imperial-explore", "imperial/explore.html", "Imperial explorer"],
    ["oxford", "oxford/", "Oxford"],
    ["cambridge", "cambridge/", "Cambridge"],
    ["london", "london/", "University of London"],
  ];
  // pages that exist on the live site; a page can override with window.SITE_PAGES
  const LIVE = ["home", "universities", "number-one", "eu", "us", "world", "imperial", "imperial-explore", "oxford", "cambridge", "london"];
  function render() {
    const nav = document.getElementById("nav");
    if (!nav) return;
    const base = nav.dataset.base || "";
    const cur = nav.dataset.current;
    const have = window.SITE_PAGES || LIVE;
    nav.innerHTML = PAGES.filter(p => have.includes(p[0])).map(([key, href, label]) =>
      `<a href="${base}${href}"${key === cur ? ' aria-current="page"' : ""}>${label}</a>`).join("") +
      `<a href="https://github.com/sthsci/cooked-whatif">GitHub</a>`;
  }
  window.SiteNav = { render, PAGES };
  if (document.readyState !== "loading") render(); else document.addEventListener("DOMContentLoaded", render);
})();
