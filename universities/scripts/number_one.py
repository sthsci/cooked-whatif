"""
"Make your university #1": for every university, the smallest change to a real league table's recipe that puts it top.

1. Reconstruct each league table (Complete University Guide, Guardian, Times, QS, THE, ARWU) as a recipe: non-negative
   weights on our nearest equivalents of the things the table says it measures (TABLE_PROXIES), fitted by
   non-negative least squares to the table's order of the UK universities it ranks (measures centred on those).
   The Guardian gets no research measure, ARWU only research and reputation, and so on. This is how each table behaves on our data, not its published method.
2. For each university and each table, find the weights closest to the table's recipe (fewest points of weight moved)
   under which the university comes first. If that is impossible, escalate:
     level 1  Tweak             re-weight the table's own measures, every UK university in the field
     level 2  Reframe           bring in any other measure (pay growth, low AI exposure, small size, gender balance...)
     level 3  Redraw the field  compare only with a peer group (a nation, region, size band, mission group...)
     level 4  Anything goes     single-measure rankings allowed, and if need be a field picked to suit
   No weight may exceed 50% at levels 1-3, so every recipe mixes at least two measures.

    python3 scripts/number_one.py      # writes number-one-data.js
"""
import json
import re
from pathlib import Path

import numpy as np
from scipy.optimize import linprog, minimize, nnls
from scipy.stats import norm, rankdata, spearmanr

ROOT = Path(__file__).resolve().parent.parent
CAP = 0.5
MARGIN = 0.02  # score lead required, in z units

# key, dims field, transform, sign, label, word for the ranking's name, kind
MEASURES = [
    ("entry", "entry", None, 1, "Entry grades", "Entry Standards", "standard"),
    ("nss", "nss", None, 1, "Student satisfaction", "Student Experience", "standard"),
    ("ref_gpa", "ref_gpa", None, 1, "Research quality", "Research Excellence", "standard"),
    ("research_power", "research_power", "log", 1, "Research volume", "Research Power", "standard"),
    ("fame", "fame", "log", 1, "Global profile", "Global Profile", "standard"),
    ("pay1", "pay1", "log", 1, "Pay after 1 year", "Graduate Start", "standard"),
    ("pay5", "pay5", "log", 1, "Pay after 5 years", "Earnings", "standard"),
    ("pay_growth", "pay_growth", None, 1, "Pay growth", "Momentum", "standard"),
    ("premium", "premium", None, 1, "Pay above subject mix", "Value Added", "standard"),
    ("work_study5", "work_study5", None, 1, "In work or study", "Employability", "standard"),
    ("further_study1", "further_study1", None, 1, "Further study", "Scholarship", "standard"),
    ("polar4_q1", "polar4_q1", None, 1, "Widening participation", "Opportunity", "standard"),
    ("low_ai", "ai", None, -1, "Low AI exposure", "Low AI Exposure", "creative"),
    ("hands_on", "physical", None, 1, "Hands-on work", "Hands-On Learning", "creative"),
    ("small", "grads", "log", -1, "Small and personal", "Intimacy", "creative"),
    ("big", "grads", "log", 1, "Scale", "Scale", "creative"),
    ("breadth", "breadth", None, 1, "Subject breadth", "Breadth", "creative"),
    ("focus", "breadth", None, -1, "Specialist focus", "Focus", "creative"),
    ("balance", "women", "balance", 1, "Gender balance", "Balance", "creative"),
    ("stem", "stem", None, 1, "STEM share", "STEM", "creative"),
    ("arts", "arts_hums", None, 1, "Arts & humanities share", "Culture", "creative"),
    ("health", "health", None, 1, "Health share", "Health", "creative"),
]
TABLES = [  # key, dims field, label, short label, scope
    ("cug", "rank_cug", "Complete University Guide 2027", "CUG", "uk"),
    ("guardian", "rank_guardian", "Guardian University Guide 2027", "Guardian", "uk"),
    ("times", "rank_times", "Times/Sunday Times Good University Guide 2027", "Times", "uk"),
    ("qs", "rank_qs", "QS World University Rankings 2027", "QS", "world"),
    ("the", "rank_the", "THE World University Rankings 2026", "THE", "world"),
    ("arwu", "rank_arwu", "ARWU 2026", "ARWU", "world"),
]
LEVELS = ["Tweak", "Reframe", "Redraw the field", "Anything goes"]
# our nearest equivalents of what each table says it measures
TABLE_PROXIES = {
    "cug": ["entry", "nss", "ref_gpa", "research_power", "work_study5", "further_study1", "pay1"],   # entry, satisfaction, research quality and intensity, graduate prospects
    "guardian": ["entry", "nss", "premium", "work_study5", "further_study1", "pay1"],                  # entry tariff, satisfaction, value added, career after 15 months
    "times": ["entry", "nss", "ref_gpa", "work_study5", "further_study1", "pay1"],                     # entry, teaching and experience, research quality, graduate prospects
    "qs": ["fame", "research_power", "ref_gpa", "pay5", "work_study5"],                                # reputation, citations, employment outcomes
    "the": ["fame", "research_power", "ref_gpa", "further_study1", "pay5"],                            # reputation, research volume and quality, doctorates, industry
    "arwu": ["fame", "research_power", "ref_gpa"],                                                      # prizes, highly cited researchers, papers
}


def load():
    blob = json.loads(re.sub(r"^window\.UNIS = |;\s*$", "", (ROOT / "data.js").read_text(encoding="utf-8")))
    U = blob["universities"]
    raw, Z, missing = [], [], []
    for key, field, tr, sign, *_ in MEASURES:
        col = np.array([np.nan if u["dims"].get(field) is None else float(u["dims"][field]) for u in U])
        if tr == "log":
            col = np.log(col)
        elif tr == "balance":
            col = -np.abs(col - 50)
        z = sign * (col - np.nanmean(col)) / np.nanstd(col)
        missing.append(np.isnan(z))
        Z.append(np.where(np.isnan(z), 0.0, z))  # missing counts as average
        raw.append(col)
    return U, np.array(Z).T, np.array(missing).T


def groups(U):
    """Peer groups a league table might plausibly report: nation, region, mission group, size, profile and pairs of them."""
    n = len(U)
    d = lambda k: [u["dims"].get(k) for u in U]
    grads = np.array(d("grads"), float)
    lo, hi = np.quantile(grads, [1 / 3, 2 / 3])
    region = [u["region"] if u["region"] and u["region"] != "Total" else u["dims"]["nation"] for u in U]
    where = lambda x: "in " + ("" if x in ("London", "England", "Scotland", "Wales", "Northern Ireland") or x.startswith("Yorkshire") else "the ") + x.replace("The Humber", "the Humber")
    facets = {
        "nation": {where(x): [i for i in range(n) if U[i]["dims"]["nation"] == x] for x in set(d("nation"))},
        "region": {where(x): [i for i in range(n) if region[i] == x] for x in set(region) if x not in ("England", "Scotland", "Wales")},
        "mission": {"in the Russell Group": [i for i in range(n) if U[i]["dims"]["russell"] == "Russell Group"],
                    "outside the Russell Group": [i for i in range(n) if U[i]["dims"]["russell"] != "Russell Group"]},
        "size": {"among small universities": [i for i in range(n) if grads[i] < lo],
                 "among mid-sized universities": [i for i in range(n) if lo <= grads[i] < hi],
                 "among large universities": [i for i in range(n) if grads[i] >= hi]},
        "profile": {"among specialist institutions": [i for i in range(n) if U[i]["dims"]["n_subjects"] <= 6],
                    "among multi-subject universities": [i for i in range(n) if U[i]["dims"]["n_subjects"] > 6],
                    "among STEM-led universities": [i for i in range(n) if U[i]["dims"]["stem"] >= 50],
                    "among arts-led universities": [i for i in range(n) if U[i]["dims"]["arts_hums"] >= 40],
                    "among health-led universities": [i for i in range(n) if U[i]["dims"]["health"] >= 40]},
    }
    out = {}
    for f, g in facets.items():
        for name, members in g.items():
            out[name] = members
    place = {**facets["nation"], **facets["region"]}
    for pname, pm in place.items():  # pairs: a place and a kind of university
        for f in ("mission", "size", "profile"):
            for name, members in facets[f].items():
                both = sorted(set(pm) & set(members))
                label = (f"{name} {pname}" if name.startswith("among") else
                         f"among Russell Group universities {pname}" if name == "in the Russell Group" else f"{pname}, {name}")
                out[label] = both
    out = {k: v for k, v in out.items() if len(v) >= 5 and len(v) < n}
    return dict(sorted(out.items(), key=lambda kv: -len(kv[1])))


def fit_capped(X, y, cap):
    """Least squares y ~ X v with v >= 0 and no weight above `cap` of the total; returns weights summing to 1."""
    v0, _ = nnls(X, y)
    v0 = np.minimum(v0, cap * v0.sum()) + 1e-3
    k = X.shape[1]
    cons = [{"type": "ineq", "fun": lambda v, j=j: cap * v.sum() - v[j]} for j in range(k)]
    cons.append({"type": "ineq", "fun": lambda v: v.sum() - 1e-3})
    r = minimize(lambda v: ((X @ v - y) ** 2).sum(), v0, jac=lambda v: 2 * X.T @ (X @ v - y),
                 bounds=[(0, None)] * k, constraints=cons, method="SLSQP", options={"maxiter": 500, "ftol": 1e-10})
    v = np.where(r.x < 1e-6, 0, r.x)
    return v / v.sum()


def reconstruct(U, Z):
    recipes = {}
    keys = [m[0] for m in MEASURES]
    for key, field, label, short, scope in TABLES:
        std_idx = [keys.index(m) for m in TABLE_PROXIES[key]]
        r = np.array([np.nan if u["dims"].get(field) is None else float(u["dims"][field]) for u in U])
        ok = ~np.isnan(r)
        y = norm.ppf((rankdata(-r[ok]) - 0.5) / ok.sum())  # normal scores of standing, best = highest
        # centre the measures on the universities this table ranks: world tables rank only the research-heavy part
        # of the field, and a measure on which they are all above average would otherwise add a constant the fit can't use
        X = Z[ok][:, std_idx]
        w = fit_capped(X - X.mean(0), y, CAP)
        full = np.zeros(Z.shape[1])
        full[std_idx] = w
        rho = spearmanr(Z[ok] @ full, -r[ok])[0]
        recipes[key] = dict(w=full, rho=float(rho), n=int(ok.sum()), ranks=r, own=np.isin(np.arange(Z.shape[1]), std_idx))
    return recipes


def nudge(Z, i, field, base, allowed, cap):
    """Weights closest to `base` (L1) under which university i leads everyone else in `field`. None if impossible."""
    k = Z.shape[1]
    others = [j for j in field if j != i]
    D = Z[others] - Z[i]                     # need D @ w <= -MARGIN
    # variables: w (k), d (k); minimise sum d, d >= |w - base|
    c = np.r_[np.zeros(k), np.ones(k)]
    A = [np.c_[D, np.zeros((len(D), k))],
         np.c_[np.eye(k), -np.eye(k)],      # w - d <= base
         np.c_[-np.eye(k), -np.eye(k)]]     # -w - d <= -base
    b = np.r_[np.full(len(D), -MARGIN), base, -base]
    bounds = [(0, cap if a else 0) for a in allowed] + [(0, None)] * k
    r = linprog(c, A_ub=np.vstack(A), b_ub=b, A_eq=[np.r_[np.ones(k), np.zeros(k)]], b_eq=[1], bounds=bounds, method="highs")
    if r.status != 0:
        return None
    w = np.where(r.x[:k] < 1e-6, 0, r.x[:k])
    return w / w.sum()


def solve(U, Z, recipes, G):
    n, k = Z.shape
    every = np.ones(k, bool)
    no_size = np.array([m[0] not in ("small", "big") for m in MEASURES])  # inside a size band, size is not a virtue
    allowed_in = lambda g: no_size if g and "-sized" in g or g and ("small universities" in g or "large universities" in g) else every
    everyone = list(range(n))
    gnames = list(G)
    out = []
    for i in range(n):
        per = {}
        mine = [g for g in gnames if i in G[g]]
        for key, *_ in TABLES:
            base = recipes[key]["w"]
            sol = None
            for level, allowed in ((0, recipes[key]["own"]), (1, every)):
                w = nudge(Z, i, everyone, base, allowed, CAP)
                if w is not None:
                    sol = (level, None, w)
                    break
            if sol is None:
                for g in mine:  # largest peer group first
                    w = nudge(Z, i, G[g], base, allowed_in(g), CAP)
                    if w is not None:
                        sol = (2, g, w)
                        break
            if sol is None:
                for g in [None] + mine:
                    w = nudge(Z, i, everyone if g is None else G[g], base, allowed_in(g), 1.0)
                    if w is not None:
                        sol = (3, g, w)
                        break
            if sol is None:  # a field picked to suit: everyone it beats on its strongest measure
                best = max(range(k), key=lambda m: (Z[:, m] < Z[i, m] - MARGIN).sum())
                field = [j for j in everyone if Z[j, best] < Z[i, best] - MARGIN] + [i]
                w = np.zeros(k)
                w[best] = 1
                name = f"bespoke:{best}"
                G[name] = sorted(field)
                sol = (3, name, w)
            level, g, w = sol
            per[key] = dict(level=level, field=g, w=w, moved=float(np.abs(w - base).sum() / 2))
        out.append(per)
    return out


def main():
    U, Z, missing = load()
    n, k = Z.shape
    recipes = reconstruct(U, Z)
    G = groups(U)
    sols = solve(U, Z, recipes, G)
    used = sorted(G, key=lambda g: (-len(G[g]), g))
    gid = {g: j for j, g in enumerate(used)}

    def phrase(g):
        if g.startswith("bespoke:"):
            m = MEASURES[int(g.split(":")[1])]
            return f"among universities with less {m[4].lower()} than this one"
        return g

    blob = dict(
        built="2026-12-06", cap=CAP, margin=MARGIN, levels=LEVELS,
        measures=[dict(key=m[0], label=m[4], word=m[5], kind=m[6]) for m in MEASURES],
        unis=[dict(id=u["id"], name=u["name"], short=u["short"], russell=u["dims"]["russell"] == "Russell Group") for u in U],
        z=[[round(float(x), 3) for x in row] for row in Z],
        missing=[[j for j in range(k) if missing[i, j]] for i in range(n)],
        groups=[dict(name=phrase(g), members=G[g]) for g in used],
        tables=[dict(key=t[0], label=t[2], short=t[3], scope=t[4], rho=round(recipes[t[0]]["rho"], 3), n=recipes[t[0]]["n"],
                     own=[j for j in range(k) if recipes[t[0]]["own"][j]],
                     w=[round(float(x), 4) for x in recipes[t[0]]["w"]],
                     ranks=[None if np.isnan(x) else int(round(x)) for x in recipes[t[0]]["ranks"]]) for t in TABLES],
        solutions=[{t: dict(level=s[t]["level"], field=None if s[t]["field"] is None else gid[s[t]["field"]],
                            w=[[j, round(float(x), 4)] for j, x in enumerate(s[t]["w"]) if x > 0], moved=round(s[t]["moved"], 4))
                    for t in s} for s in sols],
    )
    (ROOT / "number-one-data.js").write_text("window.NUMBER_ONE = " + json.dumps(blob, separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8")
    # report
    for t in TABLES:
        r = recipes[t[0]]
        top = sorted(((r["w"][j], MEASURES[j][4]) for j in range(k) if r["w"][j] > 0.02), reverse=True)
        print(f"{t[3]:9} rho={r['rho']:.2f} n={r['n']:3}  " + ", ".join(f"{lab} {w:.0%}" for w, lab in top))
    best = []
    for i, s in enumerate(sols):
        key = min(s, key=lambda t: (s[t]["level"], -len(G[s[t]["field"]]) if s[t]["field"] else -n, s[t]["moved"]))
        best.append((s[key]["level"], key, s[key]["moved"], s[key]["field"]))
    lv = np.bincount([b[0] for b in best], minlength=4)
    print("best level per university:", dict(zip(LEVELS, lv.tolist())))
    print("groups used:", len(used), "| bespoke fields:", sum(1 for g in used if g.startswith("bespoke")))
    for nm in ["Oxford", "Cambridge", "Imperial", "Bath", "Coventry", "Bolton", "Kingston", "Westminster", "Falmouth", "Goldsmiths"]:
        i = next(j for j, u in enumerate(U) if u["short"] == nm)
        lvl, key, moved, g = best[i]
        w = sols[i][key]["w"]
        top = ", ".join(f"{MEASURES[j][4]} {w[j]:.0%}" for j in np.argsort(-w)[:3] if w[j] > 0.01)
        print(f"  {nm:12} {LEVELS[lvl]:16} via {key:8} moved {moved:5.0%}  field: {phrase(g) if g else 'all UK'}  | {top}")


if __name__ == "__main__":
    main()
