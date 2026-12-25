"""
Switzerland's twelve universities, built in switzerland/ from the Leiden list, into this edition's table.

Switzerland sits with the EU-27 on this page and in the continental Europe region on the world pages.
Its rows keep their ROR-based ids (CH-...), so nothing downstream has to be renamed; the switzerland/
folder stays the source of record for how they were built.

    python3 scripts/add_switzerland.py        # -> data/universities.csv, data/sources/wikidata.csv

Nine of this edition's twenty measures come from ETER, which was downloaded for the EU-27 only:
international and women graduates, Erasmus, doctorate rate, international and industry co-authorship,
EU projects, students per academic staff, and size. They are empty for the Swiss rows, and the analysis
treats an empty value as unknown rather than average. Everything else -- AI exposure, hands-on work, the
field mix, research output, highly cited papers, fame, age and the rankings -- is measured the same way
as for the rest of the page.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / "data" / "universities.csv"
WD = ROOT / "data" / "sources" / "wikidata.csv"
SRC = ROOT.parent / "switzerland" / "data" / "universities.csv"

def rank_value(r):
    """As in build_table.py: '=45' -> 45; '201-250' -> 225.5; '1501+' -> 1725; '' -> nan."""
    r = (r if isinstance(r, str) else "").replace("=", "").replace("\u2013", "-").strip()
    if not r or r.lower().startswith("rep"):
        return np.nan
    if r.endswith("+"):
        return float(r[:-1]) * 1.15
    if "-" in r:
        a, b = r.split("-")[:2]
        return (float(a) + float(b)) / 2
    return float(r)


SAME = ["id", "name", "short", "lat", "lon", "founded", "ror", "wikidata", "field_source", "ai", "physical",
        "women", "foreign", "phd_rate", "pubs", "top10", "breadth", "n_fields", "stem", "health", "arts_hums",
        "business", "education", "leiden_p", "leiden_top10", "leiden_pp10", "rank_the", "rank_arwu"] + [f"f{i:02d}" for i in range(11)]
RENAME = {"local_name": "local", "city": "where", "category": "kind", "phd_grads": "doctors",
          "grads": "grads", "student_staff": "student_faculty", "sitelinks": "fame"}


def swiss_rows(cols):
    ch = pd.read_csv(SRC, dtype={"id": str, "ror": str, "wikidata": str})
    out = pd.DataFrame(index=ch.index, columns=cols, dtype=object)
    for c in SAME:
        if c in cols:
            out[c] = ch[c]
    for eu_col, ch_col in RENAME.items():
        out[eu_col] = ch[ch_col]
    out["country"] = "CH"
    out["country_name"] = "Switzerland"
    out["public"] = ch.control.eq("Public")
    out["the_rank"] = ch.rank_the.map(rank_value)
    out["arwu_rank"] = ch.rank_arwu.map(rank_value)
    return out


def main():
    eu = pd.read_csv(TABLE, dtype={"id": str, "ror": str, "wikidata": str})
    kept = eu[~eu.id.str.startswith("CH-")]
    out = pd.concat([kept, swiss_rows(list(eu.columns))], ignore_index=True)
    # the Leiden position is a place in this edition's own order, so it is counted again over the whole table
    out["leiden_rank"] = out.leiden_p.rank(ascending=False, method="min").where(out.leiden_p.notna())
    out.to_csv(TABLE, index=False)

    # Wikipedia titles for the fame links, from the Swiss table's English article names
    ch = pd.read_csv(SRC, dtype={"id": str, "ror": str, "wikidata": str})
    wd = pd.read_csv(WD, dtype=str)
    wd = wd[~wd.eter_id.str.startswith("CH-")]
    add = pd.DataFrame({"eter_id": ch.id, "ror": ch.ror, "wikidata": ch.wikidata,
                        "sitelinks": ch.fame.astype("Int64").astype(str), "wiki_en": ch.enwiki})
    pd.concat([wd, add], ignore_index=True).to_csv(WD, index=False)
    print(f"{len(kept)} already here + {len(ch)} Swiss = {len(out)}; "
          f"empty for the Swiss rows: {[c for c in out.columns if out[c].notna().mean() > 0.5 and out.tail(len(ch))[c].isna().all()]}")


if __name__ == "__main__":
    main()
