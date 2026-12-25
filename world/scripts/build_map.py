"""The world map: writes world/data/map.js (window.MAP) from world.csv, places.csv, groups.json, the retraction index and tuition.

    python3 -I world/scripts/build_map.py

Where each university is comes from world/data/places.csv, made by .claude/work/place/build_places.py from Wikidata (P625, else the
headquarters' coordinates, else the main campus) and, where Wikidata has none, from ROR's town. The land outlines in
world/data/land.js are Natural Earth 1:50m (public domain), simplified; see world/scripts/land.js.
"""
import csv
import json
from pathlib import Path

R = Path(__file__).resolve().parents[2]
D = R / "world" / "data"
read = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
num = lambda s: float(s) if s not in ("", None) else None


def main():
    W = read(D / "world.csv")
    place = {r["id"]: r for r in read(D / "places.csv")}
    retr = {r["id"]: r for r in read(D / "retraction_index.csv")}
    fees = {r["id"]: r for r in read(D / "tuition.csv")}
    prox = {r["id"]: r for r in read(D / "proximity.csv")} if (D / "proximity.csv").exists() else {}
    G = json.load(open(D / "groups.json", encoding="utf-8"))
    grp = dict(zip(G["ids"], G["km"]["labels"]))
    names = [g[0] if isinstance(g, list) else g for g in G["km"].get("names", [])]
    if not names:                                           # the labels of the groups live with the profile pages
        s = (R / "university" / "data.js").read_text()
        names = [g[0] for g in json.loads(s[s.index("=") + 1:].strip().rstrip(";"))["groups"]]

    rows, miss = [], 0
    for r in W:
        p = place.get(r["id"], {})
        if not p.get("lat"):
            miss += 1
        t = retr.get(r["id"], {}); f = fees.get(r["id"], {})
        rows.append([
            r["id"], r["name"], r["short"], r["where"], r["country"], r["ed"],
            round(float(p["lat"]), 3) if p.get("lat") else None,
            round(float(p["lng"]), 3) if p.get("lng") else None,
            p.get("site", "") or "",
            p.get("where", "") or "",                                         # the town, as ROR's geonames entry names it
            num(r["leiden_p"]) and round(float(r["leiden_p"])),          # papers 2021-2024
            num(r["leiden_pp10"]),                                        # % among the 10% most cited
            num(r["fame"]) and round(float(r["fame"])),                   # Wikipedia language editions
            num(r["ai"]),
            num(r["age"]) and round(float(r["age"])),
            num(t.get("rate_per_10000", "")),
            num(f.get("tuition_ppp", "")) and round(float(f["tuition_ppp"])),
            grp.get(r["id"], -1),
            num((prox.get(r["id"]) or {}).get("papers_25km", "")),            # research within reach: see world/scripts/proximity.py
            num((prox.get(r["id"]) or {}).get("stations_2km", "")),
            num((prox.get(r["id"]) or {}).get("air_pax_100km", "")),
            num((prox.get(r["id"]) or {}).get("conferences_2016_2025", "")),
        ])
    out = {
        "built": "2026-12-25", "n": len(rows), "no_place": miss, "groups": names,
        "fields": ["id", "name", "short", "where", "country", "ed", "lat", "lng", "site", "town",
                   "papers", "top10", "profile", "ai", "age", "retractions", "tuition", "group",
                   "near", "stations", "pax", "conf"],
        "unis": rows,
    }
    s = "/* Every university on the map: where it is, its own website and the measures the map colours by. Written by world/scripts/build_map.py. */\nwindow.MAP = " + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + ";\n"
    (D / "map.js").write_text(s, encoding="utf-8")
    print(f"{len(rows)} universities, {miss} without a place, {sum(1 for r in rows if r[8])} with a website, {sum(1 for r in rows if r[18] is not None)} with research within reach, {len(s)/1024:.0f} kB")


if __name__ == "__main__":
    main()
