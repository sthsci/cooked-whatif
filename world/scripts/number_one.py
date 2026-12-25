"""
"Make your university #1", world edition: the smallest change to a real league table's recipe that puts a university
top among all 3,424 universities of the regional editions (the World #1 pool, data/world.csv).

Same method and solver as the UK, EU and US editions (../../universities/scripts/number_one.py):
1. Rebuild each table (THE World University Rankings 2027, ARWU 2025, Leiden Ranking Open Edition 2026) as a recipe:
   non-negative weights, none above 50%, on our nearest equivalents of what the table says it measures
   (TABLE_PROXIES), fitted to the table's order of the universities here that it ranks (measures centred on those).
   Only measures that every region shares can be used: global profile, research volume and highly cited share.
2. For each university and table, find the weights closest to the recipe under which it comes first, escalating
   from re-weighting the table's own measures, to any measure, to a peer group (a region, country, continent,
   profile or age group, or a pair of these), to anything goes.

THE and ARWU positions are their world positions, the same editions for every region: the UK's come from the THE 2027
and ARWU 2025 lists (data/sources/*_uk.csv), matched by name, as the other regions' were. Leiden publishes no single
ranking, so its position is by number of highly cited papers among the universities here, as in the other editions.

Measures are z-scored across all 3,424 universities and capped at 4 standard deviations; a missing value counts as
average (the UK edition has no business share; 22 universities have no research figures).

    python3 -I scripts/number_one.py      # writes number-one-data.js (about four minutes on 12 cores)
"""
import csv
import importlib.util
import json
import os
import re
import time
import unicodedata
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
TOP = ROOT.parent
UK_SCRIPT = TOP / "universities" / "scripts" / "number_one.py"
Z_CAP = 4.0
EDDIR = {"uk": "universities", "eu": "eu", "us": "us", "ca": "canada", "anz": "anz", "ea": "east-asia", "ch": "switzerland", "jp": "japan", "sa": "south-asia", "me": "middle-east"}
REGION = {"uk": "the UK", "eu": "the EU", "us": "the US", "ca": "Canada", "anz": "Australia and New Zealand",
          "ea": "East Asia", "sa": "South and Southeast Asia", "me": "the Middle East", "ch": "Switzerland", "jp": "Japan"}
THE_COUNTRIES = {"Netherlands", "United States", "United Kingdom", "United Arab Emirates", "Philippines"}

# key, dims field, transform, sign, label, word for the ranking's name, kind
MEASURES = [
    ("fame", "fame", "log", 1, "Global profile", "Global Profile", "standard"),
    ("pubs", "pubs", "log", 1, "Research volume", "Research Power", "standard"),
    ("top10", "top10", None, 1, "Highly cited papers", "Citation Impact", "standard"),
    ("low_ai", "ai", None, -1, "Low AI exposure", "Low AI Exposure", "creative"),
    ("hands_on", "physical", None, 1, "Hands-on work", "Hands-On Learning", "creative"),
    ("balance", "women", "balance", 1, "Gender balance", "Balance", "creative"),
    ("stem", "stem", None, 1, "STEM share", "STEM", "creative"),
    ("arts", "arts_hums", None, 1, "Arts & humanities share", "Culture", "creative"),
    ("health", "health", None, 1, "Health share", "Health", "creative"),
    ("business", "business", None, 1, "Business & law share", "Enterprise", "creative"),
    ("heritage", "age", "log", 1, "Age", "Heritage", "creative"),
    ("young", "age", "log", -1, "Youth", "Young Ambition", "creative"),
]
TABLES = [  # key, dims field, label, short label, scope
    ("the", "rank_the", "THE World University Rankings 2027", "THE", "world"),
    ("arwu", "rank_arwu", "ARWU 2025", "ARWU", "world"),
    ("leiden", "rank_leiden", "CWTS Leiden Ranking Open Edition 2026", "Leiden", "pool"),
]
TABLE_PROXIES = {
    # reputation, research environment and quality: the only parts of THE's recipe every region has a measure for
    "the": ["fame", "pubs", "top10"],
    # prizes and highly cited researchers (profile), papers, highly cited papers
    "arwu": ["fame", "pubs", "top10"],
    # number of highly cited papers
    "leiden": ["pubs", "top10"],
}
# the UK edition's names where they differ from the THE 2027 and ARWU 2025 lists (renamed or abbreviated there)
UK_ALIAS = {
    "Anglia Ruskin University": "Anglia Ruskin University (ARU)",
    "London School of Economics": "London School of Economics and Political Science",
    "Scotland's Rural College": "SRUC (Scotland's Rural College)",
    "University of Central Lancashire": "University of Lancashire",
    "University of the West of England": "UWE Bristol (University of the West of England)",
    "University College London": "UCL",
    "Solent University": "Solent University, Southampton",
    "University of Bolton": "University of Greater Manchester",
    "Bishop Grosseteste University": "Lincoln Bishop University",
    "University College of Estate Management": "University of the Built Environment",
    "University of St Mark and St John": "Plymouth Marjon University",
    "Buckinghamshire New University": "Bucks New University",
    "Brunel University London": "Brunel University of London",
}

_spec = importlib.util.spec_from_file_location("uk_number_one", UK_SCRIPT)
uk = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(uk)
uk.MEASURES, uk.TABLES, uk.TABLE_PROXIES = MEASURES, TABLES, TABLE_PROXIES
CAP, MARGIN, LEVELS = uk.CAP, uk.MARGIN, uk.LEVELS


def norm(s):
    s = s.replace("’", "").replace("'", "").replace("\xa0", " ").replace("&", " and ")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", re.sub(r"^the ", "", s)).split())


def rank_value(r):
    """'=45' -> 45; '201-250' -> 225.5; '2001+' -> 2301.15 (rough), as in the regional editions; '' -> None."""
    r = (r or "").replace("=", "").replace("–", "-").strip()
    if not r or r.lower().startswith("rep"):
        return None
    if r.endswith("+"):
        return float(r[:-1]) * 1.15
    if "-" in r:
        a, b = r.split("-")[:2]
        return (float(a) + float(b)) / 2
    return float(r)


def edition(ed):
    """The edition's own table of universities. Switzerland and Japan are regions of the world pool with no
    edition page of their own, so they have no data.js and contribute nothing extra here."""
    f = TOP / EDDIR[ed] / "data.js"
    if not f.exists():
        return {}
    t = f.read_text(encoding="utf-8")
    return {u["id"]: u for u in json.loads(t[t.index("{"): t.rindex("}") + 1])["universities"]}


def printed_ranks(ed, ids):
    """The positions as THE and ARWU print them ('=45', '201–250'), by the edition's own id."""
    if ed == "uk":
        the = {norm(r["name"]): r["rank"] for r in csv.DictReader(open(ROOT / "data" / "sources" / "the_wur_2027_uk.csv", encoding="utf-8"))}
        arwu = {norm(r["name"]): r["rank"] for r in csv.DictReader(open(ROOT / "data" / "sources" / "arwu_2025_uk.csv", encoding="utf-8"))}
        look = lambda table, name: table.get(norm(UK_ALIAS.get(name, name))) or table.get(norm(name))  # the alias, else the name
        return {i: (look(the, name), look(arwu, name)) for i, name in ids.items()}
    f = TOP / EDDIR[ed] / "data" / "universities.csv"
    if not f.exists():
        return {i: (None, None) for i in ids}
    rows = {r["id"]: r for r in csv.DictReader(open(f, encoding="utf-8"))}
    return {i: ((rows[i].get("rank_the") or None) if i in rows else None, (rows[i].get("rank_arwu") or None) if i in rows else None) for i in ids}


def where(country):
    return ("in the " if country in THE_COUNTRIES else "in ") + country


def load():
    W = list(csv.DictReader(open(ROOT / "data" / "world.csv", encoding="utf-8")))
    num = lambda x: float(x) if x not in ("", None, "nan") else None
    eds = {ed: edition(ed) for ed in EDDIR}
    printed = {}
    for ed in EDDIR:
        ids = {r["src_id"]: r["name"] for r in W if r["ed"] == ed}
        printed.update({(ed, k): v for k, v in printed_ranks(ed, ids).items()})
    U = []
    for r in W:
        src = eds[r["ed"]].get(r["src_id"], {"dims": {}})
        the, arwu = printed[(r["ed"], r["src_id"])]
        lp, lpp = num(r["leiden_p"]), num(r["leiden_pp10"])
        dims = dict(fame=num(r["fame"]), pubs=num(r["pubs"]), top10=num(r["top10"]), ai=num(r["ai"]), physical=num(r["physical"]),
                    women=num(r["women"]), stem=num(r["stem"]), arts_hums=num(r["arts_hums"]), health=num(r["health"]),
                    business=src["dims"].get("business"), age=num(r["age"]), founded=num(r["founded"]),
                    rank_the=rank_value(the), rank_arwu=rank_value(arwu), leiden_top10=lp * lpp / 100 if lp and lpp is not None else None)
        U.append(dict(id=r["id"], ed=r["ed"], name=r["name"], short=r["short"], country=r["country"], where=r["where"],
                      the=the, arwu=arwu, dims=dims))
    # Leiden: position by number of highly cited papers among the universities here
    lt = np.array([np.nan if u["dims"]["leiden_top10"] is None else u["dims"]["leiden_top10"] for u in U])
    ok = ~np.isnan(lt)
    order = np.argsort(-lt[ok], kind="stable")
    pos = np.empty(ok.sum())
    pos[order] = np.arange(1, ok.sum() + 1)
    for i, p in zip(np.where(ok)[0], pos):
        U[i]["dims"]["rank_leiden"] = float(p)
    Z, missing = [], []
    for key, field, tr, sign, *_ in MEASURES:
        col = np.array([np.nan if u["dims"].get(field) is None else float(u["dims"][field]) for u in U])
        if tr == "log":
            col = np.where(col > 0, np.log(np.where(col > 0, col, 1)), np.nan)
        elif tr == "balance":
            col = -np.abs(col - 50)
        z = np.clip(sign * (col - np.nanmean(col)) / np.nanstd(col), -Z_CAP, Z_CAP)
        missing.append(np.isnan(z))
        Z.append(np.where(np.isnan(z), 0.0, z))  # missing counts as average
    return U, np.array(Z).T, np.array(missing).T


def groups(U):
    """Peer groups a league table might plausibly report: region, country, continent, state or province, profile, age,
    research standing, and pairs of a place with one of the others."""
    n = len(U)
    d = lambda k: np.array([np.nan if u["dims"].get(k) is None else u["dims"][k] for u in U], float)
    stem, health, arts, bus, founded = d("stem"), d("health"), d("arts_hums"), d("business"), d("founded")
    leiden = [u["dims"].get("leiden_top10") is not None for u in U]
    asia = lambda u: u["ed"] in ("ea", "sa") or (u["ed"] == "me" and u["country"] != "Egypt")
    facets = {
        "region": {"in " + REGION[e]: [i for i in range(n) if U[i]["ed"] == e] for e in EDDIR},
        "continent": {"in Europe": [i for i in range(n) if U[i]["ed"] in ("uk", "eu")],
                      "in North America": [i for i in range(n) if U[i]["ed"] in ("us", "ca")],
                      "in Asia": [i for i in range(n) if asia(U[i])],
                      "outside Europe and North America": [i for i in range(n) if U[i]["ed"] not in ("uk", "eu", "us", "ca")]},
        "country": {where(c): [i for i in range(n) if U[i]["country"] == c] for c in sorted({u["country"] for u in U})},
        # states, provinces and nations (England, California, Ontario, Tamil Nadu, Beijing...); the same as a country where
        # the edition gives only the country, and then dropped as a duplicate below
        "state": {"in " + w: [i for i in range(n) if U[i]["where"] == w] for w in sorted({u["where"] for u in U if u["where"]})},
        "profile": {"among STEM-led universities": [i for i in range(n) if stem[i] >= 50],
                    "among arts-led universities": [i for i in range(n) if arts[i] >= 40],
                    "among health-led universities": [i for i in range(n) if health[i] >= 40],
                    "among business-led universities": [i for i in range(n) if bus[i] >= 40]},
        "age": {"among universities founded before 1800": [i for i in range(n) if founded[i] < 1800],
                "among universities founded since 1970": [i for i in range(n) if founded[i] >= 1970],
                "among universities founded since 2000": [i for i in range(n) if founded[i] >= 2000]},
        "research": {"among universities in the Leiden Ranking": [i for i in range(n) if leiden[i]],
                     "among universities outside the Leiden Ranking": [i for i in range(n) if not leiden[i]]},
    }
    out = {}
    for g in facets.values():
        out.update(g)
    place = {**facets["region"], **facets["continent"], **facets["country"], **facets["state"]}
    for pname, pm in place.items():  # pairs: a place and a kind of university
        for f in ("profile", "age", "research"):
            for name, members in facets[f].items():
                out[f"{name} {pname}"] = sorted(set(pm) & set(members))
    seen, uniq = set(), {}
    for k, v in out.items():  # the same members under two names (the US and the United States): keep the first
        key = tuple(sorted(v))
        if 5 <= len(v) < n and key not in seen:
            seen.add(key)
            uniq[k] = sorted(v)
    return dict(sorted(uniq.items(), key=lambda kv: -len(kv[1])))


# ---- solving, in parallel: the shared solver's escalation, one university at a time
_Z = _R = _G = None


def _init(Z, recipes, G):
    global _Z, _R, _G
    _Z, _R, _G = Z, recipes, G


def _solve_one(i):
    Z, recipes, G = _Z, _R, _G
    n, k = Z.shape
    every = np.ones(k, bool)
    everyone = list(range(n))
    mine = [g for g in G if i in G[g]]  # largest first (G is sorted by size)
    per, bespoke = {}, None
    for key, *_ in TABLES:
        base = recipes[key]["w"]
        sol = None
        for level, allowed in ((0, recipes[key]["own"]), (1, every)):
            w = uk.nudge(Z, i, everyone, base, allowed, CAP)
            if w is not None:
                sol = (level, None, w)
                break
        if sol is None:
            for g in mine:
                w = uk.nudge(Z, i, G[g], base, every, CAP)
                if w is not None:
                    sol = (2, g, w)
                    break
        if sol is None:
            for g in [None] + mine:
                w = uk.nudge(Z, i, everyone if g is None else G[g], base, every, 1.0)
                if w is not None:
                    sol = (3, g, w)
                    break
        if sol is None:  # a field picked to suit: everyone it beats on its strongest measure
            best = max(range(k), key=lambda m: (Z[:, m] < Z[i, m] - MARGIN).sum())
            field = [j for j in everyone if Z[j, best] < Z[i, best] - MARGIN] + [i]
            w = np.zeros(k)
            w[best] = 1
            name = f"bespoke:{best}:{i}"  # one per university, so no two share (and overwrite) a field
            bespoke = (name, sorted(field))
            sol = (3, name, w)
        level, g, w = sol
        per[key] = dict(level=level, field=g, w=w, moved=float(np.abs(w - base).sum() / 2))
    return per, bespoke


def main():
    t0 = time.time()
    U, Z, missing = load()
    n, k = Z.shape
    recipes = uk.reconstruct(U, Z)
    for t in TABLES:
        r = recipes[t[0]]
        top = sorted(((r["w"][j], MEASURES[j][4]) for j in range(k) if r["w"][j] > 0.02), reverse=True)
        print(f"{t[3]:7} rho={r['rho']:.2f} n={r['n']:4}  " + ", ".join(f"{lab} {w:.0%}" for w, lab in top), flush=True)
    G = groups(U)
    print(len(G), "peer groups", flush=True)
    with Pool(min(4, os.cpu_count()), initializer=_init, initargs=(Z, recipes, G)) as pool:
        res = pool.map(_solve_one, range(n), chunksize=8)
    sols = [r[0] for r in res]
    for r in res:
        if r[1]:
            G[r[1][0]] = r[1][1]
    print(f"solved in {time.time() - t0:.0f} s", flush=True)
    used = sorted({s[t]["field"] for s in sols for t in s if s[t]["field"] is not None} | set(), key=lambda g: (-len(G[g]), g))
    gid = {g: j for j, g in enumerate(used)}

    def phrase(g):
        if g.startswith("bespoke:"):  # lower-case the measure's name but keep acronyms: "among universities it beats on STEM share"
            label = re.sub(r"\b[A-Z][a-z]+\b", lambda w: w.group(0).lower(), MEASURES[int(g.split(":")[1])][4])
            return f"among universities it beats on {label}"
        return g

    printed = {"the": [u["the"] for u in U], "arwu": [u["arwu"] for u in U]}
    blob = dict(
        built="2026-12-09", edition="world", cap=CAP, margin=MARGIN, z_cap=Z_CAP, levels=LEVELS,
        measures=[dict(key=m[0], label=m[4], word=m[5], kind=m[6]) for m in MEASURES],
        unis=[dict(id=u["id"], ed=u["ed"], name=u["name"], short=u["short"], country=u["country"]) for u in U],
        z=[[round(float(x), 3) for x in row] for row in Z],
        missing=[[j for j in range(k) if missing[i, j]] for i in range(n)],
        # a field picked to suit is everyone the university beats on one measure: sent as [measure, university] and
        # expanded by the page, which keeps the file small
        groups=[dict(name=phrase(g), rule=[int(g.split(":")[1]), int(g.split(":")[2])]) if g.startswith("bespoke:")
                else dict(name=phrase(g), members=G[g]) for g in used],
        tables=[dict(key=t[0], label=t[2], short=t[3], scope=t[4], rho=round(recipes[t[0]]["rho"], 3), n=recipes[t[0]]["n"],
                     own=[j for j in range(k) if recipes[t[0]]["own"][j]],
                     w=[round(float(x), 4) for x in recipes[t[0]]["w"]],
                     ranks=[None if np.isnan(x) else round(float(x), 1) for x in recipes[t[0]]["ranks"]],
                     printed=[x.replace("-", "–") if x else None for x in printed[t[0]]] if t[0] in printed else None) for t in TABLES],
        solutions=[{t: dict(level=s[t]["level"], field=None if s[t]["field"] is None else gid[s[t]["field"]],
                            w=[[j, round(float(x), 4)] for j, x in enumerate(s[t]["w"]) if x > 0], moved=round(s[t]["moved"], 4))
                    for t in s} for s in sols],
    )
    (ROOT / "number-one-data.js").write_text("window.NUMBER_ONE_WORLD = " + json.dumps(blob, separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8")
    best = []
    for i, s in enumerate(sols):
        key = min(s, key=lambda t: (s[t]["level"], -len(G[s[t]["field"]]) if s[t]["field"] else -n, s[t]["moved"]))
        best.append((s[key]["level"], key, s[key]["moved"], s[key]["field"]))
    lv = np.bincount([b[0] for b in best], minlength=4)
    print("best level per university:", dict(zip(LEVELS, lv.tolist())))
    print("groups used:", len(used), "| bespoke fields:", sum(1 for g in used if g.startswith("bespoke")))
    for nm in ["Oxford", "Harvard", "Tsinghua", "Peking", "Toronto", "Melbourne", "NUS", "IIT Bombay", "Tehran", "Bath", "Bologna", "Purdue", "KAIST"]:
        hits = [j for j, u in enumerate(U) if u["short"] == nm]
        if not hits:
            continue
        i = hits[0]
        lvl, key, moved, g = best[i]
        w = sols[i][key]["w"]
        top = ", ".join(f"{MEASURES[j][4]} {w[j]:.0%}" for j in np.argsort(-w)[:3] if w[j] > 0.01)
        print(f"  {nm:12} {LEVELS[lvl]:16} via {key:7} moved {moved:5.0%}  field: {phrase(g) if g else 'everyone'}  | {top}")


if __name__ == "__main__":
    main()
