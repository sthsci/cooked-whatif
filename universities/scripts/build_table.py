"""
Build data/universities.csv (one row per UK university) and data/university_subjects.csv.

    python3 scripts/build_table.py

Inputs: data/sources/* (see README). Assumptions: scripts/subjects.py.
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
sys.path.insert(0, str(ROOT / "scripts"))
import subjects as sj  # noqa: E402

num = lambda s: pd.to_numeric(s, errors="coerce")

# ---------------------------------------------------------------- AI exposure per subject
ai = {r["SOC Code"]: float(r["ai_applicability_score"]) for r in csv.DictReader(open(SRC / "microsoft_ai_applicability_scores_v1.1.csv"))}
phys = {r["soc2018"]: float(r["physical_share"]) for r in csv.DictReader(open(SRC / "microsoft_physical_share.csv"))}
occ_ai = {k: np.mean([ai[c] for c in codes]) for k, (_, codes) in sj.OCC.items()}
occ_ph = {k: np.mean([phys[c] for c in codes]) for k, (_, codes) in sj.OCC.items()}
subj_ai, subj_ph = {}, {}
for s, mix in sj.M.items():
    tot = sum(mix.values())
    subj_ai[s] = sum(w * occ_ai[k] for k, w in mix.items()) / tot
    subj_ph[s] = sum(w * occ_ph[k] for k, w in mix.items()) / tot

EXCLUDE = {"Grwp Llandrillo Menai"}  # a further-education college group, not a university
# approximate UCAS points for the LEO prior-attainment bands (band 9 "other" and "not known" are left out)
ENTRY_POINTS = {"prior_attainment_1": 400, "prior_attainment_2": 360, "prior_attainment_3": 330, "prior_attainment_4": 270,
                "prior_attainment_5": 210, "prior_attainment_6": 150, "prior_attainment_7": 100, "prior_attainment_8": 240}

# ---------------------------------------------------------------- LEO
leo = pd.read_csv(SRC / "dfe_leo_2022-23_provider_subject.csv", dtype=str)
for c in ["grads", "earnings_median", "earnings_LQ", "earnings_UQ", "sust_emp_fs_or_both", "sust_emp_with_or_without_fs", "fs_with_or_without_sust_emp", "no_sust_dest"]:
    leo[c] = num(leo[c])
leo["YAG"] = leo.YAG.astype(int)
nat = leo[(leo.ukprn == "Total") & (leo.provider_type == "HEI")]
nat_med5 = nat[(nat.YAG == 5) & (nat.cah2_code != "Total")].set_index("cah2_code").earnings_median.to_dict()
SUBJ_NAME = nat[nat.cah2_code != "Total"].drop_duplicates("cah2_code").set_index("cah2_code").cah2_subject_name.to_dict()
missing = set(SUBJ_NAME) - set(sj.M)
assert not missing, f"no job mix for {missing}"

hei = leo[(leo.provider_type == "HEI") & (leo.ukprn != "Total")]
tot = hei[hei.cah2_code == "Total"]
y1 = tot[tot.YAG == 1].set_index("ukprn")
keep = y1[(y1.grads >= 100) & ~y1.provider_name.isin(EXCLUDE)].index
print(f"{len(keep)} universities with 100+ graduates in the latest LEO cohort")

chars = pd.read_csv(SRC / "dfe_leo_2022-23_provider_characteristics.csv", dtype=str)
chars["grads"] = num(chars.grads); chars["YAG"] = chars.YAG.astype(int)
chars = chars[chars.YAG == 1]

nss = pd.read_csv(SRC / "ofs_nss_2026_provider_all_undergraduates.csv", dtype=str)
nss["pos"] = num(nss["Positivity measure (%)"])
nss_theme = nss[nss.Question.str.startswith("Theme")].groupby("UKPRN").pos.mean()

ref = pd.read_csv(SRC / "ref2021_overall_profiles.csv", dtype=str)
for c in ["FTE of submitted staff", "4*", "3*", "2*", "1*"]:
    ref[c] = num(ref[c]).fillna(0)
ref["gpa"] = (4 * ref["4*"] + 3 * ref["3*"] + 2 * ref["2*"] + ref["1*"]) / 100
ref["w"] = ref["FTE of submitted staff"]
refg = ref.groupby("Institution code (UKPRN)").apply(lambda g: pd.Series({
    "ref_gpa": (g.gpa * g.w).sum() / g.w.sum() if g.w.sum() else np.nan,
    "ref_fte": g.w.sum(), "ref_4star": (g["4*"] * g.w).sum() / g.w.sum() if g.w.sum() else np.nan}), include_groups=False)

# ---------------------------------------------------------------- names
NAMES = {
    "Imperial College of Science, Technology and Medicine": ("Imperial College London", "Imperial"),
    "University College London": ("University College London", "UCL"),
    "London School of Economics and Political Science": ("London School of Economics", "LSE"),
    "The London School of Economics and Political Science": ("London School of Economics", "LSE"),
    "King's College London": ("King's College London", "KCL"),
    "University of Northumbria At Newcastle": ("Northumbria University", "Northumbria"),
    "Goldsmiths' College": ("Goldsmiths, University of London", "Goldsmiths"),
    "Queen Mary University of London": ("Queen Mary University of London", "QMUL"),
    "Royal Holloway and Bedford New College": ("Royal Holloway, University of London", "Royal Holloway"),
    "School of Oriental and African Studies": ("SOAS University of London", "SOAS"),
    "University of Newcastle Upon Tyne": ("Newcastle University", "Newcastle"),
    "The University of Newcastle-upon-Tyne": ("Newcastle University", "Newcastle"),
    "University of Durham": ("Durham University", "Durham"),
    "The University of Edinburgh": ("University of Edinburgh", "Edinburgh"),
    "Queen's University of Belfast": ("Queen's University Belfast", "Queen's Belfast"),
    "The Queen's University of Belfast": ("Queen's University Belfast", "Queen's Belfast"),
    "City St George's, University of London": ("City St George's, University of London", "City St George's"),
    "Birkbeck College": ("Birkbeck, University of London", "Birkbeck"),
    "University of the Arts, London": ("University of the Arts London", "UAL"),
    "The University of the West of Scotland": ("University of the West of Scotland", "UWS"),
    "University of the West of England, Bristol": ("University of the West of England", "UWE Bristol"),
    "The Open University": ("The Open University", "Open University"),
    "London Metropolitan University": ("London Metropolitan University", "London Met"),
    "Manchester Metropolitan University": ("Manchester Metropolitan University", "Manchester Met"),
    "Leeds Beckett University": ("Leeds Beckett University", "Leeds Beckett"),
    "Liverpool John Moores University": ("Liverpool John Moores University", "LJMU"),
    "Oxford Brookes University": ("Oxford Brookes University", "Oxford Brookes"),
    "Glyndwr University": ("Wrexham University", "Wrexham"),
    "University of Wales Trinity Saint David": ("University of Wales Trinity Saint David", "UWTSD"),
    "SRUC": ("Scotland's Rural College", "SRUC"),
    "The University of St Andrews": ("University of St Andrews", "St Andrews"),
    "University of St Andrews": ("University of St Andrews", "St Andrews"),
    "The University of St. Andrews": ("University of St Andrews", "St Andrews"),
    "University of The Arts, London": ("University of the Arts London", "UAL"),
    "University of The Highlands and Islands": ("University of the Highlands and Islands", "UHI"),
    "University of The West of England, Bristol": ("University of the West of England", "UWE Bristol"),
    "The University of The West of Scotland": ("University of the West of Scotland", "UWS"),
    "The University of Law Limited": ("The University of Law", "Univ. of Law"),
    "University of Keele": ("Keele University", "Keele"),
    "The University of Lancaster": ("Lancaster University", "Lancaster"),
    "The School of Oriental and African Studies": ("SOAS University of London", "SOAS"),
    "Roehampton University": ("University of Roehampton", "Roehampton"),
    "Norwich University of The Arts": ("Norwich University of the Arts", "NUA"),
    "University For The Creative Arts": ("University for the Creative Arts", "UCA"),
    "Conservatoire For Dance and Drama": ("Conservatoire for Dance and Drama", "CDD"),
    "The Liverpool Institute For Performing Arts": ("Liverpool Institute for Performing Arts", "LIPA"),
    "St. George's Hospital Medical School": ("St George's, University of London", "St George's"),
    "The Royal Central School of Speech and Drama": ("Royal Central School of Speech and Drama", "Central"),
    "Guildhall School of Music and Drama": ("Guildhall School of Music and Drama", "Guildhall"),
    "Trinity Laban Conservatoire of Music and Dance": ("Trinity Laban Conservatoire of Music and Dance", "Trinity Laban"),
    "Rose Bruford College of Theatre and Performance": ("Rose Bruford College", "Rose Bruford"),
    "Royal Conservatoire of Scotland": ("Royal Conservatoire of Scotland", "RCS"),
    "The Royal Veterinary College": ("Royal Veterinary College", "RVC"),
    "Queen Margaret University, Edinburgh": ("Queen Margaret University", "Queen Margaret"),
    "St Mary's University, Twickenham": ("St Mary's University, Twickenham", "St Mary's"),
    "Brunel University London": ("Brunel University London", "Brunel"),
    "Ravensbourne University London": ("Ravensbourne University London", "Ravensbourne"),
    "Arts University Bournemouth": ("Arts University Bournemouth", "AUB"),
    "Arts University Plymouth": ("Arts University Plymouth", "AU Plymouth"),
    "University College Birmingham": ("University College Birmingham", "UCB"),
    "University College of Estate Management": ("University College of Estate Management", "UCEM"),
    "Writtle University College": ("Writtle University College", "Writtle"),
    "Glasgow School of Art": ("Glasgow School of Art", "GSA"),
    "Cardiff Metropolitan University": ("Cardiff Metropolitan University", "Cardiff Met"),
    "The Open University": ("The Open University", "Open Univ."),
    "The Royal Agricultural University": ("Royal Agricultural University", "RAU"),
}

def clean_name(n):
    if n in NAMES:
        return NAMES[n]
    full = re.sub(r"^The ", "", n.strip())
    full = re.sub(r"\s+", " ", full)
    m = re.match(r"University of (the )?(.+)$", full)
    short = m.group(2) if m else re.sub(r"\s+University$", "", full)
    short = re.sub(r",.*$", "", short)
    return full, short

# ---------------------------------------------------------------- per university
subj = hei[(hei.cah2_code != "Total")]
rows, subj_rows = [], []
for uk in keep:
    t = tot[tot.ukprn == uk]
    g = lambda yag, col: t[t.YAG == yag][col].iloc[0] if (t.YAG == yag).any() else np.nan
    name_raw = y1.loc[uk, "provider_name"]
    full, short = clean_name(name_raw)
    s = subj[subj.ukprn == uk]
    mix = s.groupby("cah2_code").grads.sum(min_count=1).fillna(0)
    mix = mix[mix > 0]
    share = mix / mix.sum()
    s5 = s[s.YAG == 5].set_index("cah2_code")
    mix5 = s5.grads.fillna(0); mix5 = mix5[mix5 > 0]
    exp5 = (mix5 / mix5.sum() * pd.Series(nat_med5)).sum() if len(mix5) else np.nan
    ent = -(share * np.log(share)).sum()
    c = chars[chars.ukprn == uk]
    cnt = lambda typ, vals: c[(c.characteristic_type == typ) & c.characteristic_value.isin(vals)].grads.sum()
    women = cnt("sex", ["F"]) / max(1, cnt("sex", ["F", "M"]))
    polar = cnt("POLAR4", ["POLAR4_1"]) / max(1, cnt("POLAR4", [f"POLAR4_{i}" for i in range(1, 6)]))
    pa_all = cnt("prior_attainment_code", [f"prior_attainment_{i}" for i in range(1, 10)])
    hi_entry = cnt("prior_attainment_code", ["prior_attainment_1", "prior_attainment_2"]) / pa_all if pa_all else np.nan
    pa = c[(c.characteristic_type == "prior_attainment_code") & c.characteristic_value.isin(list(ENTRY_POINTS))]
    pa_n = pa.grads.fillna(0)
    entry = float((pa_n * pa.characteristic_value.map(ENTRY_POINTS)).sum() / pa_n.sum()) if pa_n.sum() >= 30 else np.nan
    pay5 = g(5, "earnings_median")
    rows.append(dict(
        ukprn=uk, name=full, short=short, provider_name=name_raw,
        nation=y1.loc[uk, "provider_country_name"], region=y1.loc[uk, "provider_region_name"],
        russell=full in sj.RUSSELL,
        grads=int(g(1, "grads")),
        ai=round(float((share * pd.Series(subj_ai)).sum()), 4),
        physical=round(float(100 * (share * pd.Series(subj_ph)).sum()), 1),
        pay1=g(1, "earnings_median"), pay3=g(3, "earnings_median"), pay5=pay5,
        pay_growth=round(100 * (pay5 / g(1, "earnings_median") - 1), 1) if pay5 == pay5 else np.nan,
        premium=round(100 * (pay5 / exp5 - 1), 1) if pay5 == pay5 and exp5 == exp5 else np.nan,
        work_study5=g(5, "sust_emp_fs_or_both"), further_study1=g(1, "fs_with_or_without_sust_emp"),
        women=round(100 * women, 1), polar4_q1=round(100 * polar, 1),
        high_entry=round(100 * hi_entry, 1) if hi_entry == hi_entry else np.nan,
        entry=round(entry) if entry == entry else np.nan,
        breadth=round(float(math.exp(ent)), 2), n_subjects=int((share > 0.005).sum()),
        stem=round(float(100 * share[share.index.isin(sj.STEM)].sum()), 1),
        health=round(float(100 * share[share.index.isin(sj.HEALTH)].sum()), 1),
        arts_hums=round(float(100 * share[share.index.isin(sj.ARTS_HUMS)].sum()), 1),
        nss=round(float(nss_theme.get(uk, np.nan)), 1),
        ref_gpa=round(float(refg.ref_gpa.get(uk, np.nan)), 3), ref_fte=round(float(refg.ref_fte.get(uk, np.nan)), 1),
        ref_4star=round(float(refg.ref_4star.get(uk, np.nan)), 1),
    ))
    for code, sh in share.sort_values(ascending=False).items():
        p5 = s5.earnings_median.get(code, np.nan) if code in s5.index else np.nan
        subj_rows.append(dict(ukprn=uk, cah2=code, subject=SUBJ_NAME[code], share=round(float(sh), 4),
                              ai=round(subj_ai[code], 4), pay5=p5))
df = pd.DataFrame(rows)
df.to_csv(ROOT / "data" / "universities.csv", index=False)
pd.DataFrame(subj_rows).to_csv(ROOT / "data" / "university_subjects.csv", index=False)
pd.DataFrame([dict(cah2=k, subject=SUBJ_NAME[k], ai=round(subj_ai[k], 4), physical=round(100 * subj_ph[k], 1),
                   national_pay5=nat_med5.get(k)) for k in sorted(SUBJ_NAME)]).to_csv(ROOT / "data" / "subjects.csv", index=False)
print(df.describe().T[["count", "min", "50%", "max"]].to_string())
print(df[df.isna().any(axis=1)][["name"] + [c for c in df.columns if df[c].isna().any()]].to_string())
