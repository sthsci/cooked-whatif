"""
The edition's universities on Wikidata (CC0), found by ROR ID (P6782): number of Wikipedia language editions with an
article (fame), founding year, English Wikipedia title, the administrative areas it is located in (P131, up to three
levels) and which of those is a first-level subdivision of its country (state, province, region), THE and ARWU
identifiers.

    python3 -I scripts/fetch_wikidata.py      # writes data/sources/wikidata.csv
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
sys.path.insert(0, str(ROOT / "scripts"))
import unis  # noqa: E402

HDR = {"User-Agent": "cooked-whatif-site/1.0", "Accept": "application/sparql-results+json"}
URL = "https://query.wikidata.org/sparql"
Q = """
SELECT ?item ?ror ?label ?sitelinks ?inception ?enwiki ?the ?arwu ?a1 ?a1l ?a2 ?a2l ?a3 ?a3l WHERE {
  VALUES ?ror { %s }
  ?item wdt:P6782 ?ror .
  OPTIONAL { ?item rdfs:label ?label . FILTER(LANG(?label) = "en") }
  OPTIONAL { ?item wikibase:sitelinks ?sitelinks . }
  OPTIONAL { ?item wdt:P571 ?inception . }
  OPTIONAL { ?item wdt:P5586 ?the . }
  OPTIONAL { ?item wdt:P5242 ?arwu . }
  OPTIONAL { ?enwiki schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> . }
  OPTIONAL { ?item wdt:P131 ?a1 . ?a1 rdfs:label ?a1l . FILTER(LANG(?a1l) = "en")
    OPTIONAL { ?a1 wdt:P131 ?a2 . ?a2 rdfs:label ?a2l . FILTER(LANG(?a2l) = "en")
      OPTIONAL { ?a2 wdt:P131 ?a3 . ?a3 rdfs:label ?a3l . FILTER(LANG(?a3l) = "en") } } }
}"""
FIRST = """SELECT ?a WHERE { VALUES ?a { %s } ?a wdt:P31/wdt:P279* wd:Q10864048 . }"""


def get(query):
    for attempt in range(5):
        try:
            req = urllib.request.Request(URL, data=urllib.parse.urlencode({"query": query}).encode(), headers=HDR)
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read())["results"]["bindings"]
        except Exception as e:  # noqa: BLE001 - retry transient gateway errors
            print("   retry", attempt + 1, e, flush=True)
            time.sleep(10 * (attempt + 1))
    raise RuntimeError("query failed")


def main():
    u = unis.load()
    rows = {}
    rors = list(u.ror)
    for i in range(0, len(rors), 100):
        part = " ".join(f'"{r}"' for r in rors[i:i + 100])
        for b in get(Q % part):
            g = lambda k: b.get(k, {}).get("value", "")
            qid = g("item").rsplit("/", 1)[-1]
            r = rows.setdefault((g("ror"), qid), dict(ror=g("ror"), wikidata=qid, label=g("label"), sitelinks=g("sitelinks"), founded="",
                                                      enwiki="", the_id="", arwu_id="", adm=[]))
            if g("enwiki"):
                r["enwiki"] = urllib.parse.unquote(g("enwiki").rsplit("/", 1)[-1]).replace("_", " ")
            for f, k in [("the_id", "the"), ("arwu_id", "arwu")]:
                r[f] = r[f] or g(k)
            m = re.match(r"^\+?(-?\d+)-", g("inception"))
            y = m.group(1) if m else ""
            if y and (not r["founded"] or int(y) < int(r["founded"])):
                r["founded"] = y
            chain = [(g(f"a{k}").rsplit("/", 1)[-1], g(f"a{k}l")) for k in (1, 2, 3) if g(f"a{k}")]
            if chain and chain not in r["adm"]:
                r["adm"].append(chain)
        print(f"  {min(i + 100, len(rors))}/{len(rors)}", flush=True)
        time.sleep(1)
    adm = sorted({q for r in rows.values() for ch in r["adm"] for q, _ in ch})
    first = set()
    for i in range(0, len(adm), 200):
        first |= {b["a"]["value"].rsplit("/", 1)[-1] for b in get(FIRST % " ".join("wd:" + q for q in adm[i:i + 200]))}
        time.sleep(1)
    out = []
    for r in rows.values():
        ch = r["adm"][0] if r["adm"] else []
        state = next((l for q, l in ch if q in first), "")
        city = ch[0][1] if ch and ch[0][0] not in first else ""
        out.append(dict(ror=r["ror"], wikidata=r["wikidata"], label=r["label"], sitelinks=r["sitelinks"], founded=r["founded"],
                        enwiki=r["enwiki"], the_id=r["the_id"], arwu_id=r["arwu_id"], city=city, state=state,
                        adm=" > ".join(l for _, l in ch)))
    out.sort(key=lambda d: (d["ror"], -int(d["sitelinks"] or 0)))
    with open(SRC / "wikidata.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    found = {o["ror"] for o in out}
    print(f"{len(out)} items for {len(found)} of {len(rors)} RORs; state {sum(bool(o['state']) for o in out)}, "
          f"founded {sum(bool(o['founded']) for o in out)}, enwiki {sum(bool(o['enwiki']) for o in out)}")


if __name__ == "__main__":
    main()
