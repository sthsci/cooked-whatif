"""
"Make your university #1", EU edition: the smallest change to a real league table's recipe that puts a university top.

Same method and solver as the UK edition (../../universities/scripts/number_one.py), on the EU measures:
1. Rebuild each table (THE World University Rankings 2027, ARWU 2025, Leiden Ranking Open Edition 2026) as a recipe:
   non-negative weights, none above 50%, on our nearest equivalents of what the table says it measures
   (TABLE_PROXIES), fitted to the table's order of the EU universities it ranks (measures centred on those).
2. For each university and table, find the weights closest to the recipe under which it comes first, escalating
   from re-weighting the table's own measures, to any measure, to a peer group (a country, region, alliance, size
   band, profile...), to anything goes.

Measures are z-scored across the 766 universities and capped at 4 standard deviations, so one extreme value
(a doctoral school's doctorates per graduate, say) cannot carry a ranking alone. A missing value counts as average.

    python3 scripts/number_one.py      # writes number-one-data.js
"""
import csv
import importlib.util
import json
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
UK_SCRIPT = ROOT.parent / "universities" / "scripts" / "number_one.py"
Z_CAP = 4.0

# key, dims field, transform, sign, label, word for the ranking's name, kind
MEASURES = [
    ("fame", "fame", "log", 1, "Global profile", "Global Profile", "standard"),
    ("pubs", "pubs", "log", 1, "Research volume", "Research Power", "standard"),
    ("top10", "top10", None, 1, "Highly cited papers", "Citation Impact", "standard"),
    ("intl_copub", "intl_copub", None, 1, "International co-authorship", "Global Reach", "standard"),
    ("industry_copub", "industry_copub", None, 1, "Industry co-authorship", "Industry Links", "standard"),
    ("eu_projects", "eu_projects", "log1p", 1, "EU research projects", "European Research", "standard"),
    ("phd_rate", "phd_rate", None, 1, "Doctorates", "Scholarship", "standard"),
    ("foreign", "foreign", None, 1, "International graduates", "International Outlook", "standard"),
    ("staff", "student_staff", "log", -1, "Staff per student", "Teaching Intensity", "standard"),
    ("erasmus", "erasmus_out", None, 1, "Erasmus exchange", "Mobility", "creative"),
    ("low_ai", "ai", None, -1, "Low AI exposure", "Low AI Exposure", "creative"),
    ("hands_on", "physical", None, 1, "Hands-on work", "Hands-On Learning", "creative"),
    ("small", "grads", "log", -1, "Small and personal", "Intimacy", "creative"),
    ("big", "grads", "log", 1, "Scale", "Scale", "creative"),
    ("breadth", "breadth", None, 1, "Field breadth", "Breadth", "creative"),
    ("focus", "breadth", None, -1, "Specialist focus", "Focus", "creative"),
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
    ("leiden", "rank_leiden", "CWTS Leiden Ranking Open Edition 2026", "Leiden", "eu"),
]
TABLE_PROXIES = {
    # teaching (reputation, staff per student, doctorates), research environment and quality, international outlook, industry
    "the": ["fame", "pubs", "top10", "intl_copub", "industry_copub", "eu_projects", "phd_rate", "foreign", "staff"],
    # prizes and highly cited researchers (profile), papers, highly cited papers
    "arwu": ["fame", "pubs", "top10"],
    # number of highly cited papers, plus the collaboration indicators Leiden also publishes
    "leiden": ["pubs", "top10", "intl_copub", "industry_copub"],
}
REGION_NAME = {"N": "Northern Europe", "W": "Western Europe", "S": "Southern Europe", "E": "Central and Eastern Europe"}

# the solver is the UK edition's, run on these measures and tables
_spec = importlib.util.spec_from_file_location("uk_number_one", UK_SCRIPT)
uk = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(uk)
uk.MEASURES, uk.TABLES, uk.TABLE_PROXIES = MEASURES, TABLES, TABLE_PROXIES
CAP, MARGIN, LEVELS = uk.CAP, uk.MARGIN, uk.LEVELS


def load():
    blob = json.loads(re.sub(r"^window\.UNIS = |;\s*$", "", (ROOT / "data.js").read_text(encoding="utf-8")))
    U = blob["universities"]
    Z, missing = [], []
    for key, field, tr, sign, *_ in MEASURES:
        col = np.array([np.nan if u["dims"].get(field) is None else float(u["dims"][field]) for u in U])
        if tr == "log":
            col = np.where(col > 0, np.log(np.where(col > 0, col, 1)), np.nan)
        elif tr == "log1p":
            col = np.log1p(col)
        elif tr == "balance":
            col = -np.abs(col - 50)
        z = np.clip(sign * (col - np.nanmean(col)) / np.nanstd(col), -Z_CAP, Z_CAP)
        missing.append(np.isnan(z))
        Z.append(np.where(np.isnan(z), 0.0, z))  # missing counts as average
    return blob, U, np.array(Z).T, np.array(missing).T


def where(country_name):
    return "in the " + country_name if country_name in ("Netherlands",) else "in " + country_name


def groups(U):
    """Peer groups a league table might plausibly report: country, region, alliance, size, profile, age and pairs."""
    n = len(U)
    d = lambda k: np.array([np.nan if u["dims"].get(k) is None else u["dims"][k] for u in U], float)
    grads, stem, health, arts, bus, nf, founded = d("grads"), d("stem"), d("health"), d("arts_hums"), d("business"), d("n_fields"), d("founded")
    lo, hi = np.quantile(grads, [1 / 3, 2 / 3])
    alliances = [set(a for a in u["alliance"].split(";") if a) for u in U]
    facets = {
        "country": {where(c): [i for i in range(n) if U[i]["country_name"] == c] for c in sorted({u["country_name"] for u in U})},
        "region": {"in " + REGION_NAME[r]: [i for i in range(n) if U[i]["dims"]["region"] == r] for r in REGION_NAME},
        "mission": {"in a European Universities alliance": [i for i in range(n) if alliances[i]],
                    "outside the European Universities alliances": [i for i in range(n) if not alliances[i]]},
        "alliance": {f"in the {a} alliance": [i for i in range(n) if a in alliances[i]] for a in sorted(set().union(*alliances))},
        "size": {"among small universities": [i for i in range(n) if grads[i] < lo],
                 "among mid-sized universities": [i for i in range(n) if lo <= grads[i] < hi],
                 "among large universities": [i for i in range(n) if grads[i] >= hi]},
        "profile": {"among specialist institutions": [i for i in range(n) if nf[i] <= 3],
                    "among multi-field universities": [i for i in range(n) if nf[i] > 3],
                    "among STEM-led universities": [i for i in range(n) if stem[i] >= 50],
                    "among arts-led universities": [i for i in range(n) if arts[i] >= 40],
                    "among health-led universities": [i for i in range(n) if health[i] >= 40],
                    "among business-led universities": [i for i in range(n) if bus[i] >= 40],
                    "among universities of applied sciences": [i for i in range(n) if U[i]["category"] == "University of applied sciences"]},
        "age": {"among universities founded before 1800": [i for i in range(n) if founded[i] < 1800],
                "among universities founded since 1970": [i for i in range(n) if founded[i] >= 1970]},
    }
    out = {}
    for f, g in facets.items():
        out.update(g)
    place = {**facets["country"], **facets["region"]}
    for pname, pm in place.items():  # pairs: a place and a kind of university
        for f in ("mission", "size", "profile", "age"):
            for name, members in facets[f].items():
                both = sorted(set(pm) & set(members))
                label = (f"{name} {pname}" if name.startswith("among") else
                         f"among alliance universities {pname}" if name == "in a European Universities alliance" else f"{pname}, {name}")
                out[label] = both
    out = {k: v for k, v in out.items() if 5 <= len(v) < n}
    return dict(sorted(out.items(), key=lambda kv: -len(kv[1])))


def published(U):
    """The positions as each table prints them ('=45', '201–250', '1501+'), for the page to show."""
    with open(ROOT / "data" / "universities.csv", encoding="utf-8") as f:
        rows = {r["id"]: r for r in csv.DictReader(f)}
    return {key: [rows[u["id"]].get(field, "") or None for u in U] for key, field in (("the", "rank_the"), ("arwu", "rank_arwu"))}


def main():
    blob_in, U, Z, missing = load()
    n, k = Z.shape
    recipes = uk.reconstruct(U, Z)
    for t in TABLES:
        r = recipes[t[0]]
        top = sorted(((r["w"][j], MEASURES[j][4]) for j in range(k) if r["w"][j] > 0.02), reverse=True)
        print(f"{t[3]:7} rho={r['rho']:.2f} n={r['n']:3}  " + ", ".join(f"{lab} {w:.0%}" for w, lab in top), flush=True)
    G = groups(U)
    print(len(G), "peer groups", flush=True)
    sols = uk.solve(U, Z, recipes, G)
    used = sorted(G, key=lambda g: (-len(G[g]), g))
    gid = {g: j for j, g in enumerate(used)}

    def phrase(g):
        if g.startswith("bespoke:"):
            m = MEASURES[int(g.split(":")[1])]
            return f"among universities with less {m[4].lower()} than this one"
        return g

    printed = published(U)
    blob = dict(
        built="2026-12-08", edition="eu", cap=CAP, margin=MARGIN, z_cap=Z_CAP, levels=LEVELS,
        measures=[dict(key=m[0], label=m[4], word=m[5], kind=m[6]) for m in MEASURES],
        unis=[dict(id=u["id"], name=u["name"], short=u["short"], country=u["country_name"],
                   **({"local": u["local"]} if u["local"] and u["local"] != u["name"] else {})) for u in U],
        z=[[round(float(x), 3) for x in row] for row in Z],
        missing=[[j for j in range(k) if missing[i, j]] for i in range(n)],
        groups=[dict(name=phrase(g), members=G[g]) for g in used],
        tables=[dict(key=t[0], label=t[2], short=t[3], scope=t[4], rho=round(recipes[t[0]]["rho"], 3), n=recipes[t[0]]["n"],
                     own=[j for j in range(k) if recipes[t[0]]["own"][j]],
                     w=[round(float(x), 4) for x in recipes[t[0]]["w"]],
                     ranks=[None if np.isnan(x) else round(float(x), 1) for x in recipes[t[0]]["ranks"]],
                     printed=[x.replace("-", "–") if x else None for x in printed[t[0]]] if t[0] in printed else None) for t in TABLES],
        solutions=[{t: dict(level=s[t]["level"], field=None if s[t]["field"] is None else gid[s[t]["field"]],
                            w=[[j, round(float(x), 4)] for j, x in enumerate(s[t]["w"]) if x > 0], moved=round(s[t]["moved"], 4))
                    for t in s} for s in sols],
    )
    (ROOT / "number-one-data.js").write_text("window.NUMBER_ONE_EU = " + json.dumps(blob, separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8")
    best = []
    for i, s in enumerate(sols):
        key = min(s, key=lambda t: (s[t]["level"], -len(G[s[t]["field"]]) if s[t]["field"] else -n, s[t]["moved"]))
        best.append((s[key]["level"], key, s[key]["moved"], s[key]["field"]))
    lv = np.bincount([b[0] for b in best], minlength=4)
    print("best level per university:", dict(zip(LEVELS, lv.tolist())))
    print("groups used:", len(used), "| bespoke fields:", sum(1 for g in used if g.startswith("bespoke")))
    for nm in ["Sorbonne", "LMU Munich", "KU Leuven", "Bologna", "TU Delft", "Copenhagen", "Charité", "Unicusano", "Tartu", "Porto"]:
        hits = [j for j, u in enumerate(U) if u["short"] == nm]
        if not hits:
            continue
        i = hits[0]
        lvl, key, moved, g = best[i]
        w = sols[i][key]["w"]
        top = ", ".join(f"{MEASURES[j][4]} {w[j]:.0%}" for j in np.argsort(-w)[:3] if w[j] > 0.01)
        print(f"  {nm:12} {LEVELS[lvl]:16} via {key:7} moved {moved:5.0%}  field: {phrase(g) if g else 'all EU'}  | {top}")


if __name__ == "__main__":
    main()
