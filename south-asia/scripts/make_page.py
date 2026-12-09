"""Derive south-asia/index.html from us/index.html (as anz/index.html was), after analyse.py finish.

    python3 -I scripts/make_page.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
s = (ROOT / "us" / "index.html").read_text()
blob = json.loads((ROOT / "south-asia" / "data.js").read_text()[len("window.UNIS = "):].rstrip().rstrip(";"))
U = blob["universities"]
AN = blob["analysis"]
N = len(U)
NF = len(AN["features"])
assert NF == 11
cnt = {}
for u in U:
    cnt[u["cc"]] = cnt.get(u["cc"], 0) + 1
OFF = sum(1 for u in U if u["student_source"])
V = blob["meta"]["proxy_validation"]
PC = AN["place_check"]
pct = lambda v: f"{round(v * 100)}%"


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


COUNTRIES = (f"India ({cnt['IN']}), Indonesia ({cnt['ID']}), Pakistan ({cnt['PK']}), Malaysia ({cnt['MY']}), Thailand ({cnt['TH']}), "
             f"Vietnam ({cnt['VN']}), Bangladesh ({cnt['BD']}), Singapore ({cnt['SG']}), Sri Lanka ({cnt['LK']}), the Philippines ({cnt['PH']}), "
             f"Nepal ({cnt['NP']}), Brunei ({cnt['BN']}) and Cambodia ({cnt['KH']})")
VAL = (f"Tested by leaving out one edition at a time on 946 universities in the EU, US, Canada and East Asia editions, where real "
       f"graduate mixes are known, the estimate tells types of university apart well (Pearson r {V['ai']['r']:.2f} for AI exposure, "
       f"{V['physical']['r']:.2f} for hands-on work, {V['stem']['r']:.2f} for the STEM share, {V['health']['r']:.2f} for the health share, "
       f"{V['business']['r']:.2f} for business and law) but ranks similar comprehensive universities only roughly: the rank correlation "
       f"for AI exposure is {V['ai']['rho']:.2f} overall and 0.68 in East Asia, and the arts and humanities share is weak (r {V['arts_hums']['r']:.2f}).")

# ---------------------------------------------------------------- head, header, static text
rep("<title>AI Exposure of US Universities</title>", "<title>AI Exposure of Universities in South and Southeast Asia</title>")
rep('content="How exposed to AI is your university? 698 US universities, placed by the AI exposure of their graduates\' fields of study, fame, research, pay, selectivity and more,',
    f'content="How exposed to AI is your university? {N} universities in South and Southeast Asia, placed by the AI exposure of their fields (estimated from research output), fame, research and more,')
rep('data-current="us"', 'data-current="south-asia"')
rep("<h1>How exposed to AI is <br>your university?</h1>", "<h1>How exposed to AI are universities in <br>South and Southeast Asia?</h1>")
block('<p class="lede">698 universities', "</p>",
      f'<p class="lede">{N} universities in {COUNTRIES}: every one in the CWTS Leiden Ranking 2026. Each is placed by how much of its graduates\' typical work AI can already do, how famous it is, and {NF - 2} more measures of research and field mix. Then PCA, UMAP and a Bonsai tree sort out which universities really resemble each other, across borders.')
block('<p class="credit">Original idea and chart:', "</p>",
      '<p class="credit">Original idea and chart: <b>“你的大学要凉了吗？” (“Is your university going cold?”) by @lesliedqbb</b>, which mapped Chinese universities by fame and AI exposure. The scoring follows <b>“How cooked is your job?” by @Ananth7e</b>. This is a recreation of that idea for universities in South and Southeast Asia, built with Claude (Opus 5.5) as a test, after the <a href="../universities/">UK</a>, <a href="../eu/">EU</a>, <a href="../us/">US</a> and <a href="../east-asia/">East Asia</a> editions. It is not affiliated with or endorsed by @lesliedqbb, @Ananth7e, any university, any government or the ranking organisations.')
rep("  </header>\n", f'''  </header>
  <div class="estbox" style="margin:4px 0 14px;padding:10px 14px;border-left:3px solid var(--f-bus);background:var(--chip);border-radius:6px;font-size:13.5px;line-height:1.5;color:var(--ink-2)">
    <b style="color:var(--ink)">Estimated from research, not counted from graduates.</b> None of these countries publishes open graduate numbers by university and field of study. So every university's field mix, and with it its AI exposure, hands-on work, field breadth and STEM, health, arts and business shares, is <b>estimated from its research output</b>: its papers in the Leiden Ranking's five main fields, plus words in its name (such as “Medical” or “Technology”). These figures are marked <i>est.</i> on the cards and in the table. {VAL} Women's share and graduate numbers are official, for Malaysia's 20 public universities and Singapore's five ({OFF} in all), and missing elsewhere.
  </div>
''')
rep('placeholder="Search universities, cities or states, e.g. Michigan"', 'placeholder="Search universities, cities or states, e.g. Kerala, Bandung"')
rep("(papers and highly cited papers), so some agreement is built in. THE World University Rankings 2027 and ARWU 2025 positions come from each ranking's own published table, matched to IPEDS institutions via Wikidata identifiers and names, and by hand for 22 entries whose names differ (such as “Penn State (Main campus)”).",
    "(papers and highly cited papers), and here the field mix is also estimated from Leiden's papers, so some agreement is built in. THE World University Rankings 2027 and ARWU 2025 positions come from each ranking's own published table, matched to the universities here via Wikidata identifiers and names, and by hand for two whose names differ (KIIT and Saveetha).")
rep("The field-to-job mixes are judgement calls made with Claude, set out in <code>us/scripts/cip.py</code>, which maps each US field of study onto the EU edition's mixes in <code>eu/scripts/fields.py</code> and adds US-specific ones (such as law, ministry, physician assistants and real estate).",
    "The field-to-job mixes are the EU edition's (<code>eu/scripts/fields.py</code>), judgement calls made with Claude. Here they enter through the research-field proxy (<code>world/scripts/research_proxy.py</code>), which gives each of the 11 ISCED-F broad fields an AI exposure and hands-on score fitted to the graduate-based scores of other editions.")

# ---------------------------------------------------------------- notes
e2 = PC["eta2"]
em = PC["eta2_measures"]
top_em = sorted(em.items(), key=lambda kv: -kv[1])[:3]
LBL = {c["key"]: c["label"] for c in AN["features"]}
block("      <li><b>Universities.</b> Four-year degree-granting", "    </ul>\n  </section>\n\n  <section id=\"comments\">", f'''      <li><b>Universities.</b> Every university in the CWTS Leiden Ranking Open Edition 2026 in South and Southeast Asia: {COUNTRIES}. Leiden lists universities with enough indexed research, so most teaching-only and private colleges are not here, and India's and Indonesia's counts reflect how many of their universities publish. Universitas Amikom Yogyakarta, which Leiden's list files under India, is counted in Indonesia. One more Leiden university, Universitas Putra Indonesia “YPTK”, is left out because its field figures could not be read. English names are Leiden's.</li>
      <li><b>Field mix (estimated).</b> No country here publishes open graduate numbers by university and field: Malaysia's Ministry of Higher Education and Singapore's Ministry of Education publish graduates per university but by field only for all universities together, and the portals of Thailand (data.go.th), Indonesia (PDDikti) and India (NIRF, AISHE) refused or challenged automated downloads. So each university's mix is estimated from its research: its Leiden papers 2021–2024 in five main fields (social sciences and humanities; biomedical and health sciences; physical sciences and engineering; life and earth sciences; mathematics and computer science) are spread over the 11 ISCED-F broad fields of graduates by a matrix fitted to universities in other editions that have both, with name words adding their own mixes (medicine, technology and engineering fitted; education, economics and management, languages, agriculture, law and arts set by judgement). {VAL} It cannot see a university's teaching-only departments, and it pulls every comprehensive university towards the same average mix.</li>
      <li><b>AI exposure</b> is built in two steps, as in every edition: each field gets an assumed mix of typical graduate jobs scored with Microsoft Research's AI applicability score, and a university's score is the average over its field mix. Here the second step uses the estimated mix and broad fields only, so AI exposure varies much less than in editions with real graduate data. The score measures how much of a job's work AI chatbots already do, not whether the job will disappear. In the Bonsai tree, every field-mix measure carries an extra error bar for the estimate (√(1 − r²) of its validation correlation), so research, fame and age weigh relatively more.</li>
      <li><b>Students.</b> Official figures exist for {OFF} universities and are shown but not used in the analysis: Malaysia's 20 public universities (Statistik Pendidikan Tinggi 2024, Ministry of Higher Education: bachelor's and master's graduates in 2024 and the women among them) and Singapore's five autonomous universities in Leiden (Ministry of Education via data.gov.sg: graduates in 2025 and the women among them; NIE counted with NTU). For the rest, women's share and size are missing and those universities are hidden when either is on an axis.</li>
      <li><b>Research, fame and age.</b> Papers and highly cited papers are from the CWTS Leiden Ranking Open Edition 2026 (all sciences, 2021–2024, fractional counting, core publications, no minimum number of papers), which covers every university here. <b>Fame</b> is <span id="fameNote">the number of Wikipedia language editions with an article on the university</span>. <b>Age</b> is years since the founding year in Wikidata, which for some universities is a predecessor college's founding.</li>
      <li><b>Rankings</b> (THE World University Rankings 2027, ARWU 2025 and the CWTS Leiden Ranking Open Edition 2026) are compared with the analysis but never used in PCA, UMAP or Bonsai. The world position orders the universities here by the geometric mean of their THE and ARWU positions (or whichever one places them); Leiden orders them by number of highly cited papers (2021–2024, fractional counting, core publications). “Predicted” positions come from a ridge regression on the {NF} standardised measures, scored out of sample (20-fold cross-validation): each prediction comes from a model that never saw that university.</li>
      <li><b>Does region drive the picture?</b> Region (the six groups of the chips above) explains {pct(e2["pc1"])} of the variation in PCA 1, {pct(e2["pc2"])} in PCA 2 and {pct(e2["pc3"])} in PCA 3. The measures that differ most by region are {", ".join(f"{LBL[k].lower()} ({pct(v)})" for k, v in top_em)}; AI exposure {pct(em["ai"])}. Each university's 10 nearest neighbours across all measures are {pct(PC["same_place"]["All measures"])} from its own region, against {pct(PC["same_place_expected"])} by chance.</li>
      <li>Every measure is trimmed at its 1st and 99th percentiles before standardising, so a few extreme values do not dominate. Missing values (a few founding years, and fame for universities without a Wikipedia article) are filled with the median for PCA and UMAP, and given very wide error bars for Bonsai. The card for each university lists anything that was filled in.</li>
''')
rep('data-term="Comments: US universities and AI"', 'data-term="Comments: South and Southeast Asian universities and AI"')
block("    <p><b>Credit.</b> The original idea is the chart", "  </footer>", '''    <p><b>Credit.</b> The original idea is the chart “你的大学要凉了吗？” by @lesliedqbb, which placed Chinese universities by fame (名气大 ↔ 谁啊?) and AI exposure (值 ↔ 凉了). This is a recreation of that idea for universities in South and Southeast Asia, built with Claude (Opus 5.5) as a test, after the <a href="../universities/">UK</a>, <a href="../eu/">EU</a>, <a href="../us/">US</a> and <a href="../east-asia/">East Asia</a> editions. @Ananth7e's “How cooked is your job?” inspired the scoring, as in the <a href="../imperial/">Imperial programmes edition</a>. Neither author has any connection to this page.</p>
    <p><b>Data.</b> CWTS Leiden Ranking Open Edition 2026: universities, papers, highly cited papers and papers by main field (CC0). Malaysia: Ministry of Higher Education, Statistik Pendidikan Tinggi 2024, chapter 2 (public universities). Singapore: Ministry of Education, graduates and enrolment by institution, via data.gov.sg (Singapore Open Data Licence). All downloaded December 2026. Microsoft Research, <i>Working with AI</i>, <a href="https://github.com/microsoft/working-with-ai">data v1.1</a> (CC BY 4.0). THE World University Rankings 2027 and ARWU 2025 positions only. Wikidata (CC0). Tree: <a href="https://github.com/dhdegroot/Bonsai-data-representation">Bonsai</a> (CC BY-NC 4.0). Not affiliated with or endorsed by any university, ministry or ranking organisation.</p>
''')

# ---------------------------------------------------------------- data dimensions
EST = "Estimated from research output (Leiden main fields) × job mix"
block("    const money = v => \"$\" + Math.round(v / 1000) + \"k\";\n  const DIMS = [\n", "  const FAM_VARS", r'''  const DIMS = [
    { key: "ai", label: "AI exposure", est: true, long: "AI exposure (estimated from research output)", basis: "Estimate × job mix", fmt: v => v.toFixed(3), tick: v => v.toFixed(2), lo: "less AI exposure", hi: "more AI exposure",
      desc: "Each broad field of study gets an assumed mix of typical graduate jobs, scored with Microsoft Research's AI applicability score (how often people use an AI chatbot for a job's tasks, and how well it does them), then averaged over the university's field mix. Here the field mix is estimated from the university's research papers, not counted from graduates, so the score is an estimate: it separates medical, technical and business universities well but ranks similar comprehensive universities only roughly.", src: "Microsoft Research Working with AI v1.1 × research-field proxy (Leiden 2026)" },
    { key: "fame", label: "Fame", long: "Fame (Wikipedia language editions with an article)", basis: "Data", log: true, fmt: v => Math.round(v) + (Math.round(v) === 1 ? " language" : " languages"), tick: v => Math.round(v), lo: "less famous", hi: "more famous",
      desc: "How many language editions of Wikipedia have an article on the university. A rough stand-in for how well known a university is: the “名气” axis of the original chart.", src: "Wikidata sitelinks, December 2026" },
    { key: "physical", label: "Hands-on work", est: true, long: "Hands-on share of graduates' typical work (%, estimated)", basis: "Estimate × job mix", fmt: pct, tick: pct, lo: "more desk-based", hi: "more hands-on",
      desc: "Share of the typical graduate jobs' work activities that are physical, such as clinical care, labs, farms and sites, averaged over the estimated field mix. Physical work is largely out of a chatbot's reach.", src: "Microsoft physical-task weights on O*NET × research-field proxy" },
    { key: "women", label: "Women", official: true, long: "Women among graduates (%, official data, Malaysia's public universities and Singapore only)", basis: "Data", fmt: pct, tick: pct, lo: "fewer women", hi: "more women",
      desc: "Share of women among graduates: bachelor's and master's graduates in 2024 at Malaysia's 20 public universities, all graduates in 2025 at Singapore's universities. Not available elsewhere, so not used in the analysis; universities without it are hidden when it is on an axis.", src: "Ministry of Higher Education Malaysia; Ministry of Education Singapore (data.gov.sg)" },
    { key: "breadth", label: "Field breadth", est: true, long: "Field breadth (effective number of broad fields, estimated)", basis: "Estimate", fmt: v => v.toFixed(1), tick: v => v.toFixed(0), lo: "specialist", hi: "broad",
      desc: "How many of the 11 broad fields of education (ISCED-F) a university teaches, as an effective number (exp of entropy), from the estimated field mix. Estimated mixes are smoother than real ones, so breadth is high everywhere and only specialists stand out.", src: "Research-field proxy" },
    { key: "stem", label: "STEM share", est: true, long: "Graduates in STEM fields (%, estimated)", basis: "Estimate", fmt: pct, tick: pct, lo: "less STEM", hi: "more STEM",
      desc: "Estimated share of graduates in natural sciences and maths, computing, engineering, and agriculture and veterinary science (ISCED-F 05–08).", src: "Research-field proxy" },
    { key: "health", label: "Health share", est: true, long: "Graduates in health and welfare (%, estimated)", basis: "Estimate", fmt: pct, tick: pct, lo: "less health", hi: "more health",
      desc: "Estimated share of graduates in medicine, dentistry, nursing, pharmacy, therapy and social work (ISCED-F 09). The best-estimated share (r 0.82 in validation).", src: "Research-field proxy" },
    { key: "arts_hums", label: "Arts & humanities", est: true, long: "Graduates in arts and humanities (%, estimated, weak)", basis: "Estimate", fmt: pct, tick: pct, lo: "fewer arts & humanities", hi: "more arts & humanities",
      desc: "Estimated share of graduates in arts, design, languages, history, philosophy and religion (ISCED-F 02). The weakest estimate (r 0.21 in validation): arts and humanities publish little, so research output says little about how many students they teach.", src: "Research-field proxy" },
    { key: "business", label: "Business & law", est: true, long: "Graduates in business, administration and law (%, estimated)", basis: "Estimate", fmt: pct, tick: pct, lo: "less business & law", hi: "more business & law",
      desc: "Estimated share of graduates in business, management, accounting, finance, public administration and law (ISCED-F 04).", src: "Research-field proxy" },
    { key: "pubs", label: "Research output", long: "Research output (scientific papers, 2021–2024)", basis: "Data", log: true, fmt: v => v >= 1e4 ? (v / 1e3).toFixed(1) + "k" : Math.round(v).toLocaleString("en-US"), tick: big, lo: "less research", hi: "more research",
      desc: "Scientific papers 2021–2024 in the Leiden Ranking (core publications, fractional counting: a paper with authors from four universities counts a quarter to each).", src: "CWTS Leiden Ranking Open Edition 2026" },
    { key: "top10", label: "Highly cited papers", long: "Highly cited papers (% in the world's top 10%)", basis: "Data", fmt: v => v.toFixed(1) + "%", tick: v => v.toFixed(0) + "%", lo: "fewer highly cited papers", hi: "more highly cited papers",
      desc: "Share of the university's papers that are among the 10% most cited in their field and year worldwide (Leiden: 2021–2024, fractional counting). 10% is the world average. Small universities' shares are noisy.", src: "CWTS Leiden Ranking Open Edition 2026" },
    { key: "grads", label: "Size", official: true, long: "Size (graduates a year; official data, Malaysia's public universities and Singapore only)", basis: "Data", log: true, fmt: v => v >= 1e4 ? (v / 1e3).toFixed(1) + "k" : Math.round(v).toLocaleString("en-US"), tick: big, lo: "smaller", hi: "bigger",
      desc: "Graduates in one year: bachelor's and master's graduates in 2024 at Malaysia's public universities, all graduates in 2025 at Singapore's. Not available elsewhere, so not used in the analysis.", src: "Ministry of Higher Education Malaysia; Ministry of Education Singapore" },
    { key: "age", label: "Age", long: "Age (years since founding)", basis: "Data", log: true, fmt: v => Math.round(v) + " years", tick: v => Math.round(v), lo: "younger", hi: "older",
      desc: "Years since the founding year recorded in Wikidata (sometimes a predecessor college's).", src: "Wikidata" },
    { key: "rank_sa", label: "World rank (here)", short: "World, position here", long: "World rankings: position among the universities here (1 = top)", rank: true, lo: "lower in the world rankings", hi: "higher in the world rankings",
      desc: "The universities here put in order by the geometric mean of their THE 2027 and ARWU 2025 world positions (or whichever one places them). Rankings are compared with the analysis but never used in PCA, UMAP or Bonsai.", src: "THE World University Rankings 2027; ARWU 2025" },
    { key: "rank_the", label: "THE world position", short: "THE", long: "THE World University Rankings 2027 position", rank: true, logRank: true, table: false, lo: "lower in THE", hi: "higher in THE",
      desc: "World position in the Times Higher Education World University Rankings 2027: teaching, research environment, research quality, industry and international outlook. Bands (e.g. 601–800) are drawn at their middle.", src: "timeshighereducation.com, retrieved Dec 2026" },
    { key: "rank_arwu", label: "ARWU world position", short: "ARWU", long: "Academic Ranking of World Universities 2025 position", rank: true, logRank: true, table: false, lo: "lower in ARWU", hi: "higher in ARWU",
      desc: "World position in the Shanghai Academic Ranking of World Universities 2025, which counts Nobel prizes, highly cited researchers and papers in Nature and Science. Bands are drawn at their middle.", src: "shanghairanking.com, retrieved Dec 2026" },
    { key: "rank_leiden", label: "Leiden rank (here)", short: "Leiden", long: "Leiden Ranking: position among the universities here by highly cited papers (1 = top)", rank: true, lo: "lower in Leiden", hi: "higher in Leiden",
      desc: "The universities here put in order by their number of papers in the world's top 10% most cited (2021–2024, fractional counting) in the CWTS Leiden Ranking Open Edition 2026. A research-only ranking that rewards size.", src: "CWTS Leiden Ranking Open Edition 2026 (CC0)" },
    { key: "umap1", label: "UMAP 1", long: "UMAP 1", basis: "Analysis", fmt: v => v.toFixed(2), tick: v => v.toFixed(0),
      desc: "First axis of a two-dimensional UMAP embedding of all NF_ standardised measures. Only nearness matters: universities close together have similar profiles.", src: "UMAP (n_neighbors 15, min_dist 0.25)" },
    { key: "umap2", label: "UMAP 2", long: "UMAP 2", basis: "Analysis", fmt: v => v.toFixed(2), tick: v => v.toFixed(0),
      desc: "Second axis of the UMAP embedding.", src: "UMAP (n_neighbors 15, min_dist 0.25)" },
    { key: "umap3d1", label: "UMAP 3D 1", long: "UMAP 3D 1", basis: "Analysis", fmt: v => v.toFixed(2), tick: v => v.toFixed(0), desc: "Axis 1 of a three-dimensional UMAP embedding.", src: "UMAP 3D" },
    { key: "umap3d2", label: "UMAP 3D 2", long: "UMAP 3D 2", basis: "Analysis", fmt: v => v.toFixed(2), tick: v => v.toFixed(0), desc: "Axis 2 of the 3D UMAP embedding.", src: "UMAP 3D" },
    { key: "umap3d3", label: "UMAP 3D 3", long: "UMAP 3D 3", basis: "Analysis", fmt: v => v.toFixed(2), tick: v => v.toFixed(0), desc: "Axis 3 of the 3D UMAP embedding.", src: "UMAP 3D" },
    { key: "family", label: "Bonsai family", long: "Bonsai family", basis: "Analysis", cat: true,
      cats: [], desc: "Groups of universities that sit close together on the Bonsai tree. The tree is cut top-down into seven clades of at least 15 universities; smaller side branches form one “Small branches” group. Numbered from lowest to highest average AI exposure.", src: "Bonsai tree" },
    { key: "field", label: "Country", long: "Country", basis: "Data", cat: true,
      cats: [["India", "--fam1"], ["Pakistan", "--fam2"], ["Bangladesh", "--fam3"], ["Sri Lanka", "--fam4"], ["Nepal", "--fam5"], ["Singapore", "--fam6"], ["Malaysia", "--fam7"], ["Brunei", "--fam8"], ["Indonesia", "--f-bus"], ["Thailand", "--f-sci"], ["Vietnam", "--f-med"], ["Philippines", "--f-eng", "The Philippines"], ["Cambodia", "--f-com"]],
      desc: "The country the university is in.", src: "CWTS Leiden Ranking (corrected for one university)" },
    { key: "students", label: "Student data", long: "Official student data", basis: "Data", cat: true,
      cats: [["Official", "--f-eng", "Official student data (Malaysia's public universities, Singapore)"], ["None", "--f-com", "No open student data"]],
      desc: "Whether official figures for graduates and the women among them exist for the university. Field mixes are estimated from research everywhere.", src: "Ministry of Higher Education Malaysia; Ministry of Education Singapore" },
    { key: "subregion", label: "South or Southeast Asia", long: "South or Southeast Asia", basis: "Data", cat: true,
      cats: [["South Asia", "--ug"], ["Southeast Asia", "--pgr"]], desc: "India, Pakistan, Bangladesh, Sri Lanka and Nepal are South Asia; the rest Southeast Asia.", src: "" },
    { key: "level", label: "Region", long: "Region (country or group of countries)", basis: "Data", cat: true,
      cats: [["IN", "--ug", "India"], ["PK", "--pgt", "Pakistan"], ["SAO", "--mres", "Bangladesh, Sri Lanka and Nepal"], ["SGMY", "--pgr", "Singapore, Malaysia and Brunei"], ["ID", "--f-bus", "Indonesia"], ["SEO", "--f-med", "Thailand, Vietnam, the Philippines and Cambodia"]],
      desc: "Six groups used for colour and shape: India, Pakistan and Indonesia on their own, and the smaller countries in three groups.", src: "" },
  ];
'''.replace("NF_", str(NF)))
rep("      desc: `Principal component ${j + 1} explains ${pctv}% of the variation across the 21 standardised measures.", f"      desc: `Principal component ${{j + 1}} explains ${{pctv}}% of the variation across the {NF} standardised measures.")
rep('      src: "PCA of 21 standardised measures (see the PCA section)" };', f'      src: "PCA of {NF} standardised measures (see the PCA section)" }};')
block("  const LEVEL_NAME = { NE: \"Northeast\"", "  const P = D.universities", '''  const LEVEL_NAME = { IN: "India", PK: "Pakistan", SAO: "Bangladesh, Sri Lanka, Nepal", SGMY: "Singapore, Malaysia, Brunei", ID: "Indonesia", SEO: "Thailand, Vietnam, Philippines, Cambodia" };
  const LEVEL_SHORT = { IN: "India", PK: "Pakistan", SAO: "BD, LK, NP", SGMY: "SG, MY, BN", ID: "Indonesia", SEO: "TH, VN, PH, KH" };
  const LEVEL_VAR = { IN: "ug", PK: "pgt", SAO: "mres", SGMY: "pgr", ID: "f-bus", SEO: "f-med" };
  const LEVELS = Object.keys(LEVEL_NAME).filter(k2 => D.universities.some(u => u.dims.region === k2));
  const COUNTRY_ORDER = ["IN", "PK", "BD", "LK", "NP", "SG", "MY", "BN", "ID", "TH", "VN", "PH", "KH"];

''')
block("    p.dims.level = p.level; p.dims.field = p.dims.aau;", "  });\n  const BY_ID", '''    p.dims.level = p.level; p.dims.field = p.country;
    p.wkey = `${p.cc}:${p.where}`;
    p.hay = fold([p.name, p.short, p.wiki ? p.wiki[0] : "", p.where, p.country, p.region_name, p.dims.family].join(" "));
''')
rep("  const LEVEL_SHAPE = { NE: 0, MW: 1, S: 3, W: 2 };  // circle, square, diamond, triangle\n  const catShape = (d, cat, i) => d.key === \"level\" ? LEVEL_SHAPE[cat] : i;",
    "  const LEVEL_SHAPE = { IN: 0, PK: 1, SAO: 2, SGMY: 3, ID: 4, SEO: 5 };  // circle, square, triangle, diamond, cross, star\n  const catShape = (d, cat, i) => d.key === \"level\" ? LEVEL_SHAPE[cat] : i % SHAPES.length;")
block('  fieldEl.setAttribute("aria-label", "State");', '  fieldEl.onchange', '''  fieldEl.setAttribute("aria-label", "Country, state or data source");
  const nOf = f => P.filter(f).length;
  const CNAME = D.meta.countries;
  fieldEl.innerHTML = opt("all", "All countries and states") + opt("official", `With official student data (${nOf(p => p.student_source)})`) +
    COUNTRY_ORDER.filter(c => P.some(p => p.cc === c)).map(c => {
      const ws = [...new Set(P.filter(p => p.cc === c).map(p => p.wkey))].sort();
      const nm = CNAME[c].replace(/^the /, "The ");
      return `<optgroup label="${esc(nm)}">` + opt("c:" + c, `All of ${CNAME[c]} (${nOf(p => p.cc === c)})`) +
        (ws.length > 1 ? ws.map(w => opt("w:" + w, `${w.split(":")[1]} (${nOf(p => p.wkey === w)})`)).join("") : "") + "</optgroup>";
    }).join("");
''')
rep('const inFilter = p => state.levels.has(p.level) && (state.field === "all" || p.state === state.field) && !rankHidden(p);',
    'const inFilter = p => state.levels.has(p.level) && (state.field === "all" || (state.field === "official" && !!p.student_source) || state.field === "c:" + p.cc || state.field === "w:" + p.wkey) && !rankHidden(p);')
rep('const rankHidden = p => state.view !== "tree" && [state.x, state.y, state.z].some(k2 => k2 && DIM[k2] && DIM[k2].rank && p.missing.has(k2));',
    'const rankHidden = p => state.view !== "tree" && [state.x, state.y, state.z].some(k2 => k2 && DIM[k2] && (DIM[k2].rank || DIM[k2].official) && p.missing.has(k2));')
rep('if (d.rank && p.missing && p.missing.has(state.c)) return css("--ink-3");', 'if ((d.rank || d.official) && p.missing && p.missing.has(state.c)) return css("--ink-3");')
block("  const PRESETS = [\n", "  ];\n  const presetsEl", '''  const PRESETS = [
    ["The original: AI exposure × fame", { view: "map", x: "ai", y: "fame", z: null, c: "level" }],
    ["World rankings × AI exposure", { view: "map", x: "ai", y: "rank_sa", z: null, c: "level" }],
    ["Leiden × PCA 1", { view: "map", x: "pc1", y: "rank_leiden", z: null, c: "family" }],
    ["UMAP map", { view: "map", x: "umap1", y: "umap2", z: null, c: "family" }],
    ["UMAP by region", { view: "map", x: "umap1", y: "umap2", z: null, c: "level" }],
    ["Bonsai tree", { view: "tree", c: "family" }],
    ["PCA biplot", { view: "map", x: "pc1", y: "pc2", z: null, c: "level" }],
    ["Research output × highly cited", { view: "map", x: "pubs", y: "top10", z: null, c: "ai", pal: "viridis" }],
    ["Hands-on work × AI exposure", { view: "map", x: "physical", y: "ai", z: null, c: "health", pal: "cividis" }],
    ["AI exposure by country", { view: "map", x: "field", y: "ai", z: null, c: "level" }],
    ["AI exposure by Bonsai family", { view: "map", x: "family", y: "ai", z: null, c: "level" }],
    ["Official data: women × AI exposure", { view: "map", x: "women", y: "ai", z: null, c: "field" }],
    ["STEM × health share", { view: "map", x: "stem", y: "health", z: null, c: "ai", pal: "viridis" }],
    ["AI exposure distribution", { view: "map", x: "ai", y: null, z: null, c: "level" }],
    ["3D: AI × fame × research", { view: "map", x: "ai", y: "fame", z: "pubs", c: "level" }],
    ["3D: UMAP", { view: "map", x: "umap3d1", y: "umap3d2", z: "umap3d3", c: "family" }],
    ["3D: PCA 1 × 2 × 3", { view: "map", x: "pc1", y: "pc2", z: "pc3", c: "ai", pal: "viridis" }],
''')
# ---------------------------------------------------------------- card, table, families
rep('<span>${esc(p.state_name)}</span><span class="aw">${esc(p.dims.carnegie)} · ${esc(p.dims.family)}</span>',
    '<span>${esc(p.country)}</span><span class="aw">${esc(p.dims.family)}</span>')
rep('${esc([p.city, p.control, p.aau ? "AAU" : "", p.hbcu ? "HBCU" : "", p.landgrant ? "Land-grant" : ""].filter(Boolean).join(" · "))}',
    '${esc([p.where !== p.country ? p.where : "", p.student_source ? "official student data: " + p.student_source : ""].filter(Boolean).join(" · "))}')
rep('const miss = [...p.missing].filter(k2 => !DIM[k2].rank).map(k2 => DIM[k2].label);', 'const miss = [...p.missing].filter(k2 => !DIM[k2].rank && !DIM[k2].official).map(k2 => DIM[k2].label);')
rep('<span class="v">${m ? "n/a" : d.fmt(v)}</span>', '<span class="v">${m ? "n/a" : d.fmt(v)}${d.est && !m ? `<sup title="estimated from research output" style="color:var(--ink-3);margin-left:3px;font-size:9.5px">est.</sup>` : ""}</span>')
rep('<div class="sec"><span>Biggest fields</span><span>share · AI · hands-on</span></div>',
    '<div class="sec"><span>Biggest broad fields <span title="estimated from research output" style="font-weight:400">(est.)</span></span><span>share · AI · hands-on</span></div>')
rep('${state.pinned === p ? "" : `<div class="note">Click to pin</div>`}`;\n  }\n  function leagueHTML',
    '<div class="note">Field mix, AI exposure, hands-on work and field shares are estimated from research output (Leiden main fields), not counted from graduates.</div>\n      ${state.pinned === p ? "" : `<div class="note">Click to pin</div>`}`;\n  }\n  function leagueHTML')
rep("Its 21 measures predict", f"Its {NF} measures predict")
rep("lines.push(`US position", "lines.push(`Position here")
rep('const COLS = [{ key: "title", label: "University" }, { key: "level", label: "State" }, { key: "field", label: "Carnegie class" }].concat(TNUM.map(d => ({ key: d.key, label: d.label, d })));',
    'const COLS = [{ key: "title", label: "University" }, { key: "level", label: "Country" }, { key: "field", label: "State or city" }].concat(TNUM.map(d => ({ key: d.key, label: d.est ? d.label + " (est.)" : d.label, d })));')
rep('const get = p => sk === "title" ? p.title : sk === "level" ? p.state_name : sk === "field" ? p.dims.carnegie : val(p, sk);',
    'const get = p => sk === "title" ? p.title : sk === "level" ? p.country : sk === "field" ? p.where : val(p, sk);')
rep("<td>${esc(p.state_name)}</td><td>${esc(p.dims.carnegie)}</td>", "<td>${esc(p.country)}</td><td>${esc(p.where)}</td>")
rep("and research output, pay, students per faculty, fame, size and age were logged.", "and research output, fame and age were logged.")
a = s.index('    document.getElementById("fidelityNote").innerHTML = `<b>Reading it:</b> among the flat pictures')
b = s.index("\n", a)
s = s[:a] + '''    const p3 = F("PCA, first 3");
    document.getElementById("fidelityNote").innerHTML = `<b>Reading it:</b> the Bonsai tree keeps the overall layout ${b.rho >= p2.rho ? "better than" : "less well than"} 2D PCA (ρ ${b.rho.toFixed(2)} against ${p2.rho.toFixed(2)}; 2D UMAP ${u2.rho.toFixed(2)}, 3D PCA ${p3.rho.toFixed(2)}) and keeps ${Math.round(b.knn * 100)}% of local neighbours, against ${Math.round(p2.knn * 100)}% for 2D PCA and ${Math.round(u2.knn * 100)}% for 2D UMAP. ▲ marks the best in each column.`;''' + s[b:]
# ---------------------------------------------------------------- export furniture
rep('source: "Data: IPEDS 2022–23 and College Scorecard (US Department of Education); Microsoft Research, Working with AI (v1.1); CWTS Leiden Ranking 2026; OpenAlex; Wikidata.',
    'source: "Data: CWTS Leiden Ranking 2026 (field mix estimated from research output); Ministry of Higher Education Malaysia; Ministry of Education Singapore; Microsoft Research, Working with AI (v1.1); Wikidata.')
rep("sthsci.github.io/cooked-whatif/us", "sthsci.github.io/cooked-whatif/south-asia")
rep('items: LEVELS.filter(l => state.levels.has(l)).map(l => ({ shape: SHAPE_NAMES[LEVEL_SHAPE[l]], color: css("--ink-3"), label: LEVEL_NAME[l] }))',
    'items: LEVELS.filter(l => state.levels.has(l)).map(l => ({ shape: SHAPE_NAMES[LEVEL_SHAPE[l]] || "circle", color: css("--ink-3"), label: LEVEL_NAME[l] }))')
rep(".map(({ c, i }) => ({ shape: SHAPE_NAMES[catShape(d, c[0], i)], color:", ".map(({ c, i }) => ({ shape: SHAPE_NAMES[catShape(d, c[0], i)] || \"circle\", color:")
rep('const SHAPE_NAMES = ["circle", "square", "triangle", "diamond", "cross"];', 'const SHAPE_NAMES = ["circle", "square", "triangle", "diamond", "cross", "star"];')

# ---------------------------------------------------------------- global wording
s = s.replace("rank_us", "rank_sa")
s = s.replace("Together they place ${RL.rank_sa.n} of the ${P.length} universities in the world rankings and ${RL.rank_leiden.n} in Leiden. Most master's universities and liberal arts colleges are left out.",
              "Together they place ${RL.rank_sa.n} of the ${P.length} universities in the world rankings and ${RL.rank_leiden.n} in Leiden; most universities with little research are not in THE or ARWU.")
s = s.replace("Chart of US universities", "Chart of universities in South and Southeast Asia")
s = s.replace("US universities", "South and Southeast Asian universities").replace("us-universities", "south-asia-universities")
s = s.replace("US position", "position here")
s = s.replace("21 measures", f"{NF} measures").replace("21 standardised", f"{NF} standardised").replace("the other 20 held fixed", f"the other {NF - 1} held fixed")
s = s.replace("/^(?!Pell)[A-Z][a-z]/", "/^[A-Z][a-z]/")
s = s.replace("698 leaves", f"{N} leaves")
s = s.replace("(research output and doctorates, for example)", "(research output and fame, for example)")
for bad in ("IPEDS", "Carnegie", "carnegie", "AAU", "aau", "Scorecard", "Pell", "\"pay\"", "premium", "student_faculty", "crosswalk", "698",
            "data-current=\"us\"", "cooked” they", "replaced", "will be replace", "state_name", "STATES", "HBCU"):
    assert bad not in s, bad
import re
low = re.sub(r"how cooked is your job\?|cooked-whatif", "", s.lower())
assert "cooked" not in low, low[low.index("cooked") - 80: low.index("cooked") + 40]
for m in re.finditer(r"\breplac\w*", low):
    ctx = low[m.start() - 60: m.end() + 30]
    if "<" not in ctx and ".replace(" not in low[m.start() - 1: m.end() + 1]:
        print("check wording:", ctx.replace("\n", " "))
(ROOT / "south-asia" / "index.html").write_text(s)
print("wrote south-asia/index.html", len(s))
