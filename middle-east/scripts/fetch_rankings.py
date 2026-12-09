"""
World rankings for the Middle East edition: THE World University Rankings 2027, ARWU 2025 and the CWTS Leiden
Ranking Open Edition 2026 (Asia and Africa lists), with the EU edition's parser (eu/scripts/fetch_rankings.py),
filtered to Turkey, Iran, Israel, the Arab states of West Asia and Egypt. Cyprus is in the EU edition.

    python3 -I scripts/fetch_rankings.py            # downloads into data/sources/raw/rank_*/, writes three CSVs
    python3 -I scripts/fetch_rankings.py --cached   # the same from the saved downloads

The Leiden registry (eu/data/sources/leiden_open_2026_universities.xlsx) defines who is in the edition: every
university it lists in these countries. Only position, name and an identifier are kept from THE and ARWU, used for
comparison only; the Leiden Ranking Open Edition is CC0. Leiden settings as for the other editions: all fields,
2021-2024, fractional counting, core publications, at least 100 publications, ordered by P.
"""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
RAW = SRC / "raw"
_spec = importlib.util.spec_from_file_location("eu_rankings", ROOT.parent / "eu" / "scripts" / "fetch_rankings.py")
eu = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(eu)
UA = "cooked-whatif-site/1.0"
eu.UA = UA

# Leiden registry country -> ISO code used in this edition
COUNTRY = {"Turkey": "TR", "Iran": "IR", "Israel": "IL", "Saudi Arabia": "SA", "United Arab Emirates": "AE", "Qatar": "QA",
           "Kuwait": "KW", "Oman": "OM", "Bahrain": "BH", "Iraq": "IQ", "Jordan": "JO", "Lebanon": "LB", "Syria": "SY",
           "Palestinian Territory": "PS", "Yemen": "YE", "Egypt": "EG"}
CODES = set(COUNTRY.values())
THE_PLACE = {"Turkey": "TR", "Iran": "IR", "Israel": "IL", "Saudi Arabia": "SA", "United Arab Emirates": "AE", "Qatar": "QA",
             "Kuwait": "KW", "Oman": "OM", "Bahrain": "BH", "Iraq": "IQ", "Jordan": "JO", "Lebanon": "LB", "Syria": "SY",
             "Palestine": "PS", "Yemen": "YE", "Egypt": "EG", "Türkiye": "TR", "Northern Cyprus": None}
ARWU_PLACE = {k: v for k, v in THE_PLACE.items() if v}


def fetch(url, out, form=None):
    cmd = ["curl", "-s", "-m", "180", "--compressed", "-A", UA, url, "-o", str(out)]
    if form:
        cmd[1:1] = ["-X", "POST"] + [a for k, v in form.items() for a in ("--data-urlencode", f"{k}={v}")]
    subprocess.run(cmd)  # ARWU's server can end a complete response in a way curl reports as exit 23


def main():
    files = dict(the=RAW / "rank_the" / "the_wur_2027.json", arwu=RAW / "rank_arwu" / "arwu_2025.json",
                 leiden_as=RAW / "rank_leiden" / "leiden_asia.html", leiden_af=RAW / "rank_leiden" / "leiden_africa.html")
    if "--cached" not in sys.argv:
        for p in files.values():
            p.parent.mkdir(parents=True, exist_ok=True)
        fetch(eu.THE_URL, files["the"])
        fetch(eu.ARWU_URL, files["arwu"])
        fetch(eu.LEIDEN_URL, files["leiden_as"], dict(eu.LEIDEN_FORM, continent_code="AS"))
        fetch(eu.LEIDEN_URL, files["leiden_af"], dict(eu.LEIDEN_FORM, continent_code="AF"))
    rows = json.loads(files["the"].read_text())
    rows = rows["data"] if isinstance(rows, dict) else rows
    the = pd.DataFrame([dict(rank_order=r["rank_order"], rank=r["rank"], name=r["name"], country=THE_PLACE[r["location"]],
                             url=r.get("url", "")) for r in rows if THE_PLACE.get(r.get("location"))])
    rows = json.loads(files["arwu"].read_text())["data"]["rankings"]
    arwu = pd.DataFrame([dict(rank=r["ranking"], name=r["univNameEn"], country=ARWU_PLACE[r["region"]], slug=r["univUp"])
                         for r in rows if r.get("region") in ARWU_PLACE])
    registry = pd.read_excel(ROOT.parent / "eu" / "data" / "sources" / "leiden_open_2026_universities.xlsx")
    reg = registry[registry.Country.isin(COUNTRY)].copy()
    reg["country"] = reg.Country.map(COUNTRY)
    reg = reg.rename(columns={"University": "name", "ROR ID": "ror"})[["name", "ror", "country"]]
    reg["ror"] = reg.ror.astype(str).str.replace("https://ror.org/", "", regex=False)
    reg.to_csv(SRC / "leiden_registry_me.csv", index=False)
    parts = []
    for k in ("leiden_as", "leiden_af"):
        df = eu.leiden(files[k].read_text(), registry)
        parts.append(df[df.country.isin(CODES)].rename(columns={"rank_europe": "rank_continent"}))
    leiden = pd.concat(parts, ignore_index=True)
    # Helwan University is listed under its new name (Capital University - Egypt), which the registry does not carry
    leiden.loc[leiden.name.str.startswith("Capital University") & leiden.country.eq("EG"), "ror"] = "00h55v928"
    leiden["ror"] = leiden.ror.astype(str).str.replace("https://ror.org/", "", regex=False)
    for name, df in [("the_wur_2027_me.csv", the), ("arwu_2025_me.csv", arwu), ("leiden_open_2026_me.csv", leiden)]:
        df.to_csv(SRC / name, index=False)
        print(name, len(df), "rows", df.country.value_counts().to_dict())
    print("registry", len(reg), reg.country.value_counts().to_dict())
    print("registry universities missing from the Leiden list:", len(set(reg.ror) - set(leiden.ror)))


if __name__ == "__main__":
    main()
