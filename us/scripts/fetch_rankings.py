"""
World rankings for the US edition: THE World University Rankings 2027, ARWU 2025 and the CWTS Leiden Ranking
Open Edition 2026 (North America), with the EU edition's fetcher (eu/scripts/fetch_rankings.py) filtered to the US.

    python3 scripts/fetch_rankings.py      # writes data/sources/{the_wur_2027_us,arwu_2025_us,leiden_open_2026_us}.csv

Only position, name and an identifier are kept. THE and ARWU positions are used for comparison only; the Leiden
Ranking Open Edition is CC0. Leiden settings as for the EU: all fields, 2021-2024, fractional counting, core
publications, at least 100 publications, ordered by P.
"""
import importlib.util
import json
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
_spec = importlib.util.spec_from_file_location("eu_rankings", ROOT.parent / "eu" / "scripts" / "fetch_rankings.py")
eu = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(eu)
US_NAMES = {"United States", "United States of America", "USA"}
UA = "us-university-ai-explorer/0.1 (open data visualisation project)"


def get_json(url):
    """ARWU's server can end a complete response in a way curl reports as an error (exit 23); keep the body if it parses."""
    out = subprocess.run(["curl", "-s", "-m", "120", "--compressed", "-A", UA, url], capture_output=True).stdout
    return json.loads(out.decode("utf-8"))


def main():
    raw_the = get_json(eu.THE_URL)
    rows = raw_the["data"] if isinstance(raw_the, dict) else raw_the
    the = pd.DataFrame([dict(rank_order=r["rank_order"], rank=r["rank"], name=r["name"], url=r.get("url", ""))
                        for r in rows if r.get("location") in US_NAMES])
    raw_arwu = get_json(eu.ARWU_URL)["data"]["rankings"]
    arwu = pd.DataFrame([dict(rank=r["ranking"], name=r["univNameEn"], slug=r["univUp"])
                         for r in raw_arwu if r.get("region") in US_NAMES])
    form = dict(eu.LEIDEN_FORM, continent_code="NA")
    registry = pd.read_excel(ROOT.parent / "eu" / "data" / "sources" / "leiden_open_2026_universities.xlsx")
    leiden = eu.leiden(eu.curl(eu.LEIDEN_URL, form), registry)
    leiden = leiden[leiden.country == "US"].rename(columns={"rank_europe": "rank_na"})
    for name, df in [("the_wur_2027_us.csv", the), ("arwu_2025_us.csv", arwu), ("leiden_open_2026_us.csv", leiden)]:
        df.to_csv(SRC / name, index=False)
        print(name, len(df), "rows")


if __name__ == "__main__":
    main()
