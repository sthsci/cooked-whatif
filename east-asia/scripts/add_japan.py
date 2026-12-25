"""
Japan's universities, built in japan/ from the Leiden list, into this edition's table.

Japan belongs to the East Asia region, so its 108 universities are part of this edition:
the same columns, the same scores, the same place filter. The japan/ folder stays the
source of record (its own README says how the rows were built); this script copies the
finished rows in, and can be run again after japan/ is rebuilt.

    python3 -I scripts/add_japan.py          # -> data/universities.csv

Rows keep their JP- ids, so the world ids (ea:JP-...) do not change. The rows are
appended after the rest of the edition, in the order japan/ lists them. Two columns are
empty for them, as they are for most of the edition: women students and size (bachelor's
graduates), which Japan's open data do not give by university. The analysis treats an
empty value as unknown rather than average, so this costs the rows nothing but certainty.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT.parent / "japan" / "data" / "universities.csv"
OUT = ROOT / "data" / "universities.csv"


def main():
    rows = list(csv.DictReader(OUT.open()))
    cols = list(csv.DictReader(OUT.open()).fieldnames)
    new = list(csv.DictReader(SRC.open()))
    if list(new[0].keys()) != cols:
        sys.exit(f"columns differ: {set(cols) ^ set(new[0].keys())}")
    kept = [r for r in rows if not r["id"].startswith("JP-")]
    out = kept + new
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    print(f"{len(kept)} already here + {len(new)} from Japan = {len(out)}")


if __name__ == "__main__":
    main()
