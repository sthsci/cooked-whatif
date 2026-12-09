"""
Build the South and Southeast Asia universities table.

    python3 -I scripts/build_table.py      # writes data/universities.csv, data/fields.csv

Universities (scripts/unis.py): every university in the CWTS Leiden Ranking Open Edition 2026 in India, Pakistan,
Bangladesh, Sri Lanka, Nepal, Singapore, Malaysia, Indonesia, Thailand, Vietnam, the Philippines, Brunei and Cambodia.

Field mix: none of these countries publishes open graduate numbers by university and field of study (Malaysia's
Ministry of Higher Education and Singapore's Ministry of Education publish graduates by university, but by field only
for all universities together; Thailand's, Indonesia's and India's portals block automated downloads). So every
university's field mix is the research-field proxy of world/scripts/research_proxy.py: its papers in Leiden's five
main fields (and words in its name) turned into an estimated mix of graduates over the eleven ISCED-F broad fields,
with AI exposure and hands-on work scored from that mix. field_source is "research proxy" for all.

Official student data, where it exists, fills the columns it covers: women's share of graduates and the number of
graduates for Malaysia's 20 public universities (Statistik Pendidikan Tinggi 2024, scripts/read_my_mohe.py:
bachelor's and master's graduates, 2024) and Singapore's five autonomous universities in Leiden (data.gov.sg,
scripts/read_sg_moe.py: all graduates, 2025). Elsewhere these are left empty and not used in the analysis.

Research: Leiden papers 2021-2024 (fractional counting, core publications) and the share in the world's top 10% most
cited; every university here is in Leiden. Fame: Wikipedia language editions (Wikidata sitelinks). Age: Wikidata.
"""
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
sys.path.insert(0, str(ROOT / "scripts"))
import unis  # noqa: E402

YEAR = 2026
BROAD = {"00": "Generic programmes", "01": "Education", "02": "Arts and humanities", "03": "Social sciences, journalism and information",
         "04": "Business, administration and law", "05": "Natural sciences, mathematics and statistics",
         "06": "Information and communication technologies", "07": "Engineering, manufacturing and construction",
         "08": "Agriculture, forestry, fisheries and veterinary", "09": "Health and welfare", "10": "Services"}
COUNTRY_NAME = {v[0]: k for k, v in unis.COUNTRIES.items()}
COUNTRY_NAME["PH"] = "the Philippines"
MY_ROR = {"UM": "00rzspn62", "USM": "02rgb2k63", "UKM": "00bw8d226", "UPM": "02e91jd64", "UTM": "026w31v75", "UUM": "01ss10648",
          "UIAM": "03s9hs139", "UNIMAS": "05b307002", "UMS": "040v70252", "UPSI": "005bjd415", "UiTM": "030847t23",
          "UniSZA": "00bnk2e50", "UMT": "02474f074", "USIM": "020ast312", "UTHM": "01c5wha71", "UTeM": "01xb6rs26",
          "UMPSA": "01704wp68", "UNIMAP": "00xmkb790", "UMK": "0463y2v87", "UPNM": "00t53pv34"}
NAME = {"03qvjzj64": "St. John's National Academy of Health Sciences"}
NAME_FIX = [("New Dehli", "New Delhi")]
# short labels for the chart
SHORT = {"01tgyzw49": "NUS", "02e7b5302": "NTU Singapore", "050qmg959": "SMU", "01v2c2791": "SIT", "05j6fvn87": "SUTD",
         "00rzspn62": "Universiti Malaya", "02rgb2k63": "USM", "00bw8d226": "UKM", "02e91jd64": "UPM", "026w31v75": "UTM",
         "030847t23": "UiTM", "03s9hs139": "IIUM", "01ss10648": "UUM", "05b307002": "UNIMAS", "040v70252": "UMS",
         "005bjd415": "UPSI", "00bnk2e50": "UniSZA", "02474f074": "UMT", "020ast312": "USIM", "01c5wha71": "UTHM",
         "01xb6rs26": "UTeM", "01704wp68": "UMPSA", "00xmkb790": "UniMAP", "0463y2v87": "UMK", "00t53pv34": "UPNM",
         "048g2sh07": "UTP", "050pq4m56": "UTAR", "03kxdn807": "UNITEN", "04zrbnc33": "Multimedia Univ", "026wwrx19": "UniKL",
         "05bk57929": "IISc", "01ztcvt22": "IISc", "053rcsq61": "AcSIR", "04gx72j20": "BHU", "04gzb2213": "Delhi Univ",
         "02dwcqs71": "AIIMS New Delhi", "02xzytt36": "Manipal", "00qzypv28": "VIT", "050113w36": "SRM",
         "0190ak572": "JNU", "03kw9gc02": "AMU", "00ha14p11": "Jamia Millia", "02ap6vq31": "Panjab Univ",
         "00hhrbd92": "Anna Univ", "02af4h012": "Jadavpur", "01e7v7w47": "Calcutta Univ", "0558dym53": "PGIMER",
         "001p3jz28": "BITS Pilani", "02n9z0v62": "Amrita", "008s7jv08": "Homi Bhabha NI",
         "0116gfb32": "UI", "03ke6d638": "UGM", "00apj8t60": "ITB", "04ctejd88": "Airlangga", "00xqf8t64": "Padjadjaran",
         "01znkr924": "Mahidol", "028wp3y58": "Chulalongkorn", "05m2fqn25": "Chiang Mai", "03cq4gr50": "Khon Kaen",
         "0575ycz84": "Prince of Songkla", "05gzceg21": "Kasetsart", "002yp7f20": "Thammasat",
         "00waaqh38": "VNU Ho Chi Minh City", "02jmfj006": "VNU Hanoi", "0574eex11": "HUST Hanoi",
         "011maz450": "Punjab Univ (Lahore)", "04s9hft57": "Quaid-i-Azam", "03w2j5y17": "NUST", "00nqqvk19": "COMSATS",
         "05wv2vq37": "Dhaka Univ", "02rg1r889": "Tribhuvan", "02phn5242": "Colombo", "02qnf3n86": "UBD",
         "03tbh6y23": "UP Diliman", "030s54078": "UP Los Baños", "01rrczv41": "UP Manila", "04xftk194": "De La Salle",
         "00d25af97": "Santo Tomas", "04jpmg381": "UHS Cambodia"}
RULES = [(r"^Indian Inst Technol \(Indian Sch Mines\)", "IIT (ISM) Dhanbad"), (r"^Indian Inst Technol (.+)", r"IIT \1"),
         (r"^Indian Inst Sci Educ & Res (.+)", r"IISER \1"), (r"^Indian Inst Informat Technol (.+)", r"IIIT \1"),
         (r"^Indian Inst Management (.+)", r"IIM \1"), (r"^All India Inst Med Sci - (.+)", r"AIIMS \1"),
         (r"^All India Inst Med Sci (.+)", r"AIIMS \1"), (r"^Natl Inst Technol - (.+)", r"NIT \1"), (r"^Natl Inst Technol (.+)", r"NIT \1"),
         (r"^Univ Islam Negeri (.+)", r"UIN \1"), (r"^Inst Agama Islam Negeri (.+)", r"IAIN \1"),
         (r"\bNew Dehli\b", "New Delhi"), (r"\bUniv\b", "Univ"), (r"\bTechnol\b", "Tech"), (r"\bNatl\b", "Nat")]


# ranked entries whose Wikidata identifiers and names do not match: ROR -> THE slug / ARWU slug
THE_ID = {"00k8zt527": "kiit-university"}
ARWU_ID = {"0034me914": "saveetha-university-1"}


def short_of(ror, leiden_short):
    if ror in SHORT:
        return SHORT[ror]
    s = leiden_short
    for a, b in RULES:
        s = re.sub(a, b, s)
    return s


def norm(s):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\bthe\b", "", str(s).lower().replace("&", "and")))


def main():
    u0 = unis.load()
    wd = pd.read_csv(SRC / "wikidata.csv", dtype=str).fillna("")
    wd["sl"] = pd.to_numeric(wd.sitelinks, errors="coerce").fillna(0)
    wd = wd.sort_values("sl", ascending=False).drop_duplicates("ror").set_index("ror")
    lei = pd.read_csv(SRC / "leiden_open_2026_sa.csv", dtype={"ror": str}).drop_duplicates("ror").set_index("ror")
    num = lambda v: float(str(v).replace(",", ""))
    oa = pd.read_csv(SRC / "openalex_works.csv", dtype={"ror": str}).drop_duplicates("ror").set_index("ror")
    px = pd.read_csv(SRC / "research_proxy.csv", dtype={"ror": str}).drop_duplicates("ror").set_index("ror")
    the = pd.read_csv(SRC / "the_wur_2027_sa.csv", dtype=str).fillna("")
    arwu = pd.read_csv(SRC / "arwu_2025_sa.csv", dtype=str).fillna("")
    my = pd.read_csv(SRC / "my_mohe_2024.csv")
    my["ror"] = my.ua.map(MY_ROR)
    assert my.ror.notna().all(), my[my.ror.isna()]
    my = my.set_index("ror")
    sg = pd.read_csv(SRC / "sg_moe.csv", dtype={"ror": str}).set_index("ror")

    the["slug"] = the.url.str.rsplit("/", n=1).str[-1]
    the_by = {**{(c, norm(n)): (r, n) for n, c, r in zip(the.name, the.cc, the["rank"])}, **{s: (r, n) for n, s, r in zip(the.name, the.slug, the["rank"])}}
    arwu_by = {**{(c, norm(n)): (r, n) for n, c, r in zip(arwu.name, arwu.cc, arwu["rank"])},
               **{s.lower(): (r, n) for n, s, r in zip(arwu.name, arwu.slug, arwu["rank"]) if s}}
    matched = set()
    rows, fields_out = [], []
    bai = dict(zip(BROAD, [None] * 11))
    for x in u0.itertuples():
        ror = x.ror
        if ror not in px.index or pd.isna(px.ai.get(ror)):
            print("no field proxy (not in Leiden's field figures), left out:", x.leiden_name, ror)
            continue
        P = px.loc[ror]
        w = wd.loc[ror] if ror in wd.index else None
        L = lei.loc[ror] if ror in lei.index else None
        name = NAME.get(ror, x.leiden_name)
        for a, b in NAME_FIX:
            name = name.replace(a, b)
        names = [name, x.leiden_name] + ([w.label, w.enwiki] if w is not None else [])
        rk_the = the_by.get(THE_ID.get(ror)) or (the_by.get(w.the_id) if w is not None and w.the_id else None) or next((the_by[(x.cc, norm(n))] for n in names if (x.cc, norm(n)) in the_by), None)
        rk_arwu = arwu_by.get(ARWU_ID.get(ror)) or (arwu_by.get(w.arwu_id.lower()) if w is not None and w.arwu_id else None) or next((arwu_by[(x.cc, norm(n))] for n in names if (x.cc, norm(n)) in arwu_by), None)
        matched |= {("THE", rk_the[1])} if rk_the else set()
        matched |= {("ARWU", rk_arwu[1])} if rk_arwu else set()
        founded = int(w.founded) if w is not None and w.founded else None
        sh = {b: float(P[f"f{b}"]) / 100 for b in BROAD}
        tot = sum(sh.values())
        sh = {b: v / tot for b, v in sh.items()}
        ent = -sum(s * math.log(s) for s in sh.values() if s > 0)
        for b in sorted(sh, key=lambda b: -sh[b]):
            fields_out.append(dict(id=x.id, broad=b, field=BROAD[b], share=round(sh[b], 4)))
        # official student data
        grads = women = enrol = foreign = np.nan
        student_source = ""
        if ror in my.index:
            m = my.loc[ror]
            grads = m.bachelors + m.masters
            women = 100 * (m.bachelors_women + m.masters_women) / grads
            enrol, foreign = m.enrolment, 100 * m.enrolment_foreign / m.enrolment
            student_source = "Malaysia MOHE 2024"
        elif ror in sg.index:
            g = sg.loc[ror]
            grads, women, enrol = g.grads, 100 * g.grads_women / g.grads, g.enrolment
            student_source = "Singapore MOE 2025"
        state = w.state if w is not None else ""
        city = w.city if w is not None else ""
        if x.cc == "SG":
            state, city = "", "Singapore"
        where = state or city or COUNTRY_NAME[x.cc]
        rows.append(dict(
            id=x.id, name=name, short=short_of(ror, L["short"] if L is not None else name), ror=ror,
            wikidata=w.wikidata if w is not None else "", enwiki=w.enwiki if w is not None else "",
            country=x.country, cc=x.cc, subregion=x.subregion, region=x.region, where=where, state=state, city=city,
            founded=founded, age=YEAR - founded if founded else np.nan,
            ai=float(P.ai), physical=float(P.physical), stem=float(P.stem), health=float(P.health),
            arts_hums=float(P.arts_hums), business=float(P.business), breadth=round(math.exp(ent), 2),
            field_source=P.field_source, student_source=student_source,
            women=round(women, 1) if not np.isnan(women) else np.nan, grads=grads, enrolment=enrol,
            foreign=round(foreign, 1) if not np.isnan(foreign) else np.nan,
            fame=float(w.sitelinks) if w is not None and w.sitelinks else np.nan,
            leiden_p=num(L.p) if L is not None else np.nan, leiden_top10=num(L.p_top10) if L is not None else np.nan,
            leiden_pp10=float(L.pp_top10) if L is not None else np.nan,
            openalex_works=oa.works_2021_2024.get(ror, np.nan), openalex_cite=oa.mean_citedness_2yr.get(ror, np.nan),
            rank_the=rk_the[0] if rk_the else "", rank_arwu=rk_arwu[0] if rk_arwu else "",
            **{f"f{b}": round(100 * sh[b], 1) for b in BROAD},
        ))
    u = pd.DataFrame(rows)
    print("THE entries not matched:", len([1 for n in the.name if ("THE", n) not in matched]), "of", len(the),
          [(n, c, r) for n, c, r in zip(the.name, the.cc, the["rank"]) if ("THE", n) not in matched and r[:1].isdigit() and int(re.sub(r"\D.*", "", r) or 9999) <= 600])
    print("ARWU entries not matched:", [(n, r) for n, r in zip(arwu.name, arwu["rank"]) if ("ARWU", n) not in matched])
    u["pubs"] = u.leiden_p
    u["top10"] = u.leiden_pp10
    u["n_pubs"] = u.leiden_p
    u["pubs_est"] = False
    u["top10_est"] = False
    u["rank_leiden"] = u.leiden_top10.rank(ascending=False, method="min")
    dup = u.short[u.short.duplicated(keep=False)]
    for i in dup.index:
        u.loc[i, "short"] = f"{u.short[i]} ({u['where'][i] if u['where'][i] != u.short[i] else u.cc[i]})"
    assert not u.short.duplicated().any(), u.short[u.short.duplicated(keep=False)]
    u.to_csv(ROOT / "data" / "universities.csv", index=False)
    pd.DataFrame(fields_out).to_csv(ROOT / "data" / "fields.csv", index=False)
    print(f"{len(u)} universities:", u.country.value_counts().to_dict())
    print("regions:", u.region.value_counts().to_dict())
    print("THE", (u.rank_the != "").sum(), "ARWU", (u.rank_arwu != "").sum(), "official student data", (u.student_source != "").sum())
    print("missing: fame", u.fame.isna().sum(), "age", u.age.isna().sum(), "pubs", u.pubs.isna().sum(), "top10", u.top10.isna().sum())
    print(u.groupby("country")[["ai", "physical", "stem", "health", "business", "top10"]].median().round(3).to_string())
    print(u.sort_values("ai")[["short", "cc", "ai", "physical", "stem", "health", "arts_hums", "business"]].iloc[list(range(8)) + list(range(-8, 0))].to_string())


if __name__ == "__main__":
    main()
