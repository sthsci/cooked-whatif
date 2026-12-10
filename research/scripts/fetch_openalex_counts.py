"""
Articles and reviews, and the highly cited among them, 2021-2024, for the research organisations and for a calibration sample of universities
that the Leiden Ranking also ranks. Each count is over an institution's whole lineage in OpenAlex: the institution and
every institute below it, each work counted once. Only journal articles and reviews count, as in the Leiden Ranking:
the Pacific Northwest National Laboratory's record, for one, holds about 250,000 datasets a year.

    python3 -I scripts/fetch_openalex_counts.py ids      # free single-record requests: the OpenAlex ids of the
                                                         # calibration universities (one per university)
    python3 -I scripts/fetch_openalex_counts.py check    # 2 requests: confirms a batched count equals a direct one
    python3 -I scripts/fetch_openalex_counts.py counts   # about 2 requests per 50 institutions

"Highly cited" uses OpenAlex's citation_normalized_percentile: a work is in the top 10% if it is among the 10% most
cited works of its subfield and year. The share of an institution's works in that top 10% is then put on the scale of
Leiden's PP(top 10%) with a straight-line fit over the calibration universities (build.py), and works on the scale
of Leiden's paper counts with the median ratio of Leiden papers to works over the same universities.

Counts are batched: one request asks for the works of up to 50 institutions at once (an OR filter on the lineage),
grouped by lineage institution. Every work of a requested institution matches the filter, so its group count is its
exact total. Only the 200 largest groups come back, so an institution that is missing from a batch is asked again in
a smaller batch.

Writes data/sources/calibration_universities.csv and data/sources/openalex_counts.csv (key, works, top10_works).
Keyless, generic user agent; stops on a 429 and never creates a key.
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
WORLD = ROOT.parent / "world" / "data" / "world.csv"
UA = "cooked-whatif-site/1.0"
YEARS = "2021-2024"
TYPES = "article|review"  # journal articles and reviews only: some records carry hundreds of thousands of datasets
CALIB = SRC / "calibration_universities.csv"
COUNTS = SRC / "openalex_counts.csv"
EVERY = 8  # every 8th Leiden-ranked university, ordered by PP(top 10%): about 300, spread over the whole range


def get(url):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code == 429:
                sys.exit(f"OpenAlex says the keyless allowance is used up (429, Retry-After {e.headers.get('Retry-After')} s). "
                         "Stopping; run again after the reset. Never create a key.")
            time.sleep(4 * (k + 1))
        except (urllib.error.URLError, TimeoutError):
            time.sleep(4 * (k + 1))
    raise RuntimeError(url)


def ids():
    rows = [r for r in csv.DictReader(open(WORLD, encoding="utf-8")) if r["leiden_pp10"] and r["leiden_p"] and r["ror"]]
    rows = list({r["ror"]: r for r in rows}.values())
    rows.sort(key=lambda r: (float(r["leiden_pp10"]), r["ror"]))
    sample = rows[EVERY // 2::EVERY]
    have = {r["ror"]: r for r in csv.DictReader(open(CALIB, encoding="utf-8"))} if CALIB.exists() else {}
    out = []
    for i, r in enumerate(sample):
        if r["ror"] in have:
            out.append(have[r["ror"]])
            continue
        d = get("https://api.openalex.org/institutions/ror:" + r["ror"] + "?select=id,display_name")
        if d:
            out.append(dict(ror=r["ror"], openalex=d["id"].rsplit("/", 1)[-1], name=r["name"], ed=r["ed"],
                            leiden_p=r["leiden_p"], leiden_pp10=r["leiden_pp10"]))
        time.sleep(0.3)
        if i % 50 == 49:
            print(f"  {i + 1} of {len(sample)}", flush=True)
    with open(CALIB, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["ror", "openalex", "name", "ed", "leiden_p", "leiden_pp10"])
        w.writeheader()
        w.writerows(out)
    print(f"{len(out)} of {len(sample)} calibration universities found in OpenAlex -> {CALIB}")


def targets():
    """(OpenAlex id, size hint) for every organisation and calibration university."""
    roots = json.loads((SRC / "openalex_roots.json").read_text())
    t = {r["id"]: r["works_count"] or 0 for r in roots.values()}
    for r in csv.DictReader(open(CALIB, encoding="utf-8")):
        t.setdefault(r["openalex"], float(r["leiden_p"]) * 20)
    return t


def batch(keys, top10):
    flt = "authorships.institutions.lineage:" + "|".join(keys) + f",publication_year:{YEARS},type:{TYPES}"
    if top10:
        flt += ",citation_normalized_percentile.is_in_top_10_percent:true"
    d = get("https://api.openalex.org/works?" + urllib.parse.urlencode(
        {"filter": flt, "group_by": "authorships.institutions.lineage", "per_page": 200}))
    got = {g["key"].rsplit("/", 1)[-1]: g["count"] for g in d.get("group_by", [])}
    return {k: got[k] for k in keys if k in got}


def direct(key, top10):
    flt = f"authorships.institutions.lineage:{key},publication_year:{YEARS},type:{TYPES}"
    if top10:
        flt += ",citation_normalized_percentile.is_in_top_10_percent:true"
    return get("https://api.openalex.org/works?" + urllib.parse.urlencode({"filter": flt, "per_page": 1, "select": "id"}))["meta"]["count"]


def check():
    t = targets()
    keys = sorted(t, key=lambda k: -t[k])[40:43]
    g = batch(keys, False)
    d = direct(keys[0], False)
    print(f"batched {g.get(keys[0])} vs direct {d} for {keys[0]}; all three found: {len(g) == 3}")


def counts():
    t = targets()
    have = {r["key"]: r for r in csv.DictReader(open(COUNTS))} if COUNTS.exists() else {}
    for col, top10 in (("works", False), ("top10_works", True)):
        todo = sorted([k for k in t if not (k in have and have[k].get(col) not in (None, ""))], key=lambda k: -t[k])
        size = 50
        while todo and size >= 1:
            print(f"{col}: {len(todo)} institutions in batches of {size}", flush=True)
            miss = []
            for i in range(0, len(todo), size):
                part = todo[i:i + size]
                got = batch(part, top10)
                for k in part:
                    if k in got:
                        have.setdefault(k, dict(key=k, works="", top10_works=""))[col] = got[k]
                    else:
                        miss.append(k)
                time.sleep(1)
            todo, size = miss, (size // 5 if size > 1 else 0)
        for k in todo:  # not even alone in its own top 200: it has no works in the period
            have.setdefault(k, dict(key=k, works="", top10_works=""))[col] = 0
        with open(COUNTS, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["key", "works", "top10_works"])
            w.writeheader()
            w.writerows(sorted(have.values(), key=lambda r: r["key"]))
    print(f"{len(have)} institutions -> {COUNTS}")


if __name__ == "__main__":
    {"ids": ids, "check": check, "counts": counts}[sys.argv[1] if len(sys.argv) > 1 else "ids"]()
