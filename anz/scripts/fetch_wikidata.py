"""
Universities in Australia and New Zealand on Wikidata (CC0): every item in either country that is an instance of a
university (or a subclass), with its official website (used to link it to the TEQSA register), number of Wikipedia
language editions (fame), founding year, ROR ID (to match the Leiden Ranking and OpenAlex), THE and ARWU
identifiers and English Wikipedia title.

    python3 scripts/fetch_wikidata.py      # writes data/sources/wikidata.csv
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
UA = {"User-Agent": "anz-university-ai-explorer/0.1 (open data visualisation project)", "Accept": "application/sparql-results+json"}
URL = "https://query.wikidata.org/sparql"
# universities the class query misses: Monash (website monash.edu), and the University of Adelaide and the University
# of South Australia, marked "former university" since their 2026 merger into Adelaide University (the 2025 graduate
# data still reports them separately), and the Australian University of Theology
EXTRA = ["Q598841", "Q15574", "Q15576", "Q4824013"]
Q = """
SELECT ?item ?label ?country ?website ?sitelinks ?ror ?the ?arwu ?inception ?enwiki WHERE {
  %s
  OPTIONAL { ?item rdfs:label ?label . FILTER(LANG(?label) = "en") }
  OPTIONAL { ?item wdt:P856 ?website . }
  OPTIONAL { ?item wikibase:sitelinks ?sitelinks . }
  OPTIONAL { ?item wdt:P6782 ?ror . }
  OPTIONAL { ?item wdt:P5586 ?the . }
  OPTIONAL { ?item wdt:P5242 ?arwu . }
  OPTIONAL { ?item wdt:P571 ?inception . }
  OPTIONAL { ?enwiki schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> . }
}"""


def get(query):
    for attempt in range(4):
        try:
            req = urllib.request.Request(URL, data=urllib.parse.urlencode({"query": query}).encode(), headers=UA)
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read())["results"]["bindings"]
        except Exception as e:  # noqa: BLE001 - retry transient gateway errors
            print("   retry", attempt + 1, e, flush=True)
            time.sleep(10 * (attempt + 1))
    raise RuntimeError("query failed")


def domain(url):
    host = urllib.parse.urlparse(url if "//" in url else "https://" + url).netloc.lower()
    return re.sub(r"^www\d?\.", "", host.split(":")[0])


def main():
    rows = {}
    cls = "VALUES ?country { wd:Q408 wd:Q664 }\n  ?item wdt:P17 ?country ; wdt:P31/wdt:P279* wd:Q3918 ."
    extra = "VALUES ?item { %s }\n  ?item wdt:P17 ?country ." % " ".join("wd:" + q for q in EXTRA)
    for b in get(Q % cls) + get(Q % extra):
        g = lambda k: b.get(k, {}).get("value", "")
        qid = g("item").rsplit("/", 1)[-1]
        r = rows.setdefault(qid, dict(wikidata=qid, label=g("label"), country="AU" if g("country").endswith("Q408") else "NZ",
                                      domains=set(), sitelinks=g("sitelinks"), ror="", the_id="", arwu_id="", founded="", enwiki=""))
        if g("website"):
            r["domains"].add(domain(g("website")))
        for f, k in [("ror", "ror"), ("the_id", "the"), ("arwu_id", "arwu")]:
            r[f] = r[f] or g(k)
        if g("enwiki"):
            r["enwiki"] = urllib.parse.unquote(g("enwiki").rsplit("/", 1)[-1]).replace("_", " ")
        m = re.match(r"^\+?(-?\d+)-", g("inception"))
        y = m.group(1) if m else ""
        if y and (not r["founded"] or int(y) < int(r["founded"])):
            r["founded"] = y  # earliest inception claim
    out = sorted(rows.values(), key=lambda d: -int(d["sitelinks"] or 0))
    for o in out:
        o["domains"] = " ".join(sorted(o["domains"]))
    with open(SRC / "wikidata.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(f"{len(out)} items; AU {sum(o['country'] == 'AU' for o in out)}, NZ {sum(o['country'] == 'NZ' for o in out)}; "
          f"ROR {sum(bool(o['ror']) for o in out)}, founded {sum(bool(o['founded']) for o in out)}")


if __name__ == "__main__":
    main()
