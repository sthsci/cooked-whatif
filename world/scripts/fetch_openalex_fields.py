"""
Research output by field for a list of institutions, from OpenAlex (keyless, polite pace).

    python3 -I scripts/fetch_openalex_fields.py RORS.txt OUT.csv            # one bare ROR id per line
    python3 -I scripts/fetch_openalex_fields.py --lineage IDS.txt OUT.csv   # OpenAlex institution ids (I123...),
                                                                            # counting all their child institutes
    add --articles to count journal articles and reviews only (as the research organisations page does)

For each institution: works published 2021-2024 grouped by the OpenAlex subfield of their primary topic (252
subfields in 26 fields). Writes one row per institution and subfield: key (ROR or OpenAlex id), subfield_id,
subfield, works; plus one row per institution with subfield_id "total" holding all works 2021-2024. Resumable:
institutions already in OUT.csv are skipped. Used by the research organisations page (research/scripts/build.py),
with --lineage --articles. (research_proxy.py takes its field mix from the Leiden Ranking instead.)
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

UA = "cooked-whatif-site/1.0"
BASE = "https://api.openalex.org/works"
YEARS = "2021-2024"


def get(url, tries=5):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                sys.exit(f"OpenAlex says the keyless allowance is used up (429, Retry-After {e.headers.get('Retry-After')} s). "
                         "Stopping; run again after the reset (finished rows are kept). Never create a key.")
            if e.code in (500, 502, 503, 504):
                time.sleep(2 + 4 * k)
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            time.sleep(2 + 4 * k)
    raise RuntimeError(f"failed: {url}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    lineage = "--lineage" in sys.argv
    types = ",type:article|review" if "--articles" in sys.argv else ""
    ids = [l.strip().replace("https://ror.org/", "").replace("https://openalex.org/", "") for l in open(args[0]) if l.strip()]
    out = Path(args[1])
    done = set()
    if out.exists():
        done = {r["key"] for r in csv.DictReader(open(out))}
    new = not out.exists()
    f = open(out, "a", newline="")
    w = csv.writer(f)
    if new:
        w.writerow(["key", "subfield_id", "subfield", "works"])
    todo = [i for i in dict.fromkeys(ids) if i not in done]
    print(f"{len(todo)} to fetch, {len(done)} already in {out}", file=sys.stderr)
    for n, key in enumerate(todo, 1):
        flt = f"authorships.institutions.lineage:{key}" if lineage else f"institutions.ror:https://ror.org/{key}"
        q = urllib.parse.urlencode({"filter": f"{flt},publication_year:{YEARS}{types}", "group_by": "primary_topic.subfield.id", "per_page": 200})
        d = get(f"{BASE}?{q}")
        w.writerow([key, "total", "", d["meta"]["count"]])
        for g in d.get("group_by", []):
            if g["key"] in ("unknown", None):
                continue
            w.writerow([key, g["key"].rsplit("/", 1)[-1], g["key_display_name"], g["count"]])
        f.flush()
        if n % 50 == 0:
            print(f"  {n}/{len(todo)}", file=sys.stderr)
        time.sleep(0.15)
    f.close()


if __name__ == "__main__":
    main()
