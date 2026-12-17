"""
Tuition for the Canadian, Australian and New Zealand universities of the world pool: the annual tuition plus compulsory
fees a domestic, full-time bachelor's student pays (see the shared brief for the format).

    python3 -I world/scripts/tuition_ca_anz.py INPUT.csv        # writes world/data/sources/tuition/ca_anz.csv

The fee figures below were transcribed from the sources named beside them (opened December 2026); only the Australian
field-mix weights are computed, from files already in the repo (anz/data/sources).

Canada
- Quebec: the Quebec-resident base fee set by the Ministry of Higher Education (98.91 $/credit x 30 credits in 2024-25)
  plus each university's mandatory institutional fees (FIO) for 30 credits in 2024-25, from the Comite consultatif sur
  l'accessibilite financiere aux etudes (CCAFE) advice on 2025-26 fees (tables 1, 6 and 8; FIO data from the ministry).
  Basis "regulated". Other Canadians pay a higher, regulated surcharge.
- Nova Scotia, New Brunswick, Prince Edward Island: MPHEC 2025-26 table A (undergraduate arts tuition, provincial
  residents entering in 2025-26) plus table C (mandatory ancillary fees, excluding health and dental insurance), as
  reported by each institution. Basis "institution".
- Memorial University of Newfoundland: its 2026/27 fee pages (NL resident, per credit hour x 30, plus the compulsory
  student services, student union and recreation fees of the St. John's campus). Basis "institution".
- Concordia University of Edmonton (private): its 2025/2026 calendar fee schedule, 30 credits. Basis "institution".
- Other provinces (Ontario, British Columbia, Alberta, Saskatchewan, Manitoba): Statistics Canada table 37-10-0121-01,
  weighted average tuition and additional compulsory fees of full-time Canadian undergraduates, 2025/2026, by province.
  Basis "country" (province average).

Australia
- Public universities (and Table B universities with Commonwealth supported places): the 2026 maximum student
  contribution per full-time year (1.0 EFTSL) of each band, as set under the Higher Education Support Act and listed by
  field of education in the Department of Education's 2026 allocation of units to funding clusters (read from Western
  Sydney University's copy, since education.gov.au refused automated requests). The fee depends on field, so each
  university gets the average over its 2025 domestic bachelor's completions by broad field of education (Department
  of Education award course completions pivot table, already extracted at anz/data/sources/au_completions_2025.csv;
  combined courses half to each field). Broad fields that span bands are split:
    - Health: by the university's own 2025 completions in courses for initial registration as a nurse (band 1) and as a
      medical practitioner, dentist or veterinarian (band 3), as shares of its Health completions (Section 14 table
      14.24 and the pivot table, all levels and citizenships); the rest of Health is band 2 (allied health etc.).
    - Natural and physical sciences, agriculture/environment, society and culture, creative arts: by the national
      narrow-field mix assumed in anz/scripts/asced.py (BROAD_MIX): mathematics 12% of sciences (band 1); agriculture,
      horticulture 38% of agriculture/environment (band 1); language and literature 6% of society and culture (band 1);
      communication and media 40% of creative arts (band 4).
  Basis "regulated". The Student Services and Amenities Fee (SSAF, A$373 for a full-time year at e.g. ANU and Bond in
  2026) is not included.
- Private universities: their own 2026 fee pages (Bond per-subject fee x 8 subjects; University of Divinity standard
  full-time year; Torrens fee schedule).

  Notre Dame Australia and Avondale: left blank (fee pages refused automated requests).

New Zealand: each university's own fee pages, Bachelor of Arts at the arts rate plus the compulsory student services
fee, 2027 (see NZ_FEES). AUT, Victoria University of Wellington, Lincoln and Otago refused automated requests: blank.
"""
import csv
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "world" / "data" / "sources" / "tuition" / "ca_anz.csv"
ANZ = ROOT / "anz" / "data" / "sources"
COLS = ["id", "tuition_local", "currency", "year", "basis", "sector", "source", "source_url", "note"]

# ---------------------------------------------------------------- Canada
STATCAN = ("Statistics Canada table 37-10-0121-01", "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3710012101")
STATCAN_2025 = {"Ontario": 10296, "British Columbia": 7811, "Alberta": 9500, "Saskatchewan": 10480, "Manitoba": 7215}

CCAFE = ("CCAFE avis sur les frais de scolarite 2025-2026 (ministry data)",
         "https://cdn-contenu.quebec.ca/cdn-contenu/adm/min/education/publications-adm/enseignement-superieur/organismes-lies/CCAFE/avis-frais-scolarite-universitaire-2025-2026.pdf")
QC_BASE_2024 = 2967.30  # 98.91 $/credit x 30 credits, Quebec residents, 2024-25 (tableaux 1 et 6)
QC_FIO_2024 = {  # FIO de base pour 30 credits, 2024-2025 (tableau 8)
    "ca:ca038": 649, "ca:ca069": 777, "ca:ca071": 273, "ca:ca070": 603, "ca:ca062": 646, "ca:ca037": 544,
    "ca:ca020": 633, "ca:ca045": 588, "ca:ca051": 524, "ca:ca034": 555, "ca:ca060": 1481, "ca:ca015": 1066,
    "ca:ca012": 868, "ca:ca011": 1523, "ca:ca004": 925, "ca:ca023": 659,
}
QC_GRAD_ONLY = {"ca:ca069", "ca:ca071"}  # ENAP, INRS: graduate studies only

MPHEC_A = "https://www.mphec.ca/media/238756/table-a_tuition-undergraduate-2025-2026.pdf"
MPHEC_C = "https://www.mphec.ca/media/238758/table-c_ancillary-and-residence-fees-2025-2026.pdf"
MPHEC = {  # id: (arts tuition, science tuition or None, mandatory ancillary fees, ancillary note)
    "ca:ca067": (10800, 10800, 1105, ""), "ca:ca065": (8869, None, 971, ""),
    "ca:ca057": (8270, 8270, 704, "ancillary fees of the Moncton campus"),
    "ca:ca030": (8908, 8951, 776, "ancillary fees of UNB Fredericton"),
    "ca:ca056": (10255, 10255, 1279, ""), "ca:ca058": (9225, 9225, 953, ""), "ca:ca024": (9030, 10245, 1111, ""),
    "ca:ca053": (9106, 9558, 1127, ""), "ca:ca046": (9070, 9750, 1471, ""), "ca:ca047": (10135, 10135, 1197, ""),
    "ca:ca050": (7630, 7630, 807, ""),
}

MUN_URL = "https://www.mun.ca/finance/tuition-fees-and-charges/tuition-fees/undergraduate-students/"
MUN = 225 * 30 + 2 * 50 + 2 * (56.93 + 5.75 + 5.75 + 4) + 2 * 73.98  # tuition + services + union + recreation

CUE_URL = "https://concordia.ab.ca/student-services/registrar/academic-calendar/2025-2026/5-0-fees/5-2-fee-schedule/"
# 30 credits = 2 semesters of 15; per-credit fees with per-semester caps
CUE = (325 * 30 + 2 * min(13.34 * 15, 120) + 2 * min(2.22 * 15, 20) + 2 * min(1.15 * 15, 10.35)
       + 2 * min(5.20 * 15, 46.80) + 18.35 * 30 + 2 * min(3.35 * 15, 30.15) + 2 * min(9.40 * 15, 84.60))

# ---------------------------------------------------------------- Australia
BAND = {1: 4738, 2: 9537, 3: 13558, 4: 17399}  # 2026 maximum student contribution per EFTSL
BAND_URL = "https://www.westernsydney.edu.au/students/fees/shared-media/2026-student-contribution-rates.pdf"
FIELD_BANDS = {  # broad field -> {band: share}; Health is set per university
    "Natural and Physical Sciences": {1: .12, 2: .88},
    "Information Technology": {2: 1}, "Engineering and Related Technologies": {2: 1}, "Architecture and Building": {2: 1},
    "Agriculture, Environmental and Related Studies": {1: .38, 2: .62},
    "Education": {1: 1}, "Management and Commerce": {4: 1},
    "Society and Culture": {1: .06, 4: .94}, "Creative Arts": {2: .60, 4: .40},
    "Food, Hospitality and Personal Services": {4: 1}, "Mixed Field Programmes": {4: 1},
}
PIVOT_ID = {"CQUniversity": "PRV12073", "RMIT University": "PRV12145", "Victoria University": "PRV12152"}
AU_PRIVATE = {  # id: (fee, year, source, url, note)
    "anz:PRV12072": (8 * 4600, "2026", "Bond University subject pages", "https://bond.edu.au/subject/stat11-111-business-statistics",
                     "full-fee; domestic fee A$4,600 per standard 10-credit subject (0.125 EFTSL) commencing 2026 x 8 subjects "
                     "= 1.0 EFTSL; Bond's three-semester year allows up to 12 subjects; excludes SSAF (A$373)"),
    "anz:PRV12135": (17472, "2026", "University of Divinity 2026 tuition fees",
                     "https://divinity.edu.au/wp-content/uploads/2025/09/2026-Tuition-Fees.pdf",
                     "full-fee (FEE-HELP); Bachelor of Theology/Ministry full year: 8 units x A$2,184; same fee for all students"),
    "anz:PRV12209": (8 * 2758, "2027", "Torrens University 2027 domestic fee schedule",
                     "https://cdn.intelligencebank.com/au/share/RyzZ/D1G8V/ylONE/original/TUA-Domestic-Pricing-guide",
                     "full-fee (FEE-HELP); Bachelor of Business A$2,758 per subject x 8 subjects (1.0 EFTSL); bachelor's subject "
                     "prices range A$2,758 (business, IT) to A$3,900 (design), i.e. A$22,064-31,200 a year; 2026 schedule no longer posted"),
}
AU_BLOCKED = {"anz:PRV12170", "anz:PRV12015"}  # Notre Dame, Avondale: fee pages refused automated requests (HTTP 403)

# ---------------------------------------------------------------- New Zealand
# Bachelor of Arts (arts-rate courses, the low end of the published range), 120 points, plus the compulsory student
# services fee for 120 on-campus points; 2027 fees as published in December 2026. Fees Free (final year, up to NZ$12,000)
# does not apply to qualifications completed in 2027 or later (University of Waikato fees-free page).
NZ_FEES = {  # id: (tuition, services fee, year, source, url, note)
    "anz:NZ-Q492467": (8072.40, 1158.00, "2027", "University of Auckland undergraduate domestic fees",
                       "https://www.auckland.ac.nz/en/study/fees-and-money-matters/tuition-fees/domestic-student-fees/undergraduate-domestic-fees.html",
                       "Bachelor of Arts 120 points NZ$8,072.40-9,312.00 (low end) + Student Services Fee NZ$9.65/point x 120"),
    "anz:NZ-Q1134606": (7860, 10.30 * 120, "2027", "Massey University domestic tuition and non-tuition fees",
                        "https://www.massey.ac.nz/study/fees-and-funding/tuition-fees-for-domestic-students/ ; https://www.massey.ac.nz/study/fees-and-funding/non-tuition-fees/",
                        "Bachelor of Arts 120 credits NZ$7,860-8,925 (low end) + student services fee NZ$10.30/credit x 120 (on campus)"),
    "anz:NZ-Q432475": (8 * 1005, 1285.40, "2027", "University of Canterbury domestic tuition fees and Student Services Fee",
                       "https://www.canterbury.ac.nz/study/getting-started/study-and-living-costs/study-costs/domestic-tuition-fees ; https://www.canterbury.ac.nz/study/getting-started/study-and-living-costs/study-costs/student-services-levy",
                       "fee band 1 (arts, teaching, humanities, languages) undergraduate NZ$1,005 per 15 points x 8 + Student Services "
                       "Fee NZ$1,285.40 for 120 on-campus points (2026: NZ$948 x 8 + NZ$1,236)"),
    "anz:NZ-Q606140": (7616, 1110, "2027", "University of Waikato domestic tuition costs",
                       "https://www.waikato.ac.nz/study/fees-costs/domestic-tuition-costs/",
                       "Bachelor of Arts indicative NZ$7,616-8,784 (low end) + Student Services Levy NZ$1,110 full year; the page "
                       "(updated Oct 2026) does not state the year, taken as 2027"),
}
NZ_NOTE = "; Fees Free (final year) does not apply to qualifications completed in 2027 or later"
NZ_BLOCKED = "university fee page refused automated requests (HTTP 403); no official per-university or national figure found"


def key(s):
    s = re.sub(r"\(.*?\)", "", str(s).lower().replace("&", "and"))
    return re.sub(r"[^a-z]", "", re.sub(r"^\s*the\s+", "", s))


def au_weighted(inp):
    """id -> (weighted student contribution, band shares) from 2025 domestic bachelor's completions."""
    d = pd.read_csv(ANZ / "au_completions_2025.csv")
    names = {key(n): i for i, n in zip(inp.id, inp.name)}
    d["id"] = [("anz:" + PIVOT_ID[n]) if n in PIVOT_ID else names.get(key(n)) for n in d.Institution]
    d = d[d.id.notna()]
    # field completions, combined courses half to each field
    def by_field(g):
        out = {}
        for r in g.itertuples(index=False):
            p, s, n = r[5], r[6], r.completions
            if s == "Not a Combined Course" or not isinstance(s, str):
                out[p] = out.get(p, 0) + n
            else:
                out[p] = out.get(p, 0) + n / 2
                out[s] = out.get(s, 0) + n / 2
        out.pop("Not Provided", None)
        return out
    si = pd.read_excel(ANZ / "raw" / "au_s14" / "2025_Section14_Award_Course_Completions.xlsx", sheet_name="14.24", header=2)
    si.columns = ["state", "inst", "nurse", "teacher", "med", "vet", "dent", "clinpsy", "aviation"]
    si = si[si.inst.notna()]
    si["key"] = [key(re.sub(r"\(.*", "", str(x))) for x in si.inst]
    si = si.set_index("key")
    res = {}
    for i, g in d.groupby("id"):
        name = inp.set_index("id").name[i]
        allf = by_field(g)
        dom = by_field(g[(g.Citizenship == "Domestic") & (g["Detailed Course Level"] == "Bachelor")])
        k = key([n for n in g.Institution][0])
        health_all = allf.get("Health", 0)
        nurse = med = 0.0
        if k in si.index and health_all > 0:
            r = si.loc[k]
            nurse = float(r.nurse) / health_all
            med = float(r.med + r.vet + r.dent) / health_all
            tot = nurse + med
            if tot > 1:
                nurse, med = nurse / tot, med / tot
        fb = dict(FIELD_BANDS, Health={1: nurse, 3: med, 2: 1 - nurse - med})
        shares = {b: 0.0 for b in BAND}
        n = sum(dom.values())
        if n == 0:
            continue
        for f, c in dom.items():
            for b, w in fb[f].items():
                shares[b] += c / n * w
        res[i] = (sum(shares[b] * BAND[b] for b in BAND), shares, n)
    return res


def main(inp_csv):
    inp = pd.read_csv(inp_csv, dtype=str).fillna("")
    au = au_weighted(inp[inp.id.str.startswith("anz:PRV")])
    rows = []
    for u in inp.itertuples():
        prov = u.where.split(",")[0].strip()
        r = dict(id=u.id, sector=u.sector or "public")
        if u.id.startswith("ca:"):
            r["currency"] = "CAD"
            if u.id == "ca:ca063":
                r.update(sector="private", tuition_local=round(CUE), year="2025/26", basis="institution",
                         source="Concordia University of Edmonton fee schedule 2025/2026", source_url=CUE_URL,
                         note="private (independent academic institution); 325 $/credit x 30 + mandatory fees "
                              "(student association, building, accident insurance, athletic, facility, processing, technology); "
                              "health/dental plan excluded")
            elif u.id in QC_FIO_2024:
                fio = QC_FIO_2024[u.id]
                note = (f"Quebec-resident rate: base fee 98.91 $/credit x 30 = 2,967.30 (set by the ministry) + this university's "
                        f"mandatory institutional fees (FIO) {fio} for 30 credits; excludes student association fees; "
                        f"other Canadians pay a higher regulated rate")
                if u.id in QC_GRAD_ONLY:
                    note += "; graduate-only institution, figure is the same per-credit base fee applied to 30 credits"
                r.update(tuition_local=round(QC_BASE_2024 + fio, 2), year="2024/25", basis="regulated", source=CCAFE[0],
                         source_url=CCAFE[1], note=note)
            elif u.id in MPHEC:
                arts, sci, anc, an = MPHEC[u.id]
                note = (f"undergraduate arts tuition {arts:,} for provincial residents entering 2025-26 + mandatory ancillary fees "
                        f"{anc:,} (excl. health/dental insurance)" + (f", {an}" if an else ""))
                if sci and sci != arts:
                    note += f"; sciences tuition {sci:,}"
                r.update(tuition_local=arts + anc, year="2025/26", basis="institution", source="MPHEC tuition tables A and C 2025-2026",
                         source_url=MPHEC_A + " ; " + MPHEC_C, note=note)
            elif u.id == "ca:ca028":
                r.update(tuition_local=round(MUN), year="2026/27", basis="institution", source="Memorial University fee pages 2026/27",
                         source_url=MUN_URL,
                         note="NL resident 225 $/credit hour x 30 + student services 50, student union/CFS/media 72.43 and "
                              "recreation 73.98 per semester x 2 (St. John's); campus renewal fee paused in 2026/27; health/dental "
                              "plans (opt-out) excluded")
            elif prov in STATCAN_2025:
                r.update(tuition_local=STATCAN_2025[prov], year="2025/26", basis="country", source=STATCAN[0], source_url=STATCAN[1],
                         note=f"province average: {prov}, full-time Canadian undergraduates, tuition + additional compulsory fees, "
                              f"weighted by enrolment over all programs")
        elif u.id.startswith("anz:PRV"):
            r["currency"] = "AUD"
            if u.id in AU_PRIVATE:
                fee, yr, src, url, note = AU_PRIVATE[u.id]
                r.update(tuition_local=fee, year=yr, basis="institution", source=src, source_url=url, note=note)
            elif u.id in au and u.sector == "public":
                v, sh, n = au[u.id]
                r.update(tuition_local=round(v), year="2026", basis="regulated",
                         source="Dept of Education 2026 student contribution bands (WSU copy); completions 2025",
                         source_url=BAND_URL,
                         note=("Commonwealth supported place: 2026 maximum student contribution per band weighted by its field mix "
                               f"(2025 domestic bachelor's completions, n={n:.0f}; band shares 1:{sh[1]:.0%} 2:{sh[2]:.0%} "
                               f"3:{sh[3]:.0%} 4:{sh[4]:.0%}); excludes SSAF (A$373)"))
            elif u.id in AU_BLOCKED:
                r["note"] = ("private Table B university; its fee pages refused automated requests (HTTP 403), so neither its "
                             "fees nor whether its places are Commonwealth supported could be checked")
        elif u.id.startswith("anz:NZ"):
            r["currency"] = "NZD"
            if u.id in NZ_FEES:
                t, s, yr, src, url, note = NZ_FEES[u.id]
                r.update(tuition_local=round(t + s, 2), year=yr, basis="institution", source=src, source_url=url, note=note + NZ_NOTE)
            else:
                r["note"] = NZ_BLOCKED
        rows.append(r)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in COLS})
    df = pd.DataFrame(rows)
    print(df.groupby(df.id.str[:3]).basis.value_counts(dropna=False))
    print(len(df), "rows ->", OUT)


if __name__ == "__main__":
    main(sys.argv[1])
