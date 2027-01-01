"""Company money and more foundations -> hosts_private.csv: funder, place, host, hostid, year, n, amount. Host names only; people are never kept.

Reads what was downloaded to dl/priv (see funding/README.md): OpenAlex's bulk award files reduced to funder, year, host; Open Payments research
payments by recipient; HERD; the REF 2021 environment data; Japan's ministry tables; Taiwan's table R2; the Swedish, Norwegian and Australian statistics;
ClinicalTrials.gov; the Research Portal Denmark; the JSPS fellowship lists. Needs duckdb and openpyxl.
"""
import collections, csv, glob, io, json, re, zipfile
import duckdb, openpyxl
P = "dl/priv/"
A = collections.defaultdict(lambda: [0, 0.0])


def add(f, pl, h, hid, y, n, a):
    v = A[f, pl or "", re.sub(r"\s+", " ", h or "").strip(), hid or "", y or 0]
    v[0] += n
    v[1] += a or 0


# 1 foundations in OpenAlex's award files: id, key, place where hosts are looked up first, list used, currency (none: counts only), first and last year
OA = """F4320306230|American Heart Association|US|aha_report_builder|USD|2015|2026
F4320306095|American Cancer Society|US|crossref_work|USD|2003|2026
F4320306219|Alzheimer's Association|US|alz_association||2008|2026
F4320306147|Brain & Behavior Research Foundation|US|bbrf_narsad|USD|1987|2026
F4320306253|Beckman Foundation|US|beckman_awarded_scientists||1991|2026
F4320308990|BrightFocus|US|brightfocus_grant_search|USD|1994|2026
F4320309446|Helmsley|US|helmsley_grants|USD|2009|2026
F4320306082|HHMI|US|hhmi_scientist_pages||1951|2026
F4320306136|Michael J. Fox Foundation|US|mjff_funded_studies||2000|2026
F4320306183|McDonnell Foundation|US|jsmf|USD|1987|2025
F4320306202|Moore Foundation|US|moore_foundation|USD|2001|2026
F4320306148|Pew|US|pew_biomed||1985|2025
F4320306151|Sloan Foundation|US|sloan_foundation|USD|2008|2026
F4320306193|Templeton|US|templeton_wp|USD|2011|2026
F4320311238|Brain Canada|CA|brain_canada|CAD|2004|2026
F4320334576|Canadian Cancer Society|CA|ccs_funding_results|CAD|2017|2026
F4320311169|Cancer Research Society|CA|crs_operating_grant_results|CAD|2015|2023
F4320309807|Takeda Science Foundation|JP|takeda_bopdb||2009|2025
F4320310760|Uehara|JP|uehara_report_search||1985|2023
F4320309785|Naito|JP|naito_foundation_grants|JPY|2006|2026
F4320323467|Mochida|JP|mochida_recipient_lists||2001|2025
F4320310657|Sumitomo Foundation|JP|sumitomo_foundation_grant_lists|JPY|2010|2025
F4320325276|Iketani|JP|iketani_grants_search||2005|2026
F4320320882|Volkswagen Foundation|DE|volkswagen_foundation_projektdatenbank|EUR|2004|2026
F4320309895|Carl Zeiss Foundation|DE|carl_zeiss_stiftung|EUR|2016|2026
F4320310707|Wilhelm Sander|DE|wss_foerderprojekte|EUR|1976|2026
F4320321179|Telethon|IT|telethon|EUR|1991|2026
F4320322777|KWF|NL|kwf||2017|2026
F4320322659|Riksbankens Jubileumsfond|SE|rj_jubileumsfond_grants|SEK|2000|2026
F4320323766|Swedish Childhood Cancer Fund|SE|barncancerfonden_beviljade_anslag|SEK|2014|2026
F4320322327|Wallenberg|SE|kaw_wallenberg_projects||2011|2026
F4320323760|Sigrid Juselius|FI|sigrid_juselius_grant_lists||2019|2026
F4320322282|Jane and Aatos Erkko|FI|jaes_donations_granted|EUR|2005|2026
F4320320904|Croucher|HK|croucher_fellows_and_scholars||1981|2026
F4320325580|India Alliance|IN|india_alliance_europepmc_grist|INR|2009|2024
F4320320442|Heart Foundation|AU|nhf_australia_grant_recipients||2018|2025
F4320320438|National Breast Cancer Foundation|AU|nbcf_research_projects||2015|2026"""
db = duckdb.connect()
db.execute("set threads=4")
for L in OA.split("\n"):
    fid, key, pl, prov, cur, lo, hi = L.split("|")
    k = 0
    for y, aff, icc, affc, iid, iname, c, n, a in db.execute(f"select y, aff, icc, affc, iid, iname, cur, sum(n), sum(a) from '{P}oa/*.parquet' where fid like '%/{fid}' and prov = ? group by all", [prov]).fetchall():
        if key == "Sigrid Juselius" and (y or 0) < 2019:      # no hosts in the earlier lists
            continue
        y = y if y and int(lo) <= y <= int(hi) else 0
        add(key, icc or affc or "?" + pl, (aff or iname or "") + "|" + (iname or ""), (iid or "").split("/")[-1], y, int(n), float(a or 0) if cur and (c == cur or key == "American Cancer Society") else 0)   # the society's list names no currency: dollars
        k += int(n)
    print(f"{key:38}{k}")

# 2 Denmark's foundations
DK = {"Novo Nordisk Foundation": "Novo Nordisk Foundation", "Carlsberg Foundation": "Carlsberg Foundation", "Lundbeck Foundation": "Lundbeck Foundation", "Villum Foundation": "Villum Foundation", "Velux Foundation": "Velux Foundation"}
names = collections.Counter()
for g in json.load(open(P + "dk_grants.json")):
    f = next((v for k, v in DK.items() if k.split()[0].lower() in str(g["f"]).lower()), None)
    if not f:
        continue
    names[g["f"]] += 1
    o = next((x for x in g["org"] or [] if x.get("role") == "Main organisation"), (g["org"] or [{}])[0])
    host = re.sub(r"^[A-ZÆØÅ]{2,5} (?=[A-Z])", "", o.get("name") or "")
    if len(host) > 80 or re.search(r"\b(I|my|PhD|we)\b", host):      # a few hold free text instead of a name
        host = ""
    add(f, (o.get("country") or "dk").upper(), host, "", int(g["y"]), 1, float(g["a"] or 0))
print(names)

# 3 United States: what drug and device makers report having paid for research; own names, and those of companies the group already owned at the end of 2019
CO = [("Pfizer", r"pfizer|wyeth|hospira|medivation|array bio"), ("Lilly", r"\blilly\b|loxo"), ("Novartis", r"novartis|avexis|advanced accelerator app"), ("Merck Sharp & Dohme", r"merck sharp"), ("AstraZeneca", r"astrazeneca|medimmune|acerta"),
      ("AbbVie", r"abbvie|pharmacyclics|stemcentrx"), ("Roche", r"genentech|roche\b|ventana|foundation medicine|spark therap"), ("Moderna", r"^moderna"), ("Johnson & Johnson", r"janssen|johnson ?(&|and) ?johnson|actelion|ethicon|biosense webster|depuy|medical device business serv|auris health"),
      ("Amgen", r"^amgen"), ("Bristol Myers Squibb", r"squibb|celgene|juno therap"), ("GSK", r"glaxosmithkline|\bgsk\b|viiv|tesaro"), ("Sanofi", r"sanofi|genzyme|bioverativ"), ("Regeneron", r"regeneron"), ("Takeda", r"takeda|shire\b|millennium pharm|baxalta|ariad"), ("Boehringer Ingelheim", r"boehringer"), ("Gilead", r"^gilead|kite pharma")]
CO = [(k, re.compile(r, re.I)) for k, r in CO]
seen = collections.defaultdict(collections.Counter)
for y in range(2019, 2026):
    for t, e, h, city, st, cc, co, n, a in json.load(open(f"{P}cms/{y}.json")):
        k = next((k for k, r in CO if r.search(co)), None)
        if k:
            seen[k][co] += a
        host = (h or e or "").strip()
        pl = "US" if cc in ("United States", "", None) else "?" + cc
        for f in ["Open Payments"] + ([k] if k else []):
            add(f, pl, host + "|" + (st or "") if host else "", "city:" + (city or "").upper().strip(" .,") if host else "", y, int(n), float(a))
for k, _ in CO:
    print(f"{k:22}{sum(seen[k].values()) / 1e6:7.0f}m ", "; ".join(f"{a} {b / 1e6:.0f}" for a, b in seen[k].most_common(9)))

# 4 United States: NSF's yearly survey of universities (HERD), money from business and from non-profit organisations, thousand dollars
def herd():
    for y in range(2016, 2026):
        if y == 2020:
            rows = csv.DictReader(open(P + "herd/2020_source.csv", encoding="latin-1"))
        else:
            z = zipfile.ZipFile(f"{P}herd/{y}.zip")
            rows = csv.DictReader(io.TextIOWrapper(z.open(next(x for x in z.namelist() if x.lower().endswith(".csv"))), encoding="latin-1"))
        for r in rows:
            q = r["questionnaire_no"].strip()
            if r.get("question", "Source") == "Source" and q in ("01.c", "01.d") and not (r.get("column") or "").strip() and float(r["data"] or 0):
                yield y, q, r["inst_name_long"], r["ipeds_unitid"], float(r["data"])
t = collections.Counter()
for y, q, name, unit, a in herd():
    add("HERD business" if q == "01.c" else "HERD nonprofit", "US", name, "ipeds:" + str(unit or "").strip().split(".")[0], y, 0, a * 1e3)
    t[q, y] += a / 1e6
print("HERD", {k: round(v, 2) for k, v in sorted(t.items())})

# 5 United Kingdom: research income in the REF 2021, pounds, seven academic years from 2013-14
ws = openpyxl.load_workbook(P + "ref/env.xlsx", read_only=True)["ResearchIncome"]
ws.reset_dimensions()
on, t = False, collections.Counter()
for r in ws.iter_rows(values_only=True):
    if r and r[0] == "Institution UKPRN code":
        on = True
        continue
    if on and r[1] and r[8]:
        s = str(r[8])
        f = "REF business" if re.search(r"industry,? commerce", s, re.I) else "REF charities" if re.search(r"charit", s, re.I) else None
        t[s] += float(r[13] or 0) / 1e6
        if f and "total" not in s.lower():
            add(f, "GB", str(r[1]), "", 2013, 0, float(r[13] or 0))
print("REF", {k: round(v) for k, v in t.items()})

# 6 Japan: what companies paid universities, thousand yen, with the number of projects; 2021 is not on the ministry's pages
DOM = {2: "（合計）", 31: "受託-（合計）", 32: "治験等合計"}
for y in (2018, 2019, 2020, 2022, 2023, 2024):
    for form in (2, 31, 32):
        ws = openpyxl.load_workbook(f"{P}mext/yr/{y}_{form}.xlsx", read_only=True, data_only=True).worksheets[0]
        ws.reset_dimensions()
        R = list(ws.iter_rows(values_only=True))
        R = [list(r) + [None] * (len(R[0]) - len(r)) for r in R]
        H = [str(x or "") for x in R[0]]
        def pick(money):
            w = "受入額" if money else "件数"
            if form == 2:
                i = [next(j for j, h in enumerate(H) if h.replace("\n", "").startswith("（合計）") and w in h)] + [j for j, h in enumerate(H) if w in h and "外国企業" in h]
            elif form == 31:
                i = [next(j for j, h in enumerate(H) if h.startswith("受託") and "（合計）" in h and w in h)] + [j for j, h in enumerate(H) if h.startswith("受託") and w in h and "外国企業" in h]
            else:
                i = [j for j, h in enumerate(H) if h.startswith("治験等合計") and w in h and ("国内企業計" in h or "外国企業" in h)]
            return i
        m, n = pick(True), pick(False)
        assert len(m) == 2 and len(n) == 2, (y, form, [H[j] for j in m], [H[j] for j in n])
        tot = [0, 0]
        for r in R[2:]:
            v = [float(r[j] or 0) if isinstance(r[j], (int, float)) else 0 for j in m + n]
            if r[0] and any(v):
                add("MEXT companies", "JP", str(r[0]), "", y, int(v[2] + v[3]), (v[0] + v[1]) * 1e3)
                tot[0] += v[0] + v[1]
                tot[1] += v[2] + v[3]
        print("MEXT", y, form, round(tot[0] / 1e6, 2), "bn yen of", round(sum(float(R[1][j] or 0) for j in m) / 1e6, 2), int(tot[1]), "projects of", int(sum(float(R[1][j] or 0) for j in n)))

# 6b Taiwan: what companies, state-owned and private, paid for cooperation projects, by calendar year, NT$
t = collections.Counter()
for r in openpyxl.load_workbook(P + "tw/r2.xlsx", read_only=True, data_only=True).worksheets[0].iter_rows(values_only=True, min_row=3):
    if r[0] and re.fullmatch(r"1\d\d", str(r[0])) and r[4]:
        assert float(r[6]) == float(r[7]) + float(r[8]) + float(r[9]), r
        add("UDB companies", "TW", str(r[4]), "", int(r[0]) + 1911, 0, float(r[8]))
        t[int(r[0]) + 1911] += float(r[8]) / 1e6
print("Taiwan, companies, NT$m", {k: round(v) for k, v in sorted(t.items())})

# 7 Sweden, every other year, SEK million; Norway, NOK thousand; Australia, dollars
for r in csv.DictReader(open(P + "scb.csv", encoding="utf8")):
    f = {"00228": "SCB companies", "00234": "SCB companies", "00230": "SCB nonprofit", "00235": "SCB nonprofit"}.get(r["source"])
    if f and r["inst"] != "all higher education institutions":
        add(f, "SE", r["inst"].strip("* "), "", int(r["year"]), 0, float(r["msek"]) * 1e6)
for r in json.load(open(P + "dbh902.json")):
    y = int(r["Årstall"])
    if y >= 2009:
        for f, ks in (("DBH business", ("Bidrag næringsliv", "Oppdrag næringsliv")), ("DBH organisations", ("Bidrag organisasjoner", "Oppdrag organisasjoner"))):
            a = sum(float(r[k] or 0) for k in ks if r[k] not in (None, "None"))
            if a:
                add(f, "NO", r["Institusjonsnavn"], "", y, 0, a * 1e3)
for L in open(P + "au/herdc.txt", encoding="utf8"):
    name, v = L.rstrip("\n").split("|")
    for i, x in enumerate(v.split(";")):
        b, g = map(float, x.split(","))
        add("HERDC companies", "AU", name.strip(), "", 2017 + i, 0, b)
        add("HERDC philanthropy", "AU", name.strip(), "", 2017 + i, 0, g)

# 8 the whole world: trials led by a university or hospital with a company taking part
NOTCO = re.compile(r"trygfonden|institut pasteur|emmes|foundation|university|hospital|institute of health|ministry|association|society\b", re.I)
for nct, lead, cls, ind, y, typ in json.load(open(P + "ctgov.json")):
    if [i for i in ind if not NOTCO.search(i)]:
        add("ClinicalTrials.gov", "*", lead, "", int(y) if y and 1990 <= int(y) <= 2026 else 0, 1, 0)

# 9 JSPS fellowships
for h, y, k, n in csv.reader(open(P + "jspsf.csv", encoding="utf8")):
    add("JSPS fellowships", "JP", h, "", int(y), int(n), 0)

w = csv.writer(open("hosts_private.csv", "w", newline="", encoding="utf8"))
w.writerow("funder place host hostid year n amount".split())
for k, v in sorted(A.items(), key=lambda z: tuple(map(str, z[0]))):
    w.writerow([*k, v[0], round(v[1], 2)])
T = collections.defaultdict(lambda: [0, 0.0])
for k, v in A.items():
    T[k[0]][0] += v[0]
    T[k[0]][1] += v[1]
print(len(A), "rows")
for k, v in T.items():
    print(f"{k:40}{v[0]:>9}{v[1] / 1e6:>12.1f}m")
