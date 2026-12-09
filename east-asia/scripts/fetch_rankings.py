"""
World rankings for the East Asia edition: THE World University Rankings 2027, ARWU 2025 and the CWTS Leiden Ranking
Open Edition 2026 (Asia), with the EU edition's parser (eu/scripts/fetch_rankings.py) filtered to mainland China,
Taiwan, South Korea, Hong Kong and Macau.

    python3 -I scripts/fetch_rankings.py            # downloads into data/sources/raw/rank_*/, writes three CSVs
    python3 -I scripts/fetch_rankings.py --cached   # the same from the saved downloads

Only position, name and an identifier are kept. THE and ARWU positions are used for comparison only; the Leiden
Ranking Open Edition is CC0. Leiden settings as for the EU: all fields, 2021-2024, fractional counting, core
publications, at least 100 publications, ordered by P.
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
THE_PLACE = {"Taiwan": "TW", "South Korea": "KR", "Hong Kong": "HK", "China": "CN", "Macao": "MO"}
ARWU_PLACE = {"China-Taiwan": "TW", "South Korea": "KR", "China-Hong Kong": "HK", "China": "CN", "China-Macau": "MO"}
LEIDEN_PLACE = {"TW", "KR", "HK", "CN", "MO"}
# Leiden flags Hong Kong universities as China (CN): they are picked out by their ROR IDs (Lingnan has under 100 papers)
HK_ROR = {"02zhqgq86", "00t33hh48", "00q4vv597", "0030zas98", "03q8dnn23", "0145fw131", "000t0f062", "0563pg902"}
# and Macau's by theirs
MO_ROR = {"01r4q9n85", "03jqs2n27", "04gpd4q15", "02sf5td35"}


def fetch(url, out, form=None):
    cmd = ["curl", "-s", "-m", "180", "--compressed", "-A", UA, url, "-o", str(out)]
    if form:
        cmd[1:1] = ["-X", "POST"] + [a for k, v in form.items() for a in ("--data-urlencode", f"{k}={v}")]
    subprocess.run(cmd)  # ARWU's server can end a complete response in a way curl reports as exit 23


def main():
    files = dict(the=RAW / "rank_the" / "the_wur_2027.json", arwu=RAW / "rank_arwu" / "arwu_2025.json",
                 leiden=RAW / "rank_leiden" / "leiden_asia.html")
    if "--cached" not in sys.argv:
        for p in files.values():
            p.parent.mkdir(parents=True, exist_ok=True)
        fetch(eu.THE_URL, files["the"])
        fetch(eu.ARWU_URL, files["arwu"])
        fetch(eu.LEIDEN_URL, files["leiden"], dict(eu.LEIDEN_FORM, continent_code="AS"))
    rows = json.loads(files["the"].read_text())
    rows = rows["data"] if isinstance(rows, dict) else rows
    the = pd.DataFrame([dict(rank_order=r["rank_order"], rank=r["rank"], name=r["name"], place=THE_PLACE[r["location"]],
                             url=r.get("url", "")) for r in rows if r.get("location") in THE_PLACE])
    rows = json.loads(files["arwu"].read_text())["data"]["rankings"]
    arwu = pd.DataFrame([dict(rank=r["ranking"], name=r["univNameEn"], place=ARWU_PLACE[r["region"]], slug=r["univUp"])
                         for r in rows if r.get("region") in ARWU_PLACE])
    registry = pd.read_excel(ROOT.parent / "eu" / "data" / "sources" / "leiden_open_2026_universities.xlsx")
    leiden = eu.leiden(files["leiden"].read_text(), registry)
    leiden["ror"] = leiden.ror.astype(str).str.zfill(9)
    leiden.loc[leiden.ror.isin(HK_ROR), "country"] = "HK"
    leiden.loc[leiden.ror.isin(MO_ROR), "country"] = "MO"
    leiden = leiden[leiden.country.isin(LEIDEN_PLACE)].rename(columns={"rank_europe": "rank_asia"})
    for name, df in [("the_wur_2027_ea.csv", the), ("arwu_2025_ea.csv", arwu), ("leiden_open_2026_ea.csv", leiden)]:
        df.to_csv(SRC / name, index=False)
        print(name, len(df), "rows", (df.place if "place" in df else df.country).value_counts().to_dict())


if __name__ == "__main__":
    main()
