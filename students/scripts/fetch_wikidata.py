"""
Wikipedia-notable alumni by subject, and each university's number of Wikipedia languages, from Wikidata (CC0).

    python3 -I scripts/fetch_wikidata.py CACHE.csv [merged]      # one query per university, resumable
    -> data/sources/wikidata_alumni.csv, data/sources/wikidata_fame.csv

People educated at the university, at a part of it (a college or school) or at a university that became or joined it, who have a page on at least one Wikipedia.
Who counts for which subject: KINDS. A person with two professions counts for both subjects. Only counts are kept. Wikipedia languages: the most of the university's own page and those of the universities that became it.
"""
import csv, json, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FELLOW = "Q111734"                      # IEEE Fellow, an award; the others are professions
KINDS = dict(
    cs="Q82594 Q5482740 Q1709010 Q15976092",                                          # computer scientists, programmers, software developers, AI researchers
    eee="Q1326886 Q56312763 Q12246069 Q10272926 Q844143 " + FELLOW,                   # electrical, electronic, telecommunications and computer engineers, hardware architects
    biology="Q864503 Q3126128 Q3779582 Q2374149 Q350979 Q15839134 Q6337803 Q12119633 Q3055126 Q16063497 Q3640160 Q15634281 Q15839136 Q1225716 Q2487799 Q2055046",
    biochemistry="Q2919046 Q15839206 Q14906342 Q84505215 Q15142825",                  # biochemists, molecular biologists, biophysicists, structural biologists, crystallographers
    chemistry="Q593644 Q16744668 Q34463094 Q43668003 Q85519878 Q66738131 Q111018205",
    physics="Q169470 Q19350898 Q11063 Q752129 Q16742096 Q63017728 Q2998308 Q29909337",  # physicists, astronomers, cosmologists
    materials="Q21329070 Q18576582 Q27947380 Q21002332",                              # materials scientists and engineers, metallurgists
    pure_maths="Q170790 Q18663426 Q115653130 Q21772571 Q14565331",                    # mathematicians, topologists, number theorists, geometers, logicians
    applied_maths="Q2732142 Q102038373 Q48999002 Q112114257 Q179985 Q15442776 Q16390131",  # statisticians, applied mathematicians, numerical analysts, operations researchers, actuaries, cryptographers
    ieee_fellows=FELLOW)
KINDS = {k.replace("_maths", "-maths"): set(v.split()) for k, v in KINDS.items()}
WORK = sorted(set().union(*KINDS.values()) - {FELLOW})
Q = """SELECT DISTINCT ?p ?k WHERE {
  { VALUES ?s { %s } } UNION { VALUES ?u { %s } ?s wdt:P361|wdt:P749 ?u }
  ?p wdt:P69 ?s . VALUES ?k { %s } ?p wdt:%s ?k .
  ?p wikibase:sitelinks ?sl . FILTER(?sl > 0) }"""
OLD = "SELECT DISTINCT ?u ?s WHERE { VALUES ?u { %s } { ?u wdt:P1365|wdt:P155 ?s } UNION { ?s wdt:P1366|wdt:P156|wdt:P7888 ?u } }"      # replaces, follows; replaced by, followed by, merged into
MORE = {"grenoble-alpes": ["Q955647"]}      # Joseph Fourier University, not linked
lock = threading.Lock(); UA = {"User-Agent": "cooked-whatif-site/1.0"}


def ask(url, data=None, head={}):
    for k in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, data=data, headers=UA | head), timeout=65))
        except (urllib.error.URLError, TimeoutError) as e:
            time.sleep(int(getattr(e, "headers", None) and e.headers.get("Retry-After") or 4 + 6 * k))
    raise RuntimeError("no answer")


def sparql(q):
    return ask("https://query.wikidata.org/sparql", urllib.parse.urlencode({"query": q, "format": "json"}).encode(), {"Accept": "application/sparql-results+json"})["results"]["bindings"]


def people(places, kinds, prop="P106"):
    "who studied at one of the places and has one of the professions (or the award); a question too large to answer in the service's minute is halved"
    try:
        return sparql(Q % (places, places, " ".join("wd:" + k for k in kinds), prop))
    except (json.JSONDecodeError, RuntimeError):            # cut off in the middle, or no answer
        if len(kinds) < 2: raise
        return people(places, kinds[::2], prop) + people(places, kinds[1::2], prop)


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
        places = " ".join("wd:" + q for q in items[u["wikidata"]]); b = people(places, WORK) + people(places, [FELLOW], "P166")
        s = [{x["p"]["value"] for x in b if x["k"]["value"].rsplit("/", 1)[1] in ks} for ks in KINDS.values()]; row = [u["id"], *map(len, s)]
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
    for name, head, row in (("wikidata_alumni", ["id", *KINDS], lambda u: done[u["id"]]), ("wikidata_fame", ["id", "language_editions"], lambda u: [u["id"], max(fame[q] for q in items[u["wikidata"]])])):
        with open(ROOT / "data" / "sources" / f"{name}.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(head); w.writerows(row(u) for u in unis)
    print("written", len(unis))


if __name__ == "__main__":
    main()
