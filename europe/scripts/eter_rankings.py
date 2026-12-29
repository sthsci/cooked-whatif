"""
The three ranking tables eu/scripts/build_table.py reads, for the countries of the Europe page that ETER covers beyond the
EU-27 and Switzerland (Norway, Serbia, Kosovo, Montenegro), from the world-wide files the site already holds.

    ETER_SET=europe python3 europe/scripts/eter_rankings.py    # -> europe/eter/data/sources/{the_wur_2027_eu,arwu_2025_eu,leiden_open_2026_europe}.csv
"""
import json
import sys
from pathlib import Path

import pandas as pd

TOP = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TOP / "eu" / "scripts"))
import eter  # noqa: E402

assert eter.MORE, "run with ETER_SET=europe"
CODE = {v: k for k, v in eter.COUNTRY.items()}
RAW = TOP / "east-asia" / "data" / "sources" / "raw"
the = json.loads((RAW / "rank_the" / "the_wur_2027.json").read_text())
the = the["data"] if isinstance(the, dict) else the
the = pd.DataFrame([dict(rank_order=r["rank_order"], rank=r["rank"], name=r["name"], country=CODE[r["location"]], url=r.get("url", ""))
                    for r in the if r.get("location") in CODE])
arwu = json.loads((RAW / "rank_arwu" / "arwu_2025.json").read_text())["data"]["rankings"]
arwu = pd.DataFrame([dict(rank=r["ranking"], name=r["univNameEn"], country=CODE[r["region"]], slug=r["univUp"]) for r in arwu if r.get("region") in CODE])
lei = pd.read_csv(TOP / "world" / "data" / "sources" / "leiden_fields_2026.csv", dtype=str, keep_default_na=False)
lei = lei[lei.country.isin(eter.COUNTRY)]
lei = pd.DataFrame(dict(leiden_id=lei.leiden_id, rank_europe="", name=lei["name"], short=lei["name"], country=lei.country, p=lei.p,
                        p_top10=lei.p_top10, pp_top10=lei.pp_top10, ror=lei.ror.str.zfill(9)))
eter.SRC.mkdir(parents=True, exist_ok=True)
for name, df in [("the_wur_2027_eu.csv", the), ("arwu_2025_eu.csv", arwu), ("leiden_open_2026_europe.csv", lei)]:
    df.to_csv(eter.SRC / name, index=False)
    print(name, len(df), "rows")
