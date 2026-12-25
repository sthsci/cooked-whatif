"""
The twelve Swiss universities, as the rest of this page: ETER rows under the ids the world pages use.

ETER covers Switzerland, so `scripts/fetch_eter.py CH` and `scripts/build_table.py` build these twelve
exactly like the EU-27: graduates by field of study, the Erasmus, doctorate, co-authorship and staff
measures, and the same inclusion rule (which keeps the twelve universities and leaves out the universities
of applied sciences and the teacher-education colleges, as it does elsewhere). This script runs after
build_table.py and does the three things ETER cannot:

    python3 -I scripts/add_switzerland.py     # -> data/universities.csv

- it gives each Swiss row the ROR-based id (CH-<ror>) the world pages, the logos and the profiles already
  use, instead of ETER's CH0001 style, so nothing downstream has to be renamed;
- it takes the name, short name and Wikipedia sitelinks from switzerland/data/universities.csv, which the
  world pages were built from (the wikidata file this page uses is keyed by ETER id and has no Swiss rows);
- it takes the THE and ARWU positions from the same place, since this page's ranking files were downloaded
  for the EU-27 only, while Switzerland's come from the world-wide tables.

Run it again after any build_table.py run; it does nothing if the ids are already ROR-based.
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


def main():
    eu = pd.read_csv(TABLE, dtype={"id": str, "ror": str, "wikidata": str})
    ch = eu.country == "CH"
    if not ch.any():
        sys.exit("no Swiss rows: run scripts/fetch_eter.py CH and scripts/build_table.py first")
    ours = pd.read_csv(SRC, dtype={"id": str, "ror": str, "wikidata": str}).set_index("ror")
    missing = set(eu.ror[ch]) - set(ours.index)
    if missing:
        sys.exit(f"no Swiss table row for {missing}")
    take = lambda col: eu.ror[ch].map(ours[col])
    eu.loc[ch, "id"] = "CH-" + eu.ror[ch]
    for col in ("name", "short", "wikidata"):
        eu.loc[ch, col] = take(col)
    eu.loc[ch, "sitelinks"] = take("fame")
    eu.loc[ch, "rank_the"] = take("rank_the")
    eu.loc[ch, "rank_arwu"] = take("rank_arwu")
    eu.loc[ch, "the_rank"] = take("rank_the").map(rank_value)
    eu.loc[ch, "arwu_rank"] = take("rank_arwu").map(rank_value)
    # Switzerland is not in Erasmus+: it runs the Swiss-European Mobility Programme instead, and ETER's zero
    # would read as "nobody goes abroad" rather than "another programme", so it is left unknown
    eu.loc[ch, ["erasmus_out", "erasmus_in"]] = np.nan
    eu.to_csv(TABLE, index=False)

    # the Wikipedia titles the fame links use, which this page's wikidata file has only for the EU-27
    wd = pd.read_csv(WD, dtype=str)
    wd = wd[~wd.eter_id.str.startswith("CH-")]
    add = pd.DataFrame({"eter_id": "CH-" + ours.index, "ror": ours.index, "wikidata": ours.wikidata.values,
                        "sitelinks": ours.fame.astype("Int64").astype(str).values, "wiki_en": ours.enwiki.values})
    pd.concat([wd, add], ignore_index=True).to_csv(WD, index=False)
    print(f"{int(ch.sum())} Swiss rows under their ROR ids; {len(eu)} on the page")


if __name__ == "__main__":
    main()
