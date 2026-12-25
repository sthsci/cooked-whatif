"""
Put one edition's places into world/data/places.csv: where each university is and its own website.

    python3 -I scripts/places_from_edition.py ch switzerland
    python3 -I scripts/places_from_edition.py jp japan

The other editions' places come from .claude/work/place/build_places.py, which reads a Wikidata dump. The editions
built by leiden_edition.py already hold the coordinates (Wikidata P625) and the website (ROR), so this reads those
two files instead. Rows for the same ids are replaced, so it can be run again.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOP = ROOT.parent
FIELDS = ["id", "lat", "lng", "where", "site", "source"]


def main():
    ed, folder = sys.argv[1], sys.argv[2]
    u = list(csv.DictReader(open(TOP / folder / "data" / "universities.csv", encoding="utf-8")))
    ror = {r["ror"]: r for r in csv.DictReader(open(TOP / folder / "data" / "sources" / "ror.csv", encoding="utf-8"))}
    out = {}
    for r in u:
        rr = ror.get(r["ror"], {})
        site = (rr.get("website") or "").strip()
        out[f"{ed}:{r['id']}"] = dict(id=f"{ed}:{r['id']}", lat=f"{float(r['lat']):.4f}" if r["lat"] else "",
                                      lng=f"{float(r['lon']):.4f}" if r["lon"] else "", where=rr.get("city", ""),
                                      site=site, source="wikidata" if r["lat"] else ("ror" if site else ""))
    path = ROOT / "data" / "places.csv"
    rows = [r for r in csv.DictReader(open(path, encoding="utf-8")) if r["id"] not in out]
    rows += list(out.values())
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    placed = sum(1 for r in out.values() if r["lat"])
    print(f"{folder}: {placed} of {len(out)} placed, {sum(1 for r in out.values() if r['site'])} with a website; places.csv now {len(rows)} rows")


if __name__ == "__main__":
    main()
