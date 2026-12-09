"""
World rankings for the South and Southeast Asia edition: THE World University Rankings 2027, ARWU 2025 and the CWTS
Leiden Ranking Open Edition 2026 (Asia), with the EU edition's parser (eu/scripts/fetch_rankings.py).

    python3 -I scripts/fetch_rankings.py            # downloads into data/sources/raw/rank_*/, writes three CSVs
    python3 -I scripts/fetch_rankings.py --cached   # the same from the saved downloads

Only position, name and an identifier are kept. THE and ARWU positions are used for comparison only; the Leiden
Ranking Open Edition is CC0. Leiden settings as for the other editions (all fields, 2021-2024, fractional counting,
core publications, ordered by P), except that no minimum number of publications is set, so that every university
of the edition gets Leiden's own figures (the other editions use at least 100 and estimate the rest from OpenAlex).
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
sys.path.insert(0, str(ROOT / "scripts"))
import unis  # noqa: E402

_spec = importlib.util.spec_from_file_location("eu_rankings", ROOT.parent / "eu" / "scripts" / "fetch_rankings.py")
eu = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(eu)
UA = "cooked-whatif-site/1.0"
CC = {c: v[0] for c, v in unis.COUNTRIES.items()}
ALIAS = {"Viet Nam": "Vietnam", "Brunei Darussalam": "Brunei"}


def fetch(url, out, form=None):
    cmd = ["curl", "-s", "-m", "180", "--compressed", "-A", UA, url, "-o", str(out)]
    if form:
        cmd[1:1] = ["-X", "POST"] + [a for k, v in form.items() for a in ("--data-urlencode", f"{k}={v}")]
    subprocess.run(cmd)  # ARWU's server can end a complete response in a way curl reports as exit 23


def main():
    files = dict(the=RAW / "rank_the" / "the_wur_2027.json", arwu=RAW / "rank_arwu" / "arwu_2025.json",
                 leiden=RAW / "rank_leiden" / "leiden_asia_all.html")
    if "--cached" not in sys.argv:
        for p in files.values():
            p.parent.mkdir(parents=True, exist_ok=True)
        fetch(eu.THE_URL, files["the"])
        fetch(eu.ARWU_URL, files["arwu"])
        fetch(eu.LEIDEN_URL, files["leiden"], dict(eu.LEIDEN_FORM, continent_code="AS", number_of_publications=0))
    cc = lambda c: CC.get(ALIAS.get(c, c))
    rows = json.loads(files["the"].read_text())
    rows = rows["data"] if isinstance(rows, dict) else rows
    the = pd.DataFrame([dict(rank_order=r["rank_order"], rank=r["rank"], name=r["name"], cc=cc(r["location"]), url=r.get("url", ""))
                        for r in rows if cc(r.get("location", ""))])
    rows = json.loads(files["arwu"].read_text())["data"]["rankings"]
    arwu = pd.DataFrame([dict(rank=r["ranking"], name=r["univNameEn"], cc=cc(r["region"]), slug=r["univUp"])
                         for r in rows if cc(r.get("region", ""))])
    registry = pd.read_excel(unis.REGISTRY)
    # one name holds double quotes, which break Leiden's HTML attribute (and so the parser): drop them on both sides
    raw = files["leiden"].read_text().replace('Universitas Putra Indonesia "YPTK"', "Universitas Putra Indonesia YPTK")
    registry["University"] = registry.University.str.replace('"', "", regex=False)
    leiden = eu.leiden(raw, registry)
    leiden = leiden[leiden.ror.isin(set(unis.load().ror))].rename(columns={"rank_europe": "rank_asia"})
    for name, df in [("the_wur_2027_sa.csv", the), ("arwu_2025_sa.csv", arwu), ("leiden_open_2026_sa.csv", leiden)]:
        df.to_csv(SRC / name, index=False)
        print(name, len(df), "rows", df.cc.value_counts().to_dict() if "cc" in df and len(df) else "")


if __name__ == "__main__":
    main()
