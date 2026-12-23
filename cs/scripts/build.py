"""
CS students page: Claude's ratings, the measured record, and how the two compare.

    python3 scripts/build.py          # -> data/cs_students.csv, cs.js

Ratings: six independent runs of Claude Opus 5.6 (data/ratings/, brief in data/rater_prompt.md), averaged.
Measured record: OpenAlex (CS papers 2021-2025), ICPC World Finals 2016-2025, Wikidata (computing alumni with a Wikipedia page).
Spaces: "claude" = the twelve aspects, z-scored; "character" = the same with the first principal component (the overall level)
taken out and each aspect z-scored again; "record" = the ten measures, z-scored. Each gets PCA and UMAP.
Groups: k-means (k = 4) on the character space; each university's refit share is how often 200 bootstrap refits, matched to
the full fit, put it in the same group. Predictions: ridge regression, 10-fold cross-validated, mean of 20 shuffles.
"""
import json, os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(v, "4")
import warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.linear_model import RidgeCV
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data"; SRC = D / "sources"; SEED = 0; K = 4; RATERS = 6
ASPECTS = [("cracked", "Technical brilliance"), ("insufferable", "Hard to sit next to"), ("theory", "Theory & maths"), ("systems", "Building systems"),
           ("ai", "AI & machine learning"), ("contests", "Programming contests"), ("research", "Heading for research"), ("startups", "Founding companies"),
           ("big_tech", "Top tech & trading jobs"), ("breadth", "Interests beyond computing"), ("teamwork", "Teamwork"), ("pressure", "Workload & pressure")]
RECORD = [("volume", "CS papers"), ("top10", "Highly cited CS papers"), ("focus", "CS share of all papers"), ("ai_share", "AI & vision share"), ("theory_share", "Theory share"),
          ("systems_share", "Systems share"), ("company", "Papers with companies"), ("intl", "Papers with other countries"), ("icpc", "ICPC World Finals record"), ("alumni", "Computing alumni on Wikipedia")]
COMPANIES = [("google", "Google"), ("microsoft", "Microsoft"), ("meta", "Meta"), ("amazon", "Amazon"), ("apple", "Apple"), ("nvidia", "Nvidia"), ("ibm", "IBM"), ("openai", "OpenAI"), ("anthropic", "Anthropic"),
             ("samsung", "Samsung"), ("huawei", "Huawei"), ("tencent", "Tencent"), ("alibaba", "Alibaba"), ("bytedance", "ByteDance"), ("baidu", "Baidu")]
# Rank correlation of our Google + Microsoft + Meta + Amazon + Apple + Nvidia counts with the undergraduate head counts College Transitions
# took from LinkedIn (collegetransitions.com/dataverse/top-feeders-tech, 2025 update), over the 21 US universities on both lists. Worked out by hand, Dec 2026.
LINKEDIN = dict(rho=0.65, n=21)
A = [k for k, _ in ASPECTS]; E = [k for k, _ in RECORD]
z = lambda d: (d - d.mean(0)) / d.std(0, ddof=0)


def load():
    u = pd.read_csv(D / "universities.csv", keep_default_na=False).set_index("id")
    R = [pd.read_csv(D / "ratings" / f"rater{k}.csv").set_index("id") for k in range(1, RATERS + 1)]
    for r in R:
        assert set(r.index) == set(u.index) and r.index.is_unique and list(r.columns) == A + ["know"] and r.min().min() >= 0 and r.max().max() <= 100
    X = np.stack([r.loc[u.index].values for r in R]).astype(float)
    o = pd.read_csv(SRC / "openalex_cs.csv").set_index("id").loc[u.index]
    ic = pd.read_csv(SRC / "icpc_finals.csv").set_index("id").loc[u.index]
    al = pd.read_csv(SRC / "wikidata_alumni.csv").set_index("id").loc[u.index]
    fame = np.log(pd.read_csv(SRC / "wikidata_fame.csv").set_index("id").loc[u.index].language_editions)
    shr = lambda a, k=50: (a + k * a.sum() / o.cs.sum()) / (o.cs + k)      # small counts are pulled to the overall share
    e = pd.DataFrame(dict(volume=np.log10(o.cs), top10=shr(o.top10), focus=o.cs / o.all_fields, ai_share=shr(o.ai + o.vision), theory_share=shr(o.theory),
                          systems_share=shr(o.networks + o.hardware + o.software), company=shr(o.company), intl=shr(o.international), icpc=ic.score, alumni=np.log1p(al.alumni)))[E]
    assert not e.isna().any().any()
    return u, X, e, o, ic, al, fame


def icc(X):
    k, n = X.shape; g = X.mean(); r = X.mean(0); c = X.mean(1)
    msr = k * ((r - g) ** 2).sum() / (n - 1); msc = n * ((c - g) ** 2).sum() / (k - 1); mse = ((X - r - c[:, None] + g) ** 2).sum() / ((n - 1) * (k - 1))
    return (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n)


def cv(X, y, reps=20):
    P = [cross_val_predict(make_pipeline(StandardScaler(), RidgeCV(np.logspace(-2, 3, 20))), X, y, cv=KFold(10, shuffle=True, random_state=s)) for s in range(reps)]
    r2 = [1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum() for p in P]
    return np.mean(P, 0), float(np.mean(r2))


def orient(p, cols, want):      # fix each component's sign: the named column points up
    for i, w in enumerate(want):
        if p.components_[i][cols.index(w)] < 0:
            p.components_[i] *= -1


def layout(X, cols, want):
    import umap
    p = PCA(random_state=SEED).fit(X); orient(p, cols, want); P = (X - p.mean_) @ p.components_.T
    U = umap.UMAP(n_neighbors=15, min_dist=0.3, random_state=SEED).fit_transform(X)
    return p, P[:, :3], (U - U.mean(0)) / U.std(0)


def groups(X):
    km = KMeans(K, n_init=50, random_state=SEED).fit(X); lab = km.labels_; rng = np.random.default_rng(SEED); keep = np.zeros(len(X)); ar = []
    for b in range(200):
        i = rng.integers(0, len(X), len(X)); l = KMeans(K, n_init=5, random_state=b).fit(X[i]).predict(X)
        ar.append(adjusted_rand_score(lab, l)); C = np.array([[((lab == a) & (l == c)).sum() for c in range(K)] for a in range(K)])
        r, c = linear_sum_assignment(-C); m = dict(zip(c, r)); keep += np.array([m[x] for x in l]) == lab
    return lab, keep / 200, float(np.mean(ar)), float(silhouette_score(X, lab))


def main():
    u, X, e, o, ic, al, fame = load()
    M = pd.DataFrame(X.mean(0), index=u.index, columns=A + ["know"]); lo, hi = X.min(0), X.max(0)
    Z = z(M[A]); pc = PCA().fit(Z); w = pc.components_[0]
    ch = z(pd.DataFrame(Z.values - np.outer(Z.values @ w, w), index=u.index, columns=A)); Ze = z(e)
    spaces = {"claude": layout(Z.values, A, ["cracked", "breadth", "teamwork"]), "character": layout(ch.values, A, ["breadth", "teamwork", "startups"]), "record": layout(Ze.values, E, ["volume", "icpc", "alumni"])}
    lab, keep, stab, sil = groups(ch.values)
    # names go to groups by what each is highest on, so they survive a rebuild
    G = pd.DataFrame(ch.values, columns=A).groupby(lab).mean(); names = {}
    for col, sign, nm in [("theory", 1, "Theory and contests"), ("breadth", 1, "Broad and career-minded"), ("teamwork", 1, "Builders and team players"), ("teamwork", -1, "Intense and competitive")]:
        names[int((G[col] * sign).drop(index=list(names)).idxmax())] = nm
    order = ["Theory and contests", "Builders and team players", "Broad and career-minded", "Intense and competitive"]; gi = np.array([order.index(names[l]) for l in lab])
    # what predicts each score
    reg = pd.get_dummies(u.region).astype(float).values; r2 = {}; pred = {}
    for k in A:
        y = M[k].values; pred[k], a = cv(e.values, y)
        r2[k] = dict(record=a, fame=cv(fame.values[:, None], y)[1], region=cv(reg, y)[1], both=cv(np.c_[e.values, reg], y)[1], record_fame=cv(np.c_[e.values, fame.values], y)[1])
    near = lambda Q: [[int(j) for j in np.argsort(((Q - q) ** 2).sum(1), kind="stable") if j != i][:4] for i, q in enumerate(Q)]
    nc, ne = near(Z.values), near(Ze.values)
    chart = pd.read_csv(SRC / "charts_read_off.csv").set_index("id")
    rho = {g: dict(n=len(d), cracked=round(d.x_px.corr(M.cracked[d.index], "spearman"), 2), insufferable=round(d.y_px.corr(M.insufferable[d.index], "spearman"), 2)) for g, d in chart.groupby("chart")}
    dist = lambda Q: np.sqrt(((Q[:, None] - Q[None]) ** 2).sum(-1))[np.triu_indices(len(Q), 1)]
    r1 = lambda v: [round(float(x), 3) for x in v]
    # people now at the technology companies: shown on the page, not used in the record or the predictions. "<3" is stored as -1
    co = pd.read_csv(SRC / "company_people.csv", dtype=str).set_index("id").loc[u.index].replace("<3", "-1").astype(int)[[k for k, _ in COMPANIES] + ["total"]]
    ct = pd.read_csv(SRC / "company_totals.csv").set_index("company"); tot = co.total.replace(-1, 1.5)
    tech = dict(people={k: int(ct.people[k]) for k, _ in COMPANIES}, past={k: int(ct.with_a_past[k]) for k, _ in COMPANIES}, linkedin=LINKEDIN, jobs=round(float(M.big_tech.corr(tot, "spearman")), 2),
                jobs_by={k: round(float(M.big_tech[u.region == k].corr(tot[u.region == k], "spearman")), 2) for k in ("us", "uk", "eu", "ea")})
    S = dict(tech=tech, n=len(u), countries=int(u.country.nunique()), raters=RATERS, halo=round(float(pc.explained_variance_ratio_[0]), 3), stability=round(stab, 2), silhouette=round(sil, 2),
             icc={k: round(float(icc(X[:, :, i])), 2) for i, k in enumerate(A + ["know"])}, within5=round(float((abs(X[:, :, :12] - X.mean(0)[:, :12]) <= 5).mean()), 3),
             charts=rho, r2={k: {a: round(b, 2) for a, b in v.items()} for k, v in r2.items()}, contests_icpc=round(float(M.contests.corr(e.icpc, "spearman")), 2),
             cracked_insufferable=round(float(M.cracked.corr(M.insufferable)), 2), know_bigtech=round(float(M.know.corr(M.big_tech)), 2), know_cracked=round(float(M.know.corr(M.cracked)), 2),
             mantel=round(float(np.corrcoef(dist(Z.values), dist(Ze.values))[0, 1]), 2), finalists=int((ic.finals > 0).sum()), papers=int(o.cs.sum()),
             regions={k: dict(teamwork=round(float(M.teamwork[u.region == k].mean()), 1), pressure=round(float(M.pressure[u.region == k].mean()), 1)) for k in sorted(set(u.region))},
             groups=[dict(name=nm, n=int((gi == i).sum()), refit=round(float(keep[gi == i].mean()), 2), means=r1(ch.values[gi == i].mean(0)), regions={k: int(v) for k, v in u.region[gi == i].value_counts().items()}) for i, nm in enumerate(order)])
    sp = {k: dict(evr=r1(p.explained_variance_ratio_[:3]), load=[r1(c) for c in p.components_[:3]]) for k, (p, _, _) in spaces.items()}
    rows = []
    for i, (id_, r) in enumerate(u.iterrows()):
        raw = [int(o.cs[id_]), round(o.top10[id_] / o.cs[id_], 3), round(o.cs[id_] / o.all_fields[id_], 3), round((o.ai + o.vision)[id_] / o.cs[id_], 3), round(o.theory[id_] / o.cs[id_], 3),
               round((o.networks + o.hardware + o.software)[id_] / o.cs[id_], 3), round(o.company[id_] / o.cs[id_], 3), round(o.international[id_] / o.cs[id_], 3), float(ic.score[id_]), int(al.alumni[id_])]
        rows.append(dict(id=id_, n=r["name"], s=r.short, c=r.country, r=r.region, m=[round(float(v), 1) for v in M.iloc[i]], lo=[int(v) for v in lo[i]], hi=[int(v) for v in hi[i]], e=raw,
                         ez=[round(float(v), 2) for v in Ze.iloc[i]], f=[int(ic.finals[id_]), int(ic.medals[id_]), int(ic.best[id_]) if ic.best[id_] == ic.best[id_] else None],
                         g=int(gi[i]), gk=round(float(keep[i]), 2), p=[round(float(pred[k][i]), 1) for k in A], co=[int(v) for v in co.iloc[i]], nc=nc[i], ne=ne[i], xy={k: [r1(P[i]), r1(U[i])] for k, (_, P, U) in spaces.items()},
                         by=[k for k, v in (("chart", r.by_chart), ("research", str(r.by_research) == "True"), ("icpc", str(r.by_icpc) == "True")) if v]))
    out = dict(aspects=ASPECTS, record=RECORD, companies=COMPANIES, stats=S, spaces=sp, unis=rows)
    (ROOT / "cs.js").write_text("/* built by scripts/build.py */\nwindow.CS = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n")
    T = u[["name", "short", "country", "region", "ror", "wikidata", "by_chart", "by_research", "by_icpc"]].join(M.round(1)).join(e.round(4).add_prefix("record_")).join(co.total.replace(-1, "<3").rename("people_at_15_tech_companies"))
    T["group"] = [order[g] for g in gi]; T["group_refit_share"] = keep.round(2); T["cracked_predicted"] = pred["cracked"].round(1); T.to_csv(D / "cs_students.csv")
    print(json.dumps({k: v for k, v in S.items()}, indent=1)); print({k: v["evr"] for k, v in sp.items()})


if __name__ == "__main__":
    main()
