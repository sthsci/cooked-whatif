#!/usr/bin/env python3
"""Fetch a pilot cohort of life-science researchers from OpenAlex, without a key, for the career paths page.

Stages, each resumable. Results are cached under careers/data/raw/, which git ignores: they are individual
publication histories, and only aggregates are published.
  seed     the first authors of sampled life-science articles published 2002-2007 with 2-15 authors: a global
           sample, and a sample of the articles from each focus university (first author there)
  authors  their author records (affiliation years, works count, ORCID), 50 per request
  works    for those who look early-career at the seed article (first affiliation at most three years before it),
           every article and review with at most 30 authors, several authors per request
  roots    the parent institutions met in those papers' lineages, 50 per request
  geo      the locations and associated institutions (teaching hospitals' universities) of the institutions build.py
           lists in raw/nodes_needed.json, 50 per request; run build.py, geo, then build.py again

Every list request costs one credit of OpenAlex's keyless daily allowance; --budget caps what one run spends, and
a 429 stops the run. Single-entity requests (the focus universities) are free. Run with python3 -I.

  python3 -I careers/scripts/fetch.py seed authors          # about 110 requests
  python3 -I careers/scripts/fetch.py works --budget 500    # about 2,500 people per 400 requests
  python3 -I careers/scripts/fetch.py roots
"""
import argparse
import csv
import datetime
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "data" / "raw"
API = "https://api.openalex.org"
UA = "cooked-whatif-site/1.0"
# Life Sciences is OpenAlex domain 1: biochemistry, genetics and molecular biology, immunology and microbiology,
# neuroscience, agricultural and biological sciences, pharmacology
BASE = "publication_year:2002-2007,primary_topic.domain.id:1,type:article,authors_count:2-15"
GLOBAL_PAGES = 18   # 200 articles each, sampled with seeds 1..18
FOCUS_PAGES = 2
# focus universities: one per region of the site, by ROR
FOCUS = {
    "imperial": "041kmwe10", "harvard": "03vek6s52", "karolinska": "056d84691", "pku": "02v51f717",
    "nus": "01tgyzw49", "toronto": "03dbr7087", "melbourne": "01ej9dk98", "huji": "03qxff017",
}
MAX_AUTHORS = 30   # papers with more authors say little about where someone works or whose lab it is

SPENT = 0
BUDGET = 0


def short(u):
    return (u or "").rsplit("/", 1)[-1]


def get(path, params, cost=1):
    """One API request. cost=1 for list requests, 0 for single entities."""
    global SPENT
    if cost and SPENT >= BUDGET:
        raise RuntimeError("budget")
    url = f"{API}/{path}?" + urllib.parse.urlencode(params, safe=":|,<>-*")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.load(r)
            SPENT += cost
            if cost:
                with open(RAW / "credits.log", "a") as f:
                    f.write(f"{datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M:%S} {path}\n")
            time.sleep(0.15)
            return data
        except urllib.error.HTTPError as e:
            if e.code == 429:
                sys.exit(f"429 from OpenAlex after {SPENT} list requests in this run; stopping. "
                         f"{e.read()[:300].decode('utf-8', 'replace')}")
            if e.code >= 500 and attempt < 3:
                time.sleep(4 * (attempt + 1))
                continue
            sys.exit(f"HTTP {e.code} for {url}: {e.read()[:300].decode('utf-8', 'replace')}")
        except (urllib.error.URLError, TimeoutError):
            if attempt < 3:
                time.sleep(4 * (attempt + 1))
                continue
            raise


def chunks(xs, n):
    for i in range(0, len(xs), n):
        yield xs[i:i + n]


def focus_ids():
    p = RAW / "focus.json"
    have = json.loads(p.read_text()) if p.exists() else {}
    for key, ror in FOCUS.items():
        if key not in have:
            d = get(f"institutions/ror:{ror}", {"select": "id,display_name,ror,country_code"}, cost=0)
            have[key] = {"id": short(d["id"]), "name": d["display_name"], "ror": ror, "cc": d["country_code"]}
    p.write_text(json.dumps(have, indent=1))
    return have


def seed():
    out = RAW / "seeds.csv"
    rows = list(csv.DictReader(open(out))) if out.exists() else []
    done = {(r["group"], r["page"]) for r in rows}
    done |= {tuple(l.split()) for l in (RAW / "seed_pages.txt").read_text().split("\n") if l} if (RAW / "seed_pages.txt").exists() else set()
    jobs = [("global", s, BASE) for s in range(1, GLOBAL_PAGES + 1)]
    for key, f in focus_ids().items():
        jobs += [(key, s, BASE + f",authorships.institutions.lineage:{f['id']}") for s in range(1, FOCUS_PAGES + 1)]
    focus = {k: f["id"] for k, f in focus_ids().items()}
    for group, s, flt in jobs:
        if (group, str(s)) in done:
            continue
        d = get("works", {"filter": flt, "sample": 200, "seed": s, "per_page": 200,
                          "select": "id,publication_year,authorships"})
        for w in d["results"]:
            a = next((a for a in w["authorships"] if a["author_position"] == "first"), None)
            if not a or not a["author"].get("id"):
                continue
            if group != "global":
                lin = {short(x) for i in a["institutions"] for x in (i.get("lineage") or [i.get("id")])}
                if focus[group] not in lin:
                    continue
            rows.append({"group": group, "page": s, "author": short(a["author"]["id"]),
                         "year": w["publication_year"], "work": short(w["id"])})
        with open(out, "w", newline="") as f:
            wr = csv.DictWriter(f, ["group", "page", "author", "year", "work"])
            wr.writeheader()
            wr.writerows(rows)
        with open(RAW / "seed_pages.txt", "a") as f:
            f.write(f"{group} {s}\n")
        print(f"seed {group} {s}: {len(rows)} rows", flush=True)


def load_authors():
    p = RAW / "authors.jsonl"
    return {a["id"]: a for a in map(json.loads, open(p))} if p.exists() else {}


def authors():
    seeds = list(csv.DictReader(open(RAW / "seeds.csv")))
    have = load_authors()
    todo = list(dict.fromkeys(r["author"] for r in seeds if r["author"] not in have))
    print(f"authors: {len(have)} cached, {len(todo)} to fetch ({-(-len(todo) // 50)} requests)", flush=True)
    for chunk in chunks(todo, 50):
        d = get("authors", {"filter": "openalex:" + "|".join(chunk), "per_page": 50,
                            "select": "id,orcid,works_count,affiliations"})
        got = {}
        for a in d["results"]:
            years = [y for x in a.get("affiliations") or [] for y in x.get("years") or []]
            got[short(a["id"])] = {"id": short(a["id"]), "orcid": short(a.get("orcid")) or None,
                                   "works_count": a.get("works_count") or 0, "first": min(years) if years else None,
                                   "n_aff": len(a.get("affiliations") or [])}
        with open(RAW / "authors.jsonl", "a") as f:
            for i in chunk:
                f.write(json.dumps(got.get(i, {"id": i, "missing": True})) + "\n")


def cohort():
    """The seeded people who look early-career at their seed article, in seed order (global first)."""
    seeds = list(csv.DictReader(open(RAW / "seeds.csv")))
    A = load_authors()
    out, seen = [], set()
    for r in sorted(seeds, key=lambda r: r["group"] != "global"):
        a = A.get(r["author"])
        if not a or a.get("missing") or r["author"] in seen:
            continue
        y = int(r["year"])
        if a["first"] and 1999 <= a["first"] and y - 3 <= a["first"] <= y + 1 and 3 <= a["works_count"] <= 400:
            out.append((r["author"], a["works_count"], r["group"]))
            seen.add(r["author"])
    return out


def works():
    people = cohort()
    done_p = RAW / "works_done.txt"
    done = set(done_p.read_text().split()) if done_p.exists() else set()
    todo = [p for p in people if p[0] not in done]
    inst_p = RAW / "institutions.json"
    INST = json.loads(inst_p.read_text()) if inst_p.exists() else {}
    print(f"works: cohort {len(people)}, {len(done)} done, {len(todo)} to fetch "
          f"(about {sum(p[1] for p in todo) * 0.75 / 200:.0f} requests)", flush=True)
    batch, size = [], 0
    packs = []
    for p in todo:
        if batch and (size + p[1] > 700 or len(batch) >= 40):
            packs.append(batch)
            batch, size = [], 0
        batch.append(p[0])
        size += p[1]
    if batch:
        packs.append(batch)
    for k, b in enumerate(packs):
        bset = set(b)
        flt = "author.id:" + "|".join(b) + f",type:article|review,authors_count:1-{MAX_AUTHORS}"
        # page numbers, not cursors: OpenAlex wants a key for cursor paging, but not for pages
        page, count, recs = 1, None, []
        try:
            while count is None or (page - 1) * 200 < count:
                d = get("works", {"filter": flt, "per_page": 200, "page": page,
                                  "select": "id,publication_year,authorships"})
                count = d["meta"]["count"]
                page += 1
                for w in d["results"]:
                    n = len(w["authorships"])
                    for a in w["authorships"]:
                        aid = short((a.get("author") or {}).get("id"))
                        if aid not in bset:
                            continue
                        ins = []
                        for i in a.get("institutions") or []:
                            if not i.get("id"):
                                continue
                            iid = short(i["id"])
                            ins.append(iid)
                            if iid not in INST:
                                INST[iid] = {"name": i.get("display_name"), "ror": short(i.get("ror")) or None,
                                             "cc": i.get("country_code"), "type": i.get("type"),
                                             "lineage": [short(x) for x in i.get("lineage") or []]}
                        recs.append({"a": aid, "w": short(w["id"]), "y": w["publication_year"],
                                     "p": (a.get("author_position") or "m")[0], "n": n,
                                     "c": bool(a.get("is_corresponding")), "i": ins})
                if not d["results"]:
                    break
        except RuntimeError:
            print(f"budget reached after {SPENT} requests; {k} of {len(packs)} batches done", flush=True)
            break
        with open(RAW / "works.jsonl", "a") as f:
            for r in recs:
                f.write(json.dumps(r) + "\n")
        with open(done_p, "a") as f:
            f.write("\n".join(b) + "\n")
        inst_p.write_text(json.dumps(INST))
        if k % 10 == 0:
            print(f"works batch {k + 1}/{len(packs)}, {SPENT} requests", flush=True)


def roots():
    inst_p = RAW / "institutions.json"
    INST = json.loads(inst_p.read_text())
    need = sorted({x for i in INST.values() for x in i["lineage"]} - set(INST))
    print(f"roots: {len(need)} parent institutions to fetch ({-(-len(need) // 50)} requests)", flush=True)
    for chunk in chunks(need, 50):
        d = get("institutions", {"filter": "openalex:" + "|".join(chunk), "per_page": 50,
                                 "select": "id,display_name,ror,country_code,type,lineage"})
        for i in d["results"]:
            INST[short(i["id"])] = {"name": i.get("display_name"), "ror": short(i.get("ror")) or None,
                                    "cc": i.get("country_code"), "type": i.get("type"),
                                    "lineage": [short(x) for x in i.get("lineage") or []]}
        inst_p.write_text(json.dumps(INST))


def geo_rec(i):
    g = i.get("geo") or {}
    return {"id": short(i["id"]), "lat": g.get("latitude"), "lon": g.get("longitude"), "city": g.get("city"),
            "cc": g.get("country_code"), "country": g.get("country"),
            "assoc": [{"id": short(a.get("id")), "ror": short(a.get("ror")) or None, "rel": a.get("relationship"),
                       "type": a.get("type")} for a in i.get("associated_institutions") or []]}


def geo():
    """Locations and associated institutions of the institutions build.py lists in raw/nodes_needed.json."""
    need = json.loads((RAW / "nodes_needed.json").read_text())
    p = RAW / "geo.json"
    G = json.loads(p.read_text()) if p.exists() else {}
    todo = [x for x in need if x not in G]
    ids = [x for x in todo if not x.startswith("ror:")]
    rors = [x[4:] for x in todo if x.startswith("ror:")]
    print(f"geo: {len(ids)} institutions and {len(rors)} universities to look up "
          f"({-(-len(ids) // 50) + -(-len(rors) // 50)} requests)", flush=True)
    sel = "id,ror,geo,associated_institutions"
    for chunk in chunks(ids, 50):
        d = get("institutions", {"filter": "openalex:" + "|".join(chunk), "per_page": 50, "select": sel})
        for i in d["results"]:
            G[short(i["id"])] = geo_rec(i)
        for x in chunk:
            G.setdefault(x, {"missing": True})
        p.write_text(json.dumps(G))
    for chunk in chunks(rors, 50):
        d = get("institutions", {"filter": "ror:" + "|".join(chunk), "per_page": 50, "select": sel})
        for i in d["results"]:
            G["ror:" + short(i.get("ror"))] = geo_rec(i)
        for x in chunk:
            G.setdefault("ror:" + x, {"missing": True})
        p.write_text(json.dumps(G))


def main():
    global BUDGET
    ap = argparse.ArgumentParser()
    ap.add_argument("stages", nargs="+", choices=["seed", "authors", "works", "roots", "geo"])
    ap.add_argument("--budget", type=int, default=150, help="most list requests this run")
    args = ap.parse_args()
    BUDGET = args.budget
    RAW.mkdir(parents=True, exist_ok=True)
    gi = RAW / ".gitignore"
    if not gi.exists():
        gi.write_text("# individual publication histories: kept local, only aggregates are published\n*\n")
    try:
        for s in args.stages:
            {"seed": seed, "authors": authors, "works": works, "roots": roots, "geo": geo}[s]()
    except RuntimeError:
        print(f"budget of {BUDGET} list requests reached", flush=True)
    print(f"{SPENT} list requests this run", flush=True)


if __name__ == "__main__":
    main()
