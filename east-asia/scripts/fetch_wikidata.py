"""
Universities in mainland China, Taiwan, South Korea, Hong Kong and Macau on Wikidata, with their English, Chinese and Korean names and
aliases (to match the ministries' school names), number of Wikipedia language editions (fame), founding year,
ROR ID (Leiden Ranking and OpenAlex), THE and ARWU identifiers, coordinates and location.

    python3 -I scripts/fetch_wikidata.py            # writes data/sources/raw/wikidata/*.json and data/sources/wikidata.csv
    python3 -I scripts/fetch_wikidata.py --cached   # reuses saved query results

Uses the Wikidata Query Service, one query per place (mainland China and Macau: by the ROR IDs of the universities in the
Leiden Ranking, in batches). Wikidata is CC0.
"""
import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
RAW = SRC / "raw" / "wikidata"
HEAD = {"User-Agent": "cooked-whatif-site/1.0",
        "Accept": "application/sparql-results+json"}
URL = "https://query.wikidata.org/sparql"
# Hong Kong: the eight UGC-funded universities, by ROR ID (a search by location times out); Lingnan by its name
HK_ROR = ["02zhqgq86", "00t33hh48", "00q4vv597", "0030zas98", "03q8dnn23", "0145fw131", "000t0f062"]
ISA = "?item wdt:P31/wdt:P279* wd:Q38723 ."
PLACE = {"TW": "?item wdt:P17 wd:Q865 . " + ISA, "KR": "?item wdt:P17 wd:Q884 . " + ISA,
         "HK": "{ VALUES ?r { %s } ?item wdt:P6782 ?r . } UNION { ?item rdfs:label \"Lingnan University\"@en . } "
               % " ".join(f'"{r}"' for r in HK_ROR) + ISA,
         # Korean universities whose Wikidata items lack a country or type statement (CHA University, Songwon University)
         "KR_extra": "VALUES ?item { wd:Q16098196 wd:Q12602960 }"}
# mainland China and Macau: every university in the Leiden Ranking Open Edition 2026, by ROR ID (written by fetch_rankings.py)
_lei = list(csv.DictReader(open(SRC / "leiden_open_2026_ea.csv", encoding="utf-8")))
_cn = sorted({r["ror"].zfill(9) for r in _lei if r["country"] in ("CN", "MO")})
for _k in range(0, len(_cn), 70):
    PLACE[f"CN{_k // 70}"] = "VALUES ?r { %s } ?item wdt:P6782 ?r ." % " ".join(f'"{r}"' for r in _cn[_k:_k + 70])
Q = """
SELECT ?item ?sitelinks ?ror ?the ?arwu ?inception ?coord ?locLabel ?enwiki
       (GROUP_CONCAT(DISTINCT ?nm; separator="|") AS ?names) (SAMPLE(?en) AS ?enLabel) WHERE {
  %s
  ?item wikibase:sitelinks ?sitelinks .
  OPTIONAL { ?item rdfs:label ?en . FILTER(LANG(?en) = "en") }
  OPTIONAL { { ?item rdfs:label ?nm } UNION { ?item skos:altLabel ?nm }
             FILTER(LANG(?nm) IN ("en", "zh", "zh-hant", "zh-tw", "zh-hk", "zh-hans", "zh-cn", "ko")) }
  OPTIONAL { ?item wdt:P6782 ?ror . }
  OPTIONAL { ?item wdt:P5586 ?the . }
  OPTIONAL { ?item wdt:P5242 ?arwu . }
  OPTIONAL { ?item wdt:P571 ?inception . }
  OPTIONAL { ?item wdt:P625 ?coord . }
  OPTIONAL { ?item wdt:P131 ?loc . ?loc rdfs:label ?locLabel . FILTER(LANG(?locLabel) = "en") }
  OPTIONAL { ?enwiki schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> . }
}
GROUP BY ?item ?sitelinks ?ror ?the ?arwu ?inception ?coord ?locLabel ?enwiki"""
# founding years of predecessors (replaces / follows, any number of steps), so that merged universities such as
# National Yang Ming Chiao Tung (2021) keep the age of their oldest predecessor
PRED_Q = """
SELECT ?item (MIN(?inc) AS ?earliest) WHERE {
  VALUES ?item { %s }
  ?item (wdt:P1365|wdt:P155)+ ?pred .
  ?pred wdt:P571 ?inc .
} GROUP BY ?item"""


def get(query):
    for attempt in range(4):
        try:
            req = urllib.request.Request(URL, data=urllib.parse.urlencode({"query": query}).encode(), headers=HEAD)
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read())["results"]["bindings"]
        except Exception as e:  # noqa: BLE001 - retry transient gateway errors
            print("   retry", attempt + 1, e, flush=True)
            time.sleep(15 * (attempt + 1))
    raise RuntimeError("query failed")


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    rows = {}
    for place, clause in PLACE.items():
        f = RAW / f"{place}.json"
        if "--cached" in sys.argv and f.exists():
            res = json.loads(f.read_text())
        else:
            res = get(Q % clause)
            f.write_text(json.dumps(res, ensure_ascii=False))
        for b in res:
            g = lambda k: b.get(k, {}).get("value", "")
            qid = g("item").rsplit("/", 1)[-1]
            r = rows.setdefault(qid, dict(wikidata=qid, place=place[:2], name_en="", names=set(), sitelinks=g("sitelinks"), ror="",
                                          the_id="", arwu_id="", founded="", lat="", lon="", where="", enwiki=""))
            r["name_en"] = r["name_en"] or g("enLabel")
            r["names"] |= set(filter(None, g("names").split("|")))
            for f, k in [("ror", "ror"), ("the_id", "the"), ("arwu_id", "arwu"), ("where", "locLabel")]:
                r[f] = r[f] or g(k)
            if g("enwiki") and not r["enwiki"]:
                r["enwiki"] = urllib.parse.unquote(g("enwiki").rsplit("/", 1)[-1]).replace("_", " ")
            m = re.match(r"^\+?(-?\d+)-", g("inception"))
            if m and (not r["founded"] or int(m.group(1)) < int(r["founded"])):
                r["founded"] = m.group(1)  # earliest inception claim
            m = re.match(r"Point\(([-\d.]+) ([-\d.]+)\)", g("coord"))
            if m and not r["lat"]:
                r["lon"], r["lat"] = m.groups()
        print(place, len(res), "result rows", flush=True)
        time.sleep(3)
    qids = sorted(rows)
    f = RAW / "predecessors.json"
    if "--cached" in sys.argv and f.exists():
        pred = json.loads(f.read_text())
    else:
        pred = []
        for i in range(0, len(qids), 300):
            pred += get(PRED_Q % " ".join(f"wd:{q}" for q in qids[i:i + 300]))
            time.sleep(3)
        f.write_text(json.dumps(pred, ensure_ascii=False))
    for r in rows.values():
        r["founded_pred"] = ""
    for b in pred:
        m = re.match(r"^\+?(-?\d+)-", b["earliest"]["value"])
        if m:
            rows[b["item"]["value"].rsplit("/", 1)[-1]]["founded_pred"] = m.group(1)
    out = sorted(rows.values(), key=lambda d: (d["place"], -int(d["sitelinks"] or 0)))
    for o in out:
        o["names"] = "|".join(sorted(o["names"]))
    with open(SRC / "wikidata.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    for p in ("TW", "KR", "HK", "CN"):
        sub = [o for o in out if o["place"] == p]
        print(p, len(sub), "items; ROR", sum(bool(o["ror"]) for o in sub), "founded", sum(bool(o["founded"]) for o in sub),
              "with an older predecessor", sum(bool(o["founded_pred"]) and (not o["founded"] or int(o["founded_pred"]) < int(o["founded"])) for o in sub))


if __name__ == "__main__":
    main()
