"""
Link every four-year US institution in IPEDS to Wikidata by its IPEDS unit ID (property P1771), and read:
its number of Wikipedia language editions (fame), founding year, ROR ID (to match the Leiden Ranking), THE and
ARWU identifiers, English Wikipedia title, and membership of the Association of American Universities (AAU).

    python3 scripts/fetch_wikidata.py      # writes data/sources/wikidata.csv

Uses the Wikidata Query Service, 300 IPEDS IDs per query. Wikidata is CC0.
"""
import csv
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
UA = {"User-Agent": "us-university-ai-explorer/0.1 (open data visualisation project)", "Accept": "application/sparql-results+json"}
URL = "https://query.wikidata.org/sparql"
AAU_Q = 'SELECT ?aau WHERE { ?aau rdfs:label "Association of American Universities"@en . ?aau wdt:P31 ?type . } LIMIT 5'
Q = """
SELECT ?ipeds ?item ?sitelinks ?ror ?the ?arwu ?inception ?enwiki ?aau WHERE {
  VALUES ?ipeds { %s }
  ?item wdt:P1771 ?ipeds .
  OPTIONAL { ?item wikibase:sitelinks ?sitelinks . }
  OPTIONAL { ?item wdt:P6782 ?ror . }
  OPTIONAL { ?item wdt:P5586 ?the . }
  OPTIONAL { ?item wdt:P5242 ?arwu . }
  OPTIONAL { ?item wdt:P571 ?inception . }
  OPTIONAL { ?enwiki schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> . }
  OPTIONAL { ?item wdt:P463 ?aau . FILTER(?aau = wd:%s) }
}"""


def get(query):
    for attempt in range(4):
        try:
            req = urllib.request.Request(URL, data=urllib.parse.urlencode({"query": query}).encode(), headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read())["results"]["bindings"]
        except Exception as e:  # noqa: BLE001 - retry transient gateway errors
            print("   retry", attempt + 1, e, flush=True)
            time.sleep(10 * (attempt + 1))
    raise RuntimeError("query failed")


def main():
    ids = [r["UNITID"] for r in csv.DictReader(open(SRC / "ipeds_hd2023.csv", encoding="utf-8"))]
    aau = [b["aau"]["value"].rsplit("/", 1)[-1] for b in get(AAU_Q)]
    print("AAU item:", aau)
    rows = {}
    for i in range(0, len(ids), 300):
        for b in get(Q % (" ".join(f'"{x}"' for x in ids[i:i + 300]), aau[0])):
            g = lambda k: b.get(k, {}).get("value", "")
            r = rows.setdefault(g("ipeds"), dict(unitid=g("ipeds"), wikidata=g("item").rsplit("/", 1)[-1], sitelinks=g("sitelinks"),
                                                 ror="", the_id="", arwu_id="", founded="", enwiki="", aau=""))
            if r["wikidata"] != g("item").rsplit("/", 1)[-1]:  # two items share an IPEDS ID: keep the better-linked one
                if int(g("sitelinks") or 0) <= int(r["sitelinks"] or 0):
                    continue
                r.update(wikidata=g("item").rsplit("/", 1)[-1], sitelinks=g("sitelinks"), ror="", the_id="", arwu_id="", founded="", enwiki="")
            for f, k in [("ror", "ror"), ("the_id", "the"), ("arwu_id", "arwu"), ("enwiki", "enwiki")]:
                r[f] = r[f] or g(k)
            if g("enwiki"):
                r["enwiki"] = urllib.parse.unquote(g("enwiki").rsplit("/", 1)[-1]).replace("_", " ")
            m = re.match(r"^\+?(-?\d+)-", g("inception"))
            y = m.group(1) if m else ""
            if y and (not r["founded"] or int(y) < int(r["founded"])):
                r["founded"] = y  # earliest inception claim
            r["aau"] = r["aau"] or ("1" if g("aau") else "")
        print(f"  {min(i + 300, len(ids))}/{len(ids)}", flush=True)
        time.sleep(2)
    out = sorted(rows.values(), key=lambda d: int(d["unitid"]))
    with open(SRC / "wikidata.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(f"{len(out)} linked; ROR {sum(bool(o['ror']) for o in out)}, AAU {sum(bool(o['aau']) for o in out)}, "
          f"founded {sum(bool(o['founded']) for o in out)}")


if __name__ == "__main__":
    main()
