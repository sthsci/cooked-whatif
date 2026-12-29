"""
How concentrated a university's retractions are among its own authors, without naming or counting any one person.

    python3 -I scripts/retraction_authors.py CACHE_DIR      # -> data/retraction_authors.csv (+ data/sources/openalex_institutions.csv)

A retraction rate says how often a university's papers are withdrawn, not whether the withdrawals come from one
group or from all over the place. This reads the retracted papers themselves (OpenAlex, CC0: articles and reviews
published 2015-2024 that it marks as retracted, the same set as fetch_papers.py counts) and, for each university,
measures how unevenly they are spread across the authors who wrote them there.

**No personal data leaves the build.** OpenAlex returns author names; they are dropped as each page arrives, and the
only thing kept is the pseudonymous author id, used to tell one author from another while counting. The cache of
reduced pages holds those ids and lives outside the repository (CACHE_DIR, as for the other OpenAlex scripts). The
file this writes has one row per university and no row, column or figure for an individual: how many retracted
papers it is on, how many of its authors wrote them, and what share of them the busiest one and the busiest five
are on. A university appears only with at least 20 such papers and at least 10 distinct authors, so no share can
be read back to a person, and the shares are rounded to whole numbers.

About 350 requests at one a second: 69 to look up the institution ids, a dozen to size the date ranges and 273 to page
through the papers. Resumable; stops at a 429, as OpenAlex asks. It uses no key and no account: cursor paging now wants
one, so the search is cut into date ranges that fit in the first 10,000 results instead.
"""
import csv, datetime, json, sys, time, urllib.error, urllib.parse, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://api.openalex.org/"
AGENT = "cooked-whatif-site/1.0"
FILTER = "publication_year:2015-2024,type:article|review,is_retracted:true"
MIN_PAPERS, MIN_AUTHORS = 20, 10          # below these a share could point at one person, so the university is left out
CAP = 9800                                # how deep OpenAlex pages without a key


def get(url, f=None):
    if f is not None and f.exists():
        return json.loads(f.read_text())
    keep = f
    for k in range(5):
        time.sleep(1.1)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=90) as r:
                d = json.loads(r.read())
            if keep is not None:
                keep.write_text(json.dumps(d))
            return d
        except urllib.error.HTTPError as e:
            if e.code == 429:
                sys.exit("OpenAlex asked us to stop (429); run it again later")
            if e.code < 500 and e.code != 403:
                raise
        except Exception:
            pass
        time.sleep(4 * (k + 1))
    raise SystemExit("OpenAlex did not answer: " + url[:120])


def institutions(cache):
    """our id -> OpenAlex institution id, by ROR; kept as a source file so the build can be repeated"""
    out = ROOT / "data" / "sources" / "openalex_institutions.csv"
    rows = [r for r in csv.DictReader(open(ROOT / "data" / "world.csv", encoding="utf-8")) if r["ror"]]
    by_ror = {r["ror"]: r["openalex"] for r in csv.DictReader(open(out, encoding="utf-8"))} if out.exists() else {}
    papers = ROOT / "data" / "sources" / "openalex_papers.csv"      # fetch_papers.py has looked most of them up already
    if papers.exists():
        by_ror = {**{r["ror"]: r["openalex_id"] for r in csv.DictReader(open(papers, encoding="utf-8")) if r["ror"] == r["counts_for"]}, **by_ror}
    rors = sorted({r["ror"] for r in rows} - set(by_ror))
    if len(rors) > .03 * len(rows):
        for i in range(0, len(rors), 50):
            d = get(BASE + "institutions?per-page=50&select=id,ror&filter=ror:" + "|".join(rors[i:i + 50]), cache / f"ids_{rors[i]}.json")
            for x in d["results"]:
                by_ror[x["ror"].rsplit("/", 1)[-1]] = x["id"].rsplit("/", 1)[-1]
            print(f"  institutions {i + 50}/{len(rors)}", flush=True)
    have = {r["id"]: by_ror[r["ror"]] for r in rows if r["ror"] in by_ror}
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["id", "ror", "openalex"])
        w.writerows([r["id"], r["ror"], by_ror[r["ror"]]] for r in rows if r["ror"] in by_ror)
    return have


def count(lo, hi):
    f = f"{FILTER},from_publication_date:{lo},to_publication_date:{hi}"
    return get(BASE + "works?per-page=1&select=id&filter=" + urllib.parse.quote(f, safe=":|,-"))["meta"]["count"]


def slices(lo, hi):
    """date ranges small enough to page through: without a key OpenAlex serves the first 10,000 of a search and
       asks for one beyond that, so a range that holds more is cut in half until each part fits"""
    n = count(lo, hi)
    if n <= CAP or lo == hi:
        yield lo, hi, n
        return
    mid = lo + (hi - lo) / 2
    yield from slices(lo, mid)
    yield from slices(mid + datetime.timedelta(days=1), hi)


def reduce(works):
    """what a page is kept as: one pseudonymous author id per author, with the institutions behind them; names are dropped here, on arrival"""
    return [[[a["author"]["id"].rsplit("/", 1)[-1], sorted({i.rsplit("/", 1)[-1] for s in a.get("institutions") or [] for i in (s.get("lineage") or [])})]
             for a in (w.get("authorships") or []) if (a.get("author") or {}).get("id")] for w in works]


def pages(cache):
    """every retracted paper as [[author id, [institution ids]], ...]"""
    done, plan = 0, cache / "slices.json"      # the ranges are kept with the pages: OpenAlex's counts move, and new ranges would mean new pages
    if not plan.exists():
        plan.write_text(json.dumps([[str(lo), str(hi), n] for lo, hi, n in slices(datetime.date(2015, 1, 1), datetime.date(2024, 12, 31))]))
    for lo, hi, n in json.loads(plan.read_text()):
        f = f"{FILTER},from_publication_date:{lo},to_publication_date:{hi}"
        for pg in range(1, -(-n // 200) + 1):
            cf = cache / f"page_{lo}_{pg:03d}.json"
            if cf.exists():
                yield json.loads(cf.read_text())
            else:
                raw = get(BASE + f"works?per-page=200&page={pg}&select=id,authorships&filter=" + urllib.parse.quote(f, safe=":|,-"))
                works = reduce(raw["results"])
                cf.write_text(json.dumps(works))
                yield works
            done += 1
            if done % 25 == 0:
                print(f"  page {done}", flush=True)


def gini(xs):
    xs = sorted(xs); s = sum(xs); k = len(xs)
    return round(sum((2 * (i + 1) - k - 1) * x for i, x in enumerate(xs)) / (k * s), 3) if s and k > 1 else 0.0


def main():
    cache = Path(sys.argv[1] if len(sys.argv) > 1 else ".cache"); cache.mkdir(parents=True, exist_ok=True)
    ours = institutions(cache)                                   # our id -> OpenAlex id
    mine = {v: k for k, v in ours.items()}                       # and back
    onpaper = defaultdict(list)                                  # university -> its own authors on each of its retracted papers
    seen = 0
    for works in pages(cache):
        for w in works:
            here = defaultdict(set)                              # university -> its authors on this paper
            for aid, ins in w:
                for i in ins:
                    u = mine.get(i)
                    if u:
                        here[u].add(aid)
            for u, authors in here.items():
                onpaper[u].append(frozenset(authors))
        seen += len(works)
    print(f"{seen} retracted papers; {len(onpaper)} universities on them", flush=True)

    out = ROOT / "data" / "retraction_authors.csv"
    kept = 0
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["id", "papers", "authors", "top1", "top5", "gini"])
        for u in sorted(onpaper, key=lambda u: -len(onpaper[u])):
            mine_ = onpaper[u]; n = len(mine_)
            c = Counter(a for s in mine_ for a in s)
            if n < MIN_PAPERS or len(c) < MIN_AUTHORS:
                continue
            # papers that have at least one of the busiest authors on them: a paper with two of them still counts once
            five = {a for a, _ in c.most_common(5)}; one = {c.most_common(1)[0][0]}
            share = lambda who: round(100 * sum(1 for s in mine_ if s & who) / n)
            w.writerow([u, n, len(c), share(one), share(five), gini(c.values())])
            kept += 1
    print(f"{kept} universities with at least {MIN_PAPERS} retracted papers and {MIN_AUTHORS} authors -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
