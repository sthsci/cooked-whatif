"""
Builds the Cambridge, Oxford and University of London programme maps from the Imperial map (imperial/index.html),
so all programme pages share one design and one set of fixes. Only the words and a few data-driven details change.

    python3 scripts/make_programme_pages.py      # writes cambridge/index.html, london/index.html (and oxford/ when its data exists)
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEMBER_KEYS = ["ucl", "kcl", "lse", "qmul", "city-st-georges", "st-georges", "royal-holloway",
               "goldsmiths", "birkbeck", "soas", "rvc", "central"]   # as in scripts/programmes.py and assets/nav.js
CREDIT = ("Original idea and chart: <b>“How cooked is your job?” by @Ananth7e</b>. This page is a recreation of that chart for {what}, "
          "built with Claude (Opus 5.5) as a test. It is not affiliated with or endorsed by @Ananth7e or {who}.")
AI_P = ("<p><b>AI exposure (→).</b> The share-weighted average of each job's <i>AI applicability score</i> from Microsoft Research's "
        "<a href=\"https://arxiv.org/abs/2507.07935\">“Working with AI”</a> study (Tomlinson et al., data v1.1). The score combines how often people "
        "use an AI chatbot for a job's work activities, how often it succeeds and how much of each activity it covers. Its authors stress that "
        "it measures applicability, not whether a job will be replaced.</p>")
HAIRS_P = ("<p><b>The cross-hairs.</b> The vertical line is the median AI applicability score across all 785 scored US occupations "
           "(<span id=\"mMedAI\"></span>). The horizontal line is the UK median full-time salary (<span id=\"mMedPay\"></span>, ONS ASHE 2026). "
           "The pay axis uses a log scale.</p>")
CODE_P = "<p>Code, data and the full mapping: <a href=\"https://github.com/sthsci/cooked-whatif\">github.com/sthsci/cooked-whatif</a> (<code>scripts/programmes.py</code>).</p>"
JOBS_P = ("<p><b>Graduate jobs.</b> Each subject brings an assumed mix of typical destination jobs, including the non-graduate jobs many graduates "
          "hold. These are the same mixes the UK universities page uses (<code>universities/scripts/subjects.py</code>), judgement calls made with "
          "Claude. Research master's add 15% academic jobs and doctorates 35%.</p>")

PAGES = {
    "cambridge": dict(
        current="cambridge", name="Cambridge", who="the University of Cambridge",
        title="AI Exposure of Cambridge Degrees",
        h1="How exposed to AI is <br>your Cambridge degree?",
        lede="Every University of Cambridge undergraduate Tripos, taught master's, research master's and PhD, placed by how much of its graduates' "
             "typical work AI can already do (→) and what Cambridge graduates in its subjects earn five years on (↑).",
        what="Cambridge programmes", search="Search programmes, e.g. economics",
        desc="Scatter plot of University of Cambridge programmes. Horizontal axis: AI exposure of typical graduate jobs. Vertical axis: "
             "five-year pay of Cambridge graduates in the programme's subjects. The same data is in the table below the chart.",
        th=("Programme", "Level", "Department"),
        counts="`${P.length} in all: ${META.counts.UG} undergraduate Triposes, ${META.counts.PGT} taught master's and diplomas (MPhil, MSt, MASt, MBA, "
               "PGCert and others), ${META.counts.MRES} research master's (MPhil and MRes by research) and ${META.counts.PGR} doctoral routes.`",
        method=f"""<div>
        <p><b>Programmes.</b> <span id="mCounts"></span> They come from Cambridge's public undergraduate and postgraduate course finders, read on 6 December 2026. Full-time and part-time versions of one course share a mark. The pre-degree Foundation Year is left out.</p>
        <p><b>Subjects.</b> Each course title is matched to one or more of the 35 subject groups (CAH level 2) that the DfE uses, by keyword rules, with the department as a fallback. Natural Sciences, Human, Social and Political Sciences, and the other joint courses get a fixed mix. The card lists the subjects behind each mark.</p>
        {JOBS_P}
      </div>
      <div>
        {AI_P}
        <p><b>Typical pay (↑).</b> The median pay, five years after graduating, of Cambridge's own first-degree graduates in the course's subjects (DfE LEO, tax year 2022-23), weighted by the subject mix. Where LEO hides a subject at Cambridge (physics and chemistry, for example, are reported inside Natural Sciences), the national median for the subject is scaled by Cambridge's overall pay premium, and the card says it is estimated. Postgraduate courses use the same subject figures, because LEO does not report postgraduate pay by university.</p>
      </div>
      <div>
        {HAIRS_P}
        <p><b>Caveats.</b> The AI scores come from US chatbot use in 2024. A course's position rests on keyword matching and assumed job mixes, so courses in the same subject share a spot (marks are nudged apart so all stay visible). Pay is first-degree graduates' pay, so a PhD sits wherever its subject's graduates sit.</p>
        {CODE_P}
      </div>""",
        data_p="AI applicability scores: Tomlinson, Jaffe, Wang, Counts &amp; Suri, <i>Working with AI</i>, <a href=\"https://github.com/microsoft/working-with-ai\">microsoft/working-with-ai</a>, CC BY 4.0. Pay: Department for Education, LEO graduate outcomes provider-level data 2022-23, Open Government Licence v3.0. UK median salary: ONS ASHE 2026. Programme list: cam.ac.uk. Not affiliated with or endorsed by the University of Cambridge.",
        term="Comments: Cambridge programmes and AI",
        source="Data: Microsoft Research, Working with AI (v1.1); DfE LEO 2022-23; University of Cambridge course finders. After “How cooked is your job?” by @Ananth7e. sthsci.github.io/cooked-whatif/cambridge",
        subtitle="`${visible().length} Cambridge programmes${fac} (${lv.join(\", \")}): AI exposure of their typical graduate jobs (→) against Cambridge graduates' pay in those subjects five years on (↑).`",
        file="cambridge-ai-exposure-map", group_aria="School",
    ),
    "oxford": dict(
        current="oxford", name="Oxford", who="the University of Oxford",
        title="AI Exposure of Oxford Degrees",
        h1="How exposed to AI is <br>your Oxford degree?",
        lede="Every University of Oxford undergraduate course, taught master's, research master's and DPhil, placed by how much of its graduates' "
             "typical work AI can already do (→) and what Oxford graduates in its subjects earn five years on (↑).",
        what="Oxford programmes", search="Search programmes, e.g. PPE",
        desc="Scatter plot of University of Oxford programmes. Horizontal axis: AI exposure of typical graduate jobs. Vertical axis: "
             "five-year pay of Oxford graduates in the programme's subjects. The same data is in the table below the chart.",
        th=("Programme", "Level", "Department"),
        counts="`${P.length} in all: ${META.counts.UG} undergraduate courses, ${META.counts.PGT} taught master's, diplomas and certificates (MSc, MPhil, MSt, BCL, PGCE, MBA and others), "
               "${META.counts.MRES} research master's (MSc by Research) and ${META.counts.PGR} doctoral routes (DPhil, Centres for Doctoral Training and other doctorates).`",
        method=f"""<div>
        <p><b>Programmes.</b> <span id="mCounts"></span> They come from Oxford's undergraduate A-Z and its graduate course finder, read on 6 December 2026; foundation years are left out.</p>
        <p><b>Subjects.</b> Each course title is matched to one or more of the 35 subject groups (CAH level 2) that the DfE uses, by keyword rules. PPE and the other joint courses get a fixed mix. The card lists the subjects behind each mark.</p>
        {JOBS_P}
      </div>
      <div>
        {AI_P}
        <p><b>Typical pay (↑).</b> The median pay, five years after graduating, of Oxford's own first-degree graduates in the course's subjects (DfE LEO, tax year 2022-23), weighted by the subject mix. Where LEO hides a subject at Oxford, the national median for the subject is scaled by Oxford's overall pay premium, and the card says it is estimated. Postgraduate courses use the same subject figures.</p>
      </div>
      <div>
        {HAIRS_P}
        <p><b>Caveats.</b> The AI scores come from US chatbot use in 2024. A course's position rests on keyword matching and assumed job mixes, so courses in the same subject share a spot. Pay is first-degree graduates' pay, so a DPhil sits wherever its subject's graduates sit.</p>
        {CODE_P}
      </div>""",
        data_p="AI applicability scores: Tomlinson, Jaffe, Wang, Counts &amp; Suri, <i>Working with AI</i>, <a href=\"https://github.com/microsoft/working-with-ai\">microsoft/working-with-ai</a>, CC BY 4.0. Pay: Department for Education, LEO graduate outcomes provider-level data 2022-23, Open Government Licence v3.0. UK median salary: ONS ASHE 2026. Programme list: ox.ac.uk. Not affiliated with or endorsed by the University of Oxford.",
        term="Comments: Oxford programmes and AI",
        source="Data: Microsoft Research, Working with AI (v1.1); DfE LEO 2022-23; University of Oxford course listings. After “How cooked is your job?” by @Ananth7e. sthsci.github.io/cooked-whatif/oxford",
        subtitle="`${visible().length} Oxford programmes${fac} (${lv.join(\", \")}): AI exposure of their typical graduate jobs (→) against Oxford graduates' pay in those subjects five years on (↑).`",
        file="oxford-ai-exposure-map", group_aria="Division",
    ),
    "london": dict(
        current="london", name="University of London", who="the University of London or any of its member institutions",
        title="AI Exposure of University of London Degrees",
        h1="How exposed to AI is your <br>University of London degree?",
        lede="The University of London's member institutions, split into the subjects they teach. Each mark is one subject at one institution, "
             "such as Law at LSE or Medicine at King's. It is placed by how much of its graduates' typical work AI can already do (→) and what "
             "those graduates earn five years on (↑).",
        what="the University of London's member institutions", search="Search, e.g. law or UCL",
        desc="Scatter plot of subjects taught at University of London member institutions. Horizontal axis: AI exposure of typical graduate jobs. "
             "Vertical axis: five-year pay of that institution's graduates in that subject. The same data is in the table below the chart.",
        th=("Subject", "Field", "Institution"),
        counts="`${P.length} subjects across ${META.groups.length} member institutions: ${META.counts.UG} in science and engineering, ${META.counts.PGT} in social sciences, law and business, ${META.counts.MRES} in arts and humanities and ${META.counts.PGR} in medicine and health.`",
        method=f"""<div>
        <p><b>Subjects, not single courses.</b> <span id="mCounts"></span> The University of London is a federation, so this page splits each member institution into the 35 subject groups (CAH level 2) of the DfE's LEO data. A subject is shown if it accounts for at least 2% of that institution's first-degree graduates. Members that teach only postgraduates (London Business School, the London School of Hygiene &amp; Tropical Medicine, the Institute of Cancer Research) or that LEO does not cover (the Courtauld, the Royal Academy of Music) are left out, as are University of London Worldwide's distance degrees. City and St George's merged in 2024, but LEO still reports them separately.</p>
        {JOBS_P.replace(" Research master's add 15% academic jobs and doctorates 35%.", "")}
      </div>
      <div>
        {AI_P}
        <p><b>Typical pay (↑).</b> The median pay, five years after graduating, of that institution's own first-degree graduates in that subject (DfE LEO, tax year 2022-23). Where LEO hides it, the national median for the subject is scaled by the institution's overall pay premium, and the card says it is estimated.</p>
      </div>
      <div>
        {HAIRS_P}
        <p><b>Caveats.</b> The AI scores come from US chatbot use in 2024. All marks for one subject share the same AI exposure, because the job mixes are per subject; what moves them apart is each institution's real pay. Colours show four broad fields, not degree levels.</p>
        {CODE_P}
      </div>""",
        data_p="AI applicability scores: Tomlinson, Jaffe, Wang, Counts &amp; Suri, <i>Working with AI</i>, <a href=\"https://github.com/microsoft/working-with-ai\">microsoft/working-with-ai</a>, CC BY 4.0. Pay and subject mix: Department for Education, LEO graduate outcomes provider-level data 2022-23, Open Government Licence v3.0. UK median salary: ONS ASHE 2026. Not affiliated with or endorsed by the University of London or its member institutions.",
        term="Comments: University of London subjects and AI",
        source="Data: Microsoft Research, Working with AI (v1.1); DfE LEO 2022-23. After “How cooked is your job?” by @Ananth7e. sthsci.github.io/cooked-whatif/london",
        subtitle="`${visible().length} subjects at University of London member institutions${fac} (${lv.join(\", \")}): AI exposure of their typical graduate jobs (→) against their graduates' pay five years on (↑).`",
        file="london-ai-exposure-map", group_aria="Member institution",
        howto="Each mark is one subject at one member institution. Hover or tap one to see the jobs its graduates typically go into;",
    ),
}


def make(slug, c):
    s = (ROOT / "imperial/index.html").read_text(encoding="utf-8")

    def rep(old, new, count=1):
        nonlocal s
        assert s.count(old) == count, (slug, s.count(old), old[:70])
        s = s.replace(old, new)

    def cut(start, end, new):
        nonlocal s
        i = s.index(start)
        j = s.index(end, i) + len(end)
        s = s[:i] + new + s[j:]

    rep("<title>AI Exposure of Imperial Degrees</title>", f"<title>{c['title']}</title>")
    cut('<meta name="description" content="', '">', f'<meta name="description" content="{c["lede"]} A recreation of @Ananth7e\'s \'How cooked is your job?\' chart, built with Claude as a test.">')
    rep('data-current="imperial"', f'data-current="{c["current"]}"')
    rep("<h1>How exposed to AI is <br>your Imperial degree?</h1>", f"<h1>{c['h1']}</h1>")
    cut('<p class="lede">', "</p>", f'<p class="lede">{c["lede"]}</p>')
    cut('<p class="credit">', "</p>", '<p class="credit">' + CREDIT.format(what=c["what"], who=c["who"]) + "</p>")
    rep('<select id="faculty" aria-label="Faculty">', f'<select id="faculty" aria-label="{c["group_aria"]}">')
    rep('placeholder="Search programmes, e.g. physics"', f'placeholder="{c["search"]}"')
    cut('<desc id="chartDesc">', "</desc>", f'<desc id="chartDesc">{c["desc"]}</desc>')
    rep('  <section class="archive" id="archive"></section>\n\n', "")
    rep('<th><button data-k="title">Programme</button></th>', f'<th><button data-k="title">{c["th"][0]}</button></th>')
    rep('<th><button data-k="level">Level</button></th>', f'<th><button data-k="level">{c["th"][1]}</button></th>')
    rep('<th><button data-k="dept">Department</button></th>', f'<th><button data-k="dept">{c["th"][2]}</button></th>')
    rep("<h2>All programmes", "<h2>All subjects" if slug == "london" else "<h2>All programmes")
    i = s.index('<section id="method">')
    j = s.index("<div class=\"cols\">", i) + len("<div class=\"cols\">")
    k = s.index("</section>", j)
    s = s[:j] + "\n      " + c["method"] + "\n    </div>\n  " + s[k:]
    cut("<p><b>Data.</b>", "</p>", f"<p><b>Data.</b> {c['data_p']}</p>")
    rep('data-term="Comments: Imperial programmes and AI"', f'data-term="{c["term"]}"')
    rep("Both pages share one thread.", "")
    rep('<script src="../assets/art.js"></script>\n', "")
    if c.get("howto"):
        rep("Each mark is a programme. Hover or tap one to see the jobs its graduates typically go into;", c["howto"])
    # data-driven details
    rep('''    PGR: { name: "Doctoral",            short: "PhD", sym: d3.symbolTriangle, size: 70 },
  };''', '''    PGR: { name: "Doctoral",            short: "PhD", sym: d3.symbolTriangle, size: 70 },
  };
  if (META.levels) for (const [k, n] of Object.entries(META.levels)) LEVELS[k].name = n;
  if (META.levelShort) for (const [k, n] of Object.entries(META.levelShort)) LEVELS[k].short = n;''')
    rep('const FACULTIES = ["Engineering", "Natural Sciences", "Medicine", "Business School", "Languages & Communication"];',
        'const FACULTIES = META.groups;')
    rep('<option value="all">All faculties</option>', '<option value="all">${esc(META.groupLabel)}</option>')
    cut('document.getElementById("mCounts").textContent =', ";\n", f'document.getElementById("mCounts").textContent =\n    {c["counts"]};\n')
    rep('<div class="dept">${esc(p.dept)} · ${esc(p.faculty)}</div>',
        '<div class="dept">${esc([p.dept, p.faculty].filter((v, i, a) => v && a.indexOf(v) === i).join(" · "))}</div>')
    rep('<span>share · AI · pay</span>', '<span>share · AI</span>')
    rep('<span class="py">${fmtPay(m.o.y)}</span>', '${m.o.y != null ? `<span class="py">${fmtPay(m.o.y)}</span>` : ""}')
    rep('''<a class="link" href="${esc(p.url)}" target="_blank" rel="noopener">${p.level === "PGR" ? "Doctoral study page" : "Course page"} on imperial.ac.uk ↗</a>''',
        '''<div class="note" style="color:var(--ink-2)">${subjLine(p)}</div>
      ${p.url ? `<a class="link" href="${esc(p.url)}" target="_blank" rel="noopener">Course page on ${esc(META.site)} ↗</a>` : ""}''')
    rep("  function showCard() {", '''  function subjLine(p) {
    const subj = p.subjects.map(([k, w]) => esc(META.subjects[k]) + (p.subjects.length > 1 ? ` ${Math.round(w * 100)}%` : "")).join(", ");
    const pay = p.est && p.est.length ? "pay partly estimated from national figures" : `pay of ${esc(META.short)} graduates in ${p.subjects.length > 1 ? "these subjects" : "this subject"}`;
    return `Subject${p.subjects.length > 1 ? "s" : ""}: ${subj} · ${pay}`;
  }
  function showCard() {''')
    rep('Gazette.archive(document.getElementById("archive"));\n', "")
    cut("FK.configure({ source:", "});", f'FK.configure({{ source: "{c["source"]}" }});')
    rep('const autoTitle = () => "How exposed to AI is your Imperial degree?";', f'const autoTitle = () => "{c["h1"].replace("<br>", "")}";')
    cut("    return `${visible().length} Imperial programmes", "`;\n", f"    return {c['subtitle']};\n")
    rep('name: "imperial-ai-exposure-map"', f'name: "{c["file"]}"')
    assert "imperial.ac.uk" not in s.split("<footer>")[0].split("<section id=\"method\">")[0], slug
    if slug.count("/"):                      # london/<member>/: everything it loads is one level further up
        s = s.replace('"../assets/', '"../../assets/').replace('"../universities/', '"../../universities/')
        s = s.replace('data-base="../"', 'data-base="../../"').replace('href="../"', 'href="../../"')
        s = s.replace('"../methods/', '"../../methods/').replace('"../world/', '"../../world/').replace('"../university/', '"../../university/')
    out = ROOT / slug / "index.html"
    out.write_text(s, encoding="utf-8")
    print("wrote", out.relative_to(ROOT))


FEDERATION = ("<b>A university in its own right.</b> {name} is a member of the University of London, a federation of self-governing "
              "institutions, not a campus or a department of it. It sets its own admissions, teaches its own courses and, like the other "
              "members, awards degrees in its own name. This page is its own; the <a href=\"../\">federation page</a> puts all twelve "
              "members on one chart.")


def member_pages():
    """One page for each member of the University of London, from the words of the federation's page."""
    import json
    base = PAGES["london"]
    for key in MEMBER_KEYS:
        folder = f"london/{key}"
        blob = json.loads((ROOT / folder / "data/programmes.json").read_text(encoding="utf-8"))
        meta, progs = blob["meta"], blob["programmes"]
        name, short, n = meta["uni"], meta["short"], len(progs)
        c = dict(base)
        c["current"] = "london"
        c["name"] = name
        c["who"] = name
        c["what"] = name
        c["title"] = f"AI Exposure of {short} Degrees"
        c["h1"] = f"How exposed to AI is <br>your {short} degree?"
        c["lede"] = (f"Every subject {short} teaches to enough graduates for the government to publish a figure, placed by how much of its "
                     f"graduates' typical work AI can already do (\u2192) and what those graduates earn five years on (\u2191). "
                     f"{short} is one of the twelve members of the University of London, each a university in its own right.")
        c["search"] = f"Search subjects at {short}"
        c["desc"] = (f"Scatter plot of the subjects taught at {name}. Horizontal axis: AI exposure of typical graduate jobs. "
                     f"Vertical axis: five-year pay of its graduates in that subject. The same data is in the table below the chart.")
        c["th"] = ("Subject", "Field", "Institution")
        c["counts"] = ('`${P.length} subject' + ('' if n == 1 else 's') + ' at ' + short.replace('"', '') +
                       ', from the Department for Education\u2019s record of what its graduates studied and earn`')
        c["method"] = base["method"].replace(
            "<p><b>Subjects, not single courses.</b>",
            "<p>" + FEDERATION.format(name=name) + "</p>\n        <p><b>Subjects, not single courses.</b>")
        c["term"] = f"Comments: {short} subjects and AI"
        c["source"] = (f"Data: Microsoft Research, Working with AI (v1.1); DfE LEO 2022-23. After \u201cHow cooked is your job?\u201d by "
                       f"@Ananth7e. sthsci.github.io/cooked-whatif/london/{key}")
        c["subtitle"] = ('`${visible().length} subject${visible().length === 1 ? "" : "s"} at ' + short.replace('"', '') +
                         ' (${lv.join(", ")}): AI exposure of their typical graduate jobs (\u2192) against what their graduates earn (\u2191)`')
        c["file"] = f"{key}-ai-exposure-map"
        c["group_aria"] = "Institution"
        c["howto"] = (f"Each mark is one subject at {short}. Hover or tap one to see the jobs its graduates typically go into;")
        make(folder, c)


if __name__ == "__main__":
    for slug, c in PAGES.items():
        if (ROOT / slug / "data.js").exists():
            make(slug, c)
    member_pages()
