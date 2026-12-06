"""
Fame proxy: English Wikipedia page views for each university over 12 months.

    python3 scripts/fetch_wikipedia.py

Resolves each university's article title (exact title with redirects, else the top search hit,
with a few manual overrides), then sums monthly user page views (all access methods) from the
Wikimedia REST API for November 2025 to October 2026. Writes data/sources/wikipedia_pageviews.csv.
"""
import csv
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "uk-university-ai-explorer/0.1 (open data visualisation project)"}
START, END = "2025110100", "2026103100"
OVERRIDE = {
    "The University of Law": "The University of Law",
    "The Open University": "Open University",
    "University of the Arts London": "University of the Arts London",
    "Royal Central School of Speech and Drama": "Royal Central School of Speech and Drama",
    "University College Birmingham": "University College Birmingham",
    "Hartpury University": "Hartpury University and Hartpury College",
    "Leeds Conservatoire": "Leeds Conservatoire",
    "Scotland's Rural College": "Scotland's Rural College",
    "City St George's, University of London": "City St George's, University of London",
    "St George's, University of London": "St George's, University of London",
    "Writtle University College": "Writtle University College",
    "University of the Highlands and Islands": "University of the Highlands and Islands",
    "Queen Margaret University": "Queen Margaret University",
    "St Mary's University, Twickenham": "St Mary's University, Twickenham",
}


def get(url, tries=6):
    """GET JSON politely: on 429 wait for the server's Retry-After (or back off) and try again."""
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            return json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == tries - 1:
                raise
            wait = int(e.headers.get("retry-after") or 10 * (i + 1))
            print(f"  rate limited, waiting {wait}s")
            time.sleep(wait + 1)


def resolve_batch(names):
    """Exact titles (following redirects) for up to 50 names in one request."""
    titles = [OVERRIDE.get(n, n) for n in names]
    q = get("https://en.wikipedia.org/w/api.php?action=query&format=json&redirects=1&titles=" + urllib.parse.quote("|".join(titles)))
    norm = {x["from"]: x["to"] for x in q["query"].get("normalized", [])}
    redir = {x["from"]: x["to"] for x in q["query"].get("redirects", [])}
    found = {p["title"] for p in q["query"]["pages"].values() if "missing" not in p}
    out = {}
    for n, t in zip(names, titles):
        t2 = redir.get(norm.get(t, t), norm.get(t, t))
        out[n] = t2 if t2 in found else None
    return out


def resolve(name):
    t = OVERRIDE.get(name, name)
    q = get("https://en.wikipedia.org/w/api.php?action=query&format=json&redirects=1&titles=" + urllib.parse.quote(t))
    pages = q["query"]["pages"]
    page = next(iter(pages.values()))
    if "missing" not in page:
        return page["title"]
    q = get("https://en.wikipedia.org/w/api.php?action=query&format=json&list=search&srlimit=1&srsearch=" + urllib.parse.quote(name + " university"))
    hits = q["query"]["search"]
    return hits[0]["title"] if hits else None


def views(title):
    t = urllib.parse.quote(title.replace(" ", "_"), safe="")
    d = get(f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{t}/monthly/{START}/{END}")
    return sum(i["views"] for i in d.get("items", []))


rows = list(csv.DictReader(open(ROOT / "data" / "universities.csv")))
titles = {}
for i in range(0, len(rows), 50):
    titles.update(resolve_batch([r["name"] for r in rows[i:i + 50]]))
    time.sleep(2)
out = []
for r in rows:
    try:
        title = titles.get(r["name"]) or resolve(r["name"])
        v = views(title) if title else ""
    except Exception as e:  # keep going; a missing value is imputed later
        title, v = None, ""
        print("failed", r["name"], e)
    out.append(dict(ukprn=r["ukprn"], name=r["name"], wikipedia_title=title or "", views_12m=v))
    print(f'{v:>9} {r["name"]} -> {title}')
    time.sleep(1.0)
with open(ROOT / "data" / "sources" / "wikipedia_pageviews.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]))
    w.writeheader(); w.writerows(out)
