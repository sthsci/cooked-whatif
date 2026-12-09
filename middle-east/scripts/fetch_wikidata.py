"""
The edition's universities on Wikidata (CC0), looked up by ROR ID: English label, number of Wikipedia language
editions (fame), earliest founding year, the city it is located in and that city's first-level region, THE and ARWU
identifiers and English Wikipedia title.

    python3 -I scripts/fetch_wikidata.py      # reads data/sources/leiden_registry_me.csv, writes data/sources/wikidata.csv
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
HEAD = {"User-Agent": "cooked-whatif-site/1.0", "Accept": "application/sparql-results+json"}
URL = "https://query.wikidata.org/sparql"
Q = """
SELECT ?ror ?item ?label ?sitelinks ?inception ?city ?cityLabel ?region ?regionLabel ?the ?arwu ?enwiki ?arlabel ?falabel ?trlabel ?helabel WHERE {
  VALUES ?ror { %s }
  ?item wdt:P6782 ?ror .
  OPTIONAL { ?item rdfs:label ?label . FILTER(LANG(?label) = "en") }
  OPTIONAL { ?item rdfs:label ?arlabel . FILTER(LANG(?arlabel) = "ar") }
  OPTIONAL { ?item rdfs:label ?falabel . FILTER(LANG(?falabel) = "fa") }
  OPTIONAL { ?item rdfs:label ?trlabel . FILTER(LANG(?trlabel) = "tr") }
  OPTIONAL { ?item rdfs:label ?helabel . FILTER(LANG(?helabel) = "he") }
  OPTIONAL { ?item wikibase:sitelinks ?sitelinks . }
  OPTIONAL { ?item wdt:P571 ?inception . }
  OPTIONAL { ?item wdt:P131 ?city . ?city rdfs:label ?cityLabel . FILTER(LANG(?cityLabel) = "en")
             OPTIONAL { ?city wdt:P131* ?region . ?region wdt:P31/wdt:P279* wd:Q10864048 . ?region rdfs:label ?regionLabel . FILTER(LANG(?regionLabel) = "en") } }
  OPTIONAL { ?item wdt:P5586 ?the . }
  OPTIONAL { ?item wdt:P5242 ?arwu . }
  OPTIONAL { ?enwiki schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> . }
}"""


def get(query):
    for attempt in range(5):
        try:
            req = urllib.request.Request(URL, data=urllib.parse.urlencode({"query": query}).encode(), headers=HEAD)
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read())["results"]["bindings"]
        except Exception as e:  # noqa: BLE001 - retry transient gateway errors
            print("   retry", attempt + 1, e, flush=True)
            time.sleep(10 * (attempt + 1))
    raise RuntimeError("query failed")


def main():
    rors = [r["ror"] for r in csv.DictReader(open(SRC / "leiden_registry_me.csv", encoding="utf-8"))]
    rows = {}
    for i in range(0, len(rors), 60):
        batch = rors[i:i + 60]
        for b in get(Q % " ".join(f'"{r}"' for r in batch)):
            g = lambda k: b.get(k, {}).get("value", "")
            qid = g("item").rsplit("/", 1)[-1]
            r = rows.setdefault(qid, dict(ror=g("ror"), wikidata=qid, label=g("label"), label_ar="", label_fa="", label_tr="", label_he="", sitelinks=g("sitelinks"),
                                          founded="", city="", region="", the_id="", arwu_id="", enwiki=""))
            for lang in ("ar", "fa", "tr", "he"):
                r[f"label_{lang}"] = r[f"label_{lang}"] or g(f"{lang}label")
            for f, k in [("the_id", "the"), ("arwu_id", "arwu"), ("city", "cityLabel"), ("region", "regionLabel")]:
                r[f] = r[f] or g(k)
            if g("enwiki"):
                r["enwiki"] = urllib.parse.unquote(g("enwiki").rsplit("/", 1)[-1]).replace("_", " ")
            m = re.match(r"^\+?(-?\d+)-", g("inception"))
            y = m.group(1) if m else ""
            if y and (not r["founded"] or int(y) < int(r["founded"])):
                r["founded"] = y  # earliest inception claim
        print(f"  {min(i + 60, len(rors))}/{len(rors)}", flush=True)
        time.sleep(1)
    out = sorted(rows.values(), key=lambda d: -int(d["sitelinks"] or 0))
    with open(SRC / "wikidata.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(f"{len(out)} items for {len(set(o['ror'] for o in out))} of {len(rors)} RORs; founded {sum(bool(o['founded']) for o in out)}, "
          f"city {sum(bool(o['city']) for o in out)}, region {sum(bool(o['region']) for o in out)}")


if __name__ == "__main__":
    main()
