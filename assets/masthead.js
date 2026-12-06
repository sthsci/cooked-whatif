/* Masthead for the Gazette look: a fictional broadsheet with no university branding. */
(function () {
  "use strict";
  const fleuron = `<svg viewBox="0 0 120 40" aria-hidden="true"><path d="M60 4 C66 14 78 16 88 12 C80 20 80 28 88 36 C76 32 66 34 60 38 C54 34 44 32 32 36 C40 28 40 20 32 12 C42 16 54 14 60 4 Z" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="60" cy="21" r="4" fill="currentColor"/><line x1="0" x2="26" y1="21" y2="21" stroke="currentColor" stroke-width="1.2"/><line x1="94" x2="120" y1="21" y2="21" stroke="currentColor" stroke-width="1.2"/><circle cx="20" cy="21" r="2" fill="currentColor"/><circle cx="100" cy="21" r="2" fill="currentColor"/></svg>`;
  const date = new Date().toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
  function render(el) {
    if (!el) return;
    el.innerHTML = `<div class="mh-top"><span>Est. MMXXVI</span><span>All-UK Edition</span><span>Price: free to all</span></div>
      <div class="mh-row"><div class="mh-art mh-orn">${fleuron}</div>
        <div class="mh-title"><div class="mh-name">The Quadrangle Courier</div>
          <div class="mh-motto">Being a register of every British university, its graduates, and the coming of the machines</div></div>
        <div class="mh-art mh-orn flip">${fleuron}</div></div>
      <div class="mh-bar"><span>No. 149</span><span>${date}</span><span>Universities edition · PCA, UMAP &amp; Bonsai</span></div>
      <p class="mh-note">An unofficial broadsheet. Not a real newspaper, and not affiliated with any university, @lesliedqbb or @Ananth7e.</p>`;
  }
  window.Masthead = { render };
})();
