"""
Research output from OpenAlex (CC0) for institutions the Leiden Ranking does not cover: works published
2021-2024 and the two-year mean citedness, looked up by ROR ID, 50 per request.

    python3 scripts/fetch_openalex.py                         # Canadian institutions in data/sources/wikidata.csv
    python3 scripts/fetch_openalex.py ROR_LIST.txt OUT.csv     # any list of ROR IDs (used for the world pool)

Runs without an API key, within OpenAlex's small shared daily allowance (about $0.0001 a request).
OpenAlex counts every work it links to the institution (articles, preprints, datasets...), so its counts are
scaled to the Leiden Ranking's where the two overlap (build_table.py).
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "canada-university-ai-explorer/0.1 (open data visualisation project)"
YEARS = range(2021, 2025)


def fetch(rors):
    out = []
    for i in range(0, len(rors), 50):
        batch = rors[i:i + 50]
        url = ("https://api.openalex.org/institutions?per-page=50&select=ror,display_name,summary_stats,counts_by_year&filter=ror:"
               + "|".join(f"https://ror.org/{r}" for r in batch))
        for attempt in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                    d = json.loads(r.read())
                break
            except urllib.error.HTTPError as e:
                if e.code == 429:  # the keyless daily allowance is used up: stop rather than push on
                    raise SystemExit("OpenAlex answered 429 (rate limit); stopping")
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
        time.sleep(1.0)
    return out


def main():
    if len(sys.argv) == 3:
        rors = [l.strip() for l in open(sys.argv[1]) if l.strip()]
        dest = Path(sys.argv[2])
    else:
        rors = sorted({r["ror"] for r in csv.DictReader(open(ROOT / "data" / "sources" / "wikidata.csv", encoding="utf-8")) if r["ror"]})
        dest = ROOT / "data" / "sources" / "openalex.csv"
    out = fetch(rors)
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(len(out), "institutions written to", dest)


if __name__ == "__main__":
    main()
