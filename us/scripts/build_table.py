"""
Build the US universities table from IPEDS, the College Scorecard, Wikidata, OpenAlex and the world rankings.

    python3 -I scripts/build_table.py      # writes data/universities.csv, data/fields.csv

Universities: four-year institutions in the 50 states and DC that are doctoral universities in the 2021 Carnegie
Classification (R1, R2, D/PU) with at least 500 bachelor's, master's and professional graduates a year, large
master's universities (M1) with at least 1,500, baccalaureate arts & sciences colleges with at least 300, plus every
institution placed by THE, ARWU or the Leiden Ranking.

AI exposure and hands-on work: each graduate's field (four-digit CIP, first major, bachelor's, master's and
professional doctorates, 2022-23) gets the job mix of scripts/cip.py, scored with Microsoft's AI applicability
score and physical-task share, as in the UK and EU editions.
"""
import csv
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
UKSRC = ROOT.parent / "universities" / "data" / "sources"
sys.path.insert(0, str(ROOT / "scripts"))
import cip  # noqa: E402

YEAR = 2026
REGION = {**{s: "NE" for s in "CT ME MA NH RI VT NJ NY PA".split()},
          **{s: "MW" for s in "IL IN MI OH WI IA KS MN MO NE ND SD".split()},
          **{s: "S" for s in "DE FL GA MD NC SC VA DC WV AL KY MS TN AR LA OK TX".split()},
          **{s: "W" for s in "AZ CO ID MT NV NM UT WY AK CA HI OR WA".split()}}
STATES = {"AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado",
          "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia", "FL": "Florida", "GA": "Georgia", "HI": "Hawaii",
          "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana",
          "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi",
          "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey",
          "NM": "New Mexico", "NY": "New York", "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma",
          "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
          "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
          "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming"}
CARNEGIE = {15: "R1: very high research", 16: "R2: high research", 17: "Doctoral/professional", 18: "Master's (larger)",
            19: "Master's (medium)", 20: "Master's (small)", 21: "Liberal arts college", 22: "Baccalaureate (diverse)",
            25: "Medical school", 26: "Health professions", 27: "Research institution"}
CIP2_NAME = {"01": "Agriculture", "03": "Natural resources", "04": "Architecture", "05": "Area & ethnic studies",
             "09": "Communication & journalism", "10": "Communications technology", "11": "Computer science",
             "12": "Personal & culinary services", "13": "Education", "14": "Engineering", "15": "Engineering technology",
             "16": "Languages", "19": "Family & consumer sciences", "22": "Law", "23": "English", "24": "Liberal arts",
             "25": "Library science", "26": "Biology", "27": "Mathematics & statistics", "28": "Military science",
             "29": "Military technology", "30": "Interdisciplinary studies", "31": "Recreation & fitness",
             "38": "Philosophy & religion", "39": "Theology", "40": "Physical sciences", "41": "Science technology",
             "42": "Psychology", "43": "Security & law enforcement", "44": "Public administration & social work",
             "45": "Social sciences", "46": "Construction trades", "47": "Mechanic & repair", "48": "Precision production",
             "49": "Transportation", "50": "Visual & performing arts", "51": "Health professions", "52": "Business",
             "54": "History", "60": "Medical residency", "61": "Medical residency"}
# short names for the best-known universities; the rest follow the rules in short()
SHORT = {
    "Massachusetts Institute of Technology": "MIT", "California Institute of Technology": "Caltech",
    "University of California, Los Angeles": "UCLA", "Georgia Institute of Technology": "Georgia Tech",
    "University of Pennsylvania": "Penn", "Pennsylvania State University": "Penn State",
    "University of North Carolina at Chapel Hill": "UNC Chapel Hill", "University of Texas at Austin": "UT Austin",
    "University of Illinois Urbana-Champaign": "UIUC", "University of Southern California": "USC",
    "New York University": "NYU", "Washington University in St. Louis": "WashU", "University of Washington": "UW Seattle",
    "Boston University": "Boston University", "Boston College": "Boston College", "Miami University": "Miami (Ohio)",
    "University of Miami": "Miami", "Carnegie Mellon University": "Carnegie Mellon", "Johns Hopkins University": "Johns Hopkins",
    "Virginia Tech": "Virginia Tech", "Rensselaer Polytechnic Institute": "RPI", "Worcester Polytechnic Institute": "WPI",
    "Rochester Institute of Technology": "RIT", "Louisiana State University": "LSU", "Brigham Young University": "BYU",
    "Texas Christian University": "TCU", "Southern Methodist University": "SMU", "Florida International University": "FIU",
    "University of Central Florida": "UCF", "Virginia Commonwealth University": "VCU", "George Washington University": "GWU",
    "University at Buffalo": "Buffalo", "Stony Brook University": "Stony Brook", "Columbia University": "Columbia",
    "The New School": "The New School", "University of Nebraska Omaha": "Nebraska Omaha",
    "University of Massachusetts Amherst": "UMass Amherst", "University of Maryland, College Park": "Maryland",
    "University of Michigan": "Michigan", "University of Wisconsin–Madison": "Wisconsin–Madison",
    "University of Minnesota": "Minnesota", "Ohio State University": "Ohio State", "Arizona State University": "Arizona State",
    "Texas A&M University": "Texas A&M", "Indiana University Bloomington": "Indiana", "Purdue University": "Purdue",
    "Rutgers University–New Brunswick": "Rutgers", "University of Colorado Boulder": "CU Boulder",
    "University of Texas Southwestern Medical Center": "UT Southwestern", "Icahn School of Medicine at Mount Sinai": "Mount Sinai",
    "Baylor College of Medicine": "Baylor Medicine", "Rockefeller University": "Rockefeller",
    "Mayo Clinic College of Medicine and Science": "Mayo Clinic", "University of Texas Health Science Center at Houston": "UTHealth Houston",
    "University of Texas Health Science Center at San Antonio": "UT Health San Antonio", "Medical University of South Carolina": "MUSC",
    "Indiana University–Purdue University Indianapolis": "IUPUI", "Savannah College of Art and Design": "SCAD",
    "United States Naval Academy": "Naval Academy", "United States Military Academy": "West Point", "Virginia Military Institute": "VMI",
    "Albert Einstein College of Medicine": "Einstein Medicine", "Sewanee: The University of the South": "Sewanee",
    "College of William & Mary": "William & Mary", "Teachers College, Columbia University": "Teachers College",
    "MD Anderson Cancer Center": "MD Anderson", "University of Maryland, Baltimore County": "UMBC", "University of Illinois Chicago": "UIC",
    "Illinois Institute of Technology": "Illinois Tech", "Missouri University of Science and Technology": "Missouri S&T",
    "South Dakota School of Mines and Technology": "South Dakota Mines", "LSU Health Sciences Center New Orleans": "LSU Health New Orleans",
    "University of Massachusetts Medical School": "UMass Chan Medical", "SUNY Downstate Medical Center": "SUNY Downstate",
    "State University of New York Upstate Medical University": "SUNY Upstate", "California Polytechnic State University, San Luis Obispo": "Cal Poly SLO",
    "University of Arkansas for Medical Sciences": "UAMS", "University of Oklahoma Health Sciences Center": "OU Health Sciences",
    "Texas Tech University Health Sciences Center": "Texas Tech Health Sciences", "Catholic University of America": "Catholic University",
    "New York Institute of Technology": "NYIT", "Florida Institute of Technology": "Florida Tech", "Stevens Institute of Technology": "Stevens",
    "John Jay College of Criminal Justice": "John Jay College", "Queens College, City University of New York": "Queens College",
    "Hobart and William Smith Colleges": "Hobart and William Smith", "College of Saint Benedict and Saint John's University": "Saint Benedict & Saint John's",
    "Indiana University of Pennsylvania": "IUP", "Southern Illinois University Carbondale": "SIU Carbondale",
    "Southern Illinois University Edwardsville": "SIU Edwardsville", "Metropolitan State University of Denver": "MSU Denver",
    "American Public University System": "American Public University", "New Jersey Institute of Technology": "NJIT",
    "Embry–Riddle Aeronautical University, Daytona Beach": "Embry–Riddle Daytona Beach", "University of Tennessee Health Sciences": "UT Health Science Center",
    "Rutgers University–Camden": "Rutgers–Camden", "Rutgers University–Newark": "Rutgers–Newark", "City College of New York": "City College of New York",
    "Uniformed Services University of the Health Sciences": "Uniformed Services University", "University of Colorado Colorado Springs": "UCCS",
    "University of Colorado Denver": "CU Denver", "University of Colorado Anschutz Medical Campus": "CU Anschutz",
    "Washington State University": "Washington State", "University of Nebraska–Lincoln": "Nebraska–Lincoln",
    "University of Texas at Dallas": "UT Dallas", "University of Texas at El Paso": "UTEP", "University of Texas at San Antonio": "UTSA",
    "University of Texas at Arlington": "UT Arlington", "University of Texas Medical Branch": "UTMB", "University of Texas Rio Grande Valley": "UTRGV",
    "University of Nevada, Las Vegas": "UNLV", "University of Nevada, Reno": "Nevada, Reno", "University of South Florida": "USF",
    "Pennsylvania Western University": "PennWest", "Northeastern University Professional Programs": "Northeastern Professional Programs",
    "University of Hawaiʻi at Mānoa": "Hawaiʻi at Mānoa", "University of Connecticut": "UConn", "Connecticut College": "Connecticut College",
    "Louisiana State University Shreveport": "LSU Shreveport", "University of the People": "University of the People", "Indiana University Bloomington": "Indiana", "Iowa State University": "Iowa State",
}


# ranked entries whose names and Wikidata identifiers do not match: ranking slug -> IPEDS UNITID
THE_ID = {"new-york-university-nyu": 193900, "purdue-university-west-lafayette": 243780, "penn-state-main-campus": 214777,
          "university-massachusetts": 166629, "arizona-state-university-tempe": 104151, "indiana-university": 151351,
          "northeastern-university-us": 167358, "university-georgia-usa": 139959, "mizzou-university-missouri": 178396,
          "suny-university-albany": 196060, "suny-binghamton-university": 196079, "south-dakota-mines": 219347}
ARWU_ID = {"rockefeller-university": 195049, "the-ohio-state-university-columbus": 204796,
           "mayo-clinic-college-of-medicine-and-science": 173957, "pennsylvania-state-university-university-park": 214777,
           "purdue-university-west-lafayette": 243780, "rutgers-the-state-university-of-new-jersey-new-brunswick": 186380,
           "louisiana-state-university-baton-rouge": 159391, "university-of-oklahoma-norman": 207500,
           "the-university-of-new-mexico-albuquerque": 187985, "the-university-of-alabama-tuscaloosa": 100751}
SKIP = {483124}
# research identifiers Wikidata lacks: Leiden and OpenAlex count Rutgers as one university (credited to New Brunswick,
# its main campus) and Mayo Clinic as a whole (its college has few graduates but the clinic's research)
ROR_FIX = {186380: "05vt9qd57", 498571: "01w8vjw54", 173957: "02qp3tb03"}  # Arizona State University Digital Immersion: ASU's online programmes, reported apart since 2023


def clean_ipeds(n):
    n = re.sub(r"-Main Campus$| Campus Immersion$", "", n)
    return re.sub(r"\s*-\s*", ", ", n)


GENERIC = {"National", "American", "Western", "Southern", "Northern", "Eastern", "Central", "Catholic", "Christian", "State",
           "Union", "Liberty", "Columbia", "Concordia", "Regent", "Trinity", "Bethel", "Marian", "Wheaton", "Augustana"}
RULES = [(r"^University of California, (.+)$", r"UC \1"), (r"^California State University, (.+)$", r"Cal State \1"),
         (r"^California State Polytechnic University, (.+)$", r"Cal Poly \1"), (r"^State University of New York (?:at )?(.+)$", r"SUNY \1"),
         (r"^University of North Carolina (?:at )?(.+)$", r"UNC \1"), (r"^University of Texas (?:at )?(.+)$", r"UT \1"),
         (r"^Texas A&M University[–-](.+)$", r"Texas A&M–\1"), (r"^University of Wisconsin[–-](.+)$", r"Wisconsin–\1"),
         (r"^University of Massachusetts (.+)$", r"UMass \1"), (r"^University of Nebraska(?: at|–)? (.+)$", r"Nebraska \1"),
         (r"^University of ([A-Z][a-z]+(?: [A-Z][a-z]+)?),? (?:at )?([A-Z].+)$", r"\1 \2"), (r"^University of (?:the )?(.+)$", r"\1")]


def short(name):
    if name in SHORT:
        return SHORT[name]
    s = re.sub(r"\s*\([^)]*\)$", "", name)
    s = re.sub(r"^The ", "", s)
    for pat, rep in RULES:
        if re.match(pat, s):
            return re.sub(pat, rep, s)
    m = re.match(r"^(.+?) (University|College)$", s)
    if m and not (m.group(1) in GENERIC or " " not in m.group(1) and m.group(1) in GENERIC) and not m.group(1).endswith(" of"):
        s = m.group(1)
    return s


def broad(code):
    return cip.broad_of(code)


def main():
    hd = pd.read_csv(SRC / "ipeds_hd2023.csv")
    comp = pd.read_csv(SRC / "ipeds_c2023_fields.csv", dtype={"cip4": str})
    sc = pd.read_csv(SRC / "scorecard_institution.csv").drop_duplicates("UNITID").set_index("UNITID")
    fos = pd.read_csv(SRC / "scorecard_fos_bachelors.csv", dtype={"cip4": str})
    wd = pd.read_csv(SRC / "wikidata.csv", dtype=str).fillna("")
    wd["unitid"] = wd.unitid.astype(int)
    wd = wd.set_index("unitid")
    oa = pd.read_csv(SRC / "openalex.csv", dtype={"ror": str}).drop_duplicates("ror").set_index("ror")
    the = pd.read_csv(SRC / "the_wur_2027_us.csv", dtype=str)
    arwu = pd.read_csv(SRC / "arwu_2025_us.csv", dtype=str)
    lei = pd.read_csv(SRC / "leiden_open_2026_us.csv", dtype={"ror": str}).drop_duplicates("ror").set_index("ror")
    ai = {r["SOC Code"]: float(r["ai_applicability_score"]) for r in csv.DictReader(open(UKSRC / "microsoft_ai_applicability_scores_v1.1.csv"))}
    ph = {r["soc2018"]: float(r["physical_share"]) for r in csv.DictReader(open(UKSRC / "microsoft_physical_share.csv"))}
    occ_ai = {k: np.mean([ai[c] for c in codes]) for k, (_, codes) in cip.OCC.items()}
    occ_ph = {k: np.mean([ph[c] for c in codes]) * 100 for k, (_, codes) in cip.OCC.items()}
    field_score = {}
    for c4 in comp.cip4.unique():
        code, m = cip.resolve(c4)
        field_score[c4] = (code, sum(w * occ_ai[k] for k, w in m.items()), sum(w * occ_ph[k] for k, w in m.items()))

    # rankings: THE and ARWU by Wikidata identifier, then by name; Leiden by ROR
    the["slug"] = the.url.str.rsplit("/", n=1).str[-1]
    norm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\bthe\b|\bmain campus\b", "", str(s).lower().replace("&", "and")))
    the = the[the["rank"] != "Reporter"]
    the_by = {**{norm(n): r for n, r in zip(the.name, the["rank"])}, **dict(zip(the.slug, the["rank"]))}
    arwu_by = {**{norm(n): r for n, r in zip(arwu.name, arwu["rank"])}, **{s.lower(): r for s, r in zip(arwu.slug, arwu["rank"])}}
    the_uid = {THE_ID[s]: r for s, r in zip(the.slug, the["rank"]) if s in THE_ID}
    arwu_uid = {ARWU_ID[s]: r for s, r in zip(arwu.slug, arwu["rank"]) if s in ARWU_ID}

    deg = comp[comp.award.isin(["bachelor", "master", "professional"])]
    grads = deg.groupby("UNITID").total.sum()
    rows, fields_out = [], []
    for _, h in hd.iterrows():
        uid = h.UNITID
        if h.STABBR not in REGION or uid in SKIP:
            continue
        w = wd.loc[uid] if uid in wd.index else None
        ror = ROR_FIX.get(uid) or (w.ror if w is not None else "")
        name = (w.enwiki if w is not None and w.enwiki else clean_ipeds(h.INSTNM))
        rk_the = the_uid.get(uid) or (the_by.get(w.the_id) if w is not None and w.the_id else None) or the_by.get(norm(name)) or the_by.get(norm(h.INSTNM))
        rk_arwu = arwu_uid.get(uid) or (arwu_by.get(w.arwu_id.lower()) if w is not None and w.arwu_id else None) or arwu_by.get(norm(name)) or arwu_by.get(norm(h.INSTNM))
        in_leiden = bool(ror) and ror in lei.index
        g = grads.get(uid, 0)
        cc = h.C21BASIC
        keep = (cc in (15, 16, 17) and g >= 500) or (cc == 18 and g >= 1500) or (cc == 21 and g >= 300) or rk_the or rk_arwu or in_leiden
        if not keep:
            continue
        d = deg[deg.UNITID == uid]
        if g < 50:  # graduate institutes (Rockefeller, Mayo Clinic): their doctoral fields instead
            d = comp[comp.UNITID == uid]
            if d.total.sum() < 30:
                continue
        tot = d.total.sum()
        share_c4 = d.groupby("cip4").total.sum() / tot
        a = sum(s * field_score[c][1] for c, s in share_c4.items())
        p = sum(s * field_score[c][2] for c, s in share_c4.items())
        bshare = {}
        for c, s in share_c4.items():
            bshare[broad(field_score[c][0])] = bshare.get(broad(field_score[c][0]), 0) + s
        ent = -sum(s * math.log(s) for s in bshare.values() if s > 0)
        fam = {}
        for c, s in share_c4.items():
            f = fam.setdefault(c[:2], [0, 0, 0])
            f[0] += s; f[1] += s * field_score[c][1]; f[2] += s * field_score[c][2]
        for c2, (s, sa, sp) in sorted(fam.items(), key=lambda kv: -kv[1][0]):
            fields_out.append(dict(id=uid, cip2=c2, field=CIP2_NAME.get(c2, c2), share=round(s, 4), ai=round(sa / s, 4), physical=round(sp / s, 1)))
        phd = comp[(comp.UNITID == uid) & (comp.award == "phd")].total.sum()
        # pay above the field mix: bachelor's earnings 4 years after completion against the national median per field
        f = fos[(fos.UNITID == uid) & fos.EARN_MDN_4YR.notna()]
        s = sc.loc[uid] if uid in sc.index else pd.Series(dtype=float)
        sv = lambda k: (float(s[k]) if k in s and pd.notna(s[k]) else np.nan)
        founded = int(w.founded) if w is not None and w.founded else None
        rows.append(dict(
            id=uid, name=name, ipeds_name=h.INSTNM, city=h.CITY, state=h.STABBR, state_name=STATES[h.STABBR], region=REGION[h.STABBR],
            lat=h.LATITUDE, lon=h.LONGITUD, control="Public" if h.CONTROL == 1 else "Private", carnegie=CARNEGIE.get(cc, "Other"),
            aau="AAU" if w is not None and w.aau else "", hbcu=int(h.HBCU == 1), landgrant=int(h.LANDGRNT == 1),
            founded=founded, ror=ror, wikidata=w.wikidata if w is not None else "", enwiki=w.enwiki if w is not None else "",
            grads=int(tot), bachelors=int(d[d.award == "bachelor"].total.sum()), masters=int(d[d.award == "master"].total.sum()),
            professional=int(d[d.award == "professional"].total.sum()), phd_grads=int(phd),
            ai=round(a, 4), physical=round(p, 1), women=round(100 * d.women.sum() / tot, 1), foreign=round(100 * d.nonresident.sum() / tot, 1),
            phd_rate=round(100 * phd / tot, 1), breadth=round(math.exp(ent), 2), n_fields=sum(1 for v in bshare.values() if v >= 0.02),
            stem=round(100 * sum(v for k, v in bshare.items() if k in cip.STEM), 1), health=round(100 * sum(v for k, v in bshare.items() if k in cip.HEALTH), 1),
            arts_hums=round(100 * sum(v for k, v in bshare.items() if k in cip.ARTS_HUMS), 1), business=round(100 * sum(v for k, v in bshare.items() if k in cip.BUSINESS), 1),
            pay=sv("MD_EARN_WNE_P10"), pay6=sv("MD_EARN_WNE_P6"),
            sat=sv("SAT_AVG"), admit=100.0 if sv("OPENADMP") == 1 else (None if np.isnan(sv("ADM_RATE")) else round(100 * sv("ADM_RATE"), 1)),
            pell=None if np.isnan(sv("PCTPELL")) else round(100 * sv("PCTPELL"), 1),
            completion=None if np.isnan(sv("C150_4")) else round(100 * sv("C150_4"), 1), student_faculty=sv("STUFACR"),
            fos_earn=list(zip(f.cip4, f.EARN_MDN_4YR, f.IPEDSCOUNT1.fillna(1))),
            openalex_works=oa.works_2021_2024.get(ror, np.nan) if ror else np.nan,
            openalex_cite=oa.mean_citedness_2yr.get(ror, np.nan) if ror else np.nan,
            leiden_p=float(str(lei.p[ror]).replace(",", "")) if in_leiden else np.nan,
            leiden_top10=float(str(lei.p_top10[ror]).replace(",", "")) if in_leiden else np.nan,
            leiden_pp10=float(lei.pp_top10[ror]) if in_leiden else np.nan,
            fame=float(w.sitelinks) if w is not None and w.sitelinks else np.nan,
            age=YEAR - founded if founded else np.nan,
            rank_the=rk_the or "", rank_arwu=rk_arwu or "",
            **{f"f{k}": round(100 * bshare.get(k, 0), 1) for k in cip.BROAD},
        ))
    u = pd.DataFrame(rows)
    # pay above the field mix
    nat = fos[fos.EARN_MDN_4YR.notna()].groupby("cip4").EARN_MDN_4YR.median()
    def premium(lst):
        if not lst:
            return np.nan
        wsum = sum(n for _, _, n in lst)
        return round(100 * (sum(n * e / nat[c] for c, e, n in lst) / wsum - 1), 1)
    u["premium"] = u.fos_earn.map(premium)
    u["fos_n"] = u.fos_earn.map(lambda l: int(sum(n for *_, n in l)))
    u = u.drop(columns="fos_earn")
    u["pay_growth"] = (100 * (u.pay / u.pay6 - 1)).round(1)
    # papers: Leiden where it covers the university, else OpenAlex scaled to Leiden by the median ratio of the two
    both = u.leiden_p.notna() & (u.openalex_works > 0)
    ratio = float(np.median(u.leiden_p[both] / u.openalex_works[both]))
    u["pubs_est"] = u.leiden_p.isna() & u.openalex_works.notna()
    u["pubs"] = u.leiden_p.fillna(u.openalex_works * ratio).round(0)
    # highly cited share: Leiden, else OpenAlex two-year citedness calibrated to it (log-linear fit)
    ok = u.leiden_pp10.notna() & (u.openalex_cite > 0)
    b = np.polyfit(np.log(u.openalex_cite[ok]), u.leiden_pp10[ok], 1)
    u["top10_est"] = u.leiden_pp10.isna() & (u.openalex_cite > 0)
    est = pd.Series(np.polyval(b, np.log(u.openalex_cite.where(u.openalex_cite > 0))), index=u.index).clip(lower=2)
    u["top10"] = u.leiden_pp10.fillna(est).round(2)
    u["n_pubs"] = u.leiden_p.fillna(u.openalex_works)
    # Leiden position: US universities here by number of highly cited papers
    u["rank_leiden"] = u.leiden_top10.rank(ascending=False, method="min")
    print(f"{len(u)} universities; THE {(u.rank_the != '').sum()}/{len(the)}, ARWU {(u.rank_arwu != '').sum()}/{len(arwu)}, "
          f"Leiden {u.leiden_p.notna().sum()}/{len(lei)}; papers ratio Leiden/OpenAlex {ratio:.2f}; "
          f"top10 fit {b.round(2)}, r = {np.corrcoef(np.log(u.openalex_cite[ok]), u.leiden_pp10[ok])[0, 1]:.2f}")
    # short names, unique
    u["short"] = u.name.map(short)
    dup = u.short.duplicated(keep=False)
    u.loc[dup, "short"] = u.short[dup] + " (" + u.state[dup] + ")"
    # check against the NCES CIP-to-SOC crosswalk: unweighted mean score of each field's linked jobs,
    # leaving out postsecondary teachers (linked to almost every field)
    xw = pd.read_csv(SRC / "cip_soc_crosswalk.csv", dtype=str)
    xw = xw[~xw.SOC2018Code.str.startswith("25-1") & xw.SOC2018Code.isin(ai)]
    xw["cip4"] = xw.CIP2020Code.str[:5]
    x_ai = xw.assign(s=xw.SOC2018Code.map(ai)).groupby("cip4").s.mean()
    xs = []
    for uid in u.id:
        d = deg[deg.UNITID == uid]
        sh = d.groupby("cip4").total.sum()
        sh = sh[sh.index.isin(x_ai.index)]
        xs.append(float((sh * x_ai[sh.index]).sum() / sh.sum()) if sh.sum() else np.nan)
    u["ai_crosswalk"] = np.round(xs, 4)
    from scipy.stats import spearmanr
    print(f"AI exposure vs the crosswalk version: Spearman {spearmanr(u.ai, u.ai_crosswalk, nan_policy='omit')[0]:.2f}")
    u.to_csv(ROOT / "data" / "universities.csv", index=False)
    pd.DataFrame(fields_out).query("id in @u.id").to_csv(ROOT / "data" / "fields.csv", index=False)
    print(u.groupby("carnegie").size().to_string())
    print("AAU:", (u.aau == "AAU").sum(), "| missing: sat", u.sat.isna().sum(), "pay", u.pay.isna().sum(), "fame", u.fame.isna().sum(),
          "age", u.age.isna().sum(), "pubs", u.pubs.isna().sum(), "student_faculty", u.student_faculty.isna().sum())


if __name__ == "__main__":
    main()
