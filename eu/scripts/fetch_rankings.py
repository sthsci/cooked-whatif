"""
World rankings for the EU edition: THE World University Rankings 2027, ARWU 2025 and the CWTS Leiden
Ranking Open Edition 2026.

    python3 scripts/fetch_rankings.py             # downloads, writes the three CSVs in data/sources/
    python3 scripts/fetch_rankings.py --raw DIR   # the same from saved downloads in DIR
                                                  # (the_wur_2027.json, arwu_2025.json, leiden_eu.html)

Only what the comparison needs is kept: position, name, country and an identifier (THE and ARWU page
slugs, Leiden's ROR ID), for EU institutions (THE, ARWU) or European ones (Leiden). THE and ARWU data
are the publishers' own; their positions are used here for comparison only. The Leiden Ranking Open
Edition is CC0. Leiden settings: all fields, period 2021–2024, fractional counting, core publications,
at least 100 publications, Europe, ordered by P.
"""
import html
import json
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
UA = "eu-university-ai-explorer/0.1 (open data visualisation project)"
THE_URL = "https://www.timeshighereducation.com/json/ranking_tables/world_university_rankings/2027"
ARWU_URL = "https://www.shanghairanking.com/api/pub/v1/arwu/rank?version=2025"
LEIDEN_URL = "https://open.leidenranking.com/Ranking2026/Ranking2026ListResult"
LEIDEN_FORM = dict(field_id=0, continent_code="EU", country_code="", performance_dimension=0, ranking_indicator=3,
                   fractional_counting="true", core_pubs_only="true", number_of_publications=100, period_id=16,
                   period_text="2021–2024", order_by="p")
LEIDEN_REGISTRY = ("https://zenodo.org/api/records/23598718/files/"
                   "CWTS%20Leiden%20Ranking%20Open%20Edition%202026%20-%20Universities.xlsx/content")
EU = {"Austria": "AT", "Belgium": "BE", "Bulgaria": "BG", "Croatia": "HR", "Cyprus": "CY", "Czech Republic": "CZ",
      "Czechia": "CZ", "Czech": "CZ", "Denmark": "DK", "Estonia": "EE", "Finland": "FI", "France": "FR", "Germany": "DE",
      "Greece": "GR", "Hungary": "HU", "Ireland": "IE", "Italy": "IT", "Latvia": "LV", "Lithuania": "LT",
      "Luxembourg": "LU", "Malta": "MT", "Netherlands": "NL", "Poland": "PL", "Portugal": "PT", "Romania": "RO",
      "Slovakia": "SK", "Slovenia": "SI", "Spain": "ES", "Sweden": "SE"}


def curl(url, data=None):
    """curl handles THE's compressed responses; data is a form for a POST."""
    cmd = ["curl", "-s", "-m", "120", "--compressed", "-A", UA, url]
    if data:
        cmd[1:1] = ["-X", "POST"] + [a for k, v in data.items() for a in ("--data-urlencode", f"{k}={v}")]
    return subprocess.run(cmd, capture_output=True, check=True).stdout.decode("utf-8")


def the(raw):
    rows = json.loads(raw)
    rows = rows["data"] if isinstance(rows, dict) else rows
    out = [dict(rank_order=r["rank_order"], rank=r["rank"], name=r["name"], country=EU[r["location"]], url=r.get("url", ""))
           for r in rows if r.get("location") in EU]
    return pd.DataFrame(out)


def arwu(raw):
    rows = json.loads(raw)["data"]["rankings"]
    out = [dict(rank=r["ranking"], name=r["univNameEn"], country=EU[r["region"]], slug=r["univUp"])
           for r in rows if r.get("region") in EU]
    return pd.DataFrame(out)


def leiden(raw, registry):
    out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", raw, re.S):
        m = re.search(r"/university/(\d+)", tr)
        if not m:
            continue
        tds = [html.unescape(re.sub(r"<[^>]+>", "", t)).strip() for t in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        full = html.unescape(re.search(r'<span data-tooltip="([^"]+)"', tr).group(1))
        flag = re.search(r"/flags/([A-Z]{2})\.png", tr).group(1)
        out.append(dict(leiden_id=m.group(1), rank_europe=re.match(r"\d+", tds[0]).group(), name=full, short=" ".join(tds[1].split()), country=flag,
                        p=tds[2], p_top10=tds[3], pp_top10=tds[4].rstrip("%")))
    df = pd.DataFrame(out)
    reg = registry.drop_duplicates("University").set_index("University")["ROR ID"]
    df["ror"] = df.name.map(reg)
    return df


def main():
    if "--raw" in sys.argv:
        d = Path(sys.argv[sys.argv.index("--raw") + 1])
        raw_the, raw_arwu, raw_leiden = (d / "the_wur_2027.json").read_text(), (d / "arwu_2025.json").read_text(), (d / "leiden_eu.html").read_text()
    else:
        raw_the, raw_arwu, raw_leiden = curl(THE_URL), curl(ARWU_URL), curl(LEIDEN_URL, LEIDEN_FORM)
        reg = SRC / "leiden_open_2026_universities.xlsx"
        if not reg.exists():
            subprocess.run(["curl", "-s", "-L", "-m", "120", "-A", UA, LEIDEN_REGISTRY, "-o", str(reg)], check=True)
    registry = pd.read_excel(SRC / "leiden_open_2026_universities.xlsx")
    for name, df in [("the_wur_2027_eu.csv", the(raw_the)), ("arwu_2025_eu.csv", arwu(raw_arwu)),
                     ("leiden_open_2026_europe.csv", leiden(raw_leiden, registry))]:
        df.to_csv(SRC / name, index=False)
        print(name, len(df), "rows")


if __name__ == "__main__":
    main()
