"""
The pages of Europe, North America and Africa, made from the Middle East's page: the same charts and analysis, with each
region's own words. Change the shared parts in middle-east/index.html, a region's words here, then run

    python3 -I scripts/region_page.py            # writes europe/, north-america/ and africa/index.html
    python3 scripts/brand_head.py                # the head, the sitemap and the version stamps

Every replacement has to find its text, so a change in the Middle East's page that breaks one stops the run.
The numbers in the notes come from <region>/data/universities.csv and analysis.json (scripts/region_table.py).
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = (ROOT / "middle-east" / "index.html").read_text(encoding="utf-8")
nf = lambda n: f"{n:,}"
WORDS = "no one two three four five six seven eight nine ten".split()
word = lambda n: WORDS[n] if n <= 10 else nf(n)
FAM = lambda parts: ", ".join(f'["{k}", "--fam{i + 1}", "{n}"]' for i, (k, n) in enumerate(parts))
PAPERS = "Scientific papers 2021–2024 in the Leiden Ranking (full counting). For a university that Leiden does not list, works in OpenAlex, scaled to Leiden’s count."
CITED = "2021–2024, fractional counting). 10% is the world average. For a university that Leiden does not list, estimated from its citations in OpenAlex."

R = {
    "europe": dict(
        name="Europe", code="eu", term="European universities and AI", ph="Search by name, city or country, e.g. Kraków, Bergen, Казань",
        meta="{n} universities in 48 countries, from Iceland to Russia",
        parts=[("UKI", "UK & Ireland"), ("N", "Nordics & Baltics"), ("W", "Western Europe"), ("S", "Southern Europe"), ("C", "Central Europe & the Balkans"), ("E", "Russia, Ukraine & neighbours")],
        lede="{n} universities in 48 countries, from Iceland to Russia and from Norway to Malta.",
        graduates="<b>Most countries publish graduates by university and field of study.</b> For the other {est} universities, 93 of them in Russia and Ukraine, the field mix is <b>estimated from their research output</b>: those are drawn as hollow marks and labelled “estimated”. The <a href=\"../universities/\">UK</a> and the <a href=\"../eu/\">EU</a> also have pages of their own, with measures only they publish.",
        who="<b>Universities.</b> {n} in 48 countries. The UK’s 149 are those with enough graduates in the tax records its government publishes. In the EU, Switzerland, Norway, Serbia, Kosovo and Montenegro they come from the European Tertiary Education Register (ETER): universities and other institutions that award doctorates, with at least 500 bachelor’s and master’s graduates a year or 1,500 papers, and any that THE, ARWU or Leiden ranks. In Russia, Ukraine, Belarus, Georgia, Azerbaijan, Armenia, Iceland, Bosnia and Herzegovina and North Macedonia they are the universities in the CWTS Leiden Ranking Open Edition 2026, so smaller teaching universities are missing. Leiden also adds a few that the national tables leave out. Albania, Andorra, Liechtenstein, Moldova, Monaco and San Marino have the one to three universities with the most papers in OpenAlex. Vatican City has none here. Cyprus and the Caucasus count as Europe, Turkey and Kazakhstan do not: Turkey is on the <a href=\"../middle-east/\">Middle East page</a>.",
        real="<b>Field mix: graduates ({real} universities).</b> UK: UK-domiciled first-degree graduates by subject in the government’s LEO data, 2022–23. Elsewhere: ETER’s graduates by ISCED-F broad field, in the newest year each country reports. ETER leaves long first degrees, such as medicine and law in many countries, in a class of their own that is not counted here, so medical universities look less medical than they are. The two sources cut subjects differently, so small differences between the UK and the rest mean little.",
        est="<b>Field mix: estimated from research (marked “estimated”).</b> For {est} universities, among them all of Russia’s 70 and Ukraine’s 23, this site has no figures on graduates by field.",
        women="Women among graduates, as published by ETER and, for the UK, in LEO. Not known for {nowomen} universities, which are drawn at the median.", womensrc="ETER; LEO 2022–23",
        gradsrc="LEO 2022–23 (UK); ETER (elsewhere); estimated from Leiden 2026 research output where neither has it",
        old="a predecessor’s founding", brand="ETER; DfE LEO 2022–23 (UK); field mix elsewhere estimated from CWTS Leiden Ranking 2026 research output",
        data="ETER, the European Tertiary Education Register (eter-project.com). UK: Department for Education, LEO graduate outcomes 2022–23 (Open Government Licence v3.0). ",
        gov="any university, ETER, any government"),
    "north-america": dict(
        name="North America", code="na", term="North American universities and AI", ph="Search by name, city, state or province, e.g. Toronto, Ohio, Monterrey",
        meta="{n} universities: 698 in the United States, 71 in Canada and 32 in Mexico",
        parts=[("NE", "US Northeast"), ("MW", "US Midwest"), ("S", "US South"), ("W", "US West"), ("CA", "Canada"), ("MX", "Mexico")],
        lede="{n} universities: 698 in the United States, 71 in Canada and 32 in Mexico.",
        graduates="<b>The United States and Canada publish graduates by university and field of study.</b> For Mexico’s {est} the field mix is <b>estimated from their research output</b>: those are drawn as hollow marks and labelled “estimated”. The <a href=\"../us/\">United States</a> and <a href=\"../canada/\">Canada</a> also have pages of their own, with measures only they publish.",
        who="<b>Universities.</b> {n} in three countries. The 698 in the United States are the doctoral universities, large master’s universities and liberal arts colleges of the <a href=\"../us/\">US page</a>, with any other that THE, ARWU or Leiden ranks. The 71 in Canada are the degree-granting universities in Statistics Canada’s student data with at least 300 graduates a year. Mexico’s 32 are those in the CWTS Leiden Ranking Open Edition 2026, so smaller teaching universities are missing. Central America and the Caribbean are not here yet.",
        real="<b>Field mix: graduates ({real} universities).</b> United States: bachelor’s, master’s and professional degrees by field (CIP) in IPEDS, 2022–23. Canada: the same degrees in Statistics Canada’s Postsecondary Student Information System, 2022 to 2024. The two countries’ classes of fields were put onto the same broad fields.",
        est="<b>Field mix: estimated from research (Mexico, marked “estimated”).</b> For Mexico’s {est} universities this site has no figures on graduates by university and field in a form it can use.",
        women="Share of graduates who are women. Not known for Mexico’s {nowomen}, which are drawn at the median.", womensrc="IPEDS 2022–23; Statistics Canada",
        gradsrc="IPEDS 2022–23 (US); Statistics Canada; Mexico estimated from Leiden 2026 research output",
        old="a predecessor’s founding (the Universidad Michoacana’s, 1540)", brand="IPEDS 2022–23 (US); Statistics Canada; Mexico’s field mix estimated from CWTS Leiden Ranking 2026 research output",
        data="United States: IPEDS, National Center for Education Statistics (public domain). Canada: Statistics Canada, Open Licence. ",
        gov="any university, any statistical office, any government"),
    "africa": dict(
        name="Africa", code="af", term="African universities and AI", ph="Search by name, city or country, e.g. Ibadan, Makerere, القاهرة",
        meta="{n} universities in 50 countries, from Egypt and Nigeria to South Africa",
        parts=[("N", "Northern Africa"), ("W", "Western Africa"), ("M", "Central Africa"), ("E", "Eastern Africa"), ("S", "Southern Africa")],
        lede="{n} universities in 50 countries: 35 in Nigeria, 31 in Egypt, 21 in South Africa, 15 in Algeria, 13 each in Ethiopia and Morocco, and one to eight in the others.",
        graduates="<b>This site has no figures on graduates by university and field of study for any African country.</b> The field mix of all {est} is <b>estimated from their research output</b>, so every mark is hollow, and AI exposure is a rough guide: it tells a medical, a technical and a broad university apart, not two broad ones.",
        who="<b>Universities.</b> {n} in 50 countries. 177 are the ones in the CWTS Leiden Ranking Open Edition 2026, which lists only universities with enough papers in the Web of Science: these are the continent’s research universities, a small part of all its universities. In the 23 countries where Leiden lists none, they are the one or two universities with the most papers in OpenAlex. Comoros, Eritrea, Guinea-Bissau and São Tomé and Príncipe have none with enough papers. The five parts follow the United Nations’ list of regions.",
        real=None,
        est="<b>Field mix: estimated from research (every university).</b> No table of graduates by university and field of study in a form this site can use was found for any African country.",
        women=None, womensrc=None, gradsrc="Estimated from Leiden 2026 research output (OpenAlex where Leiden has none)",
        old="a predecessor’s founding (Al-Azhar’s, 970, is the oldest here)", brand="Field mix estimated from CWTS Leiden Ranking 2026 and OpenAlex research output",
        data="", gov="any university, any government"),
    "south-america": dict(
        name="South America", code="sam", term="South American universities and AI", ph="Search by name, city or country, e.g. S\u00e3o Paulo, Santiago, Bogot\u00e1",
        meta="{n} universities in 9 countries, from Brazil and Chile to Peru and Colombia",
        parts=[("BR", "Brazil"), ("AN", "Andean countries"), ("SC", "Southern Cone"), ("GU", "The Guianas")],
        lede="{n} universities in nine countries: 116 in Brazil, 25 in Chile, 19 in Colombia, 12 in Ecuador, 11 in Argentina, 10 in Peru and one or two in each of Uruguay, Paraguay and Venezuela.",
        graduates="<b>This site has no figures on graduates by university and field of study for any South American country.</b> The field mix of all {est} is <b>estimated from their research output</b>, so every mark is hollow, and AI exposure here is the exposure of what a university publishes, not of what it teaches.",
        who="<b>Universities.</b> {n} in nine countries, the ones in the CWTS Leiden Ranking Open Edition 2026, which lists only universities with enough papers in the Web of Science. That threshold is why Brazil, which publishes most of the continent\u2019s research, holds more than half of them, and why countries with smaller research systems appear with one or two universities or not at all.",
        real=None,
        est="<b>Field mix: estimated from research (every university).</b> No table of graduates by university and field of study in a form this site can use was found for any South American country.",
        women=None, womensrc=None, gradsrc="Estimated from Leiden 2026 research output (OpenAlex where Leiden has none)",
        old="a predecessor\u2019s founding (San Marcos\u2019s, 1551, is the oldest here)", brand="Field mix estimated from CWTS Leiden Ranking 2026 and OpenAlex research output",
        data="", gov="any university, any government"),
}


def note(html, start, new):
    """Replace the note (one <li>) that starts with `start`; new=None takes it out."""
    pat = re.compile(r"      <li>(?:<b>)?" + re.escape(start) + r".*?</li>\n", re.S)
    assert len(pat.findall(html)) == 1, start
    return pat.sub(lambda m: "" if new is None else f"      <li>{new}</li>\n", html)


def source_note(A, parts, names):
    """How much of the picture goes with where the field data comes from, and with the part of the region."""
    pc = lambda v: f"{round(100 * v)}%"
    e, r = A["eta"]["field source"], A["eta"]["region"]
    top = sorted(((k, v) for k, v in e.items() if not k.startswith("pc")), key=lambda kv: -kv[1])[:3]
    lab = {f["key"]: re.sub(r" \(.*", "", f["label"]) for f in A["features"]}
    label = lambda k: lab[k] if lab[k][:2] in ("AI", "ST") else lab[k][0].lower() + lab[k][1:]
    return e, r, pc, ", ".join(f"{label(k)} ({pc(v)})" for k, v in top)


def page(folder, c):
    u = pd.read_csv(ROOT / folder / "data" / "universities.csv", keep_default_na=False, na_values=[""])
    A = json.loads((ROOT / folder / "data" / "analysis.json").read_text())
    est, n = int((u.field_source == "research proxy").sum()), len(u)
    k = dict(n=nf(n), est=nf(est), real=nf(n - est), nowomen=nf(int(u.women.isna().sum())))
    M = len(A["features"])                                       # 11 measures where women are one of them, else 10
    s = TEMPLATE

    def sub(old, new, times=1):
        nonlocal s
        assert s.count(old) == times if times else old in s, (folder, s.count(old), old[:100])
        s = s.replace(old, new)

    t = lambda x: x.format(**k)
    meta_old = "286 universities in Turkey, Iran, Israel and the Arab states of West Asia"
    sub(meta_old, t(c["meta"]), 0)
    s = re.sub(r"286 universities: every one in Turkey.*?labelled “estimated”\.", lambda m: t(c["lede"]) + " Every university is placed by how much of its graduates' typical work AI can already do, how famous it is, and "
               + f"{M - 2} more measures of research and field mix. Then PCA, UMAP and a Bonsai tree sort out which universities really resemble each other, across borders. " + t(c["graduates"]), s, count=1, flags=re.S)
    sub('data-current="middle-east"', f'data-current="{folder}"')
    sub("Search in English, Turkish, Arabic, Persian or Hebrew, e.g. Ankara, Tehran, بغداد", c["ph"])
    # the notes
    s = note(s, "Universities.", t(c["who"]))
    s = note(s, "Field mix: graduates (Turkey).", t(c["real"]) if c["real"] else None)
    m = re.search(r"For these 166 universities the field mix is estimated from research output: .*?(?=</li>)", s, re.S).group(0)
    how = m.replace("For these 166 universities the", "The").replace(" In Turkey, where both are known, the estimate tracks the graduate-based AI exposure with r 0.66 (rank correlation 0.53).", "")
    assert "Turkey" not in how
    s = note(s, "Field mix: estimated from research (everywhere else", t(c["est"]) + " " + how)
    sub(" (estimated fields, outside Turkey). In Turkey, scoring from broad fields alone keeps the universities' order with Spearman ρ 0.87.", " (estimated fields where graduates are not known).")
    a = s.index("      <li><b>Women and size</b>"); b = s.index("<b>Research</b>: papers and highly cited papers", a)
    s = s[:a] + "      <li>" + (f"<b>Women</b>: {t(c['women'])} " if c["women"] else "<b>Women and size</b> are not known for these universities. ") + s[b:]
    sub("for every university (full counting for papers, fractional counting for the top-10% share, 2021–2024).",
        f"(full counting for papers, fractional counting for the top-10% share, 2021–2024) for {nf(int((~u.pubs_est.astype(bool)).sum()))} universities. For the others both are estimated from OpenAlex and marked.")
    sub("a predecessor's founding (Istanbul University's, 1453)", c["old"])
    sub(", matched to the universities here via Wikidata identifiers and English names, and by hand for six whose names differ (such as KFUPM and Tekirdağ Namık Kemal).", ", matched to the universities here via Wikidata identifiers and names.")
    e, r, pc, top = source_note(A, None, None)
    if c["real"]:
        s = note(s, "Does the data source drive the picture?", f"<b>Does the data source drive the picture?</b> {'Partly, because it goes with the country.' if max(e['pc1'], e['pc2'], e['pc3']) >= .1 else 'Hardly.'} Whether the field mix is real or estimated explains {pc(e['pc1'])} of the variation in PCA 1, {pc(e['pc2'])} in PCA 2 and {pc(e['pc3'])} in PCA 3; "
                 f"the measures it splits most are {top}. Estimated field mixes are smoother than real ones (a research profile never puts all of a university in one field), so estimated universities sit closer together on the field measures than real ones would. "
                 f"The part of {c['name']} explains {pc(r['pc1'])} of PCA 1 and {pc(r['pc2'])} of PCA 2. Use the field-data chips above the chart to see either group alone.")
    else:
        s = note(s, "Does the data source drive the picture?", f"<b>Does the part of the continent drive the picture?</b> It explains {pc(r['pc1'])} of the variation in PCA 1, {pc(r['pc2'])} in PCA 2 and {pc(r['pc3'])} in PCA 3. Every field mix here is estimated and smoother than a real one, so the universities look more alike on the field measures than they are.")
    gaps = int(sum(len(v) for v in A["imputed"].values()))
    sub("One missing founding year is filled with the median for PCA and UMAP, and given a very wide error bar for Bonsai.",
        f"{word(gaps).capitalize()} missing value{'s are' if gaps != 1 else ' is'} filled with the median for PCA and UMAP, and given {'very wide error bars' if gaps != 1 else 'a very wide error bar'} for Bonsai." if gaps else "")
    # the measures
    a, b = s.index('    { key: "women", label: "Women (Turkey)"'), s.index('    { key: "rank_me", label:')
    women = (f'''    {{ key: "women", label: "Women", long: "Women among graduates (%)", basis: "Data", fmt: pct, tick: pct, lo: "fewer women", hi: "more women",
      desc: "{t(c['women'])}", src: "{c['womensrc']}" }},\n''') if c["women"] else ""
    s = s[:a] + women + s[b:]
    sub("real bachelor's-level graduates in Turkey; a mix estimated from research output elsewhere (tested against real graduates: r 0.71)",
        "real graduates where a country publishes them, elsewhere a mix estimated from research output (tested against real graduates: r 0.71)" if c["real"] else "here a mix estimated from research output (tested against real graduates elsewhere: r 0.71)")
    sub("Microsoft Research Working with AI v1.1 × Turkey: YÖK graduates 2023–2024; elsewhere estimated from Leiden 2026 research output", "Microsoft Research Working with AI v1.1 × " + c["gradsrc"][0].lower() * (not c["real"]) + c["gradsrc"][0] * bool(c["real"]) + c["gradsrc"][1:])
    sub("Turkey: YÖK graduates 2023–2024; elsewhere estimated from Leiden 2026 research output", c["gradsrc"], 4)
    sub("Outside Turkey this is estimated from research output (hollow marks), and only roughly.", "For some universities this is estimated from research output (hollow marks), and only roughly." if c["real"] else "Estimated from research output, and only roughly.", 4)
    sub("Scientific papers 2021–2024 in the Leiden Ranking (full counting).", PAPERS)
    sub("2021–2024, fractional counting). 10% is the world average.", CITED)
    sub('[["TR", "--fam1", "Turkey"], ["IR", "--fam2", "Iran"], ["IL", "--fam3", "Israel"], ["GULF", "--fam4", "Arabian Peninsula (Gulf states and Yemen)"], ["LEV", "--fam5", "Iraq and the Levant"]]', f"[{FAM(c['parts'])}]")
    s = re.sub(r'desc: "Where the university is: .*?", src: "Leiden Ranking registry"', lambda m: f'desc: "Where the university is: {", ".join(n for _, n in c["parts"][:-1])} or {c["parts"][-1][1]}.", src: "Each country\'s table; ROR"', s, count=1)
    sub('"Graduates by field (Turkey, YÖK)"', '"Graduates by field"')
    sub("real graduates by field of study (Turkey, from YÖK), or an estimate from its research output in Leiden's five main fields (everywhere else)", "real graduates by field of study, or an estimate from its research output in Leiden's five main fields")
    sub('src: "YÖK 2023–2024; research proxy on CWTS Leiden Ranking 2026"', f'src: "{c["gradsrc"]}"')
    sub("field mix from real graduates (Turkey)", "field mix from real graduates")
    sub('src: "YÖK; research proxy"', f'src: "{c["gradsrc"]}"')
    sub("p.state === \"TR\" ? \"Türkiye\" : \"\", ", "")
    sub("Field mix: bachelor's-level graduates 2023–2024 by faculty (YÖK).", "Field mix: graduates by field of study.")
    sub("Turkey's faculties are put onto ISCED-F in <code>middle-east/scripts/tr_fields.py</code>, and the research proxy is <code>world/scripts/research_proxy.py</code>: judgement calls and a fitted model, made with Claude.",
        "The research proxy is <code>world/scripts/research_proxy.py</code>. These are judgement calls and a fitted model, made with Claude." + (" The UK, US and Canadian classes of subjects have mixes of their own, set the same way." if c["real"] else ""))
    # the ready-made views
    if c["women"]:
        sub('["Turkey: women × AI exposure",', '["Women × AI exposure",')
    else:
        for v in ("AI × fame: graduates or estimated", "UMAP by field data", "Turkey: women × AI exposure"):
            s, k2 = re.subn(r'    \["' + re.escape(v) + r'".*?\],\n', "", s); assert k2 == 1, v
        for v in ('x: "region", y: "ai", z: null, c: "field"', 'x: "ai", y: null, z: null, c: "field"'):
            sub(v, v.replace('"field"', '"region"'))
    # footer, comments, exports
    s = re.sub(r"Turkey: Yükseköğretim Kurulu \(YÖK\).*?downloaded December 2026\. ", lambda m: c["data"], s, count=1, flags=re.S)
    sub("CWTS Leiden Ranking Open Edition 2026, including its main-field publication counts (CC0).", "CWTS Leiden Ranking Open Edition 2026, including its main-field publication counts (CC0). OpenAlex (CC0).")
    sub("any university, YÖK, any government", c["gov"])
    sub("Built with Claude (Opus 5.5) as a test", "Built with Claude (Opus 5.6) as a test")
    sub("Comments: Middle Eastern universities and AI", "Comments: " + c["term"])
    sub("YÖK higher-education statistics 2023–2024 (Turkey); field mix elsewhere estimated from CWTS Leiden Ranking 2026 research output", c["brand"])
    sub("cooked-whatif/middle-east\"", f'cooked-whatif/{folder}"')
    s = s.replace("me-universities-", f"{folder}-universities-").replace("the Middle East", c["name"])
    s = s.replace("10 measures", f"{M} measures").replace("10 standardised measures", f"{M} standardised measures")
    left = [m for m in re.findall(r".{0,40}(?:Turk|YÖK|Tehran|Ankara|West Asia|middle-east|Persian|\b286\b|\b166\b).{0,30}", re.sub(r'<script type="application/ld\+json">.*?</script>|<!-- brand -->.*?<!-- /brand -->', "", s, flags=re.S))
            if "a href" not in m and "Turkey is on" not in m and "Turkey and Kazakhstan" not in m]
    assert not left, (folder, left)
    (ROOT / folder / "index.html").write_text(s, encoding="utf-8")
    print(folder, k, M, "measures", round(len(s) / 1024), "KB")


def middle_east():
    """The one note of the template that carries results of the analysis."""
    A = json.loads((ROOT / "middle-east" / "data" / "analysis.json").read_text())
    e, r, pc, top = source_note(A, None, None)
    s = re.sub(r"Field source explains .*?\)\. (?=Estimated field mixes)", lambda m: f"Field source explains {pc(e['pc1'])} of the variation in PCA 1, {pc(e['pc2'])} in PCA 2 and {pc(e['pc3'])} in PCA 3; the measures it splits most are {top}. ", TEMPLATE, count=1)
    s = re.sub(r"Region explains \d+% of PCA 1 and \d+% of PCA 2\.", f"Region explains {pc(r['pc1'])} of PCA 1 and {pc(r['pc2'])} of PCA 2.", s, count=1)
    (ROOT / "middle-east" / "index.html").write_text(s, encoding="utf-8")


if __name__ == "__main__":
    middle_east()
    for f, c in R.items():
        page(f, c)
