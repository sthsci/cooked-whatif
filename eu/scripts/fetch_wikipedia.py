"""
Fame proxy: Wikipedia page views for each institution over 12 months, English plus local languages.

    python3 scripts/fetch_wikipedia.py

Article titles come from Wikidata sitelinks (data/sources/wikidata.csv). An institution Wikidata
could not link by ROR is looked up by exact title (following redirects) on English Wikipedia and on
its local-language Wikipedia. Monthly user page views (all access methods) are summed from the
Wikimedia REST API for November 2025 to October 2026, across English and the country's languages
(eter.LANGS). Writes data/sources/wikipedia_pageviews.csv. Skips institutions already in the file.
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "sources" / "wikipedia_pageviews.csv"
UA = {"User-Agent": "eu-university-ai-explorer/0.1 (open data visualisation project)"}
START, END = "2025110100", "2026103100"


def get(url, tries=6):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            return json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return {}
            if e.code != 429 or i == tries - 1:
                raise
            wait = int(e.headers.get("retry-after") or 10 * (i + 1))
            print(f"  rate limited, waiting {wait}s", flush=True)
            time.sleep(wait + 1)
        except urllib.error.URLError:
            time.sleep(5 * (i + 1))
    return {}


def resolve(lang, name):
    if not name:
        return None
    q = get(f"https://{lang}.wikipedia.org/w/api.php?action=query&format=json&redirects=1&titles=" + urllib.parse.quote(name))
    pages = q.get("query", {}).get("pages", {})
    page = next(iter(pages.values()), {})
    return page.get("title") if page and "missing" not in page and "invalid" not in page else None


def views(lang, title):
    t = urllib.parse.quote(title.replace(" ", "_"), safe="")
    d = get(f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{lang}.wikipedia/all-access/user/{t}/monthly/{START}/{END}")
    return sum(i["views"] for i in d.get("items", []))


wd = {r["eter_id"]: r for r in csv.DictReader(open(ROOT / "data" / "sources" / "wikidata.csv"))}
rows = list(csv.DictReader(open(ROOT / "data" / "universities.csv")))
done = {r["eter_id"]: r for r in csv.DictReader(open(OUT))} if OUT.exists() else {}
fields = ["eter_id", "name", "titles", "views_en", "views_local", "views"]
with open(OUT, "a" if done else "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    if not done:
        w.writeheader()
    for r in rows:
        if r["id"] in done:
            continue
        link = wd.get(r["id"], {})
        langs = ["en"] + eter.LANGS[r["country"]]
        titles = {l: link.get(f"wiki_{l}") for l in langs if link.get(f"wiki_{l}")}
        if not titles:
            if t := resolve("en", r["name"]):
                titles["en"] = t
            for l in eter.LANGS[r["country"]][:1]:
                if t := resolve(l, r["local_name"]):
                    titles[l] = t
        v = {l: views(l, t) for l, t in titles.items()}
        en, local = v.get("en", 0), sum(x for l, x in v.items() if l != "en")
        w.writerow(dict(eter_id=r["id"], name=r["name"], titles=json.dumps(titles, ensure_ascii=False),
                        views_en=en if titles else "", views_local=local if titles else "", views=en + local if titles else ""))
        f.flush()
        print(f'{en + local:>9} {r["country"]} {r["name"]} {titles}', flush=True)
        time.sleep(0.3)
