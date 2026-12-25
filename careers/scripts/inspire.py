#!/usr/bin/env python3
"""Fetch positions of physicists from INSPIRE-HEP author records, for the two physics fields of the career paths page.

INSPIRE covers high-energy physics and its neighbours (astrophysics, gravitation, nuclear physics). Its author records
list positions with a rank (PHD, POSTDOC, JUNIOR, SENIOR, STAFF ...), years and an institution, and the arXiv categories
the person works in. Only those fields are asked for: no names, no emails, no identifiers of other services. The
record number is used to avoid counting a person twice and is kept as a one-way hash.

Stages, each resumable. Results go to careers/data/raw/inspire/, which git ignores.
  people        everyone with a PhD position and any position ending in one of the years, year by year
  institutions  country and kind of every institution in INSPIRE, by record number

One request at a time, 1.2 seconds apart; a 403 or 429 stops the run. Run with python3 -I.

  python3 -I careers/scripts/inspire.py people institutions
"""
import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
OUT = RAW / "inspire"
API = "https://inspirehep.net/api"
UA = "cooked-whatif-site/1.0"
YEARS = range(2001, 2017)   # the PhD ended in one of these years (build_fields.py keeps only those)
SIZE = 250


def get(path, **params):
    url = f"{API}/{path}?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=120) as r:
                d = json.load(r)
            time.sleep(1.2)
            return d
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                sys.exit(f"HTTP {e.code} from INSPIRE; stopping.")
            if attempt == 3:
                sys.exit(f"HTTP {e.code} from INSPIRE four times; stopping.")
        except (urllib.error.URLError, TimeoutError):
            if attempt == 3:
                raise
        time.sleep(10 * (attempt + 1))


def pages(path, q, fields):
    page, total = 1, None
    while total is None or (page - 1) * SIZE < total:
        d = get(path, q=q, size=SIZE, page=page, fields=fields)
        total = d["hits"]["total"]
        yield page, total, d["hits"]["hits"]
        page += 1


def people():
    out, done_p = OUT / "people.jsonl", OUT / "people_done.txt"
    done = set(done_p.read_text().split()) if done_p.exists() else set()
    have = {json.loads(l)["k"] for l in open(out)} if out.exists() else set()
    for y in YEARS:
        if str(y) in done:
            continue
        rows = []
        for page, total, hits in pages("authors", f"positions.rank:PHD AND positions.end_date:{y}",
                                       "positions.rank,positions.start_date,positions.end_date,positions.current,"
                                       "positions.institution,positions.record,arxiv_categories,status"):
            for h in hits:
                k = hashlib.sha256(("inspire:" + str(h["id"])).encode()).hexdigest()[:16]
                if k in have:
                    continue
                have.add(k)
                m = h["metadata"]
                rows.append({"k": k, "status": m.get("status"), "cats": m.get("arxiv_categories") or [],
                             "pos": [{"rank": p.get("rank"), "start": (p.get("start_date") or "")[:4] or None,
                                      "end": (p.get("end_date") or "")[:4] or None, "current": bool(p.get("current")),
                                      "inst": p.get("institution"),
                                      "rec": ((p.get("record") or {}).get("$ref") or "").rsplit("/", 1)[-1] or None}
                                     for p in m.get("positions") or []]})
        with open(out, "a") as f:
            f.writelines(json.dumps(r) + "\n" for r in rows)
        with open(done_p, "a") as f:
            f.write(f"{y}\n")
        print(f"inspire people {y}: {total} records, {len(rows)} new, {len(have)} in all", flush=True)


def institutions():
    out = OUT / "institutions.json"
    I = json.loads(out.read_text()) if out.exists() else {}
    # the search serves at most 10,000 hits per question, so the record numbers are asked for in ranges
    need = {p["rec"] for l in open(OUT / "people.jsonl") for p in json.loads(l)["pos"] if p["rec"]} - set(I)
    need = sorted(need)
    print(f"inspire institutions: {len(I)} cached, {len(need)} to fetch", flush=True)
    for i in range(0, len(need), 100):
        chunk = need[i:i + 100]
        d = get("institutions", q="control_number:(" + " OR ".join(chunk) + ")", size=len(chunk),
                fields="control_number,addresses.country_code,institution_type")
        for h in d["hits"]["hits"]:
            m = h["metadata"]
            I[str(h["id"])] = {"cc": next((a["country_code"] for a in m.get("addresses") or [] if a.get("country_code")), None),
                               "type": m.get("institution_type") or []}
        for c in chunk:
            I.setdefault(c, {"cc": None, "type": []})
        out.write_text(json.dumps(I))
        if i % 1000 == 0:
            print(f"inspire institutions {i + len(chunk)}/{len(need)}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stages", nargs="+", choices=["people", "institutions"])
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for s in args.stages:
        {"people": people, "institutions": institutions}[s]()
    print("inspire: done", flush=True)
