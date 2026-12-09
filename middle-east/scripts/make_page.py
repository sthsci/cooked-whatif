"""Writes middle-east/index.html from us/index.html (as the ANZ edition does), with this edition's text and numbers.

    python3 -I scripts/make_page.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
s = (ROOT / "us" / "index.html").read_text()
blob = json.loads((ROOT / "middle-east" / "data.js").read_text()[len("window.UNIS = "):].rstrip().rstrip(";"))
U = blob["universities"]
N = len(U)
AN = blob["analysis"]
NF = len(AN["features"])
assert NF == 10
cnt = {}
for u in U:
    cnt[u["state"]] = cnt.get(u["state"], 0) + 1
n_reg = {}
for u in U:
    n_reg[u["dims"]["region"]] = n_reg.get(u["dims"]["region"], 0) + 1
n_est = sum(u["est"] for u in U)
n_grad = N - n_est
eta = AN["eta"]
pc = lambda x: f"{round(100 * x)}%"


def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n >= 1, f"missing: {old[:90]!r}"
    if count == 1:
        assert n == 1, f"{n} copies: {old[:90]!r}"
    s = s.replace(old, new)


def block(start, end, new, keep_end=True):
    global s
    a = s.index(start)
    b = s.index(end, a)
    s = s[:a] + new + (s[b:] if keep_end else s[b + len(end):])


ARAB = N - cnt["TR"] - cnt["IR"] - cnt["IL"] - cnt["EG"]
# ---------------------------------------------------------------- head, header, static text
rep("<title>AI Exposure of US Universities</title>", "<title>How exposed to AI are universities in the Middle East?</title>")
rep('content="How exposed to AI is your university? 698 US universities, placed by the AI exposure of their graduates\' fields of study, fame, research, pay, selectivity and more,',
    f'content="How exposed to AI are universities in the Middle East? {N} universities in Turkey, Iran, Israel, Egypt and the Arab states of West Asia, placed by the AI exposure of their fields of study, fame, research and more,')
rep('data-current="us"', 'data-current="middle-east"')
block('<p class="lede">698 universities', "</p>",
      f'<p class="lede">{N} universities: every one in Turkey ({cnt["TR"]}), Iran ({cnt["IR"]}), the Arab states of West Asia ({ARAB}), Egypt ({cnt["EG"]}) and Israel ({cnt["IL"]}) that the CWTS Leiden Ranking 2026 lists. Every university is placed by how much of its graduates\' typical work AI can already do, how famous it is, and 8 more measures of research and field mix. Then PCA, UMAP and a Bonsai tree sort out which universities really resemble each other, across borders. <b>Only Turkey publishes graduates by university and field of study.</b> For the other {n_est} universities the field mix is <b>estimated from their research output</b>: those are drawn as hollow marks and labelled “estimated”.',
      keep_end=True)
block('<p class="credit">Original idea and chart:', "</p>",
      '<p class="credit">Original idea and chart: <b>“你的大学要凉了吗？” (“Is your university going cold?”) by @lesliedqbb</b>, which mapped Chinese universities by fame and AI exposure. The scoring follows <b>“How cooked is your job?” by @Ananth7e</b>. This is a recreation of that idea for universities in the Middle East, built with Claude (Opus 5.5) as a test, after the <a href="../universities/">UK</a>, <a href="../eu/">EU</a>, <a href="../us/">US</a> and <a href="../anz/">Australia and New Zealand</a> editions. Cyprus is in the EU edition. It is not affiliated with or endorsed by @lesliedqbb, @Ananth7e, any university, Turkey\'s Council of Higher Education (YÖK), any government or the ranking organisations.')
rep('placeholder="Search universities, cities or states, e.g. Michigan"', 'placeholder="Search in English, Turkish, Arabic, Persian or Hebrew, e.g. Ankara, Tehran, القاهرة"')
rep("<p class=\"note\">Compared with the true distances between universities across all 21 standardised measures.",
    f"<p class=\"note\">Compared with the true distances between universities across all {NF} standardised measures.")
rep("(papers and highly cited papers), so some agreement is built in. THE World University Rankings 2027 and ARWU 2025 positions come from each ranking's own published table, matched to IPEDS institutions via Wikidata identifiers and names, and by hand for 22 entries whose names differ (such as “Penn State (Main campus)”).",
    "(papers and highly cited papers), so some agreement is built in. THE World University Rankings 2027 and ARWU 2025 positions come from each ranking's own published table, matched to the universities here via Wikidata identifiers and English names, and by hand for six whose names differ (such as KFUPM and Tekirdağ Namık Kemal).")
rep("The field-to-job mixes are judgement calls made with Claude, set out in <code>us/scripts/cip.py</code>, which maps each US field of study onto the EU edition's mixes in <code>eu/scripts/fields.py</code> and adds US-specific ones (such as law, ministry, physician assistants and real estate).",
    "The field-to-job mixes are the EU edition's, in <code>eu/scripts/fields.py</code>, set per ISCED-F field. Turkey's faculties are put onto ISCED-F in <code>middle-east/scripts/tr_fields.py</code>, and the research proxy is <code>world/scripts/research_proxy.py</code>: judgement calls and a fitted model, made with Claude.")

# ---------------------------------------------------------------- notes
fs, rg = eta["field source"], eta["region"]
block("      <li><b>Universities.</b> Four-year degree-granting", "    </ul>\n  </section>\n\n  <section id=\"comments\">", f'''      <li><b>Universities.</b> Every university in Turkey, Iran, Israel, Egypt and the Arab states of West Asia (Saudi Arabia, the United Arab Emirates, Qatar, Kuwait, Oman, Bahrain, Yemen, Iraq, Jordan, Lebanon, Syria and Palestine) in the CWTS Leiden Ranking Open Edition 2026: {N} in all. Turkey {cnt["TR"]}, Iran {cnt["IR"]}, Egypt {cnt["EG"]}, Saudi Arabia {cnt["SA"]}, Iraq {cnt["IQ"]}, Jordan {cnt["JO"]}, Israel {cnt["IL"]}, the United Arab Emirates {cnt["AE"]}, Lebanon {cnt["LB"]}, Kuwait, Qatar, Oman and Yemen 2 each, and Bahrain, Palestine and Syria 1 each. Leiden lists only universities with enough papers in the Web of Science, so this is the region's research universities, not all of its universities. Cyprus is in the <a href="../eu/">EU edition</a>. Helwan University appears in Leiden under its new name, Capital University – Egypt. The location is the Turkish province in YÖK's data and, elsewhere, the city in Wikidata.</li>
      <li><b>Field mix: graduates (Turkey).</b> YÖK's higher-education statistics for 2023–2024: table 12, graduates by university and academic unit (faculty, school or conservatoire) and sex, and table 17, the country's bachelor's graduates by ISCED-F detailed field. Each unit is put onto ISCED-F by hand: a medical school is medicine, a law faculty is law, and a faculty that teaches several fields (engineering, economics and administrative sciences, arts and sciences, health sciences) is split in the national proportions of table 17. Vocational schools (meslek yüksekokulu), which award two-year associate degrees, are left out, and so are the open-education faculties of Anadolu, Atatürk and İstanbul universities (212,000 mostly distance-learning graduates, both associate and bachelor's), so that they do not swamp those universities' campus graduates. That leaves 375,000 graduates of bachelor's-level units; 182 of them, in five unusual units, are spread like all of Turkey's graduates. Master's and doctoral graduates are not in these tables.</li>
      <li><b>Field mix: estimated from research (everywhere else, marked “estimated”).</b> No open data on graduates by university and field of study was found for Iran, Israel, Egypt or the Arab states. (Israel's Central Bureau of Statistics publishes degrees by field for the country only.) For these {n_est} universities the field mix is estimated from research output: the university's papers 2021–2024 in Leiden's five main fields, spread over the 11 ISCED-F broad fields of study by a matrix fitted on universities whose graduates are known, plus a few name keywords (“University of Medical Sciences”, technology, teacher education, agriculture, theology and so on). Tested on 946 universities with real graduate data in the EU, US, Canada and East Asia, each predicted from a model fitted without its own edition, the estimate tracks real AI exposure with Pearson r 0.71 (rank correlation 0.34; 0.83 and 0.68 in East Asia alone), the hands-on share with r 0.72, the STEM share 0.77, the health share 0.82, the business share 0.57 and the arts and humanities share only 0.21. In Turkey, where both are known, the estimate tracks the graduate-based AI exposure with r 0.66 (rank correlation 0.53). So it tells a medical, technical or comprehensive university apart, but ranks similar comprehensive universities only roughly. Bonsai is given wide error bars on these values (see below), and the card shows broad fields only.</li>
      <li><b>AI exposure</b> is built in two steps. First, each ISCED-F field gets the EU edition's assumed mix of typical jobs for its graduates, scored with Microsoft Research's AI applicability score. Second, a university's score is the graduate-weighted average over its fields (estimated fields, outside Turkey). In Turkey, scoring from broad fields alone keeps the universities' order with Spearman ρ 0.87. The score measures how much of a job's work AI chatbots already do, not what will happen to the job.</li>
      <li><b>Women and size</b> (bachelor's-level graduates) are known for Turkey only, so they are shown, but left out of PCA, UMAP and Bonsai, and universities without them are hidden when either is on an axis. In Turkey, the share of women among graduates agrees with their share among students in 2024–2025 (r 0.86). <b>Research</b>: papers and highly cited papers are from the CWTS Leiden Ranking Open Edition 2026 for every university (full counting for papers, fractional counting for the top-10% share, 2021–2024). <b>Fame</b> is <span id="fameNote">the number of Wikipedia language editions with an article on the university</span>. <b>Age</b> is years since the founding year in Wikidata, which for some universities is a predecessor's founding (Al-Azhar's, 970).</li>
      <li><b>Rankings</b> (THE World University Rankings 2027, ARWU 2025 and the CWTS Leiden Ranking Open Edition 2026) are compared with the analysis but never used in PCA, UMAP or Bonsai. The world position orders the universities here by the geometric mean of their THE and ARWU positions (or whichever one places them); Leiden orders them by number of highly cited papers (2021–2024, fractional counting, core publications). “Predicted” positions come from a ridge regression on the {NF} standardised measures, scored out of sample (20-fold cross-validation): each prediction comes from a model that never saw that university.</li>
      <li><b>Does the data source drive the picture?</b> Partly, because it coincides with a country: graduates are known only in Turkey. Field source explains {pc(fs["pc1"])} of the variation in PCA 1, {pc(fs["pc2"])} in PCA 2 and {pc(fs["pc3"])} in PCA 3; the measures it splits most are {", ".join(f"{k.replace('_', ' ')} ({pc(v)})" for k, v in sorted(((k, v) for k, v in fs.items() if not k.startswith("pc")), key=lambda kv: -kv[1])[:3])}. Estimated field mixes are smoother than real ones (a research profile never puts all of a university in one field), so estimated universities sit closer together on the field measures than real ones would. Region explains {pc(rg["pc1"])} of PCA 1 and {pc(rg["pc2"])} of PCA 2. Use the field-data chips above the chart to see either group alone.</li>
      <li>Every measure is trimmed at its 1st and 99th percentiles before standardising, so a few extreme values do not dominate. Two missing founding years are filled with the median for PCA and UMAP, and given very wide error bars for Bonsai. Bonsai's error bars on the field measures and AI exposure of estimated universities are the share of the variation the estimate failed to predict in its test (for example 0.71 standard deviations for AI exposure), so the tree leans on research, fame and age for them.</li>
''')
rep('data-term="Comments: US universities and AI"', 'data-term="Comments: Middle Eastern universities and AI"')
block("    <p><b>Credit.</b> The original idea is the chart", "  </footer>", '''    <p><b>Credit.</b> The original idea is the chart “你的大学要凉了吗？” by @lesliedqbb, which placed Chinese universities by fame (名气大 ↔ 谁啊?) and AI exposure (值 ↔ 凉了). This is a recreation of that idea for universities in the Middle East, built with Claude (Opus 5.5) as a test, after the <a href="../universities/">UK</a>, <a href="../eu/">EU</a>, <a href="../us/">US</a> and <a href="../anz/">ANZ</a> editions. @Ananth7e's “How cooked is your job?” inspired the scoring, as in the <a href="../imperial/">Imperial programmes edition</a>. Neither author has any connection to this page.</p>
    <p><b>Data.</b> Turkey: Yükseköğretim Kurulu (YÖK), higher-education statistics 2023–2024, tables 12 and 17, and student numbers 2024–2025 (istatistik.yok.gov.tr), downloaded December 2026. CWTS Leiden Ranking Open Edition 2026, including its main-field publication counts (CC0). Microsoft Research, <i>Working with AI</i>, <a href="https://github.com/microsoft/working-with-ai">data v1.1</a> (CC BY 4.0). Wikidata (CC0). THE World University Rankings 2027 and ARWU 2025 positions only. Tree: <a href="https://github.com/dhdegroot/Bonsai-data-representation">Bonsai</a> (CC BY-NC 4.0). Not affiliated with or endorsed by any university, YÖK, any government or the ranking organisations.</p>
''')

# ---------------------------------------------------------------- data dimensions
FS = "Turkey: YÖK graduates 2023–2024; elsewhere estimated from Leiden 2026 research output"
EST = " Outside Turkey this is estimated from research output (hollow marks), and only roughly."
block("    const money = v => \"$\" + Math.round(v / 1000) + \"k\";\n  const DIMS = [\n", "  const FAM_VARS", '''  const DIMS = [
    { key: "ai", label: "AI exposure", long: "AI exposure (how much of graduates' typical work AI can already do)", basis: "Data × job mix", fmt: v => v.toFixed(3), tick: v => v.toFixed(2), lo: "less AI exposure", hi: "more AI exposure",
      desc: "Each field of study gets an assumed mix of typical graduate jobs, scored with Microsoft Research's AI applicability score (how often people use an AI chatbot for a job's tasks, and how well it does them), then averaged over the university's mix of fields: real bachelor's-level graduates in Turkey; a mix estimated from research output elsewhere (tested against real graduates: r 0.71). It does not measure what will happen to jobs.", src: "Microsoft Research Working with AI v1.1 × ''' + FS + '''" },
    { key: "fame", label: "Fame", long: "Fame (Wikipedia language editions with an article)", basis: "Data", log: true, fmt: v => Math.round(v) + (Math.round(v) === 1 ? " language" : " languages"), tick: v => Math.round(v), lo: "less famous", hi: "more famous",
      desc: "How many language editions of Wikipedia have an article on the university (at least 1 is shown). A rough stand-in for how well known a university is: the “名气” axis of the original chart.", src: "Wikidata sitelinks, December 2026" },
    { key: "physical", label: "Hands-on work", long: "Hands-on share of graduates' typical work (%)", basis: "Data × job mix", fmt: pct, tick: pct, lo: "more desk-based", hi: "more hands-on",
      desc: "Share of the typical graduate jobs' work activities that are physical, such as clinical care, labs, studios, farms and sites. Physical work is largely out of a chatbot's reach.''' + EST + '''", src: "Microsoft physical-task weights on O*NET × field mix" },
    { key: "stem", label: "STEM share", long: "Graduates in STEM fields (%)", basis: "Data", fmt: pct, tick: pct, lo: "less STEM", hi: "more STEM",
      desc: "Share of graduates in natural sciences, mathematics, ICT, engineering, manufacturing and construction, and agriculture and veterinary studies (ISCED-F 05–08). Health is counted apart.''' + EST + '''", src: "''' + FS + '''" },
    { key: "health", label: "Health share", long: "Graduates in health and welfare (%)", basis: "Data", fmt: pct, tick: pct, lo: "less health", hi: "more health",
      desc: "Share of graduates in medicine, dentistry, nursing, pharmacy, therapies and social work (ISCED-F 09).''' + EST + '''", src: "''' + FS + '''" },
    { key: "arts_hums", label: "Arts & humanities", long: "Graduates in arts and humanities (%)", basis: "Data", fmt: pct, tick: pct, lo: "fewer arts & humanities", hi: "more arts & humanities",
      desc: "Share of graduates in arts, design, languages, history, philosophy and theology (ISCED-F 02). The research estimate is weakest here (r 0.21).", src: "''' + FS + '''" },
    { key: "business", label: "Business & law", long: "Graduates in business, administration and law (%)", basis: "Data", fmt: pct, tick: pct, lo: "less business & law", hi: "more business & law",
      desc: "Share of graduates in business, administration and law (ISCED-F 04).''' + EST + '''", src: "''' + FS + '''" },
    { key: "pubs", label: "Research output", long: "Research output (scientific papers, 2021–2024)", basis: "Data", log: true, fmt: v => v >= 1e4 ? (v / 1e3).toFixed(1) + "k" : Math.round(v).toLocaleString("en-GB"), tick: big, lo: "less research", hi: "more research",
      desc: "Scientific papers 2021–2024 in the Leiden Ranking (full counting).", src: "CWTS Leiden Ranking Open Edition 2026" },
    { key: "top10", label: "Highly cited papers", long: "Highly cited papers (% in the world's top 10%)", basis: "Data", fmt: v => v.toFixed(1) + "%", tick: v => v.toFixed(0) + "%", lo: "fewer highly cited papers", hi: "more highly cited papers",
      desc: "Share of the university's papers that are among the 10% most cited in their field and year worldwide (2021–2024, fractional counting). 10% is the world average.", src: "CWTS Leiden Ranking Open Edition 2026" },
    { key: "age", label: "Age", long: "Age (years since founding)", basis: "Data", log: true, fmt: v => Math.round(v) + " years", tick: v => Math.round(v), lo: "younger", hi: "older",
      desc: "Years since the founding year (inception) recorded in Wikidata; for some universities, a predecessor's.", src: "Wikidata" },
    { key: "women", label: "Women (Turkey)", long: "Women among graduates (%, Turkey only)", basis: "Data", partial: true, fmt: pct, tick: pct, lo: "fewer women", hi: "more women",
      desc: "Share of bachelor's-level graduates (2023–2024) who are women. Known for Turkey only: other universities are hidden while this is on an axis, and it is left out of the analysis.", src: "YÖK, higher-education statistics 2023–2024, table 12" },
    { key: "grads", label: "Size (Turkey)", long: "Size (bachelor's-level graduates a year, Turkey only)", basis: "Data", partial: true, log: true, fmt: v => v >= 1e4 ? (v / 1e3).toFixed(1) + "k" : Math.round(v).toLocaleString("en-GB"), tick: big, lo: "smaller", hi: "bigger",
      desc: "Graduates of bachelor's-level faculties and schools in 2023–2024, without vocational schools and open-education faculties. Known for Turkey only, and left out of the analysis.", src: "YÖK, higher-education statistics 2023–2024, table 12" },
    { key: "rank_me", label: "World rank (here)", short: "World, regional position", long: "World rankings: position among the universities here (1 = top)", rank: true, lo: "lower in the world rankings", hi: "higher in the world rankings",
      desc: "The universities here put in order by the geometric mean of their THE 2027 and ARWU 2025 world positions (or whichever one places them). Rankings are compared with the analysis but never used in PCA, UMAP or Bonsai.", src: "THE World University Rankings 2027; ARWU 2025" },
    { key: "rank_the", label: "THE world position", short: "THE", long: "THE World University Rankings 2027 position", rank: true, logRank: true, table: false, lo: "lower in THE", hi: "higher in THE",
      desc: "World position in the Times Higher Education World University Rankings 2027: teaching, research environment, research quality, industry and international outlook. Bands (e.g. 601–800) are drawn at their middle.", src: "timeshighereducation.com, retrieved Dec 2026" },
    { key: "rank_arwu", label: "ARWU world position", short: "ARWU", long: "Academic Ranking of World Universities 2025 position", rank: true, logRank: true, table: false, lo: "lower in ARWU", hi: "higher in ARWU",
      desc: "World position in the Shanghai Academic Ranking of World Universities 2025, which counts Nobel prizes, highly cited researchers and papers in Nature and Science. Bands are drawn at their middle.", src: "shanghairanking.com, retrieved Dec 2026" },
    { key: "rank_leiden", label: "Leiden rank (here)", short: "Leiden", long: "Leiden Ranking: position among the universities here by highly cited papers (1 = top)", rank: true, lo: "lower in Leiden", hi: "higher in Leiden",
      desc: "The universities here put in order by their number of papers in the world's top 10% most cited (2021–2024, fractional counting) in the CWTS Leiden Ranking Open Edition 2026. A research-only ranking that rewards size.", src: "CWTS Leiden Ranking Open Edition 2026 (CC0)" },
    { key: "umap1", label: "UMAP 1", long: "UMAP 1", basis: "Analysis", fmt: v => v.toFixed(2), tick: v => v.toFixed(0),
      desc: "First axis of a two-dimensional UMAP embedding of all ''' + str(NF) + ''' standardised measures. Only nearness matters: universities close together have similar profiles.", src: "UMAP (n_neighbors 15, min_dist 0.25)" },
    { key: "umap2", label: "UMAP 2", long: "UMAP 2", basis: "Analysis", fmt: v => v.toFixed(2), tick: v => v.toFixed(0),
      desc: "Second axis of the UMAP embedding.", src: "UMAP (n_neighbors 15, min_dist 0.25)" },
    { key: "umap3d1", label: "UMAP 3D 1", long: "UMAP 3D 1", basis: "Analysis", fmt: v => v.toFixed(2), tick: v => v.toFixed(0), desc: "Axis 1 of a three-dimensional UMAP embedding.", src: "UMAP 3D" },
    { key: "umap3d2", label: "UMAP 3D 2", long: "UMAP 3D 2", basis: "Analysis", fmt: v => v.toFixed(2), tick: v => v.toFixed(0), desc: "Axis 2 of the 3D UMAP embedding.", src: "UMAP 3D" },
    { key: "umap3d3", label: "UMAP 3D 3", long: "UMAP 3D 3", basis: "Analysis", fmt: v => v.toFixed(2), tick: v => v.toFixed(0), desc: "Axis 3 of the 3D UMAP embedding.", src: "UMAP 3D" },
    { key: "family", label: "Bonsai family", long: "Bonsai family", basis: "Analysis", cat: true,
      cats: [], desc: "Groups of universities that sit close together on the Bonsai tree. The tree is cut top-down into six clades of at least five universities; smaller side branches form one “Small branches” group. Numbered from lowest to highest average AI exposure.", src: "Bonsai tree" },
    { key: "region", label: "Region", long: "Region", basis: "Data", cat: true,
      cats: [["TR", "--fam1", "Turkey"], ["IR", "--fam2", "Iran"], ["IL", "--fam3", "Israel"], ["GULF", "--fam4", "Arabian Peninsula (Gulf states and Yemen)"], ["LEV", "--fam5", "Iraq and the Levant"], ["EG", "--fam6", "Egypt"]],
      desc: "Where the university is: Turkey, Iran, Israel, Egypt, the Arabian Peninsula (Saudi Arabia, the UAE, Qatar, Kuwait, Oman, Bahrain and Yemen) or Iraq and the Levant (Iraq, Jordan, Lebanon, Syria and Palestine).", src: "Leiden Ranking registry" },
    { key: "field", label: "Field data", long: "Field data: graduates or estimated from research", basis: "Data", cat: true,
      cats: [["Graduates", "--f-eng", "Graduates by field (Turkey, YÖK)"], ["Estimated", "--f-bus", "Estimated from research output"]],
      desc: "Where the university's field mix comes from: real graduates by field of study (Turkey, from YÖK), or an estimate from its research output in Leiden's five main fields (everywhere else). The estimate tracks real AI exposure with r 0.71 in a test on 946 universities, and ranks similar universities only roughly.", src: "YÖK 2023–2024; research proxy on CWTS Leiden Ranking 2026" },
    { key: "level", label: "Field data (marks)", long: "Field data (filled or hollow marks)", basis: "Data", cat: true,
      cats: [["G", "--ug", "Graduates (filled)"], ["P", "--pgt", "Estimated (hollow)"]],
      desc: "Filled marks: field mix from real graduates (Turkey). Hollow marks: field mix estimated from research output.", src: "YÖK; research proxy" },
  ];
''')
rep("      desc: `Principal component ${j + 1} explains ${pctv}% of the variation across the 21 standardised measures.", f"      desc: `Principal component ${{j + 1}} explains ${{pctv}}% of the variation across the {NF} standardised measures.")
rep('      src: "PCA of 21 standardised measures (see the PCA section)" };', f'      src: "PCA of {NF} standardised measures (see the PCA section)" }};')
block("  const LEVEL_NAME = { NE: \"Northeast\"", "  const P = D.universities", '''  const LEVEL_NAME = { G: "Graduate data", P: "Estimated from research" };
  const LEVEL_SHORT = LEVEL_NAME;
  const LEVEL_VAR = { G: "ug", P: "pgt" };
  const sourceOf = u => u.est ? "P" : "G";
  const LEVELS = Object.keys(LEVEL_NAME).filter(k2 => D.universities.some(u => sourceOf(u) === k2));
  const STATES = D.meta.states;

''')
rep("const P = D.universities.map((u, i) => Object.assign({}, u, { i, ox: 0, oy: 0, title: u.name, level: u.dims.region }));",
    "const P = D.universities.map((u, i) => Object.assign({}, u, { i, ox: 0, oy: 0, title: u.name, level: sourceOf(u) }));")
block("    p.dims.level = p.level; p.dims.field = p.dims.aau;", "  });\n  const BY_ID", '''    p.dims.level = p.level; p.dims.field = p.est ? "Estimated" : "Graduates";
    p.hay = fold([p.name, p.short, p.local, p.wiki ? p.wiki[0] : "", p.city, p.state_name, p.state === "TR" ? "Türkiye" : "", p.group, p.control, p.dims.field, p.est ? "estimated proxy" : "graduates", p.dims.family].join(" "));
''')
rep('view: "map", x: "ai", y: "fame", z: null, c: "level", pal: "viridis",', 'view: "map", x: "ai", y: "fame", z: null, c: "region", pal: "viridis",')
rep("  const LEVEL_SHAPE = { NE: 0, MW: 1, S: 3, W: 2 };  // circle, square, diamond, triangle\n  const catShape = (d, cat, i) => d.key === \"level\" ? LEVEL_SHAPE[cat] : i;",
    "  const LEVEL_SHAPE = { G: 0, P: 0 };  // both circles: estimated ones are hollow\n  const catShape = (d, cat, i) => d.key === \"level\" ? LEVEL_SHAPE[cat] : i % SHAPES.length;")
block('  fieldEl.setAttribute("aria-label", "State");', '  fieldEl.onchange', '''  fieldEl.setAttribute("aria-label", "Country or region");
  const nOf = f => P.filter(f).length;
  fieldEl.innerHTML = opt("all", "All countries") + `<optgroup label="Region">` + D.meta.groups.filter(g => P.some(p => p.group === g)).map(g => opt("g:" + g, `${g} (${nOf(p => p.group === g)})`)).join("") +
    `</optgroup><optgroup label="Country">` + Object.entries(STATES).filter(([c]) => P.some(p => p.state === c)).sort((a, b) => a[1].localeCompare(b[1])).map(([c, n]) => opt(c, `${n} (${nOf(p => p.state === c)})`)).join("") + `</optgroup>`;
''')
rep('const inFilter = p => state.levels.has(p.level) && (state.field === "all" || p.state === state.field) && !rankHidden(p);',
    'const inFilter = p => state.levels.has(p.level) && (state.field === "all" || p.state === state.field || state.field === "g:" + p.group) && !rankHidden(p);')
rep("const rankHidden = p => state.view !== \"tree\" && [state.x, state.y, state.z].some(k2 => k2 && DIM[k2] && DIM[k2].rank && p.missing.has(k2));",
    "const rankHidden = p => state.view !== \"tree\" && [state.x, state.y, state.z].some(k2 => k2 && DIM[k2] && (DIM[k2].rank || DIM[k2].partial) && p.missing.has(k2));")
rep('    if (d.rank && p.missing && p.missing.has(state.c)) return css("--ink-3");', '    if ((d.rank || d.partial) && p.missing && p.missing.has(state.c)) return css("--ink-3");')
block("  const PRESETS = [\n", "  ];\n  const presetsEl", '''  const PRESETS = [
    ["The original: AI exposure × fame", { view: "map", x: "ai", y: "fame", z: null, c: "region" }],
    ["AI × fame: graduates or estimated", { view: "map", x: "ai", y: "fame", z: null, c: "field" }],
    ["World rankings × AI exposure", { view: "map", x: "ai", y: "rank_me", z: null, c: "region" }],
    ["Leiden × PCA 1", { view: "map", x: "pc1", y: "rank_leiden", z: null, c: "family" }],
    ["UMAP map", { view: "map", x: "umap1", y: "umap2", z: null, c: "family" }],
    ["UMAP by region", { view: "map", x: "umap1", y: "umap2", z: null, c: "region" }],
    ["UMAP by field data", { view: "map", x: "umap1", y: "umap2", z: null, c: "field" }],
    ["Bonsai tree", { view: "tree", c: "family" }],
    ["PCA biplot", { view: "map", x: "pc1", y: "pc2", z: null, c: "family" }],
    ["Research output × highly cited", { view: "map", x: "pubs", y: "top10", z: null, c: "region" }],
    ["Health share × AI exposure", { view: "map", x: "health", y: "ai", z: null, c: "region" }],
    ["Hands-on work × AI exposure", { view: "map", x: "physical", y: "ai", z: null, c: "health", pal: "cividis" }],
    ["Turkey: women × AI exposure", { view: "map", x: "women", y: "ai", z: null, c: "health", pal: "cividis" }],
    ["AI exposure by region", { view: "map", x: "region", y: "ai", z: null, c: "field" }],
    ["AI exposure by Bonsai family", { view: "map", x: "family", y: "ai", z: null, c: "region" }],
    ["AI exposure distribution", { view: "map", x: "ai", y: null, z: null, c: "field" }],
    ["3D: AI × fame × research", { view: "map", x: "ai", y: "fame", z: "pubs", c: "region" }],
    ["3D: UMAP", { view: "map", x: "umap3d1", y: "umap3d2", z: "umap3d3", c: "family" }],
    ["3D: PCA 1 × 2 × 3", { view: "map", x: "pc1", y: "pc2", z: "pc3", c: "ai", pal: "viridis" }],
''')
# ---------------------------------------------------------------- hollow marks for estimated universities
rep('const symIcon = (idx, colour) => `<svg width="12" height="12" viewBox="-6 -6 12 12" aria-hidden="true"><path d="${d3.symbol(SHAPES[idx], 46)()}" fill="${colour}"/></svg>`;',
    'const symIcon = (idx, colour, hollow) => `<svg width="12" height="12" viewBox="-6 -6 12 12" aria-hidden="true"><path d="${d3.symbol(SHAPES[idx], hollow ? 34 : 46)()}" fill="${hollow ? "none" : colour}"${hollow ? ` stroke="${colour}" stroke-width="1.6"` : ""}/></svg>`;')
rep("b.innerHTML = `${symIcon(LEVEL_SHAPE[lv], `var(--${LEVEL_VAR[lv]})`)}${LEVEL_NAME[lv]}", "b.innerHTML = `${symIcon(LEVEL_SHAPE[lv], \"var(--ink-2)\", lv === \"P\")}${LEVEL_NAME[lv]}")
rep('.attr("d", d => shapePath(d)).attr("fill", d => colourOf(d)).attr("fill-opacity", ST().markOpacity).attr("stroke-width", ST().outline ? 1.5 : 0)',
    '.attr("d", d => shapePath(d)).attr("fill", d => colourOf(d)).attr("fill-opacity", d => d.est ? 0.1 : ST().markOpacity).attr("stroke", d => d.est ? colourOf(d) : "var(--surface)").attr("stroke-width", d => d.est ? 1.4 : (ST().outline ? 1.5 : 0))')
rep('.attr("fill", d => colourOf(d.p)).attr("fill-opacity", ST().markOpacity).attr("stroke", "var(--surface)").attr("stroke-width", ST().outline ? 1.2 : 0)',
    '.attr("fill", d => colourOf(d.p)).attr("fill-opacity", d => d.p.est ? 0.1 : ST().markOpacity).attr("stroke", d => d.p.est ? colourOf(d.p) : "var(--surface)").attr("stroke-width", d => d.p.est ? 1.2 : (ST().outline ? 1.2 : 0))')
rep("{ fill: colourOf(o.p), fillOpacity: ST().markOpacity, stroke: surf, sw: ST().outline ? 1.3 : 0, alpha: emphasised(o.p) ? 1 : 0.12 }",
    "{ fill: colourOf(o.p), fillOpacity: o.p.est ? 0.1 : ST().markOpacity, stroke: o.p.est ? colourOf(o.p) : surf, sw: o.p.est ? 1.3 : (ST().outline ? 1.3 : 0), alpha: emphasised(o.p) ? 1 : 0.12 }")
# ---------------------------------------------------------------- card, table, families
rep('return `<div class="head">${symIcon(shapeIndex(p), colourOf(p))}<span>${esc(p.state_name)}</span><span class="aw">${esc(p.dims.carnegie)} · ${esc(p.dims.family)}</span>',
    'return `<div class="head">${symIcon(shapeIndex(p), colourOf(p), p.est)}<span>${esc(p.state_name)}</span><span class="aw">${p.est ? "Field mix estimated" : "Graduate data"} · ${esc(p.dims.family)}</span>')
rep('${esc([p.city, p.control, p.aau ? "AAU" : "", p.hbcu ? "HBCU" : "", p.landgrant ? "Land-grant" : ""].filter(Boolean).join(" · "))}',
    '${esc([p.city, p.control, p.local].filter(Boolean).join(" · "))}')
rep('<div class="sec"><span>Biggest fields</span><span>share · AI · hands-on</span></div>',
    '<div class="sec"><span>${p.est ? "Estimated broad fields" : "Biggest fields"}</span><span>share · AI · hands-on</span></div>')
rep("const miss = [...p.missing].filter(k2 => !DIM[k2].rank).map(k2 => DIM[k2].label);", "const miss = [...p.missing].filter(k2 => !DIM[k2].rank && !DIM[k2].partial).map(k2 => DIM[k2].label);")
rep('${state.pinned === p ? "" : `<div class="note">Click to pin</div>`}`;\n  }\n  function leagueHTML',
    '${p.est ? `<div class="note"><b>Estimated:</b> no open data on this university\'s graduates by field, so its field mix, AI exposure and hands-on share are estimated from its research output (tested against real graduates: r 0.71 for AI exposure). Read them as rough.</div>` : `<div class="note">Field mix: bachelor\'s-level graduates 2023–2024 by faculty (YÖK).</div>`}\n      ${state.pinned === p ? "" : `<div class="note">Click to pin</div>`}`;\n  }\n  function leagueHTML')
rep("Its 21 measures predict", f"Its {NF} measures predict")
rep('const COLS = [{ key: "title", label: "University" }, { key: "level", label: "State" }, { key: "field", label: "Carnegie class" }]',
    'const COLS = [{ key: "title", label: "University" }, { key: "level", label: "Country" }, { key: "field", label: "Field data" }]')
rep('sk === "field" ? p.dims.carnegie : val(p, sk);', 'sk === "field" ? p.dims.field : val(p, sk);')
rep("<td>${esc(p.state_name)}</td><td>${esc(p.dims.carnegie)}</td>", "<td>${esc(p.state_name)}</td><td>${esc(p.dims.field)}</td>")
rep("${fz.regions.map(([c, n]) => `${esc(LEVEL_NAME[c])} ${n}`).join(\", \")}", "${fz.regions.map(([c, n]) => `${esc(D.meta.regions[c] || c)} ${n}`).join(\", \")}")
rep("and research output, pay, students per faculty, fame, size and age were logged.", "and research output, fame and age were logged.")
a = s.index('    document.getElementById("fidelityNote").innerHTML = `<b>Reading it:</b> among the flat pictures')
b = s.index("\n", a)
s = s[:a] + '''    document.getElementById("fidelityNote").innerHTML = `<b>Reading it:</b> the Bonsai tree keeps the overall layout ${b.rho >= p2.rho ? "better than" : "less well than"} 2D PCA (ρ ${b.rho.toFixed(2)} against ${p2.rho.toFixed(2)}; ${u2.rho.toFixed(2)} for 2D UMAP) and keeps ${Math.round(b.knn * 100)}% of local neighbours, against ${Math.round(p2.knn * 100)}% for 2D PCA and ${Math.round(u2.knn * 100)}% for 2D UMAP. Bonsai's wide error bars on estimated field measures let it place those universities mostly by research, fame and age, so it is not trying to keep every distance. ▲ marks the best in each column.`;''' + s[b:]
# ---------------------------------------------------------------- export furniture
rep('source: "Data: IPEDS 2022–23 and College Scorecard (US Department of Education); Microsoft Research, Working with AI (v1.1); CWTS Leiden Ranking 2026; OpenAlex; Wikidata.',
    'source: "Data: YÖK higher-education statistics 2023–2024 (Turkey); field mix elsewhere estimated from CWTS Leiden Ranking 2026 research output; Microsoft Research, Working with AI (v1.1); Wikidata.')
rep("sthsci.github.io/cooked-whatif/us", "sthsci.github.io/cooked-whatif/middle-east")
rep('items: LEVELS.filter(l => state.levels.has(l)).map(l => ({ shape: SHAPE_NAMES[LEVEL_SHAPE[l]], color: css("--ink-3"), label: LEVEL_NAME[l] }))',
    'items: LEVELS.filter(l => state.levels.has(l)).map(l => ({ shape: SHAPE_NAMES[LEVEL_SHAPE[l]] || "circle", color: css("--ink-3"), label: LEVEL_NAME[l] + (l === "P" ? " (hollow)" : "") }))')
rep(".map(({ c, i }) => ({ shape: SHAPE_NAMES[catShape(d, c[0], i)], color:", ".map(({ c, i }) => ({ shape: SHAPE_NAMES[catShape(d, c[0], i)] || \"circle\", color:")

# ---------------------------------------------------------------- global wording
s = s.replace("rank_us", "rank_me")
s = s.replace("Together they place ${RL.rank_me.n} of the ${P.length} universities in the world rankings and ${RL.rank_leiden.n} in Leiden. Most master's universities and liberal arts colleges are left out.",
              "Together they place ${RL.rank_me.n} of the ${P.length} universities in the world rankings and ${RL.rank_leiden.n} in Leiden (all of them, by construction).")
s = s.replace("US universities", "universities in the Middle East").replace("us-universities", "me-universities")
s = s.replace("US position", "regional position")
s = s.replace("21 measures", f"{NF} measures").replace("21 standardised", f"{NF} standardised").replace("the other 20 held fixed", f"the other {NF - 1} held fixed")
s = s.replace("/^(?!Pell)[A-Z][a-z]/", "/^[A-Z][a-z]/")
s = s.replace("698 leaves", f"{N} leaves")
for bad in ("IPEDS", "Carnegie", "carnegie", "AAU", "aau", "Scorecard", "Pell", "\"pay\"", "premium", "student_faculty", "crosswalk", "698", "data-current=\"us\"", "cooked” they", "replaced", "will be replace", "Michigan", "50 states"):
    assert bad not in s, bad
(ROOT / "middle-east" / "index.html").write_text(s)
print("wrote middle-east/index.html", len(s))
