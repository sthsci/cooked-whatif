"""
Computing alumni of each university on the CS students page, from Wikidata (CC0).

    python3 -I scripts/fetch_wikidata_alumni.py      # -> data/sources/wikidata_alumni.csv; one query per university, resumable

People educated at the university, or at a part of it (a college or school), whose occupation is computer scientist,
programmer or software developer/engineer and who have a page on at least one Wikipedia. Only counts are kept: all, those
born in 1970 or later, and the sum of log2(1 + language editions) over all of them.
"""
import csv, json, math, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "sources" / "wikidata_alumni.csv"
Q = """SELECT DISTINCT ?p ?sl (YEAR(?b) AS ?y) WHERE {
  { BIND(wd:%s AS ?s) } UNION { ?s wdt:P361 wd:%s } UNION { ?s wdt:P749 wd:%s }
  ?p wdt:P69 ?s . VALUES ?o { wd:Q82594 wd:Q5482740 wd:Q1709010 } ?p wdt:P106 ?o ; wikibase:sitelinks ?sl . FILTER(?sl > 0)
  OPTIONAL { ?p wdt:P569 ?b } }"""
lock = threading.Lock()


def ask(q):
    data = urllib.parse.urlencode({"query": q, "format": "json"}).encode()
    head = {"User-Agent": "cooked-whatif-site/1.0", "Accept": "application/sparql-results+json"}
    for k in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request("https://query.wikidata.org/sparql", data=data, headers=head), timeout=65))["results"]["bindings"]
        except (urllib.error.URLError, TimeoutError) as e:
            time.sleep(int(getattr(e, "headers", None) and e.headers.get("Retry-After") or 4 + 6 * k))
    raise RuntimeError("Wikidata gave no answer")


def one(u):
    seen = {}
    for b in ask(Q % ((u["wikidata"],) * 3)):
        seen[b["p"]["value"]] = (int(b["sl"]["value"]), int(b["y"]["value"]) if "y" in b else None)
    row = [u["id"], len(seen), sum(1 for _, y in seen.values() if y and y >= 1970), round(sum(math.log2(1 + s) for s, _ in seen.values()), 2)]
    with lock, open(OUT, "a", newline="") as f:
        csv.writer(f).writerow(row)


def main():
    unis = list(csv.DictReader(open(ROOT / "data" / "universities.csv")))
    if not OUT.exists():
        OUT.write_text("id,alumni,born_1970_on,reach\n")
    done = {r["id"] for r in csv.DictReader(open(OUT))}
    with ThreadPoolExecutor(3) as p:
        list(p.map(one, [u for u in unis if u["id"] not in done]))
    rows = {r["id"]: r for r in csv.DictReader(open(OUT))}
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, ["id", "alumni", "born_1970_on", "reach"]); w.writeheader(); w.writerows(rows[u["id"]] for u in unis)
    print(len(rows), "of", len(unis))


if __name__ == "__main__":
    main()
