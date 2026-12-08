"""
Research output from OpenAlex (CC0): works published 2021-2024 and the two-year mean citedness, looked up by ROR ID,
50 per request, without an API key. Same output as the US edition's fetcher (us/scripts/fetch_openalex.py).

    python3 -I scripts/fetch_openalex.py      # ROR IDs in data/ror_list.txt (written by build_table.py)
                                              # -> data/sources/openalex.csv

Stops at once if OpenAlex answers 429 (too many requests).
"""
import csv
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "east-asia-university-ai-explorer/0.1 (open data visualisation project)"
YEARS = range(2021, 2025)


def main():
    rors = [l.strip() for l in open(ROOT / "data" / "ror_list.txt") if l.strip()]
    out = []
    for i in range(0, len(rors), 50):
        batch = rors[i:i + 50]
        url = ("https://api.openalex.org/institutions?per-page=50&select=ror,display_name,summary_stats,counts_by_year&filter=ror:"
               + "|".join(f"https://ror.org/{r}" for r in batch))
        for attempt in range(3):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                    d = json.loads(r.read())
                break
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    raise SystemExit(f"OpenAlex answered 429 at batch {i // 50 + 1}: stopping")
                print("   retry", attempt + 1, e, flush=True)
                time.sleep(5 * (attempt + 1))
            except Exception as e:  # noqa: BLE001 - retry transient errors
                print("   retry", attempt + 1, e, flush=True)
                time.sleep(5 * (attempt + 1))
        else:
            raise RuntimeError(url)
        for r in d["results"]:
            works = sum(c["works_count"] for c in r["counts_by_year"] if c["year"] in YEARS)
            out.append(dict(ror=r["ror"].rsplit("/", 1)[-1], name=r["display_name"], works_2021_2024=works,
                            mean_citedness_2yr=round(r["summary_stats"].get("2yr_mean_citedness") or 0, 4)))
        print(f"  {min(i + 50, len(rors))}/{len(rors)}", flush=True)
        time.sleep(1)
    dest = ROOT / "data" / "sources" / "openalex.csv"
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    missing = sorted(set(rors) - {o["ror"] for o in out})
    print(len(out), "institutions written to", dest, "| not in OpenAlex:", missing)


if __name__ == "__main__":
    main()
