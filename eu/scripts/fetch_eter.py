"""
Download institution-level data for the EU-27 and Switzerland from ETER / EHESO (European Tertiary Education Register).

    python3 scripts/fetch_eter.py [years...] [countries...]   # default 2021 2022 2023, the EU-27 and Switzerland

Uses the same JSON query the ETER database web app (eter-project.com/heidb) sends: one request per
country and year, a few seconds apart. Writes data/sources/eter/<year>_<country>.json.
Data: ETER / EHESO, CC BY 4.0 (https://eter-project.com). Cite as "Data source: ETER project, download date".
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eter  # noqa: E402

OUT = eter.SRC / "eter"
URL = "https://eter-project.com/heidb/api/4.0/HEIs/query"
UA = {"User-Agent": "eu-university-ai-explorer/0.1 (open data visualisation project)", "Content-Type": "application/json"}
EU27 = ["AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "ES", "FI", "FR", "GR", "HR", "HU", "IE", "IT", "LT", "LU", "LV",
        "MT", "NL", "PL", "PT", "RO", "SE", "SI", "SK"]
FOE = [f"{i:02d}" for i in range(11)]
FIELDS = (
    ["BAS." + k for k in ["ETERIDYEAR", "ETERID", "RORID", "WHEDID", "INSTNAME", "INSTNAMEENGL", "REFYEAR", "ACRONYM",
                          "COUNTRY", "LEGALSTAT", "INSTCATENGL", "INSTCATSTAND", "FOUNDYEAR", "UNIHOSP",
                          "ALLIANCEACRONYM", "WEBSITE"]]
    + ["GEO." + k for k in ["NUTS2", "CITY", "COORDLAT", "COORDLON"]]
    + [f"STUD.ISCED{l}TOTAL" for l in (5, 6, 7)] + [f"STUD.ISCED{l}FOE{f}" for l in (6, 7) for f in FOE]
    + [f"GRAD.ISCED{l}{k}" for l in (6, 7) for k in ["WOMEN", "FOR", "MOB", "MOBUNCL", "FOEUNCL", "TOTAL"] + ["FOE" + f for f in FOE]]
    + ["RES." + k for k in ["RESACTIVE", "STUDISCED8TOTAL", "GRADISCED8TOTAL", "R_n_DEXP.EURO"]]
    + ["CLASS." + k for k in ["INSTCONTROL", "PHDSTATUS", "HEISIZE", "EDUCINTENSITY", "PHDINTENSITY", "SUBJECTCONC", "AGE"]]
    + ["ERA.INCOMING_STUDENTS_TOT", "ERA.OUTGOING_STUDENTS_TOT"]
    + ["EUFP." + k for k in ["PROJECTS", "COORDINATIONS", "PROJECTSERC"]]
    + ["PATPUBL." + k for k in ["PATACADEP", "PUBLFULLTOT", "PUBLFRACTOT", "PUBTCSTOT", "PUBTOP10TOT", "PUBTOP1TOT", "PUBINTTOT", "PUBINDTOT"]]
    + [f"PATPUBL.PUBLFRACFOE{f}" for f in FOE[1:10]]
    + ["PERS." + k for k in ["ACAFTETOTAL", "TOTACAHC", "TOTALFTE"]]
    + ["EXP.CURRTOTAL.EURO", "EXP.CURRTOTAL.PPP", "REV.CURRTOTAL.EURO", "REV.THIRDPARTYTOTAL.EURO", "REV.STUDFEES.EURO"]
    + ["IND.GRAD.SHAREWOMENISCED5_7", "IND.GRAD.SHAREFORISCED5_7", "IND.GRAD.SHAREMOBISCED5_7", "IND.PERS.SHAREFORACA",
       "IND.GRAD.STEMORIENT"]
    + ["SURVEY.IND.DROPOUTISCED6", "SURVEY.IND.GRAD.UNEMPLOYISCED6", "SURVEY.IND.GRAD.UNEMPLOYISCED7"]
)


def fetch(year, country):
    body = json.dumps({"filter": {"BAS.REFYEAR.v": {"$in": [year]}, "BAS.COUNTRY.v": {"$in": [country]}},
                       "fieldIds": FIELDS, "searchTerms": [str(year), country]}).encode()
    req = urllib.request.Request(URL, data=body, headers=UA, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())


def main():
    args = sys.argv[1:]
    countries = [a for a in args if not a.isdigit()] or (list(eter.COUNTRY) if eter.MORE else EU27 + ["CH"])   # Switzerland is on this page too
    years = [int(a) for a in args if a.isdigit()] or [2021, 2022, 2023]
    OUT.mkdir(parents=True, exist_ok=True)
    for year in years:
        for c in countries:
            p = OUT / f"{year}_{c}.json"
            if p.exists():
                continue
            rows = fetch(year, c)
            p.write_text(json.dumps(rows, separators=(",", ":")), encoding="utf-8")
            print(year, c, len(rows), flush=True)
            time.sleep(4)


if __name__ == "__main__":
    main()
