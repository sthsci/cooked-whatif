"""
Wikidata (CC0) for the universities in the Statistics Canada graduates table. Each institution name is looked up
with Wikidata's search; the first hit that is in Canada and a higher-education institution is kept, with its English
and French labels, number of Wikipedia language editions (fame), founding year, ROR ID (to match the Leiden Ranking
and OpenAlex), THE and ARWU identifiers and English Wikipedia title.

    python3 scripts/fetch_wikidata.py          # writes data/sources/wikidata.csv (needs data/sources/statcan_graduates.csv)
    python3 scripts/fetch_wikidata.py --fresh  # look every name up again (by default, names already linked are kept)
"""
import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
UA = {"User-Agent": "canada-university-ai-explorer/0.1 (open data visualisation project)", "Accept": "application/sparql-results+json"}
URL = "https://query.wikidata.org/sparql"
API = "https://www.wikidata.org/w/api.php"
# names Wikidata's search does not find first time
SEARCH_AS = {"University of Ottawa-Université d'Ottawa": "University of Ottawa", "Télé-université (Téluq)": "TÉLUQ",
             "Grant MacEwan University": "MacEwan University", "Western University": "University of Western Ontario",
             "Providence University College and Theological Seminary": "Providence University College"}
# names whose Canadian item is not the first Canadian higher-education hit (or lacks the country or type statements),
# picked by hand from the search results' descriptions
FIXED = {"Concordia University": "Q326342",  # university in Montreal (the first hits include US Concordias)
         "Northern Ontario School of Medicine University": "Q7058818", "St. Mary's University": "Q7590444",  # Calgary
         "The King's University": "Q6411128",  # Edmonton
         "Burman University": "Q5030647", "Canadian Mennonite University": "Q5030319", "Atlantic School of Theology": "Q4816532"}
Q = """
SELECT ?item ?en ?fr ?sitelinks ?ror ?the ?arwu ?inception ?enwiki ?ca ?hei WHERE {
  VALUES ?item { %s }
  OPTIONAL { ?item rdfs:label ?en . FILTER(LANG(?en) = "en") }
  OPTIONAL { ?item rdfs:label ?fr . FILTER(LANG(?fr) = "fr") }
  OPTIONAL { ?item wikibase:sitelinks ?sitelinks . }
  OPTIONAL { ?item wdt:P6782 ?ror . }
  OPTIONAL { ?item wdt:P5586 ?the . }
  OPTIONAL { ?item wdt:P5242 ?arwu . }
  OPTIONAL { ?item wdt:P571 ?inception . }
  OPTIONAL { ?enwiki schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> . }
  OPTIONAL { ?item wdt:P17 ?ca . FILTER(?ca = wd:Q16) }
  OPTIONAL { ?item wdt:P31/wdt:P279* ?hei . FILTER(?hei = wd:Q38723) }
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


def search(text):
    url = API + "?" + urllib.parse.urlencode(dict(action="wbsearchentities", search=text, language="en", format="json", limit=6))
    for attempt in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA["User-Agent"]}), timeout=60) as r:
                d = json.loads(r.read())
            if "search" in d:
                return d["search"]
            print("   API said:", str(d.get("error", d))[:160], flush=True)  # e.g. rate limiting: wait and retry
            time.sleep(15 * (attempt + 1))
            continue
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            wait = int(e.headers.get("Retry-After") or 0) or 15 * (attempt + 1)
            print(f"   429, waiting {wait}s", flush=True)
            time.sleep(wait)
    raise RuntimeError("search failed: " + text)


def main():
    names = sorted({g.rsplit(", ", 1)[0] for g in (r["geo"] for r in csv.DictReader(open(SRC / "statcan_graduates.csv", encoding="utf-8")))
                    if ", " in g})
    dest = SRC / "wikidata.csv"
    prev = {}
    if dest.exists() and "--fresh" not in sys.argv:
        prev = {r["statcan_name"]: r for r in csv.DictReader(open(dest, encoding="utf-8")) if r.get("statcan_name") and r["wikidata"]}
    todo = [n for n in names if n not in prev]
    print(len(names), "institutions;", len(prev), "already linked;", len(todo), "to look up")
    cands = {}
    for n in todo:
        if n in FIXED:
            cands[n] = [FIXED[n]]
            continue
        cands[n] = [x["id"] for x in search(SEARCH_AS.get(n, n))]
        time.sleep(1.5)
    qids = sorted({q for c in cands.values() for q in c})
    info = {}
    for i in range(0, len(qids), 120):
        for b in get(Q % " ".join("wd:" + q for q in qids[i:i + 120])):
            g = lambda k: b.get(k, {}).get("value", "")
            qid = g("item").rsplit("/", 1)[-1]
            r = info.setdefault(qid, dict(wikidata=qid, en=g("en"), fr=g("fr"), sitelinks=g("sitelinks"), ror="", the_id="", arwu_id="",
                                          founded="", enwiki="", ca="", hei=""))
            for f, k in [("ror", "ror"), ("the_id", "the"), ("arwu_id", "arwu"), ("ca", "ca"), ("hei", "hei")]:
                r[f] = r[f] or g(k)
            if g("enwiki"):
                r["enwiki"] = urllib.parse.unquote(g("enwiki").rsplit("/", 1)[-1]).replace("_", " ")
            m = re.match(r"^\+?(-?\d+)-", g("inception"))
            y = m.group(1) if m else ""
            if y and (not r["founded"] or int(y) < int(r["founded"])):
                r["founded"] = y  # earliest inception claim
        time.sleep(2)
    out, miss = [], []
    for n in names:
        if n in prev:
            out.append(prev[n])
            continue
        # first search hit that is in Canada and a higher-education institution (or the hand-picked item)
        hit = next((info[q] for q in cands[n] if q in info and ((info[q]["ca"] and info[q]["hei"]) or n in FIXED)), None)
        if hit is None:
            miss.append(n)
            continue
        out.append(dict(statcan_name=n, **{k: v for k, v in hit.items() if k not in ("ca", "hei")}))
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(f"{len(out)} linked; ROR {sum(bool(o['ror']) for o in out)}, founded {sum(bool(o['founded']) for o in out)}; unmatched: {miss}")


if __name__ == "__main__":
    main()
