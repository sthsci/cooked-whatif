"""
Articles and reviews published 2015-2024 by every university in data/world.csv, and how many of them OpenAlex marks as retracted (OpenAlex, CC0).

    python3 -I scripts/fetch_papers.py ROR_DIR CACHE_DIR      # -> data/sources/openalex_papers.csv
    python3 -I scripts/fetch_papers.py ROR_DIR CACHE_DIR --add      # only the universities in ROR_DIR that the file does not have yet, added at its end

The two halves of the retraction rate (retraction_index.py). Both include papers filed under a university's own
hospitals and institutes (OpenAlex's "lineage"), and those of the universities it replaced (predecessors in ROR; ROR_DIR as in retractions.py).
Grouped queries for 25 universities of similar size at a time, one request at a time, no key; resumable; stops at a 429.
"""
import csv, importlib.util, json, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://api.openalex.org/"
spec = importlib.util.spec_from_file_location("retractions", Path(__file__).resolve().parent / "retractions.py"); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
used = 0


def get(url, f):
    global used
    if f.exists():
        return json.loads(f.read_text())
    for k in range(5):
        time.sleep(1.1)
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "cooked-whatif-site/1.0"}), timeout=60)); used += 1
            f.write_text(json.dumps(d)); return d
        except urllib.error.HTTPError as e:
            if e.code == 429:
                sys.exit(f"429: daily allowance used up after {used} requests, run again later")
            print("  retry", e.code, flush=True)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            print("  retry", e, flush=True)
        time.sleep(3 + 4 * k)
    sys.exit("gave up; run again to resume")


def grouped(ids, extra, tag, cache, size=25, by="lineage"):
    """papers per institution id, lineage included; ids missing from a full first page of groups are asked again in smaller sets"""
    out, todo = {}, [ids[i:i + size] for i in range(0, len(ids), size)]
    while todo:
        b = todo.pop(0); name = f"{tag}_{b[0]}_{len(b)}.json"
        d = get(BASE + f"works?per-page=200&group_by=authorships.institutions.{by}&filter=" + urllib.parse.quote(f"publication_year:2015-2024,type:article|review{extra},authorships.institutions.{by}:" + "|".join(b), safe=":|,"), cache / name)
        g = {x["key"].rsplit("/", 1)[-1]: x["count"] for x in d["group_by"]}; full = len(d["group_by"]) >= 200; miss = [i for i in b if i not in g]
        out.update({i: g[i] for i in b if i in g})
        if miss and full and len(b) > 1:
            h = max(1, min(len(miss), len(b) // 3)); todo += [miss[i:i + h] for i in range(0, len(miss), h)]
        else:
            out.update({i: 0 for i in miss})
    return out


def main():
    rd, cache = Path(sys.argv[1]), Path(sys.argv[2]); cache.mkdir(parents=True, exist_ok=True)
    unis = R.universities(); add = "--add" in sys.argv; out = ROOT / "data" / "sources" / "openalex_papers.csv"
    every = {w["ror"] for w in unis if w["ror"]}; have = {x["counts_for"] for x in csv.DictReader(open(out))} if add else set()
    listed = sorted({w["ror"] for w in unis if w["ror"] and w["id"] not in R.ROR_EXTRA} - have); extra = sorted(set(R.ROR_EXTRA.values()) - have); pairs = []
    if add:      # the ones OpenAlex did not have last time are not asked for again: their records are not in ROR_DIR
        listed = [r for r in listed if (rd / f"{r}.json").exists()]; extra = []
    for r in listed:
        pairs.append((r, r)); pairs += [(x["id"][-9:], r) for x in json.loads((rd / f"{r}.json").read_text())["rel"] if x["type"] == "predecessor" and x["id"][-9:] not in every]
    rors = sorted({q for q, _ in pairs}); oid, oid2 = {}, {}
    for i in range(0, len(rors), 50):
        for x in get(BASE + "institutions?per-page=50&select=id,ror,works_count&filter=ror:" + "|".join(rors[i:i + 50]), cache / f"ids_{i // 50:03d}.json")["results"]:
            oid[x["ror"][-9:]] = (x["id"].rsplit("/", 1)[-1], x["works_count"])
    for x in get(BASE + "institutions?per-page=50&select=id,ror,works_count&filter=ror:" + "|".join(extra), cache / "ids_extra.json")["results"] if extra else []:
        oid2[x["ror"][-9:]] = x["id"].rsplit("/", 1)[-1]
    ids = [i for i, _ in sorted(oid.values(), key=lambda t: -t[1])]; print(len(rors), "asked,", len(ids), "found", used, "requests", flush=True)
    papers = grouped(ids, "", "p", cache); print("papers", used, flush=True)
    retracted = grouped(ids, ",is_retracted:true", "r", cache, 50); print("retracted", used, flush=True)
    own = [oid[w["ror"]][0] for w in unis if w["name"] in R.OWN_ONLY and w["ror"] in oid]; more = sorted(oid2.values())
    papers.update(grouped(more, "", "px", cache)); retracted.update(grouped(more, ",is_retracted:true", "rx", cache))
    papers.update(grouped(own, "", "po", cache, by="id")); retracted.update(grouped(own, ",is_retracted:true", "ro", cache, by="id"))
    with open(out, "a" if add else "w", newline="") as f:
        w = csv.writer(f); add or w.writerow(["ror", "openalex_id", "counts_for", "papers_2015_2024", "marked_retracted"]); oid.update({r: (i, 0) for r, i in oid2.items()}); pairs += [(r, r) for r in oid2]
        w.writerows([q, oid[q][0], r, papers.get(oid[q][0], 0), retracted.get(oid[q][0], 0)] for q, r in pairs if q in oid)
    print("written")


if __name__ == "__main__":
    main()
