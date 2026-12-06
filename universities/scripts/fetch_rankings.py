"""
League-table positions for every university, from the rankings box on its English Wikipedia article
({{Infobox UK university rankings}}). The box labels the editions it holds: Complete University Guide
2027, Guardian University Guide 2027, Times/Sunday Times Good University Guide 2027, QS World 2027,
THE World 2026 and ARWU 2026. Values are kept exactly as written; analyse.py turns them into numbers.

    python3 scripts/fetch_rankings.py      # writes data/sources/rankings_wikipedia.csv

Wikipedia editors update these boxes by hand, so a few may lag a year behind. The revision id and
timestamp of each article are saved so every value can be traced.
"""
import csv
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
UA = "cooked-whatif/1.0 (static research site; github.com/sthsci/cooked-whatif)"
FIELDS = ["Complete", "The_Guardian", "Times/Sunday_Times", "QS_W", "THE_W", "ARWU_W"]


def api(params):
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500:
                time.sleep(int(e.headers.get("Retry-After", 5 * (attempt + 1))))
                continue
            raise
    raise RuntimeError("Wikipedia API kept failing")


def parse_box(wikitext):
    m = re.search(r"\{\{\s*Infobox UK university rankings(.*?)\n\s*\}\}", wikitext, re.S | re.I)
    if not m:
        return None
    body = re.sub(r"\{\{\s*(?:nowrap|nobr)\s*\|([^{}]*)\}\}", r"\1", m.group(1), flags=re.I)
    vals = {}
    for k, v in re.findall(r"\|\s*([A-Za-z_/]+)\s*=\s*([^\n|]*)", body):
        v = re.sub(r"<ref.*?(</ref>|/>)|<!--.*?-->|\{\{.*?\}\}", "", v).strip()
        vals[k.strip()] = v
    return vals


def main():
    pv = list(csv.DictReader(open(SRC / "wikipedia_pageviews.csv", encoding="utf-8")))
    rows = [r for r in pv if r.get("wikipedia_title")]
    out = []
    for i in range(0, len(rows), 20):
        batch = rows[i:i + 20]
        d = api({"action": "query", "prop": "revisions", "rvprop": "ids|timestamp|content", "rvslots": "main",
                 "titles": "|".join(r["wikipedia_title"] for r in batch), "redirects": 1, "format": "json", "formatversion": 2})
        q = d["query"]
        norm = {x["from"]: x["to"] for x in q.get("normalized", [])}
        redir = {x["from"]: x["to"] for x in q.get("redirects", [])}
        pages = {p["title"]: p for p in q["pages"]}
        for r in batch:
            t = norm.get(r["wikipedia_title"], r["wikipedia_title"])
            p = pages.get(redir.get(t, t), {})
            rev = (p.get("revisions") or [{}])[0]
            box = parse_box(rev.get("slots", {}).get("main", {}).get("content", "")) if rev else None
            row = {"ukprn": r["ukprn"], "wikipedia_title": p.get("title", t), "revid": rev.get("revid", ""), "timestamp": rev.get("timestamp", ""),
                   "has_box": int(box is not None)}
            for f in FIELDS:
                row[f] = (box or {}).get(f, "")
            out.append(row)
        time.sleep(1)
    with open(SRC / "rankings_wikipedia.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print(len(out), "articles,", sum(r["has_box"] for r in out), "with a rankings box")


if __name__ == "__main__":
    main()
