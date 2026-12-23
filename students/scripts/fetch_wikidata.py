"""
Wikipedia-notable alumni by subject, and each university's number of Wikipedia languages, from Wikidata (CC0).

    python3 -I scripts/fetch_wikidata.py CACHE.csv [merged]      # one query per university, resumable
    -> data/sources/wikidata_alumni.csv, data/sources/wikidata_fame.csv

People educated at the university, at a part of it (a college or school) or at a university that became or joined it, who have a page on at least one Wikipedia.
cs: computer scientists, programmers, software developers and AI researchers. eee: electrical, electronic, telecommunications
and computer engineers, hardware architects, and IEEE Fellows. Only counts are kept. Wikipedia languages: the most of the university's own page and those of the universities that became it.
"""
import csv, json, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSO = ["Q82594", "Q5482740", "Q1709010", "Q15976092"]; EEO = ["Q1326886", "Q56312763", "Q12246069", "Q10272926", "Q844143"]; FELLOW = "Q111734"
Q = """SELECT DISTINCT ?p ?k WHERE {
  { VALUES ?s { %s } } UNION { VALUES ?u { %s } ?s wdt:P361|wdt:P749 ?u }
  ?p wdt:P69 ?s . { VALUES ?k { """ + " ".join("wd:" + x for x in CSO + EEO) + """ } ?p wdt:P106 ?k } UNION { VALUES ?k { wd:""" + FELLOW + """ } ?p wdt:P166 ?k }
  ?p wikibase:sitelinks ?sl . FILTER(?sl > 0) }"""
OLD = "SELECT DISTINCT ?u ?s WHERE { VALUES ?u { %s } { ?u wdt:P1365|wdt:P155 ?s } UNION { ?s wdt:P1366|wdt:P156|wdt:P7888 ?u } }"      # replaces, follows; replaced by, followed by, merged into
MORE = {"grenoble-alpes": ["Q955647"]}      # Joseph Fourier University, not linked
lock = threading.Lock(); UA = {"User-Agent": "cooked-whatif-site/1.0"}


def ask(url, data=None, head={}):
    for k in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, data=data, headers=UA | head), timeout=65))
        except (urllib.error.URLError, TimeoutError) as e:
            time.sleep(int(getattr(e, "headers", None) and e.headers.get("Retry-After") or 4 + 6 * k))
    raise RuntimeError("no answer")


def sparql(q):
    return ask("https://query.wikidata.org/sparql", urllib.parse.urlencode({"query": q, "format": "json"}).encode(), {"Accept": "application/sparql-results+json"})["results"]["bindings"]


def main():
    unis = list(csv.DictReader(open(ROOT / "data" / "universities.csv"))); cache = Path(sys.argv[1])
    done = {r[0]: r for r in csv.reader(open(cache))} if cache.exists() else {}
    items = {u["wikidata"]: [u["wikidata"]] for u in unis}; tail = lambda x: x["value"].rsplit("/", 1)[1]
    for b in sparql(OLD % " ".join("wd:" + q for q in items)):
        if tail(b["s"]) not in items:                        # not another university on the list
            items[tail(b["u"])].append(tail(b["s"]))
    for u in unis:
        items[u["wikidata"]] += MORE.get(u["id"], [])
    if len(sys.argv) > 2:                                     # "merged": ask again for the universities with predecessors only
        done = {k: r for k, r in done.items() if len(items[next(u["wikidata"] for u in unis if u["id"] == k)]) < 2}
    def one(u):
        b = sparql(Q % ((" ".join("wd:" + q for q in items[u["wikidata"]]),) * 2))
        s = [{x["p"]["value"] for x in b if x["k"]["value"].rsplit("/", 1)[1] in ks} for ks in (CSO, EEO + [FELLOW], [FELLOW])]; row = [u["id"], *map(len, s)]
        with lock, open(cache, "a", newline="") as f:
            csv.writer(f).writerow(row)
        done[u["id"]] = row
    with ThreadPoolExecutor(3) as p:
        list(p.map(one, [u for u in unis if u["id"] not in done]))
    fame = {}
    every = sorted({q for v in items.values() for q in v})
    for a in range(0, len(every), 50):
        ents = ask("https://www.wikidata.org/w/api.php?action=wbgetentities&props=sitelinks&format=json&ids=" + "|".join(every[a:a + 50]))["entities"]
        fame.update({q: sum(k.endswith("wiki") and k not in ("commonswiki", "specieswiki", "metawiki", "wikidatawiki", "mediawikiwiki", "sourceswiki") for k in e.get("sitelinks", {})) for q, e in ents.items()})
    for name, head, row in (("wikidata_alumni", ["id", "cs", "eee", "ieee_fellows"], lambda u: done[u["id"]]), ("wikidata_fame", ["id", "language_editions"], lambda u: [u["id"], max(fame[q] for q in items[u["wikidata"]])])):
        with open(ROOT / "data" / "sources" / f"{name}.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(head); w.writerows(row(u) for u in unis)
    print("written", len(unis))


if __name__ == "__main__":
    main()
