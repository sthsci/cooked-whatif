"""What a university can reach: railway stations near it, airport passengers within 100 km, and conferences held in its city.

    python3 -I world/scripts/fetch_reach.py stations     # Wikidata, one request per country
    python3 -I world/scripts/fetch_reach.py airports     # Wikidata, one request
    python3 -I world/scripts/fetch_reach.py conferences  # Crossref, about 90 requests
    python3 -I world/scripts/fetch_reach.py derive       # turns all three into world/data/sources/reach/*.csv

Open data, no key and no account: Wikidata's query service and Crossref's public API. Each run waits between requests and
saves as it goes, so it can be stopped and started again. The large raw answers stay in .claude/work/prox/ (git-ignored);
only the small derived files are published.
"""
import csv
import json
import math
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / ".claude" / "work" / "prox"
OUT = ROOT / "world" / "data" / "sources" / "reach"
WD = "https://query.wikidata.org/sparql"
UA_WD = {"User-Agent": "university-charts/1.0 (static site build)", "Accept": "application/sparql-results+json"}
UA_CR = {"User-Agent": "cooked-whatif-site/1.0"}


def sparql(q, tries=5):
    for t in range(tries):
        try:
            r = urllib.request.urlopen(urllib.request.Request(WD, data=urllib.parse.urlencode({"query": q}).encode(), headers=UA_WD), timeout=120)
            return json.load(r)["results"]["bindings"]
        except Exception as e:
            print("retry", t, str(e)[:90], flush=True); time.sleep(10)
    return []


def point(s):
    """Wikidata writes a place as Point(lng lat); a few carry stray characters."""
    if not str(s).startswith("Point("): return None                          # a few entries have no place at all, only an internal address
    a = re.findall(r"-?\d+(?:\.\d+)?(?:[eE]-?\d+)?", s)
    if len(a) < 2: return None
    lat, lng = float(a[1]), float(a[0])
    return (lat, lng) if abs(lat) <= 90 and abs(lng) <= 180 else None


def km(a, b):
    p, q = math.radians(a[0]), math.radians(b[0])
    return 12742 * math.asin(math.sqrt(math.sin((p - q) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(math.radians(a[1] - b[1]) / 2) ** 2))


def stations():
    """Railway, metro and light-rail stations with coordinates, country by country."""
    CO = json.loads((WORK / "countries.json").read_text())
    P = WORK / "stations.json"; got = json.loads(P.read_text()) if P.exists() else {}
    Q = "SELECT ?s ?c WHERE { ?s wdt:P31/wdt:P279* wd:Q548662 ; wdt:P625 ?c ; wdt:P17 wd:%s . }"
    for code, qid in CO:
        if code in got: continue
        r = sparql(Q % qid); got[code] = [[b["s"]["value"].split("/")[-1], b["c"]["value"]] for b in r]
        print(code, len(got[code]), flush=True); P.write_text(json.dumps(got)); time.sleep(1.2)
    print("stations", sum(len(v) for v in got.values()))


def airports():
    """Airports with an IATA code, coordinates and a passenger count from 2022 or later."""
    q = ("SELECT ?a ?c ?iata ?p ?y WHERE { ?a wdt:P238 ?iata ; wdt:P625 ?c . "
         "?a p:P3872 [ps:P3872 ?p ; pq:P585 ?y] . FILTER(YEAR(?y) >= 2022 && MONTH(?y) = 1) }")
    best = {}
    for b in sparql(q):
        k = b["iata"]["value"]; y = int(b["y"]["value"][:4]); p = float(b["p"]["value"])
        if k not in best or y > best[k][2]: best[k] = [b["c"]["value"], p, y]
    (WORK / "airports.json").write_text(json.dumps(best)); print(len(best), "airports")


def conferences():
    """Conference proceedings 2016-2025 that carry the event's place."""
    out, cur, seen = [], "*", 0
    while True:
        u = ("https://api.crossref.org/works?filter=type:proceedings,has-event:true,from-event-start-date:2016-01-01,"
             "until-event-start-date:2025-12-31&select=DOI,event&rows=1000&cursor=" + urllib.parse.quote(cur))
        for t in range(5):
            try: m = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA_CR), timeout=90))["message"]; break
            except Exception as e: print("retry", str(e)[:80], flush=True); time.sleep(8)
        else: break
        items = m.get("items") or []
        for i in items:
            e = i.get("event") or {}; loc = e.get("location")
            if loc: out.append([loc, (e.get("start") or {}).get("date-parts", [[None]])[0][0], e.get("name", "")[:90]])
        seen += len(items); cur = m.get("next-cursor")
        if not items or not cur: break
        time.sleep(1)
    (WORK / "events.json").write_text(json.dumps(out)); print("conferences with a place", len(out), "of", seen)


fold = lambda s: unicodedata.normalize("NFKD", (s or "").lower()).encode("ascii", "ignore").decode().strip()


def derive():
    """Turns the three raw answers into one small file per university."""
    OUT.mkdir(parents=True, exist_ok=True)
    P = {r["id"]: r for r in csv.DictReader(open(ROOT / "world/data/places.csv", encoding="utf-8"))}
    W = {r["id"]: r for r in csv.DictReader(open(ROOT / "world/data/world.csv", encoding="utf-8"))}
    uni = [(i, (float(r["lat"]), float(r["lng"]))) for i, r in P.items() if r["lat"]]

    # stations: how many within 2 km and within 10 km. A grid of whole degrees keeps the comparison small.
    grid = {}
    for v in json.loads((WORK / "stations.json").read_text()).values():
        for _, c in v:
            p = point(c)
            if p: grid.setdefault((round(p[0]), round(p[1])), []).append(p)
    near2, near10 = {}, {}
    for i, p in uni:
        close = [q for dy in (-1, 0, 1) for dx in (-1, 0, 1) for q in grid.get((round(p[0]) + dy, round(p[1]) + dx), [])]
        d = [km(p, q) for q in close]
        near2[i] = sum(x <= 2 for x in d); near10[i] = sum(x <= 10 for x in d)

    # airports: passengers a year within 100 km, the busiest one named
    air = json.loads((WORK / "airports.json").read_text())
    AP = [(k, point(v[0]), v[1], v[2]) for k, v in air.items() if point(v[0])]
    pax, apname = {}, {}
    for i, p in uni:
        tot, best = 0, None
        for k, q, n, y in AP:
            if abs(q[0] - p[0]) > 1.2: continue
            if km(p, q) <= 100:
                tot += n
                if not best or n > best[1]: best = (k, n)
        pax[i] = round(tot); apname[i] = best[0] if best else ""

    # conferences: the place as Crossref prints it, matched to the town and country of our universities
    towns = {}
    for i, r in P.items():
        if r["lat"] and r["where"]: towns.setdefault((fold(r["where"]), fold(W[i]["country"])), []).append(i)
    alias = {"korea, republic of": "south korea", "republic of korea": "south korea", "russian federation": "russia", "viet nam": "vietnam",
             "iran, islamic republic of": "iran", "islamic republic of": "iran", "taiwan, province of china": "taiwan", "province of china": "taiwan",
             "united states of america": "united states", "uk": "united kingdom", "u.k.": "united kingdom", "usa": "united states", "u.s.a.": "united states",
             "p.r. china": "china", "pr china": "china", "peoples republic of china": "china", "people's republic of china": "china",
             "hong kong sar": "hong kong", "macau sar": "macau", "macao sar": "macau", "macao": "macau", "czech republic": "czechia", "ceska republika": "czechia",
             "turkiye": "turkey", "korea (south)": "south korea", "the netherlands": "netherlands",
             "republic of singapore": "singapore", "kingdom of saudi arabia": "saudi arabia", "uae": "united arab emirates"}
    # towns that conference listings may call by an older or another name. Only the ones that help are kept: see below.
    MAYBE = {"bangalore": "bengaluru", "bombay": "mumbai", "calcutta": "kolkata", "madras": "chennai", "peking": "beijing",
                  "saigon": "ho chi minh city", "canton": "guangzhou", "xian": "xi'an", "sian": "xi'an", "st petersburg": "saint petersburg",
                  "frankfurt": "frankfurt am main", "nuremberg": "nurnberg", "cologne": "koln", "munich": "munchen", "vienna": "wien",
                  "prague": "praha", "warsaw": "warszawa", "lisbon": "lisboa", "rome": "roma", "milan": "milano", "florence": "firenze",
                  "turin": "torino", "naples": "napoli", "venice": "venezia", "seville": "sevilla", "athens": "athina", "bucharest": "bucuresti",
                  "copenhagen": "kobenhavn", "gothenburg": "goteborg", "the hague": "'s-gravenhage", "wien": "vienna", "munchen": "munich",
                  "koln": "cologne", "praha": "prague", "roma": "rome", "milano": "milan", "firenze": "florence", "napoli": "naples",
                  "torino": "turin", "venezia": "venice", "sevilla": "seville", "lisboa": "lisbon", "warszawa": "warsaw", "bucuresti": "bucharest",
                  "athina": "athens", "kobenhavn": "copenhagen", "goteborg": "gothenburg", "nurnberg": "nuremberg"}
    # an alias is used only where the name it points at is one of our towns and the name it replaces is not: it can only help
    have = {t for t, _ in towns}
    town_alias = {a: b for a, b in MAYBE.items() if b in have and a not in have}
    # a town whose country sits inside China's listings
    in_china = {t for (t, c) in towns if c in ("hong kong", "macau")}
    count, years = {}, {}
    for loc, year, _ in json.loads((WORK / "events.json").read_text()):
        parts = [fold(x) for x in str(loc).split(",") if fold(x)]
        if len(parts) < 2: continue
        town, country = parts[0], alias.get(parts[-1], parts[-1])
        if len(parts) > 2 and alias.get(", ".join(parts[-2:])): country = alias[", ".join(parts[-2:])]
        town = re.sub(r"^(the )?city of |\s*\(.*\)$", "", town)
        town = town_alias.get(town, town)
        if country == "china" and town in in_china: country = "hong kong" if town == "hong kong" else "macau"
        key = (town, country)
        if key not in towns and town in in_china: key = (town, "hong kong")
        if key in towns:
            count[key] = count.get(key, 0) + 1
            if year: years.setdefault(key, []).append(year)
    with open(OUT / "reach.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["id", "stations_2km", "stations_10km", "air_pax_100km", "busiest_airport", "conferences_2016_2025"])
        for i, _ in uni:
            key = (fold(P[i]["where"]), fold(W[i]["country"]))
            w.writerow([i, near2[i], near10[i], pax[i], apname[i], count.get(key, 0)])
    print(f"{len(uni)} universities; {sum(1 for i, _ in uni if near2[i])} have a station within 2 km; "
          f"{sum(1 for i, _ in uni if pax[i])} an airport within 100 km; {sum(count.values()):,} conferences in {len(count):,} of {len(towns):,} towns")


if __name__ == "__main__":
    {"stations": stations, "airports": airports, "conferences": conferences, "derive": derive}[sys.argv[1]]()
