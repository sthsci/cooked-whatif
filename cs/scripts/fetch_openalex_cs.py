"""
Computer science papers of each university on the CS students page, from OpenAlex (keyless; CC0).

    python3 -I scripts/fetch_openalex_cs.py          # -> data/sources/openalex_cs.csv; five requests per university, resumable

Journal articles, reviews, conference papers and book chapters (many CS proceedings are book series), 2021-2025, whose
primary topic is in OpenAlex's Computer Science field, with at least one author at the university. Counts: by subfield
(their sum is cs), with a company co-author, with authors in more than one country, in the top 10% most cited of their
field, year and type; and the university's papers in all fields. Stops on 429 and keeps what it has; never creates a key.
"""
import csv, json, sys, time, threading, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "sources" / "openalex_cs.csv"
BASE = "https://api.openalex.org/works?filter=publication_year:2021-2025,type:article|review|conference-paper|book-chapter,authorships.institutions.ror:"
CS = ",primary_topic.field.id:17"
SUB = {1702: "ai", 1707: "vision", 1703: "theory", 1705: "networks", 1708: "hardware", 1709: "hci", 1704: "graphics", 1710: "info_systems",
       1712: "software", 1711: "signal", 1706: "applications", 1700: "general", 1701: "misc"}
COLS = ["id", "cs", *SUB.values(), "company", "international", "top10", "all_fields"]
stop = threading.Event(); lock = threading.Lock()


def get(q):
    for k in range(5):
        if stop.is_set():
            raise SystemExit
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(BASE + q, headers={"User-Agent": "cooked-whatif-site/1.0"}), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                stop.set(); print("429: the keyless allowance is used up; run again after the reset"); raise SystemExit
            if e.code < 500:
                raise
        except (urllib.error.URLError, TimeoutError):
            pass
        time.sleep(2 + 3 * k)
    raise RuntimeError(q)


def one(u):
    n = lambda f: get(u["ror"] + f + "&per_page=1&select=id")["meta"]["count"]
    row = dict.fromkeys(COLS, 0) | {"id": u["id"]}
    for g in get(u["ror"] + CS + "&group_by=primary_topic.subfield.id")["group_by"]:
        k = SUB[int(g["key"].rsplit("/", 1)[1])]; row[k] = g["count"]; row["cs"] += g["count"]
    row["company"] = n(CS + ",authorships.institutions.type:company")
    row["international"] = n(CS + ",countries_distinct_count:%3E1")
    row["top10"] = n(CS + ",citation_normalized_percentile.is_in_top_10_percent:true")
    row["all_fields"] = n("")
    with lock, open(OUT, "a", newline="") as f:
        csv.DictWriter(f, COLS).writerow(row)


def main():
    unis = list(csv.DictReader(open(ROOT / "data" / "universities.csv")))
    if not OUT.exists():
        OUT.write_text(",".join(COLS) + "\n")
    done = {r["id"] for r in csv.DictReader(open(OUT))}
    with ThreadPoolExecutor(4) as p:
        list(p.map(one, [u for u in unis if u["id"] not in done]))
    rows = {r["id"]: r for r in csv.DictReader(open(OUT))}
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(rows[u["id"]] for u in unis if u["id"] in rows)
    print(len(rows), "of", len(unis))


if __name__ == "__main__":
    main()
