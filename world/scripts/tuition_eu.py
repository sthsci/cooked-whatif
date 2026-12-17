"""
Tuition for the EU-27 universities of the world pool: annual tuition plus compulsory fees for a domestic, full-time,
first-cycle student (format: id,tuition_local,currency,year,basis,sector,source,source_url,note).

    python3 -I scripts/tuition_eu.py INPUT_CSV RAW_DIR      # writes data/sources/tuition/eu.csv

INPUT_CSV  the EU input list (id,name,short,country,where,sector,ror)
RAW_DIR    folder with the downloaded open data:
           eurydice/open_2025_26.xlsx   Eurydice "Student fees and support" open data, 2025/26 data collection
                                        (https://eurydice.eacea.ec.europa.eu/media/4049/download)
           mur_ustat/2024_atenei_contribuzione_media.csv   MUR/USTAT "Contribuzione e interventi atenei 2024"
                                        (average fee per paying student, degree courses, a.y. 2023/24)

Pages read for figures hard-coded below: Eurydice Eurypedia "Higher education funding" pages for France (licence,
engineering and Ecole Centrale fees 2024/25), the Netherlands (statutory fee 2026/27), Hungary and Latvia (state-funded
places), and La Moncloa's press release on the ministry's 2024-25 public-price statistic (Spain, seven regions).

Rules, in order of preference:
1. Institution-level open data: Italy (MUR/USTAT average fee paid per fee-paying student, all universities, state and
   non-state); independent private universities elsewhere: ETER fee revenue per enrolled student (repo files
   eu/data/sources/eter/<year>_<CC>.json, latest year with data) -- an average paid, not a sticker price.
2. National/regional rules (basis "regulated"): fee-free public systems and fixed national fees, from the Eurydice
   2025/26 open data (which covers public and government-dependent private institutions) or a ministry page.
3. Eurydice "most common" standard fee where the amount varies by institution (basis "country").

Definition used (Eurydice's): tuition + registration/administrative fees. Not included: student-union, student-services
and transport-ticket contributions (German Semesterbeitrag apart from the Land administrative fee, Austrian OeH fee,
French CVEC, Italian regional DSU tax), fees for exceeding the standard study period, non-EU fees.
"""
import csv
import json
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
OUT = ROOT / "data" / "sources" / "tuition" / "eu.csv"
ETER = REPO / "eu" / "data" / "sources" / "eter"
EURYDICE_URL = "https://eurydice.eacea.ec.europa.eu/media/4049/download"
EURYDICE = "Eurydice student fees open data 2025/26"
MUR_URL = ("https://dati-ustat.mur.gov.it/dataset/b47de019-4086-4b19-bb6b-4d8bc622b195/resource/"
           "f6cfefca-4816-43bb-8516-aed2ae8283db/download/2024_atenei_contribuzione_media.csv")
ETER_URL = "https://eter-project.com/heidb/api/4.0/HEIs/query"


# Italy: ETER id -> MUR/USTAT university code
IT_MUR = {
    "IT0046": "06303", "IT0067": "05808", "IT0091": "02701", "IT0066": "05803", "IT0010": "02101", "IT0034": "01505",
    "IT0248": "01510", "IT0075": "05813", "IT0022": "08601", "IT0018": "01201", "IT0065": "05805", "IT0016": "07203",
    "IT0001": "04201", "IT0072": "05810", "IT0007": "06202", "IT0048": "06307", "IT0049": "01301", "IT0041": "05816",
    "IT0035": "01502", "IT0082": "00102", "IT0004": "07202", "IT0063": "05807", "IT0064": "05809", "IT0251": "05818",
    "IT0068": "05801", "IT0043": "06304", "IT0073": "05811", "IT0076": "05814", "IT0020": "07901", "IT0021": "06901",
    "IT0092": "02702", "IT0074": "05815", "IT0005": "07201", "IT0008": "01601", "IT0009": "03701", "IT0012": "01701",
    "IT0013": "09201", "IT0003": "07801", "IT0014": "04302", "IT0044": "06306", "IT0017": "06001", "IT0019": "08701",
    "IT0023": "03801", "IT0025": "04801", "IT0027": "07101", "IT0028": "01001", "IT0090": "01202", "IT0029": "06601",
    "IT0032": "04301", "IT0033": "08301", "IT0038": "01501", "IT0040": "01509", "IT0042": "03601", "IT0015": "07001",
    "IT0047": "06302", "IT0045": "06301", "IT0050": "02801", "IT0051": "08201", "IT0052": "03401", "IT0054": "01801",
    "IT0055": "05401", "IT0093": "00201", "IT0059": "05001", "IT0069": "05806", "IT0070": "05802", "IT0030": "07501",
    "IT0077": "06501", "IT0006": "06201", "IT0078": "09001", "IT0079": "05201", "IT0081": "06701", "IT0085": "02201",
    "IT0087": "03201", "IT0083": "00101", "IT0095": "05601", "IT0088": "03001", "IT0089": "04101", "IT0094": "02301",
    "IT0060": "07601", "IT0037": "01503", "IT0036": "01504", "IT0061": "08001", "IT0039": "01508",
}

# Sector corrections: ETER legal status missing, institution is a public establishment
SECTOR_FIX = {"FR0367": "public", "FR0463": "public", "FR0343": "public"}

# Pages read for figures not in the open data
EP = "https://eurydice.eacea.ec.europa.eu/eurypedia/{}/higher-education-funding"
EP_FR, EP_NL, EP_HU, EP_LV = (EP.format(c) for c in ("france", "netherlands", "hungary", "latvia"))
MONCLOA = ("https://www.lamoncloa.gob.es/serviciosdeprensa/notasprensa/ciencia-innovacion-universidades/paginas/2025/"
           "310125-bajada-precio-titulos-univesidad-publica.aspx")
# Spain: ministry statistic (Estadistica de Precios Publicos Universitarios 2024-25) as reported by La Moncloa:
# average price per credit, first enrolment, grado, by autonomous community (only these seven are given)
ES_CREDIT = {"ES11": ("Galicia", 11.95), "ES12": ("Asturias", 12.34), "ES70": ("Canarias", 12.5),
             "ES61": ("Andalucia", 12.62), "ES22": ("Navarra", 19.29), "ES30": ("Madrid", 18.55),
             "ES51": ("Cataluna", 18.15)}


def blank(note):
    return dict(tuition_local=None, currency="", year="", basis="", source="", source_url="", note=note)


def fixed(fee, cur, year, basis, source, url, note):
    return dict(tuition_local=fee, currency=cur, year=year, basis=basis, source=source, source_url=url, note=note)


ING = fixed(618, "EUR", "2024/25", "regulated", "Eurydice Eurypedia France", EP_FR,
            "national annual fee for the diplome d'ingenieur at public engineering schools (the first degree these "
            "schools award, a 5-year/master-level programme); CVEC not included")
CENTRALE = fixed(2572, "EUR", "2024/25", "regulated", "Eurydice Eurypedia France", EP_FR,
                 "annual engineering-diploma fee for programmes started after 1 Sept 2018 at the Ecoles Centrales "
                 "(Lille, Lyon, Marseille, Nantes) and Mines Nancy; reduced rate EUR 413")
HU_RULE = fixed(0, "HUF", "2025/26", "regulated", "Eurydice Eurypedia Hungary", EP_HU,
                "state-scholarship (state-funded) place: tuition covered by the state (partial scholarships cover "
                "50%); self-financed places pay a cost-based fee, most commonly HUF 600,000/yr (Eurydice open data "
                "2025/26)")

# Per-institution overrides: eter id -> row fields (None fee = blank)
MANUAL = {
    # France
    "FR0121": CENTRALE, "FR0084": CENTRALE, "FR0153": CENTRALE, "FR0006": CENTRALE,
    **{k: ING for k in ("FR0076", "FR0463", "FR0154", "FR0217", "FR0148", "FR0033", "FR0050", "FR0037", "FR0002",
                        "FR0243", "FR0130", "FR0185", "FR0238")},
    "FR0168": fixed(0, "EUR", "2024/25", "regulated", "Eurydice Eurypedia France", EP_FR,
                    "the Ecoles Normales Superieures provide free education and pay their (normalien) students"),
    "FR0190": fixed(0, "EUR", "2024/25", "regulated", "Eurydice Eurypedia France", EP_FR,
                    "the Ecoles Normales Superieures provide free education and pay their (normalien) students"),
    "FR0189": blank("Sciences Po sets its own income-based fees; no representative figure found"),
    "FR0208": blank("graduate school (master and doctorate only), no bachelor programme"),
    "FR0193": blank("adult/continuing education (fees per course), no standard full-time bachelor fee"),
    "FR0343": blank("engineering school under the Ministry of Industry with its own fees; not verified"),
    # Hungary: foundation-maintained former state university (ETER codes it independent private)
    "HU0076": HU_RULE,
    # special-purpose public institutions where the national rule does not describe what students pay
    "DE0023": blank("federal armed forces university (students are serving officers); no fee figure verified"),
    "DE0045": blank("federal armed forces university (students are serving officers); no fee figure verified"),
    "DE0076": blank("distance-learning university charging per-module fees; not verified"),
    "GR0001": blank("distance-learning university; fees for its programmes not verified"),
    "IE0025": blank("RCSI is a privately run college; whether the Free Fees student contribution applies was not "
                    "verified"),
    "ES0065": blank("international university for postgraduate and summer courses; no bachelor programme"),
}
ETER_PUBLIC = {  # public institutions whose students pay institution-set fees: use ETER fee revenue per student
    "AT0013": "continuing-education university (fee-based programmes)",
    "FR0173": "Paris-Dauphine sets its own (income-based) fees for many programmes",
}


def val(rec, k):
    x = rec.get(k)
    return x.get("v") if isinstance(x, dict) else None


def load_eter():
    out = {}
    for y in (2021, 2022, 2023):
        for p in ETER.glob(f"{y}_*.json"):
            try:
                rows = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                continue
            for rec in rows:
                out[(val(rec, "BAS.ETERID"), y)] = rec
    return out


def eter_fee(eter, eid):
    """Latest ETER fee revenue per enrolled student (ISCED 5-8 headcount), EUR."""
    for y in (2023, 2022, 2021):
        rec = eter.get((eid, y))
        if not rec:
            continue
        f = val(rec, "REV.STUDFEES.EURO")
        s = sum((val(rec, k) or 0) for k in ("STUD.ISCED5TOTAL", "STUD.ISCED6TOTAL", "STUD.ISCED7TOTAL",
                                              "RES.STUDISCED8TOTAL"))
        if f is not None and s > 0:
            return round(f / s), y
    return None


def eter_info(eter, eid):
    for y in (2023, 2022, 2021):
        rec = eter.get((eid, y))
        if rec:
            return {"legal": val(rec, "BAS.LEGALSTAT"), "nuts": val(rec, "GEO.NUTS2") or "",
                    "cat": val(rec, "BAS.INSTCATENGL") or ""}
    return {"legal": None, "nuts": "", "cat": ""}


def load_eurydice(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = list(wb["2_Amount of fees"].iter_rows(values_only=True))
    hdr = rows[0]
    q = {r[0]: r for r in rows[1:]}

    def get(cc, qid):
        v = q[qid][hdr.index(cc)]
        v = str(v).strip() if v is not None else ""
        parts = v.split()
        try:
            return float(parts[0]), parts[1]
        except (IndexError, ValueError):
            return None, v
    return get


def load_mur(path):
    out = {}
    with open(path, encoding="latin-1") as f:
        for r in csv.DictReader(f, delimiter=";"):
            num = lambda s: float(s.replace(".", "").replace(",", ".")) if s and s.strip() else None
            out[r["COD_Ateneo"]] = (num(r["TASSA_MEDIA_PAGANTI_LAUREA"]), num(r["TASSA_MEDIA_TOTALE_ISCRITTI_LAUREA"]),
                                    r["NOME_ATENEO"])
    return out


def row(u, fee, cur, year, basis, source, url, note, sector=None):
    if fee is not None:
        fee = int(round(fee)) if abs(fee - round(fee)) < 1e-9 or fee >= 100 else round(fee, 2)
    return {"id": u["id"], "tuition_local": "" if fee is None else fee, "currency": cur if fee is not None else "",
            "year": year if fee is not None else "", "basis": basis if fee is not None else "",
            "sector": sector or u["sector"], "source": source, "source_url": url, "note": note}


def main(input_csv, raw):
    raw = Path(raw)
    eury = load_eurydice(raw / "eurydice" / "open_2025_26.xlsx")
    mur = load_mur(raw / "mur_ustat" / "2024_atenei_contribuzione_media.csv")
    eter = load_eter()
    with open(input_csv, encoding="utf-8") as f:
        unis = list(csv.DictReader(f))

    def eurydice_row(u, cc, col, basis, note, measure="Q2", sector=None):
        v, c = eury(col, measure)
        if v is None:
            return None
        return row(u, v, c, "2025/26", basis, EURYDICE, EURYDICE_URL, note, sector)

    out = []
    for u in unis:
        eid = u["id"][3:]
        cc = eid[:2]
        info = eter_info(eter, eid)
        sector = SECTOR_FIX.get(eid, u["sector"])
        gov_dep = info["legal"] == 2          # private government-dependent: national rules apply (Eurydice scope)
        indep_private = sector == "private" and not gov_dep
        r = None
        fixnote = (f"sector corrected from input 'private' (ETER legal status missing; public establishment). "
                   if eid in SECTOR_FIX else "")
        gdnote = "government-dependent private institution; national fee rules apply. " if gov_dep else ""

        if eid in MANUAL:
            m = MANUAL[eid]
            r = row(u, m["tuition_local"], m["currency"], m["year"], m["basis"], m["source"], m["source_url"],
                    fixnote + gdnote + m["note"], sector)
        elif cc == "IT":
            code = IT_MUR[eid]
            paying, alln, name = mur[code]
            r = row(u, paying, "EUR", "2023/24", "institution", "MUR/USTAT Contribuzione e interventi atenei 2024",
                    MUR_URL, f"average annual fee per fee-paying student in degree courses (laurea, laurea magistrale "
                    f"and single-cycle; MUR code {code}); income-based fees, average over all enrolled incl. exempt "
                    f"students = EUR {alln:,.0f}; excludes regional DSU tax and stamp duty", sector)
        elif indep_private or eid in ETER_PUBLIC:
            e = eter_fee(eter, eid)
            if e:
                r = row(u, e[0], "EUR", str(e[1]), "institution", f"ETER {e[1]}", ETER_URL,
                        f"{fixnote}{ETER_PUBLIC.get(eid, '') + '; ' if eid in ETER_PUBLIC else ''}fee revenue per "
                        f"enrolled student (REV.STUDFEES.EURO / ISCED 5-8 headcount), ETER reference year {e[1]} "
                        f"(file eu/data/sources/eter/{e[1]}_{cc}.json); an average paid, not a sticker price", sector)
            else:
                r = row(u, None, "", "", "", "", "", fixnote + "independent private institution; no published "
                        "institution-level figure found", sector)
        else:
            r = public_rule(u, eid, cc, info, eury, eurydice_row, sector, fixnote + gdnote)
        out.append(r)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    cols = ["id", "tuition_local", "currency", "year", "basis", "sector", "source", "source_url", "note"]
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    print(f"wrote {OUT} ({len(out)} rows)")


FREE = {  # country: note
    "AT": "no tuition for Austrian/EU students within the standard study period plus tolerance semesters (higher "
          "fee EUR 727/yr only beyond it, Eurydice); OeH student-union fee not included",
    "CY": "no fees for Cypriot/EU first-cycle students at public universities",
    "DK": "no tuition for Danish/EU students",
    "EE": "no tuition for full-time study in Estonian-taught programmes",
    "EL": "no tuition for first-cycle studies at public universities",
    "FI": "no tuition for Finnish/EU students",
    "MT": "no tuition for Maltese/EU full-time students",
    "SE": "no tuition for Swedish/EU students",
    "GR": "no tuition for first-cycle studies at public universities",
}


def public_rule(u, eid, cc, info, eury, eurydice_row, sector, pre):
    col = {"GR": "EL"}.get(cc, cc)
    if cc in FREE:
        return eurydice_row(u, cc, col, "regulated", pre + FREE[cc] + " (Eurydice standard fee 0)", sector=sector)
    if cc == "BE":
        nuts = info["nuts"]
        flemish = nuts.startswith("BE2") or eid in ("BE0061",)       # VUB is Flemish (Brussels)
        com = "BEnl" if flemish else "BEfr"
        note = ("Flemish Community standard registration fee for 60 credits" if flemish else
                "French Community standard registration fee (minerval)") + "; reduced for grant holders"
        return eurydice_row(u, cc, com, "regulated", pre + note, sector=sector)
    if cc == "FR":
        return france(u, eid, info, eury, eurydice_row, sector, pre)
    if cc == "NL":
        return row(u, 2694, "EUR", "2026/27", "regulated", "Eurydice Eurypedia Netherlands", EP_NL, pre +
                   "statutory tuition fee (wettelijk collegegeld) for full-time students at government-funded "
                   "institutions", sector)
    if cc == "HU":
        m = HU_RULE
        return row(u, m["tuition_local"], m["currency"], m["year"], m["basis"], m["source"], m["source_url"],
                   pre + m["note"], sector)
    if cc == "LV":
        return row(u, 0, "EUR", "2025/26", "regulated", "Eurydice Eurypedia Latvia", EP_LV, pre + "state-funded "
                   "(budget) study place: no tuition; fees are charged to admitted students who do not obtain a "
                   "state-financed place, most commonly EUR 2,200/yr (Eurydice open data 2025/26); one-off "
                   "registration fee (about EUR 20) not included", sector)
    if cc == "PT":
        return eurydice_row(u, cc, "PT", "regulated", pre + "legal maximum annual propina for first-cycle "
                            "programmes at public institutions, charged by most (Eurydice minimum EUR 495)", sector=sector)
    if cc == "IE":
        return eurydice_row(u, cc, "IE", "regulated", pre + "student contribution for Free Fees Initiative students "
                            "(Eurydice most common amount, paid by 71% of first-cycle students)", sector=sector)
    if cc == "LU":
        return eurydice_row(u, cc, "LU", "institution", pre + "University of Luxembourg registration fees for "
                            "bachelor students (Eurydice; the only public university)", sector=sector)
    if cc == "RO":
        return eurydice_row(u, cc, "RO", "regulated", pre + "budget-funded (state-financed) place; about 36% of "
                            "first-cycle students are on fee-paying places (Eurydice most common fee RON 3,500/yr)",
                            sector=sector)
    if cc == "LT":
        return eurydice_row(u, cc, "LT", "regulated", pre + "state-funded study place (Eurydice standard fee); "
                            "about 32% of first-cycle students pay study fees (most commonly EUR 2,331/yr)", sector=sector)
    if cc in ("CZ", "PL", "SK", "SI", "HR"):
        notes = {
            "CZ": "no tuition in Czech-language programmes; Eurydice most common standard fee (administrative "
                  "charges, max CZK 330)",
            "PL": "no tuition for full-time Polish-language studies at public institutions; Eurydice most common "
                  "standard fee (administrative charges, max PLN 50)",
            "SK": "no tuition for full-time Slovak-language studies; Eurydice most common standard fee "
                  "(administrative charges, range EUR 7-60)",
            "SI": "no tuition for full-time study; Eurydice most common standard fee (enrolment charges, range "
                  "EUR 32.9-61)",
            "HR": "full-time study at public institutions state-funded; Eurydice most common standard fee "
                  "(maximum EUR 3,010)",
        }
        return eurydice_row(u, cc, cc, "country", pre + notes[cc], sector=sector)
    if cc == "DE":
        return eurydice_row(u, cc, "DE", "country", pre + "no tuition fees for first degrees; Eurydice most common "
                            "administrative fee (Land-dependent, EUR 0-150/yr); semester contribution for student "
                            "services, union and transit ticket not included", sector=sector)
    if cc == "ES" and info["nuts"] in ES_CREDIT and eid != "ES0067":
        reg, eur = ES_CREDIT[info["nuts"]]
        return row(u, round(eur * 60, 2), "EUR", "2024/25", "regulated", "Ministerio de Ciencia, Innovacion y "
                   "Universidades, Estadistica de Precios Publicos Universitarios 2024-25 (La Moncloa press release)",
                   MONCLOA, pre + f"regional public price set by {reg}: average price per credit for first enrolment "
                   f"in grado (EUR {eur}) x 60 ECTS", sector)
    if cc == "ES":
        if eid == "ES0067":
            pre += "UNED (national distance university, prices set by the State); "
        return eurydice_row(u, cc, "ES", "country", pre + "Eurydice most common annual fee for 60 ECTS at public "
                            "universities (regional per-credit prices, range EUR 518-1,361)", sector=sector)
    if cc == "BG":
        return row(u, None, "", "", "", "", "", pre + "annual fees for state-subsidised places are set per "
                   "professional field by the Council of Ministers (Eurydice 2025/26 range BGN 500-11,396, no most "
                   "common amount); no institution figure collected", sector)
    return row(u, None, "", "", "", "", "", pre + "no reliable figure found", sector)


def france(u, eid, info, eury, eurydice_row, sector, pre):
    if info["cat"] == "Engineering school":
        return row(u, None, "", "", "", "", "", pre + "engineering school; fee not verified", sector)
    return eurydice_row(u, "FR", "FR", "regulated", pre + "national annual registration fee for licence (bachelor) "
                        "students at public universities (Eurydice minimum = licence rate); CVEC student-life "
                        "contribution not included", measure="Q1", sector=sector)


if __name__ == "__main__":
    main(*sys.argv[1:3])
