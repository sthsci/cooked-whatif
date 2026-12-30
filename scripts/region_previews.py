"""
The small halftone maps of the eight regions on the home page and on the link-preview cards: where each region's
universities are (assets/halftone.js draws them). A few campuses lie outside the box of their region's picture, such as
those in Vladivostok, Hawaii or Alaska; every one of them is on world/map.html.

    python3 -I scripts/region_previews.py      # after world/scripts/build_world.py and the places -> assets/region-previews.js
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from regions import REGIONS  # noqa: E402

# west, south, east, north of each picture, in degrees
BOX = {"eu": [-23, 35, 60, 67], "na": [-126, 14, -62, 53], "ea": [86, 19, 147, 49], "sa": [61, -9, 128, 37],
       "me": [25, 12, 63, 42], "af": [-19, -35.5, 58, 37.5], "anz": [113, -47, 179, -10], "sam": [-82, -56, -33, 13]}


def main():
    W = list(csv.DictReader(open(ROOT / "world" / "data" / "world.csv", encoding="utf-8")))
    at = {r["id"]: (float(r["lng"]), float(r["lat"])) for r in csv.DictReader(open(ROOT / "world" / "data" / "places.csv", encoding="utf-8")) if r["lat"]}
    out = {}
    for key in REGIONS:
        us, (w, s, e, n) = [r for r in W if r["ed"] == key], BOX[key]
        pts = [[round(v, 1) for v in at[r["id"]]] for r in us if r["id"] in at]
        inside = sum(w <= x <= e and s <= y <= n for x, y in pts)
        out[key] = dict(n=len(us), countries=len({r["country"] for r in us}), box=BOX[key], pts=pts)
        print(key, len(us), "universities", out[key]["countries"], "countries,", len(pts), "with a place,", len(pts) - inside, "outside the picture")
    f = ROOT / "assets" / "region-previews.js"
    f.write_text("window.REGION_PREVIEWS = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f.name, f.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
