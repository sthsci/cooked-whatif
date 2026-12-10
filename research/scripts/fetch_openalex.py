"""
OpenAlex (CC0, keyless) for the research organisations, with as few requests as possible: batched entity calls,
100 institutions per request.

    python3 -I scripts/fetch_openalex.py roots       # 2 requests: every organisation by ROR id
    python3 -I scripts/fetch_openalex.py children    # about 1 request per 100 institutes: every descendant institute
                                                     # (the children of the roots, their children, and so on)
    python3 -I scripts/fetch_openalex.py plan        # no requests: how many the children step would need
    python3 -I scripts/fetch_openalex.py roots1      # the roots one at a time: 107 single-record requests, which
                                                     # OpenAlex does not charge against the keyless allowance
    python3 -I scripts/fetch_openalex.py children1   # the same for the children (one request per institute)

Why the children step: an institution's counts_by_year in OpenAlex count only works tagged with that institution
itself, not with its institutes. The Max Planck Society's own record has about 4,000 works for 2021-2024; its
institutes have many times that. Summing the institutes' counts gives an upper bound, because a paper shared by two
institutes of the same organisation is counted twice. The exact, de-duplicated count is one request per organisation:

    python3 -I ../world/scripts/fetch_openalex_fields.py --lineage data/sources/openalex_ids.txt data/sources/openalex_fields.csv

which also gives the field mix over all of an organisation's institutes; build.py uses it when the file exists.

Writes data/sources/openalex_roots.json, data/sources/openalex_children.json and data/sources/openalex_ids.txt.
Each record keeps id, display_name, ror, country_code, type, works_count, counts_by_year, summary_stats (two-year
mean citedness), topics (the 25 most frequent, with field and domain), lineage and the child links.
"""
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import orgs as O  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
UA = "cooked-whatif-site/1.0"
SEL = "id,display_name,ror,country_code,type,works_count,counts_by_year,summary_stats,topics,lineage,associated_institutions"


def get(flt):
    url = "https://api.openalex.org/institutions?" + urllib.parse.urlencode({"filter": flt, "per_page": 100, "select": SEL})
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90) as r:
                return json.load(r)["results"]
        except urllib.error.HTTPError as e:
            if e.code == 429:
                sys.exit(f"OpenAlex says the keyless allowance is used up (429, Retry-After {e.headers.get('Retry-After')} s). "
                         "Stopping; run again after the reset. Never create a key.")
            time.sleep(5 * (k + 1))
        except (urllib.error.URLError, TimeoutError):
            time.sleep(5 * (k + 1))
    raise RuntimeError(url)


def one(ref):
    """A single record (institutions/ror:X or institutions/I123): free under OpenAlex's keyless allowance."""
    url = f"https://api.openalex.org/institutions/{ref}?" + urllib.parse.urlencode({"select": SEL})
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code == 429:
                sys.exit(f"OpenAlex refused a single-record request (429, Retry-After {e.headers.get('Retry-After')} s). "
                         "Stopping; run again later. Never create a key.")
            time.sleep(5 * (k + 1))
        except (urllib.error.URLError, TimeoutError):
            time.sleep(5 * (k + 1))
    raise RuntimeError(url)


def slim(r):
    kids = [a["id"].rsplit("/", 1)[-1] for a in r.get("associated_institutions") or [] if a.get("relationship") == "child"]
    return dict(id=r["id"].rsplit("/", 1)[-1], name=r["display_name"], ror=(r.get("ror") or "").rsplit("/", 1)[-1],
                country=r.get("country_code"), type=r.get("type"), works_count=r.get("works_count"),
                by_year={c["year"]: c["works_count"] for c in r.get("counts_by_year") or []},
                cite2y=(r.get("summary_stats") or {}).get("2yr_mean_citedness"),
                topics=[dict(n=t["count"], field=t["field"]["display_name"], field_id=t["field"]["id"].rsplit("/", 1)[-1],
                             domain=t["domain"]["display_name"]) for t in r.get("topics") or []],
                lineage=[x.rsplit("/", 1)[-1] for x in r.get("lineage") or []], children=kids)


def roots():
    rors = list(dict.fromkeys(O.ROR.values()))
    out = {}
    for i in range(0, len(rors), 100):
        for r in get("ror:" + "|".join(f"https://ror.org/{x}" for x in rors[i:i + 100])):
            s = slim(r)
            out[s["ror"]] = s
        time.sleep(1)
    write_roots(out, rors)


def roots1():
    out = {}
    for ror in dict.fromkeys(O.ROR.values()):
        r = one(f"ror:{ror}")
        if r:
            s = slim(r)
            out[ror] = s
        time.sleep(0.3)
    write_roots(out, list(dict.fromkeys(O.ROR.values())))


def write_roots(out, rors):
    (SRC / "openalex_roots.json").write_text(json.dumps(out, ensure_ascii=False))
    ids = [out[O.ROR[k]]["id"] for k, *_ in O.ORGS if O.ROR[k] in out]
    (SRC / "openalex_ids.txt").write_text("\n".join(ids) + "\n")
    print(f"{len(out)} of {len(rors)} organisations found by ROR; missing: {[k for k, v in O.ROR.items() if v not in out]}")
    print(f"children to fetch next: {len(pending(out, {}))} institutes, about {-(-len(pending(out, {})) // 100)} requests")


def children1():
    rootrecs = json.loads((SRC / "openalex_roots.json").read_text())
    path = SRC / "openalex_children.json"
    have = json.loads(path.read_text()) if path.exists() else {}
    for depth in range(4):
        todo = pending(rootrecs, have)
        if not todo:
            break
        print(f"depth {depth + 1}: {len(todo)} institutes, one request each", flush=True)
        for i, k in enumerate(todo):
            r = one(k)
            if r:
                s = slim(r)
                have[s["id"]] = s
            else:
                have[k] = dict(id=k, name="", ror="", country=None, type=None, works_count=0, by_year={}, cite2y=None,
                               topics=[], lineage=[], children=[])
            if i % 100 == 99:
                path.write_text(json.dumps(have, ensure_ascii=False))
                print(f"  {i + 1} of {len(todo)}", flush=True)
            time.sleep(0.3)
        path.write_text(json.dumps(have, ensure_ascii=False))
    print(f"{len(have)} institutes in {path}")


def pending(rootrecs, have):
    want = set()
    for r in list(rootrecs.values()) + list(have.values()):
        want |= set(r["children"])
    root_ids = {r["id"] for r in rootrecs.values()}
    return sorted(want - set(have) - root_ids)


def children():
    rootrecs = json.loads((SRC / "openalex_roots.json").read_text())
    path = SRC / "openalex_children.json"
    have = json.loads(path.read_text()) if path.exists() else {}
    for depth in range(4):
        todo = pending(rootrecs, have)
        if not todo:
            break
        print(f"depth {depth + 1}: {len(todo)} institutes, {-(-len(todo) // 100)} requests")
        for i in range(0, len(todo), 100):
            for r in get("openalex:" + "|".join(todo[i:i + 100])):
                s = slim(r)
                have[s["id"]] = s
            path.write_text(json.dumps(have, ensure_ascii=False))
            time.sleep(1)
    print(f"{len(have)} institutes in {path}")


def main():
    step = sys.argv[1] if len(sys.argv) > 1 else "plan"
    if step == "roots":
        roots()
    elif step == "children":
        children()
    elif step == "roots1":
        roots1()
    elif step == "children1":
        children1()
    else:
        p = SRC / "openalex_roots.json"
        if not p.exists():
            print("plan: 'roots' needs 2 requests; the children step can be sized after it")
        else:
            rootrecs = json.loads(p.read_text())
            have = json.loads((SRC / "openalex_children.json").read_text()) if (SRC / "openalex_children.json").exists() else {}
            n = len(pending(rootrecs, have))
            print(f"plan: {n} institutes at the next depth, {-(-n // 100)} requests (deeper levels add a few more)")


if __name__ == "__main__":
    main()
