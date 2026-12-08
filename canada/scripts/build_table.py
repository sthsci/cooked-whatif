"""
Build the Canadian universities table from Statistics Canada, Wikidata, OpenAlex and the world rankings.

    python3 -I scripts/build_table.py      # writes data/universities.csv, data/fields.csv

Universities: every institution Statistics Canada counts as a university in its graduates table (37-10-0278,
universities subtable) with at least 300 bachelor's, professional and master's degree graduates a year (2022-2024
average), plus
every university placed by THE, ARWU or the Leiden Ranking. Institutions report at the parent level, so affiliated
schools (HEC Montréal and Polytechnique Montréal with the Université de Montréal, federated colleges with their
university) are counted with the university that reports them.

AI exposure and hands-on work: each graduate's field (four-digit CIP Canada 2021; undergraduate, post-baccalaureate
professional and master's degree programs, 2022-2024) gets the job mix of scripts/cip.py, scored with Microsoft's AI applicability score and
physical-task share, as in the UK, EU and US editions. Research doctorates are left out of the mix.
"""
import csv
import math
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
UKSRC = ROOT.parent / "universities" / "data" / "sources"
sys.path.insert(0, str(ROOT / "scripts"))
import cip  # noqa: E402

YEAR = 2026
N_YEARS = 3          # 2022, 2023 and 2024 graduates are pooled; counts below are yearly averages
MIN_GRADS = 300
PROVINCES = {"Newfoundland and Labrador": "NL", "Prince Edward Island": "PE", "Nova Scotia": "NS", "New Brunswick": "NB",
             "Quebec": "QC", "Ontario": "ON", "Manitoba": "MB", "Saskatchewan": "SK", "Alberta": "AB",
             "British Columbia": "BC", "Yukon": "YT", "Northwest Territories": "NT", "Nunavut": "NU"}
REGION = {"NL": "AT", "PE": "AT", "NS": "AT", "NB": "AT", "QC": "QC", "ON": "ON", "MB": "PR", "SK": "PR", "AB": "PR",
          "BC": "BC", "YT": "BC", "NT": "BC", "NU": "BC"}
REGION_NAME = {"AT": "Atlantic", "QC": "Quebec", "ON": "Ontario", "PR": "Prairies", "BC": "BC & the North"}
# The U15 Group of Canadian Research Universities, as listed by the group itself (u15.ca); Wikidata's membership
# statements are incomplete.
U15 = {"University of Alberta", "University of British Columbia", "University of Calgary", "Dalhousie University",
       "Université Laval", "University of Manitoba", "McGill University", "McMaster University", "Université de Montréal",
       "University of Ottawa-Université d'Ottawa", "Queen's University", "University of Saskatchewan", "University of Toronto",
       "University of Waterloo", "Western University"}
# Language of instruction, hand-coded: French-language universities and officially bilingual ones; the rest teach in English.
FRENCH = {"Université Laval", "Université de Montréal", "Université de Sherbrooke", "Université du Québec à Montréal",
          "Université du Québec à Trois-Rivières", "Université du Québec à Chicoutimi", "Université du Québec à Rimouski",
          "Université du Québec en Outaouais", "Université du Québec en Abitibi-Témiscamingue", "École de technologie supérieure",
          "École nationale d'administration publique", "Institut national de la recherche scientifique", "Télé-université (Téluq)",
          "Université de Moncton", "Université Sainte-Anne", "Université de Hearst", "Université de l'Ontario français"}
BILINGUAL = {"University of Ottawa-Université d'Ottawa", "Laurentian University"}
# Universities with a faculty of medicine: the 17 members of the Association of Faculties of Medicine of Canada (afmc.ca).
# (UQTR also reports a few MD graduates, from the Université de Montréal's medical programme taught in Trois-Rivières.)
MEDICAL = {"Memorial University of Newfoundland", "Dalhousie University", "Université Laval", "Université de Sherbrooke",
           "Université de Montréal", "McGill University", "University of Ottawa-Université d'Ottawa", "Queen's University",
           "University of Toronto", "McMaster University", "Northern Ontario School of Medicine University", "Western University",
           "University of Manitoba", "University of Saskatchewan", "University of Alberta", "University of Calgary",
           "University of British Columbia"}
DEGREES = ["ug", "postbac", "master"]  # bachelor's, post-baccalaureate professional (MD, DDS, JD, BEd...) and master's
CIP2_NAME = {"01": "Agriculture", "03": "Natural resources", "04": "Architecture", "05": "Area & gender studies",
             "09": "Communication & journalism", "10": "Communications technology", "11": "Computer science",
             "12": "Personal & culinary services", "13": "Education", "14": "Engineering", "15": "Engineering technology",
             "16": "Languages", "19": "Family & consumer sciences", "22": "Law", "23": "English", "24": "Liberal arts",
             "25": "Library science", "26": "Biology", "27": "Mathematics & statistics", "28": "Military science",
             "30": "Interdisciplinary studies", "31": "Recreation & kinesiology", "38": "Philosophy & religion",
             "39": "Theology", "40": "Physical sciences", "41": "Science technology", "42": "Psychology",
             "43": "Security & law enforcement", "44": "Public administration & social work", "45": "Social sciences",
             "46": "Construction trades", "47": "Mechanic & repair", "49": "Transportation", "50": "Visual & performing arts",
             "51": "Health professions", "52": "Business", "53": "High school", "54": "History",
             "55": "French language & literature", "60": "Health residencies", "61": "Medical residencies"}
SHORT = {"University of British Columbia": "UBC", "University of Toronto": "Toronto", "McGill University": "McGill",
         "Université de Montréal": "Montréal", "University of Ottawa-Université d'Ottawa": "Ottawa",
         "Université du Québec à Montréal": "UQAM", "Université du Québec à Trois-Rivières": "UQTR",
         "Université du Québec à Chicoutimi": "UQAC", "Université du Québec à Rimouski": "UQAR",
         "Université du Québec en Outaouais": "UQO", "Université du Québec en Abitibi-Témiscamingue": "UQAT",
         "École de technologie supérieure": "ÉTS", "École nationale d'administration publique": "ENAP",
         "Institut national de la recherche scientifique": "INRS", "Télé-université (Téluq)": "TÉLUQ",
         "Simon Fraser University": "SFU", "Toronto Metropolitan University": "TMU", "Memorial University of Newfoundland": "Memorial",
         "Wilfrid Laurier University": "Laurier", "Ontario Tech University": "Ontario Tech", "OCAD University": "OCAD",
         "NSCAD University": "NSCAD", "Grant MacEwan University": "MacEwan", "Kwantlen Polytechnic University": "Kwantlen",
         "University of Northern British Columbia": "UNBC", "University of New Brunswick": "UNB",
         "University of Prince Edward Island": "UPEI", "Emily Carr University of Art and Design": "Emily Carr",
         "Alberta University of the Arts": "AUArts", "University of the Fraser Valley": "Fraser Valley",
         "Concordia University of Edmonton": "Concordia Edmonton", "Mount Saint Vincent University": "Mount Saint Vincent",
         "Northern Ontario School of Medicine University": "NOSM", "University of King's College": "King's College (NS)",
         "St. Francis Xavier University": "St. FX", "Université de l'Ontario français": "UOF"}
# Statistics Canada name -> name in the teaching staff table (37-10-0108), where they differ; lists are summed
STAFF_AS = {"Western University": ["University of Western Ontario"],
            "Ontario Tech University": ["University of Ontario Institute of Technology"],
            "OCAD University": ["Ontario College of Art and Design"],
            "Institut national de la recherche scientifique": ["Université du Québec, Institut national de la recherche scientifique"],
            "Télé-université (Téluq)": ["Université du Québec, Téluq"],
            "École de technologie supérieure": ["Université du Québec, École de technologie supérieure"],
            "University of King's College": ["King's College"],
            "University of Ottawa-Université d'Ottawa": ["University of Ottawa"],
            "Université de Montréal": ["Université de Montréal", "École des hautes études commerciales", "Polytechnique Montréal"]}
# THE and ARWU names that differ from Statistics Canada's and Wikidata's
RANK_AS = {"university of ottawa": "University of Ottawa-Université d'Ottawa", "western university": "Western University",
           "university of western ontario": "Western University", "the university of western ontario": "Western University",
           "universite laval": "Université Laval", "laval university": "Université Laval",
           "university of montreal": "Université de Montréal", "universite de montreal": "Université de Montréal",
           "macewan university": "Grant MacEwan University", "ontario tech university": "Ontario Tech University",
           "university of ontario institute of technology": "Ontario Tech University",
           "university of sherbrooke": "Université de Sherbrooke", "universite de sherbrooke": "Université de Sherbrooke",
           "memorial university of newfoundland": "Memorial University of Newfoundland",
           "toronto metropolitan university": "Toronto Metropolitan University", "ryerson university": "Toronto Metropolitan University",
           "concordia university": "Concordia University", "university of quebec at montreal": "Université du Québec à Montréal",
           "institut national de la recherche scientifique": "Institut national de la recherche scientifique",
           "inrs": "Institut national de la recherche scientifique",
           "ecole de technologie superieure": "École de technologie supérieure",
           "university of quebec at trois rivieres": "Université du Québec à Trois-Rivières",
           "universite du quebec a trois rivieres": "Université du Québec à Trois-Rivières",
           "university of quebec at chicoutimi": "Université du Québec à Chicoutimi",
           "universite du quebec a chicoutimi": "Université du Québec à Chicoutimi",
           "universite du quebec a rimouski": "Université du Québec à Rimouski",
           "university of quebec at rimouski": "Université du Québec à Rimouski",
           "universite du quebec en outaouais": "Université du Québec en Outaouais",
           "universite du quebec a montreal": "Université du Québec à Montréal",
           "university of prince edward island": "University of Prince Edward Island",
           "university of new brunswick unb": "University of New Brunswick", "university of quebec montreal": "Université du Québec à Montréal"}
# THE ranks the Université du Québec network as one institution; it has no single counterpart here and is left out.


def norm(s):
    s = unicodedata.normalize("NFKD", str(s).replace("\u2019", "'")).encode("ascii", "ignore").decode().lower().replace("&", "and")
    s = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", re.sub(r"\(.*?\)", "", s))).strip()
    return re.sub(r"^the ", "", s)


def short(name):
    if name in SHORT:
        return SHORT[name]
    n = re.sub(r"\s*\(.*?\)", "", name)
    for pat, rep in [(r"^University of (.+)$", r"\1"), (r"^Université de (.+)$", r"\1"), (r"^Université (.+)$", r"\1"),
                     (r"^(.+) University$", r"\1")]:
        m = re.match(pat, n)
        if m:
            return m.expand(rep)
    return n


def main():
    g = pd.read_csv(SRC / "statcan_graduates.csv", dtype=str)
    g["value"] = g.value.astype(float) / N_YEARS
    g = g[g.geo.str.contains(", ")]
    g["inst"] = g.geo.str.rsplit(", ", n=1).str[0]
    g["province"] = g.geo.str.rsplit(", ", n=1).str[1]
    tot_all = (g.field == "Total, field of study") & g.status.str.startswith("Total") & (g.gender == "Total, gender")
    by_prog = g[tot_all].pivot_table(index="inst", columns="program", values="value", aggfunc="sum").fillna(0)
    women = g[(g.field == "Total, field of study") & (g.gender == "Woman") & g.program.isin(DEGREES)].groupby("inst").value.sum()
    intl = g[(g.field == "Total, field of study") & (g.status == "International students") & g.program.isin(DEGREES)].groupby("inst").value.sum()
    fld = g[~tot_all & (g.field != "Total, field of study") & g.status.str.startswith("Total") & (g.gender == "Total, gender")].copy()
    fld["code"] = fld.field.str.extract(r"\[(\d\d\.\d\d)\]")[0]
    fld = fld[fld.code.notna()]
    province = g.drop_duplicates("inst").set_index("inst").province

    enr = pd.read_csv(SRC / "statcan_enrolments.csv", dtype=str) if (SRC / "statcan_enrolments.csv").exists() else None
    staff = pd.read_csv(SRC / "statcan_staff.csv", dtype=str)
    wd = pd.read_csv(SRC / "wikidata.csv", dtype=str).fillna("").set_index("statcan_name")
    oa = pd.read_csv(SRC / "openalex.csv", dtype={"ror": str}).drop_duplicates("ror").set_index("ror") if (SRC / "openalex.csv").exists() else None
    the = pd.read_csv(SRC / "the_wur_2027_ca.csv", dtype=str)
    arwu = pd.read_csv(SRC / "arwu_2025_ca.csv", dtype=str)
    lei = pd.read_csv(SRC / "leiden_open_2026_ca.csv", dtype={"ror": str}).drop_duplicates("ror").set_index("ror")
    ai = {r["SOC Code"]: float(r["ai_applicability_score"]) for r in csv.DictReader(open(UKSRC / "microsoft_ai_applicability_scores_v1.1.csv"))}
    ph = {r["soc2018"]: float(r["physical_share"]) for r in csv.DictReader(open(UKSRC / "microsoft_physical_share.csv"))}
    occ_ai = {k: np.mean([ai[c] for c in codes]) for k, (_, codes) in cip.OCC.items()}
    occ_ph = {k: np.mean([ph[c] for c in codes]) * 100 for k, (_, codes) in cip.OCC.items()}
    field_score = {}
    for c4 in fld.code.unique():
        code, m = cip.resolve(c4)
        field_score[c4] = (code, sum(w * occ_ai[k] for k, w in m.items()), sum(w * occ_ph[k] for k, w in m.items()))

    # rankings: by name (Statistics Canada, Wikidata English and French labels), Leiden by ROR
    the = the[the["rank"] != "Reporter"]
    names_of = {}
    for inst in by_prog.index:
        keys = {norm(inst), norm(inst.split("-")[0])}
        if inst in wd.index:
            keys |= {norm(wd.loc[inst, "en"]), norm(wd.loc[inst, "fr"]), norm(wd.loc[inst, "enwiki"])}
        names_of[inst] = keys
    def find(rank_names):
        out = {}
        for n, r in rank_names:
            k = norm(n)
            target = RANK_AS.get(k) or next((i for i, ks in names_of.items() if k in ks), None)
            if target:
                out[target] = r
            else:
                print("   unmatched ranking entry:", n)
        return out
    the_by = find(zip(the.name, the["rank"]))
    arwu_by = find(zip(arwu.name, arwu["rank"]))

    # teaching staff (full-time, all ranks, including medical and dental where reported) and full-time enrolment
    st = staff[(staff.Rank == "All ranks combined (including deans)") & (staff.Statistics == "Total teaching staff")].copy()
    st_year = sorted(st.REF_DATE.unique())[-1]
    st["base"] = st.Institution.str.replace(r" - (Including|Excluding) medical and dental$", "", regex=True)
    # the latest year each university reports (a few miss the newest), counting medical and dental staff where given
    st = st.assign(inc=st.Institution.str.contains("Including")).sort_values(["REF_DATE", "inc"], ascending=False).drop_duplicates("base")
    staff_n = dict(zip(st.base, st.VALUE.astype(float)))
    ft = {}
    if enr is not None:
        e_year = sorted(enr.year.unique())[-1]
        e = enr[(enr.year == e_year) & (enr.registration == "Full-time student")].copy()
        e["inst"] = e.geo.str.rsplit(", ", n=1).str[0]
        ft = dict(zip(e.inst, e.value.astype(float)))
        print("enrolment year", e_year, "| staff year", st_year)

    rows, fields_out = [], []
    for inst, pr in by_prog.iterrows():
        degs = sum(pr.get(k, 0) for k in DEGREES)
        w = wd.loc[inst] if inst in wd.index else None
        ror = w.ror if w is not None else ""
        in_leiden = bool(ror) and ror in lei.index
        rk_the, rk_arwu = the_by.get(inst), arwu_by.get(inst)
        if not (degs >= MIN_GRADS or rk_the or rk_arwu or in_leiden):
            continue
        d = fld[(fld.inst == inst) & fld.program.isin(DEGREES)]
        if degs < 50:  # graduate institutes (INRS): their doctoral fields too
            d = fld[fld.inst == inst]
        share_c4 = d.groupby("code").value.sum()
        tot = share_c4.sum()
        if tot < 20:
            continue
        share_c4 = share_c4 / tot
        a = sum(s * field_score[c][1] for c, s in share_c4.items())
        p = sum(s * field_score[c][2] for c, s in share_c4.items())
        bshare = {}
        for c, s in share_c4.items():
            b = cip.broad_of(field_score[c][0])
            bshare[b] = bshare.get(b, 0) + s
        ent = -sum(s * math.log(s) for s in bshare.values() if s > 0)
        fam = {}
        for c, s in share_c4.items():
            f = fam.setdefault(c[:2], [0, 0, 0])
            f[0] += s; f[1] += s * field_score[c][1]; f[2] += s * field_score[c][2]
        for c2, (s, sa, sp) in sorted(fam.items(), key=lambda kv: -kv[1][0]):
            if s <= 0:
                continue
            fields_out.append(dict(id=None, inst=inst, cip2=c2, field=CIP2_NAME.get(c2, c2), share=round(s, 4), ai=round(sa / s, 4), physical=round(sp / s, 1)))
        staff_total = sum(staff_n.get(x, 0) for x in STAFF_AS.get(inst, [inst.split("-")[0], inst]) if x in staff_n) or np.nan
        if inst not in STAFF_AS and inst.split("-")[0] in staff_n and inst in staff_n and inst.split("-")[0] != inst:
            staff_total = staff_n[inst]
        prov = province[inst]
        name = re.sub(r"\s*\(.*?\)$", "", w.enwiki) if w is not None and w.enwiki else inst
        founded = int(w.founded) if w is not None and w.founded else None
        rows.append(dict(
            statcan_name=inst, name=name, short=short(inst), province=PROVINCES[prov], province_name=prov,
            region=REGION[PROVINCES[prov]], u15="U15" if inst in U15 else "",
            language="French" if inst in FRENCH else "Bilingual" if inst in BILINGUAL else "English",
            founded=founded, ror=ror, wikidata=w.wikidata if w is not None else "", enwiki=w.enwiki if w is not None else "",
            grads=round(degs), bachelors=round(pr.get("ug", 0)), professional=round(pr.get("postbac", 0)), masters=round(pr.get("master", 0)), phd_grads=round(pr.get("doctor", 0)),
            ai=round(a, 4), physical=round(p, 1),
            women=round(100 * women.get(inst, np.nan) / degs, 1) if degs else np.nan,
            foreign=round(100 * intl.get(inst, np.nan) / degs, 1) if degs else np.nan,
            phd_rate=round(100 * pr.get("doctor", 0) / max(degs, 1), 1), breadth=round(math.exp(ent), 2),
            n_fields=sum(1 for v in bshare.values() if v >= 0.02),
            stem=round(100 * sum(v for k, v in bshare.items() if k in cip.STEM), 1),
            health=round(100 * sum(v for k, v in bshare.items() if k in cip.HEALTH), 1),
            arts_hums=round(100 * sum(v for k, v in bshare.items() if k in cip.ARTS_HUMS), 1),
            business=round(100 * sum(v for k, v in bshare.items() if k in cip.BUSINESS), 1),
            medicine=int(inst in MEDICAL), ft_students=ft.get(inst, np.nan), staff=staff_total,
            openalex_works=oa.works_2021_2024.get(ror, np.nan) if (oa is not None and ror) else np.nan,
            openalex_cite=oa.mean_citedness_2yr.get(ror, np.nan) if (oa is not None and ror) else np.nan,
            leiden_p=float(str(lei.p[ror]).replace(",", "")) if in_leiden else np.nan,
            leiden_top10=float(str(lei.p_top10[ror]).replace(",", "")) if in_leiden else np.nan,
            leiden_pp10=float(lei.pp_top10[ror]) if in_leiden else np.nan,
            fame=float(w.sitelinks) if w is not None and w.sitelinks else np.nan,
            age=YEAR - founded if founded else np.nan,
            rank_the=rk_the or "", rank_arwu=rk_arwu or "",
            **{f"f{k}": round(100 * bshare.get(k, 0), 1) for k in cip.BROAD},
        ))
    u = pd.DataFrame(rows).sort_values("grads", ascending=False).reset_index(drop=True)
    u.insert(0, "id", ["ca" + str(i + 1).zfill(3) for i in range(len(u))])
    ids = dict(zip(u.statcan_name, u.id))
    u["student_faculty"] = (u.ft_students / u.staff).round(1)
    # profile, in the spirit of Maclean's three categories: a medical school and many doctorates,
    # a substantial doctoral program, or mainly undergraduate
    u["profile"] = np.where((u.medicine == 1) & (u.phd_grads >= 100), "Medical doctoral",
                            np.where(u.phd_grads >= 20, "Comprehensive", "Primarily undergraduate"))
    # papers: Leiden where it covers the university, else OpenAlex scaled to Leiden by the median ratio of the two
    both = u.leiden_p.notna() & (u.openalex_works > 0)
    ratio = float(np.median(u.leiden_p[both] / u.openalex_works[both])) if both.any() else np.nan
    u["pubs_est"] = u.leiden_p.isna() & u.openalex_works.notna()
    u["pubs"] = u.leiden_p.fillna(u.openalex_works * ratio).round(0)
    ok = u.leiden_pp10.notna() & (u.openalex_cite > 0)
    b = np.polyfit(np.log(u.openalex_cite[ok]), u.leiden_pp10[ok], 1) if ok.sum() > 5 else np.array([np.nan, np.nan])
    u["top10_est"] = u.leiden_pp10.isna() & (u.openalex_cite > 0)
    est = pd.Series(np.polyval(b, np.log(u.openalex_cite.where(u.openalex_cite > 0))), index=u.index).clip(lower=2)
    u["top10"] = u.leiden_pp10.fillna(est).round(2)
    u["n_pubs"] = u.leiden_p.fillna(u.openalex_works)
    u["rank_leiden"] = u.leiden_top10.rank(ascending=False, method="min")
    dup = u.short.duplicated(keep=False)
    u.loc[dup, "short"] = u.short[dup] + " (" + u.province[dup] + ")"
    r_fit = np.corrcoef(np.log(u.openalex_cite[ok]), u.leiden_pp10[ok])[0, 1] if ok.sum() > 5 else np.nan
    print(f"{len(u)} universities; THE {(u.rank_the != '').sum()}/{len(the)}, ARWU {(u.rank_arwu != '').sum()}/{len(arwu)}, "
          f"Leiden {u.leiden_p.notna().sum()}/{len(lei)}; papers ratio Leiden/OpenAlex {ratio:.2f}; top10 fit {b.round(2)}, r = {r_fit:.2f}")
    missing_leiden = [n for n, r in zip(lei.name, lei.index) if r not in set(u.ror)]
    if missing_leiden:
        print("   Leiden entries not in the table:", missing_leiden)
    u.to_csv(ROOT / "data" / "universities.csv", index=False)
    fo = pd.DataFrame(fields_out)
    fo = fo[fo.inst.isin(ids)].assign(id=lambda x: x.inst.map(ids)).drop(columns="inst")
    fo.to_csv(ROOT / "data" / "fields.csv", index=False)
    print(u.groupby("region").size().to_dict(), "| profiles", u.profile.value_counts().to_dict(), "| U15", (u.u15 == "U15").sum(),
          "| missing: fame", u.fame.isna().sum(), "age", u.age.isna().sum(), "ror", (u.ror == "").sum(),
          "student_faculty", u.student_faculty.isna().sum(), "pubs", u.pubs.isna().sum())


if __name__ == "__main__":
    main()
