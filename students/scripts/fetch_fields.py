#!/usr/bin/env python3
"""Paper counts for the research-field pages: OpenAlex and, for physics, INSPIRE-HEP. Both keyless.

    python3 -I scripts/fetch_fields.py CACHE_DIR [openalex|inspire] [field ...]

The queries are in ../data/fields_queries.json: which journals, topics or keywords make a paper count for a field, and which
keywords make it count for one of the field's topics. Papers of 2016-2025, articles and reviews. One request at a
time; answers are kept in CACHE_DIR, and the script stops when OpenAlex says the day's free allowance is used up.

It refreshes highly_cited, papers, inspire_papers and n_* in <field>/data/places.csv, and <field>/data/counts.json.
Each question is asked once for all the places of a field: papers with at least one of them among the authors'
institutions, grouped by institution. OpenAlex answers with the 200 largest groups, so a place with very few papers
can still be missing; its cell stays empty, and counts.json has the smallest count listed.
INSPIRE is asked for a total per place and subject, over the names listed for the place in fields_queries.json, and
counts each paper once. No author names are requested.

It does not choose the places. That was done once: the rule is in counts.json, and ../data/fields_considered.csv has
every institution seen above the cut, with what was decided about it (rated, rated with its university, left out)."""
import csv, hashlib, io, json, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
UA = {"User-Agent": "cooked-whatif-site/1.0", "Accept": "application/json"}
WHEN = "publication_year:2016-2025,type:article|review"
TOP = "citation_normalized_percentile.is_in_top_10_percent:true"
CACHE = None


def cached(url, pause, keep=lambda d: d):
    f = CACHE / (hashlib.md5(url.encode()).hexdigest() + ".json")
    if f.exists(): return json.loads(f.read_text())
    time.sleep(pause)
    try: r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90)
    except urllib.error.HTTPError as e:
        sys.exit(f"stopped: {e.code} from {url.split('/')[2]}" + (" (today's free allowance is used up; run again tomorrow)" if e.code == 429 else ""))
    d = keep(json.load(r)); f.write_text(json.dumps(d)); return d


def ask(*filters):
    "papers matching the filters, how many of them each institution listed has (200 at most), and the count below which an unlisted one must be"
    q = {"filter": ",".join([x for x in filters if x] + [WHEN]), "group_by": "authorships.institutions.lineage", "per-page": 200}
    d = cached("https://api.openalex.org/works?" + urllib.parse.urlencode(q, safe=':|,.<>"'), 1.1)
    g = {x["key"].split("/")[-1]: x["count"] for x in d["group_by"]}
    return d["meta"]["count"], g, min(g.values()) if len(g) >= 200 else 1


def inspire(names, cats=()):
    "papers with ten authors at most, over the names a place has in INSPIRE; with cats, those listed in any of these arXiv categories, each paper once"
    q = "(" + " or ".join(f'aff "{n}"' for n in names[:45]) + ") and date 2016->2025 and ac 1->10"
    if cats: q += " and (" + " or ".join("arxiv_eprints.categories:" + c for c in cats) + ")"
    return cached("https://inspirehep.net/api/literature?" + urllib.parse.urlencode({"q": q, "size": 1, "fields": "control_number"}), .5, lambda d: d["hits"]["total"])


kw = lambda k: "keywords.id:" + "|".join(k)


def base(p):
    "the filter that makes a paper count for the field"
    b = kw(p["keywords"]) if "keywords" in p else "primary_topic.id:" + "|".join(p["topic_ids"]) if "topic_ids" in p else "primary_location.source.id:" + "|".join(p["journals"].values())
    return b + (",primary_topic.field.id:" + "|".join(p["field_ids"]) if "field_ids" in p else "") + (",authors_count:<11" if "max_authors" in p else "")


def openalex(q, rows, C):
    b, few = base(q["papers"]), "authors_count:<11"; inside = {"journals": b, "field": b, "max_authors": few}.get(q["topics_within"], "")
    ours = "authorships.institutions.lineage:" + "|".join(r["openalex"] for r in rows); assert len(rows) <= 100
    C["papers"]["n"], C["highly_cited"]["n"] = ask(b)[0], ask(b, TOP)[0]
    todo = {"papers": (b,), "highly_cited": (b, TOP), **{"n_" + t: (kw(k["any"]), kw(k["also"]) if "also" in k else "", inside) for t, k in q["topics"].items()}}
    for c, f in todo.items():
        n, g, low = ask(ours, *f)
        for r in rows: r[c] = g.get(r["openalex"], 0 if low == 1 else "")
        if c[:2] == "n_": C["topics"][c[2:]] = {"n": n, "smallest": low, "source": "openalex"}
        else: C[c]["smallest"] = low


def field(slug, q, what):
    f = HERE / slug / "data" / "places.csv"; rows = list(csv.DictReader(io.StringIO(f.read_bytes().decode("utf-8")))); C = json.loads((HERE / slug / "data" / "counts.json").read_text())
    head = list(rows[0]); ins = q.get("inspire")
    if "openalex" in what: openalex(q, rows, C); C["counted"] = time.strftime("%Y-%m-%d")
    if ins and "inspire" in what:
        for r in rows:
            names = ins["names"][r["id"]]; r["inspire_papers"] = inspire(names)
            for t, cats in ins["categories"].items(): r["n_" + t] = inspire(names, cats)
        for t in ins["categories"]: C["topics"][t] = {"n": 0, "smallest": min(r["n_" + t] for r in rows), "source": "inspire"}
        C["counted_inspire"] = time.strftime("%Y-%m-%d")
    head += [c for c in rows[0] if c not in head]
    o = io.StringIO(newline=""); w = csv.DictWriter(o, head, extrasaction="ignore"); w.writeheader(); w.writerows(rows); f.write_bytes(o.getvalue().encode("utf-8"))
    (HERE / slug / "data" / "counts.json").write_text(json.dumps(C, indent=1))
    print(slug, len(rows), "places,", C["papers"]["n"], "papers,", C["highly_cited"]["n"], "highly cited")


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    CACHE = Path(sys.argv[1]); CACHE.mkdir(parents=True, exist_ok=True); rest = sys.argv[2:]
    what = [x for x in rest if x in ("openalex", "inspire")] or ["openalex", "inspire"]
    Q = json.loads((HERE / "data" / "fields_queries.json").read_text())
    for s in [x for x in rest if x not in what] or Q: field(s, Q[s], what)
