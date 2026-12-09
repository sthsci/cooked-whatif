"""
City, province and names of the mainland Chinese and Macau universities from the ROR registry (CC0), one request per
ROR ID (the universities in the Leiden Ranking, from data/sources/leiden_open_2026_ea.csv).

    python3 -I scripts/fetch_ror.py      # data/sources/raw/ror/records.jsonl -> data/sources/ror_cn.csv

Resumable: records already saved are not fetched again.
"""
import csv
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
RAW = SRC / "raw" / "ror"
UA = "cooked-whatif-site/1.0"


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    rors = sorted({r["ror"].zfill(9) for r in csv.DictReader(open(SRC / "leiden_open_2026_ea.csv", encoding="utf-8")) if r["country"] in ("CN", "MO")})
    path = RAW / "records.jsonl"
    have = {}
    if path.exists():
        for line in path.read_text().splitlines():
            d = json.loads(line)
            have[d["id"].rsplit("/", 1)[-1]] = d
    with open(path, "a") as f:
        for n, r in enumerate([r for r in rors if r not in have], 1):
            for attempt in range(4):
                try:
                    req = urllib.request.Request(f"https://api.ror.org/v2/organizations/{r}", headers={"User-Agent": UA})
                    with urllib.request.urlopen(req, timeout=60) as resp:
                        d = json.loads(resp.read())
                    break
                except urllib.error.HTTPError as e:
                    if e.code == 404:
                        d = None
                        break
                    time.sleep(5 * (attempt + 1))
                except Exception:  # noqa: BLE001 - retry transient errors
                    time.sleep(5 * (attempt + 1))
            else:
                raise RuntimeError(r)
            if d:
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
                have[r] = d
            if n % 50 == 0:
                print(f"  {n}", flush=True)
            time.sleep(0.25)
    out = []
    for r in rors:
        d = have.get(r)
        if not d:
            continue
        loc = (d.get("locations") or [{}])[0].get("geonames_details", {})
        names = d.get("names", [])
        zh = next((n["value"] for n in names if (n.get("lang") or "").startswith("zh") and "label" in n.get("types", [])), "")
        en = next((n["value"] for n in names if "ror_display" in n.get("types", [])), "")
        out.append(dict(ror=r, name_en=en, name_zh=zh, city=loc.get("name", ""), province=loc.get("country_subdivision_name", ""),
                        country=loc.get("country_name", ""), established=d.get("established") or "", types="|".join(d.get("types", []))))
    with open(SRC / "ror_cn.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(len(out), "of", len(rors), "written to", SRC / "ror_cn.csv")


if __name__ == "__main__":
    main()
