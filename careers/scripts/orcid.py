#!/usr/bin/env python3
"""Fetch the public ORCID education and employment entries of the cohort members OpenAlex links to an ORCID iD.

They are used only to check the career stages that build.py infers from publications (job titles such as
"PhD student", "Postdoctoral fellow" or "Group leader", with dates and organisations). Anonymous reads of ORCID's
public API (pub.orcid.org), about two a second; a 403 or 429 stops the run. Resumable. The parsed entries are
kept under careers/data/raw/, which git ignores; only aggregate agreement rates are published. Run with python3 -I.

  python3 -I careers/scripts/orcid.py [--limit N]
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "data" / "raw"
UA = "cooked-whatif-site/1.0"


def val(d, *path):
    for k in path:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def year(d):
    y = val(d, "year", "value")
    return int(y) if y and str(y).isdigit() else None


def entries(groups, kind):
    out = []
    for g in groups or []:
        for s in g.get("summaries") or []:
            e = s.get(f"{kind}-summary") or {}
            org = e.get("organization") or {}
            dis = org.get("disambiguated-organization") or {}
            out.append({"kind": kind, "role": e.get("role-title"), "dept": e.get("department-name"),
                        "org": org.get("name"), "cc": val(org, "address", "country"),
                        "dis": dis.get("disambiguated-organization-identifier"), "src": dis.get("disambiguation-source"),
                        "start": year(e.get("start-date")), "end": year(e.get("end-date"))})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    done_ids = set(RAW.joinpath("works_done.txt").read_text().split())
    authors = [json.loads(l) for l in open(RAW / "authors.jsonl")]
    todo = [a for a in authors if a["id"] in done_ids and a.get("orcid")]
    out_p = RAW / "orcid.jsonl"
    have = {json.loads(l)["id"] for l in open(out_p)} if out_p.exists() else set()
    todo = [a for a in todo if a["id"] not in have]
    if args.limit:
        todo = todo[:args.limit]
    print(f"orcid: {len(have)} cached, {len(todo)} to fetch", flush=True)
    for k, a in enumerate(todo):
        req = urllib.request.Request(f"https://pub.orcid.org/v3.0/{a['orcid']}/activities",
                                     headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                sys.exit(f"HTTP {e.code} from ORCID after {k} records; stopping.")
            d = None
        except (urllib.error.URLError, TimeoutError):
            time.sleep(5)
            continue
        rec = {"id": a["id"], "ok": d is not None, "e": []}
        if d:
            for kind, key in (("education", "educations"), ("qualification", "qualifications"),
                              ("employment", "employments")):
                rec["e"] += entries(val(d, key, "affiliation-group"), kind)
        with open(out_p, "a") as f:
            f.write(json.dumps(rec) + "\n")
        if k % 100 == 0:
            print(f"orcid {k}/{len(todo)}", flush=True)
        time.sleep(0.45)


if __name__ == "__main__":
    main()
