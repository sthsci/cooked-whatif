"""
Link the UK edition's universities to Wikidata by UK Provider Reference Number (property P4971), for the world pool:
number of Wikipedia language editions (global profile), founding year and ROR ID (to match the Leiden Ranking and OpenAlex).

    python3 -I scripts/fetch_uk_wikidata.py      # writes data/sources/uk_wikidata.csv

Uses the Wikidata Query Service in one query. Wikidata is CC0.
"""
import csv
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UK = ROOT.parent / "universities" / "data" / "universities.csv"
UA = {"User-Agent": "world-university-ai-explorer/0.1 (open data visualisation project)", "Accept": "application/sparql-results+json"}
Q = """
SELECT ?ukprn ?item ?sitelinks ?ror ?inception WHERE {
  VALUES ?ukprn { %s }
  ?item wdt:P4971 ?ukprn .
  OPTIONAL { ?item wikibase:sitelinks ?sitelinks . }
  OPTIONAL { ?item wdt:P6782 ?ror . }
  OPTIONAL { ?item wdt:P571 ?inception . }
}"""


def main():
    ids = [r["ukprn"] for r in csv.DictReader(open(UK, encoding="utf-8"))]
    query = Q % " ".join(f'"{x}"' for x in ids)
    for attempt in range(4):
        try:
            req = urllib.request.Request("https://query.wikidata.org/sparql", data=urllib.parse.urlencode({"query": query}).encode(), headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                rows = json.loads(r.read())["results"]["bindings"]
            break
        except Exception as e:  # noqa: BLE001 - retry transient gateway errors
            print("   retry", attempt + 1, e, flush=True)
            time.sleep(10 * (attempt + 1))
    else:
        raise RuntimeError("query failed")
    out = {}
    for b in rows:
        g = lambda k: b.get(k, {}).get("value", "")
        r = out.setdefault(g("ukprn"), dict(ukprn=g("ukprn"), wikidata=g("item").rsplit("/", 1)[-1], sitelinks=g("sitelinks"), ror="", founded=""))
        if r["wikidata"] != g("item").rsplit("/", 1)[-1]:  # two items share a UKPRN: keep the better-linked one
            if int(g("sitelinks") or 0) <= int(r["sitelinks"] or 0):
                continue
            r.update(wikidata=g("item").rsplit("/", 1)[-1], sitelinks=g("sitelinks"), ror="", founded="")
        r["ror"] = r["ror"] or g("ror")
        m = re.match(r"^\+?(-?\d+)-", g("inception"))
        if m and (not r["founded"] or int(m.group(1)) < int(r["founded"])):
            r["founded"] = m.group(1)
    rows = sorted(out.values(), key=lambda d: d["ukprn"])
    dest = ROOT / "data" / "sources" / "uk_wikidata.csv"
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} of {len(ids)} linked; ROR {sum(bool(o['ror']) for o in rows)}, founded {sum(bool(o['founded']) for o in rows)}")


if __name__ == "__main__":
    main()
