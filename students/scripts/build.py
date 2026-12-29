"""
One subject of the students channel: Claude's ratings, the measured record, and how the two compare.

    python3 scripts/build.py cs|eee|…    # -> <subject>/data.js, <subject>/data/students.csv, <subject>/index.html
    python3 scripts/build.py hub         # -> hub.js (all subjects side by side), and the row of links on every page; run after the subjects

Ratings: independent runs of Claude Opus 5.6 (<subject>/data/ratings/, brief in rater_prompt.md), averaged.
Spaces: "claude" = the aspects, z-scored; "character" = the same with the first principal component (the overall level) taken
out and each aspect z-scored again; "record" = the measured facts, z-scored. Each gets PCA and UMAP.
Groups: k-means (k = 4) on the character space; a university's refit share is how often 200 bootstrap refits, matched to the full
fit, put it in the same group. Predictions: ridge regression, 10-fold cross-validated, mean of 20 shuffles.
"""
import json, os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(v, "2")
sys.dont_write_bytecode = True
import warnings
from pathlib import Path
import numpy as np, pandas as pd
from subjects import SUBJECTS, LOG, SHARE, ready
from fields import switch
warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"; SEED = 0; K = 4
# Rank correlation of our Google + Microsoft + Meta + Amazon + Apple + Nvidia counts with the undergraduate head counts College Transitions
# took from LinkedIn (collegetransitions.com/dataverse/top-feeders-tech, 2025 update), over the US universities on both lists. Worked out by hand, Dec 2026.
LINKEDIN = dict(rho=0.77, n=28)
z = lambda d: (d - d.mean(0)) / d.std(0, ddof=0)
rk = lambda a, b: round(float(a.corr(b, "spearman")), 2)
r1 = lambda v: [round(float(x), 3) for x in v]


def ratings(key, folder="ratings"):
    A = [a for a, _ in SUBJECTS[key]["aspects"]]; u = pd.read_csv(ROOT / "data" / "universities.csv", keep_default_na=False).set_index("id")
    R = [pd.read_csv(f).set_index("id") for f in sorted((ROOT / key / "data" / folder).glob("rater*.csv"))]
    for r in R:
        assert set(r.index) == set(u.index) and r.index.is_unique and list(r.columns) == A + ["know"] and r.min().min() >= 0 and r.max().max() <= 100
    X = np.stack([r.loc[u.index].values for r in R]).astype(float); assert len(R) == SUBJECTS[key]["raters"]
    return u, A, X, pd.DataFrame(X.mean(0), index=u.index, columns=A + ["know"])


def icc(X):
    k, n = X.shape; g = X.mean(); r = X.mean(0); c = X.mean(1)
    msr = k * ((r - g) ** 2).sum() / (n - 1); msc = n * ((c - g) ** 2).sum() / (k - 1); mse = ((X - r - c[:, None] + g) ** 2).sum() / ((n - 1) * (k - 1))
    return (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n)


def cv(X, y, reps=20):
    from sklearn.linear_model import RidgeCV
    from sklearn.model_selection import KFold, cross_val_predict
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    P = [cross_val_predict(make_pipeline(StandardScaler(), RidgeCV(np.logspace(-2, 3, 20))), X, y, cv=KFold(10, shuffle=True, random_state=s)) for s in range(reps)]
    return np.mean(P, 0), float(np.mean([1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum() for p in P]))


def layout(X, cols, want):
    import umap
    from sklearn.decomposition import PCA
    p = PCA(random_state=SEED).fit(X)
    for i, w in enumerate(want):      # fix each component's sign: the named column points up
        if p.components_[i][cols.index(w)] < 0:
            p.components_[i] *= -1
    U = umap.UMAP(n_neighbors=15, min_dist=0.3, random_state=SEED).fit_transform(X)
    return p, (X - p.mean_) @ p.components_.T[:, :3], (U - U.mean(0)) / U.std(0)


def groups(X):
    from scipy.optimize import linear_sum_assignment
    from sklearn.cluster import KMeans
    from sklearn.metrics import adjusted_rand_score, silhouette_score
    lab = KMeans(K, n_init=50, random_state=SEED).fit(X).labels_; rng = np.random.default_rng(SEED); keep = np.zeros(len(X)); ar = []
    for b in range(200):
        i = rng.integers(0, len(X), len(X)); l = KMeans(K, n_init=5, random_state=b).fit(X[i]).predict(X)
        ar.append(adjusted_rand_score(lab, l)); C = np.array([[((lab == a) & (l == c)).sum() for c in range(K)] for a in range(K)])
        r, c = linear_sum_assignment(-C); m = dict(zip(c, r)); keep += np.array([m[x] for x in l]) == lab
    return lab, keep / 200, float(np.mean(ar)), float(silhouette_score(X, lab))


def subject(key):
    from sklearn.decomposition import PCA
    C = SUBJECTS[key]; u, A, X, M = ratings(key); lo, hi = X.min(0), X.max(0); D = ROOT / key / "data"
    o = pd.read_csv(D / "sources" / "openalex.csv").set_index("id").loc[u.index]; al = pd.read_csv(SRC / "wikidata_alumni.csv").set_index("id").loc[u.index]
    fame = np.log(pd.read_csv(SRC / "wikidata_fame.csv").set_index("id").loc[u.index].language_editions)
    raw, e, extra = C["record_fn"](o, al, D / "sources"); E = [k for k, *_ in C["record"]]; assert list(e) == E == list(raw) and not e.isna().any().any()
    raw = raw.fillna(0)
    for k, _, kind in C["record"]:      # OpenAlex can answer two questions about a tiny department a paper apart: 5 of 4 papers, or 1 of 0
        if kind == "share": raw[k] = raw[k].replace(np.inf, 0).clip(upper=1)
    co = pd.read_csv(SRC / "company_people.csv", dtype=str).set_index("id").loc[u.index].replace("<3", "-1").astype(int); ct = pd.read_csv(SRC / "company_totals.csv", keep_default_na=False).set_index("key")
    comp = [(k, r.label, r.group) for k, r in ct.iterrows() if r.group in C["companies"]]; comp.sort(key=lambda c: C["companies"].index(c[2])); tot = ["subject_" + key] + ["group_" + g for g in C["companies"]]

    Z = z(M[A]); pc = PCA().fit(Z); w = pc.components_[0]; ch = z(pd.DataFrame(Z.values - np.outer(Z.values @ w, w), index=u.index, columns=A)); Ze = z(e)
    spaces = {s: layout(Q.values, cols, C["axes"][s]) for s, Q, cols in (("claude", Z, A), ("character", ch, A), ("record", Ze, E))}
    lab, keep, stab, sil = groups(ch.values); G = pd.DataFrame(ch.values, columns=A).groupby(lab).mean(); names = {}
    for col, sign, nm in C["groups"]:
        names[int((G[col] * sign).drop(index=list(names)).idxmax())] = nm
    order = [g[2] for g in C["groups"]]; gi = np.array([order.index(names[l]) for l in lab])

    reg = pd.get_dummies(u.region).astype(float).values; r2 = {}; pred = {}
    for k in A:
        y = M[k].values; pred[k], a = cv(e.values, y)
        r2[k] = dict(record=a, fame=cv(fame.values[:, None], y)[1], region=cv(reg, y)[1], both=cv(np.c_[e.values, reg], y)[1], record_fame=cv(np.c_[e.values, fame.values], y)[1])
    near = lambda Q: [[int(j) for j in np.argsort(((Q - q) ** 2).sum(1), kind="stable") if j != i][:4] for i, q in enumerate(Q)]
    nc, ne = near(Z.values), near(Ze.values); num = co.replace(-1, 1.5)
    facts = {**{k: e[k] for k in E}, **{"n_" + k: np.log1p(o[k]) for k in o if k not in E}, **{"co:" + g: num["group_" + g] for g in C["companies"]}}
    F = C["focus"]; shown = [k for k in F["facts"] if k.startswith("n_")]
    S = dict(n=len(u), countries=int(u.country.nunique()), raters=C["raters"], halo=round(float(pc.explained_variance_ratio_[0]), 3), stability=round(stab, 2), silhouette=round(sil, 2),
             icc={k: round(float(icc(X[:, :, i])), 2) for i, k in enumerate(A + ["know"])}, within5=round(float((abs(X[:, :, :len(A)] - X.mean(0)[:, :len(A)]) <= 5).mean()), 3),
             r2={k: {a: round(b, 2) for a, b in v.items()} for k, v in r2.items()}, cracked_insufferable=round(float(M.cracked.corr(M.insufferable)), 2), cracked_ai=round(float(M.cracked.corr(M.ai)), 2),
             know_jobs=round(float(M.know.corr(M[C["jobs"]])), 2), know_cracked=round(float(M.know.corr(M.cracked)), 2), papers=int(raw.volume.sum()), low=int((M.know < 30).sum()), companies=len(comp), focus=[[a, f, rk(M[a], facts[f])] for a, f in F["pairs"]],
             teamwork={k: [round(float(M.teamwork[u.region == k].mean()), 1), int((u.region == k).sum())] for k in sorted(set(u.region))},
             tech=dict(people=[int(ct.people[k]) for k in tot], past=[int(ct.with_a_past[k]) for k in tot], cpeople={k: int(ct.people[k]) for k, *_ in comp}, cpast={k: int(ct.with_a_past[k]) for k, *_ in comp}, linkedin=LINKEDIN,
                       jobs=rk(M[C["jobs"]], num["subject_" + key]), jobs_by={k: rk(M[C["jobs"]][u.region == k], num["subject_" + key][u.region == k]) for k in ("na", "eu", "ea")}),
             groups=[dict(name=nm, n=int((gi == i).sum()), refit=round(float(keep[gi == i].mean()), 2), means=r1(ch.values[gi == i].mean(0)), regions={k: int(v) for k, v in u.region[gi == i].value_counts().items()}) for i, nm in enumerate(order)])
    if key == "cs":
        chart = pd.read_csv(D / "sources" / "charts_read_off.csv").set_index("id"); S["contests_icpc"] = rk(M.contests, e.icpc)
        S["charts"] = {g: dict(n=len(d), cracked=rk(d.x_px, M.cracked[d.index]), insufferable=rk(d.y_px, M.insufferable[d.index])) for g, d in chart.groupby("chart")}
        old = [pd.read_csv(f).set_index("id") for f in sorted((D / "ratings_first").glob("*.csv"))]; old = sum(old) / len(old); r = [float(old[k].corr(M[k][old.index])) for k in old if k != "know"]
        S["first_n"] = len(old); S["first_low"] = round(min(r), 2)
    rows = []; kinds = {k: t for k, _, t in C["record"]}
    for i, (id_, r) in enumerate(u.iterrows()):
        row = dict(id=id_, n=r["name"], s=r.short, c=r.country, r=r.region, m=[round(float(v), 1) for v in M.iloc[i]], lo=[int(v) for v in lo[i]], hi=[int(v) for v in hi[i]], e=[round(float(v), 3) if kinds[k] == SHARE else round(float(v), 1) for k, v in raw.iloc[i].items()],
                   x=[int(o[k[2:]][id_]) for k in shown], g=int(gi[i]), gk=round(float(keep[i]), 2), p=round(float(pred["cracked"][i]), 1), cg=[int(co[k][id_]) for k in tot], co={k: int(co[k][id_]) for k, *_ in comp if co[k][id_]},
                   nc=nc[i], ne=ne[i], xy={k: [r1(P[i][:2]), r1(U[i])] for k, (_, P, U) in spaces.items()}, by=[k for k in ("chart", "research", "icpc", "cs", "eee", "tech", "country", "science") if str(r["by_" + k]) not in ("", "False")])
        for k, v in extra.items():
            row[k] = v[i]
        rows.append(row)
    out = dict(key=key, name=C["name"], short=C["short"], who=C["short"] + " students", jobs=C["jobs"], aspects=C["aspects"], record=C["record"], xfacts=shown, focus=F, facts=C["facts"], companies=comp, cgroups=[(g, ct.label["group_" + g]) for g in C["companies"]], stats=S,
               spaces={k: dict(evr=r1(p.explained_variance_ratio_[:2]), load=[r1(c) for c in p.components_[:2]]) for k, (p, _, _) in spaces.items()}, unis=rows)
    (ROOT / key / "data.js").write_text("/* built by scripts/build.py */\nwindow.DATA = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n")
    T = u[["name", "short", "country", "region", "ror", "wikidata"]].join(M.round(1)).join(raw.round(4).add_prefix("fact_"))
    T["group"] = [order[g] for g in gi]; T["group_refit_share"] = keep.round(2); T["cracked_predicted"] = pred["cracked"].round(1); T.to_csv(D / "students.csv")
    print(json.dumps({k: v for k, v in S.items() if k not in ("tech", "icc")})); print(json.dumps(S["tech"]["jobs_by"]), S["tech"]["jobs"], {k: v["evr"] for k, v in out["spaces"].items()}, os.path.getsize(ROOT / key / "data.js")); page(key)


WORDS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()


def page(key):
    from texts import TEXT
    C = SUBJECTS[key]; t = (ROOT / "scripts" / "page.html").read_text(); na, nf, nr = WORDS[len(C["aspects"])], WORDS[len(C["record"])], WORDS[C["raters"]]
    for k, v in (TEXT[key] | dict(key=key, n=str(len(ratings(key)[0])), naspects=na, Naspects=na.capitalize(), nfacts=nf, runs=nr, Runs=nr.capitalize(), switch=switch(key, "../"))).items():
        t = t.replace("{{" + k + "}}", v)
    assert "{{" not in t, t[t.index("{{"):][:60]
    (ROOT / key / "index.html").write_text(t)


def hub():
    from texts import TEXT
    out = {}; u = None; shared = set.intersection(*[{"jobs" if a == C["jobs"] else a for a, _ in C["aspects"]} for C in SUBJECTS.values()])
    for key, C in ((k, SUBJECTS[k]) for k in ready()):
        u, A, X, M = ratings(key); out[key] = dict(name=C["name"], group=C["group"], short=C["short"], jobs=C["jobs"], checked=TEXT[key]["checked"], special=[l for a, l in C["aspects"] if a in C["focus"]["aspects"]], companies=int(sum(g in C["companies"] for g in pd.read_csv(SRC / "company_totals.csv", keep_default_na=False).group)), aspects=dict(C["aspects"]), m={a: [round(float(v), 1) for v in M[a]] for a in A + ["know"] if a in shared or a in (C["jobs"], "know")})
    D = dict(subjects=out, unis=[[i, r.short, r["name"], r.country, r.region] for i, r in u.iterrows()])
    (ROOT / "hub.js").write_text("/* built by scripts/build.py */\nwindow.HUB = " + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n"); print("hub", list(out), len(u))


if __name__ == "__main__":
    if sys.argv[1] == "hub":
        for k in ready():      # a new subject belongs in the row of links on every page
            page(k)
        hub()
    else:
        subject(sys.argv[1])
