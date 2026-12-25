"""
High-dimensional analysis of universities in mainland China, Taiwan, South Korea, Hong Kong and Macau: features,
uncertainties, PCA, UMAP,
and Bonsai input/output.

    python3 -I scripts/analyse.py prepare      # writes data/bonsai_input/ (features + error bars)
    (run Bonsai: scripts/run_bonsai.sh)
    python3 -I scripts/analyse.py finish       # PCA, UMAP, reads the Bonsai tree, writes data.js

Same method as the UK, EU and US editions (adapted from us/scripts/analyse.py). Features are z-scored across
institutions after trimming the most extreme 1% at each end. Each value gets a standard deviation (in z units): sampling error from the number of
graduates or papers behind it, an allowance for assumptions (the field-to-job mixes behind AI exposure,
estimated values), and a very wide error bar where a value is missing and had to be imputed. Bonsai uses
these error bars; PCA and UMAP use the (imputed) values.

Mainland China and Macau have no open data on graduates: their field mix (and so AI exposure, hands-on work, breadth and
the field shares) is a proxy estimated from research output, with an extra error bar (PROXY_SD), and their women's share
and size are missing. For PCA and UMAP those two are imputed from the 10 most similar universities that have them (on
the other measures); Bonsai treats them as unknown.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
BIN = DATA / "bonsai_input"
BOUT = DATA / "bonsai_output"
sys.path.insert(0, str(ROOT / "scripts"))
import isced_ea as I  # noqa: E402

# feature: (column, transform, label)
FEATURES = [
    ("ai", None, "AI exposure"),
    ("physical", None, "Hands-on work"),
    ("women", None, "Women students"),
    ("breadth", None, "Field breadth"),
    ("stem", None, "STEM share"),
    ("health", None, "Health share"),
    ("arts_hums", None, "Arts & humanities share"),
    ("business", None, "Business & law share"),
    ("pubs", "log", "Research output (papers)"),
    ("top10", None, "Highly cited papers"),
    ("fame", "log", "Fame (Wikipedia)"),
    ("size", "log", "Size (bachelor's graduates)"),
    ("age", "log", "Age"),
]
PHRASE = {"ai": ("less AI exposure", "more AI exposure"), "physical": ("more desk-based", "more hands-on"),
          "women": ("fewer women", "more women"), "breadth": ("more specialist", "broader field range"),
          "stem": ("less STEM", "more STEM"), "health": ("less health", "more health"),
          "arts_hums": ("fewer arts & humanities", "more arts & humanities"), "business": ("less business & law", "more business & law"),
          "pubs": ("less research", "more research"), "top10": ("fewer highly cited papers", "more highly cited papers"),
          "fame": ("less famous", "more famous"), "size": ("smaller", "bigger"), "age": ("younger", "older")}
MODEL_SD = {"ai": 0.3, "physical": 0.3, "breadth": 0.1, "fame": 0.1, "size": 0.02, "age": 0.02, "pubs": 0.05}  # in z units
ESTIMATE_SD = 0.5   # extra, for values estimated a second way (OpenAlex citations calibrated to Leiden)
IMPUTED_SD = 5.0    # effectively "unknown" for Bonsai
# extra error bar for field-mix measures estimated from research output (research proxy), in z units: sqrt(1 - r^2),
# with r the proxy's leave-one-edition-out correlation with graduate data (941 universities in the EU, US, Canada and
# East Asia editions; AI exposure: East Asia's own r 0.83). Breadth was not validated: 0.7, as for hands-on work.
PROXY_SD = {"ai": 0.56, "physical": 0.70, "stem": 0.64, "health": 0.57, "business": 0.82, "arts_hums": 0.98, "breadth": 0.70}
KNN_COLS = ("women", "size")  # imputed from similar universities (PCA and UMAP only)
FLOOR_SD = 0.05
TRIM = (1, 99)      # percentiles
REGION_NAME = {"CN": "Mainland China", "JP": "Japan", "TW": "Taiwan", "KR": "South Korea", "HK": "Hong Kong", "MO": "Macau"}

# rankings, compared with the analysis but never fed into it: key, label, short label, scope
RANKINGS = [
    ("rank_ea", "World rankings, position among the universities here (THE and ARWU)", "World, position here", "ea"),
    ("rank_the", "THE World University Rankings 2027", "THE", "ea"),
    ("rank_arwu", "Academic Ranking of World Universities (ARWU) 2025", "ARWU", "ea"),
    ("rank_leiden", "CWTS Leiden Ranking Open Edition 2026, position here by highly cited papers", "Leiden", "leiden"),
]
RANK_KEYS = [r[0] for r in RANKINGS]
HEAD = ("rank_ea", "rank_leiden")


def rank_value(r):
    """'=45' -> 45; '201-250' -> 225.5; '1501+' -> 1725 (rough); '' -> nan."""
    r = (r if isinstance(r, str) else "").replace("=", "").replace("\u2013", "-").strip()
    if not r or r.lower().startswith("rep"):
        return np.nan
    if r.endswith("+"):
        return float(r[:-1]) * 1.15
    if "-" in r:
        a, b = r.split("-")[:2]
        return (float(a) + float(b)) / 2
    return float(r)


def load():
    u = pd.read_csv(DATA / "universities.csv", dtype={"id": str, "rank_the": str, "rank_arwu": str})
    u["region"] = u.place
    u["proxy"] = u.field_source.eq("research proxy")
    u["fame_source"] = "sitelinks"
    u["sitelinks"] = u.fame
    u["size"] = u.grads
    u["age"] = u.age.clip(lower=1)
    u["the_rank"] = u.rank_the.map(rank_value)
    u["arwu_rank"] = u.rank_arwu.map(rank_value)
    u["rank_the_printed"], u["rank_arwu_printed"] = u.rank_the.fillna(""), u.rank_arwu.fillna("")
    u["rank_the"] = u.the_rank
    u["rank_arwu"] = u.arwu_rank
    u["rank_ea"] = np.log(u[["the_rank", "arwu_rank"]]).mean(axis=1).rank(method="min")
    return u


def matrices(u):
    X, S, imputed = [], [], []
    g = u.grads.clip(lower=1).to_numpy(float)
    px = u.proxy.to_numpy(bool)
    for col, tr, _ in FEATURES:
        raw = u[col].astype(float).to_numpy()
        v = raw.copy()
        miss = np.isnan(v) | ((tr == "log") & (v <= 0))
        v = np.where(miss, np.nan, v)
        if tr == "log":
            v = np.log(v)
        lo, hi = np.nanpercentile(v, TRIM)
        v = np.clip(v, lo, hi)
        med = np.nanmedian(v)
        if col not in KNN_COLS:
            v = np.where(np.isnan(v), med, v)
        mu, sd = np.nanmean(v), np.nanstd(v)
        z = (v - mu) / sd
        p = raw / 100
        binom = lambda n: np.sqrt(np.clip(p * (1 - p), 1e-4, None) / np.clip(n, 1, None)) * 100 / sd
        se = np.zeros_like(z)
        if col in ("women", "stem", "health", "arts_hums", "business"):
            se = np.where(px, 0, np.nan_to_num(binom(g)))
        elif col == "top10":
            se = binom(u.n_pubs.fillna(100).to_numpy(float))
            se = np.where(u.top10_est.to_numpy(bool), np.sqrt(se ** 2 + ESTIMATE_SD ** 2), se)
        elif col == "pubs":
            se = np.where(u.pubs_est.to_numpy(bool), 0.2, 0)
        se = np.sqrt(np.asarray(se, dtype=float) ** 2 + MODEL_SD.get(col, 0) ** 2 + (PROXY_SD.get(col, 0) ** 2) * px)
        se = np.where(miss, IMPUTED_SD, np.maximum(se, FLOOR_SD))
        X.append(z); S.append(se); imputed.append(miss)
    X = np.array(X)
    # women and size: missing for whole places (no open data), so the median would line them all up; use instead the
    # mean of the 10 most similar universities that have the value, on the other (complete) measures
    names = [c for c, _, _ in FEATURES]
    full = [i for i, c in enumerate(names) if c not in KNN_COLS and not np.isnan(X[i]).any()]
    for c in KNN_COLS:
        i = names.index(c)
        miss = np.isnan(X[i])
        if not miss.any():
            continue
        F = X[full].T
        have = np.where(~miss)[0]
        for j in np.where(miss)[0]:
            d = ((F[have] - F[j]) ** 2).sum(axis=1)
            X[i, j] = X[i, have[np.argsort(d)[:10]]].mean()
    return X, np.array(S), np.array(imputed)


def prepare():
    u = load()
    X, S, imp = matrices(u)
    BIN.mkdir(parents=True, exist_ok=True)
    np.savetxt(BIN / "features.txt", X, delimiter="\t", fmt="%.6f")
    np.savetxt(BIN / "standard_deviations.txt", S, delimiter="\t", fmt="%.6f")
    (BIN / "cellID.txt").write_text("\n".join(u.id) + "\n")
    (BIN / "geneID.txt").write_text("\n".join(c for c, _, _ in FEATURES) + "\n")
    print("Bonsai input:", X.shape, "imputed cells:", int(imp.sum()), "fame from", u.fame_source.iloc[0])
    print({FEATURES[f][0]: int(imp[f].sum()) for f in range(len(FEATURES)) if imp[f].any()})


# the tree helpers are the UK edition's
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("uk_analyse", ROOT.parent / "universities" / "scripts" / "analyse.py")
_uk = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_uk)
tree_json, leaf_distances, _walk, clade_families = _uk.tree_json, _uk.leaf_distances, _uk._walk, _uk.clade_families


def read_bonsai():
    final = sorted(BOUT.glob("final_bonsai*"))
    if not final:
        raise SystemExit("No Bonsai result in data/bonsai_output (run scripts/run_bonsai.sh)")
    f = final[-1]
    edges = pd.read_csv(f / "edgeInfo.txt", sep="\t", header=None, names=["a", "b", "len"])
    verts = pd.read_csv(f / "vertInfo.txt", sep="\t")
    nwk = next(f.glob("*.nwk")).read_text().strip()
    return f, edges, verts, nwk


def ranking_analysis(u, Z, scores, emb, emb3, D_feat, D_tree, fam, fam_label):
    """How the rankings line up with the measures, PCA, UMAP and the Bonsai tree."""
    from scipy.spatial.distance import pdist, squareform
    from scipy.stats import spearmanr
    from sklearn.linear_model import Ridge, RidgeCV
    from sklearn.model_selection import KFold, cross_val_predict
    measures = [c for c, _, _ in FEATURES] + ["pc1", "pc2", "pc3"]
    M = {c: u[c].astype(float).to_numpy() for c, _, _ in FEATURES}
    for j in range(3):
        M[f"pc{j + 1}"] = scores[:, j]
    rank = {k: u[k].astype(float).to_numpy() for k in RANK_KEYS}
    standing = {k: -v for k, v in rank.items()}

    def rho(a, b):
        ok = ~np.isnan(a) & ~np.isnan(b)
        return round(float(spearmanr(a[ok], b[ok]).statistic), 3) if ok.sum() >= 8 else None

    corr = {k: {m: rho(standing[k], M[m]) for m in measures} for k in RANK_KEYS}
    agree = {a: {b: rho(standing[a], standing[b]) for b in RANK_KEYS} for a in RANK_KEYS}

    def knn_pred(D, y, k=5):
        ok = np.where(~np.isnan(y))[0]
        pred = np.full(len(y), np.nan)
        for i in ok:
            d = D[i, ok].copy()
            d[ok == i] = np.inf
            pred[i] = y[ok[np.argsort(d)[:k]]].mean()
        return pred
    one = lambda col: squareform(pdist(Z[:, [c for c, _, _ in FEATURES].index(col)][:, None]))
    pictures = [(f"All {len(FEATURES)} measures, no reduction", D_feat), ("PCA, first 2 components", squareform(pdist(scores[:, :2]))),
                ("PCA, first 3 components", squareform(pdist(scores[:, :3]))), ("UMAP 2D", squareform(pdist(emb))),
                ("UMAP 3D", squareform(pdist(emb3))), ("Bonsai tree", D_tree),
                ("AI exposure alone", one("ai")), ("Fame alone", one("fame"))]
    know = []
    for name, D in pictures:
        row = dict(method=name)
        for k in HEAD:
            row[k] = rho(knn_pred(D, rank[k]), rank[k])
        know.append(row)
    tree_nb = {k: knn_pred(D_tree, rank[k]) for k in HEAD}

    # ridge model of the position from the standardised measures, scored out of sample (20-fold)
    models, preds, over, under = {}, {}, {}, {}
    for k in HEAD:
        y = rank[k]
        ok = ~np.isnan(y)
        alpha = float(RidgeCV(alphas=np.logspace(-2, 3, 40)).fit(Z[ok], y[ok]).alpha_)
        cv = KFold(n_splits=20, shuffle=True, random_state=1)
        loo = np.clip(cross_val_predict(Ridge(alpha=alpha), Z[ok], y[ok], cv=cv), 1, ok.sum())
        fit = Ridge(alpha=alpha).fit(Z[ok], y[ok])
        r2 = 1 - ((y[ok] - loo) ** 2).sum() / ((y[ok] - y[ok].mean()) ** 2).sum()
        coef = {FEATURES[i][0]: round(float(-fit.coef_[i]), 2) for i in range(len(FEATURES))}
        models[k] = dict(n=int(ok.sum()), alpha=round(alpha, 2), r2=round(float(r2), 3), rho=rho(-loo, -y[ok]),
                         mae=round(float(np.mean(np.abs(y[ok] - loo))), 1), coef=coef)
        p = np.full(len(y), np.nan)
        p[ok] = loo
        preds[k] = p
        res = y - p
        idx = np.where(ok)[0]
        o = idx[np.argsort(res[idx])]
        over[k] = [dict(id=u.id[i], rank=int(y[i]), pred=round(float(p[i]), 1)) for i in o[:10]]
        under[k] = [dict(id=u.id[i], rank=int(y[i]), pred=round(float(p[i]), 1)) for i in o[::-1][:10]]

    families = {}
    for f in sorted(set(fam)):
        sel = fam == f
        a = rank["rank_ea"][sel]; a = a[~np.isnan(a)]
        b = rank["rank_leiden"][sel]; b = b[~np.isnan(b)]
        families[fam_label(f)] = dict(n=int(len(a)), ea_med=float(np.median(a)) if len(a) else None,
                                      ea_q1=float(np.percentile(a, 25)) if len(a) else None,
                                      ea_q3=float(np.percentile(a, 75)) if len(a) else None,
                                      leiden_n=int(len(b)), leiden_med=float(np.median(b)) if len(b) else None,
                                      leiden_q1=float(np.percentile(b, 25)) if len(b) else None,
                                      leiden_q3=float(np.percentile(b, 75)) if len(b) else None)
    per = {}
    for i, x in enumerate(u.id):
        vals = [preds["rank_ea"][i], tree_nb["rank_ea"][i], preds["rank_leiden"][i], tree_nb["rank_leiden"][i]]
        if not all(np.isnan(v) for v in vals):
            per[x] = [None if np.isnan(v) else round(float(v), 1) for v in vals]
    return dict(
        list=[dict(key=k, label=l, short=sh, scope=sc, n=int((~np.isnan(rank[k])).sum())) for k, l, sh, sc in RANKINGS],
        measures=measures, corr=corr, agree=agree, know=know, models=models, over=over, under=under,
        families=families, per=per, retrieved="2026-12-07",
    )


def finish():
    from sklearn.decomposition import PCA
    import umap
    from scipy.spatial.distance import pdist, squareform
    from scipy.stats import spearmanr
    u = load()
    X, S, imp = matrices(u)
    Z = X.T
    pca = PCA(n_components=min(10, Z.shape[1])).fit(Z)
    comps = pca.components_.copy()
    for j in range(comps.shape[0]):
        if comps[j, np.argmax(np.abs(comps[j]))] < 0:
            comps[j] *= -1
    scores = Z @ comps.T
    emb = umap.UMAP(n_neighbors=15, min_dist=0.25, random_state=42).fit_transform(Z)
    emb3 = umap.UMAP(n_components=3, n_neighbors=15, min_dist=0.25, random_state=42).fit_transform(Z)
    folder, edges, verts, nwk = read_bonsai()
    tree = tree_json(edges, verts)
    leaves = list(u.id)
    D_tree = leaf_distances(tree, leaves)
    fam_raw = clade_families(tree, leaves, k=7, min_size=15)
    real = sorted({f for f in fam_raw if f > 0}, key=lambda f: u.ai.values[fam_raw == f].mean())
    fam = np.array([real.index(f) + 1 if f > 0 else len(real) + 1 for f in fam_raw])
    outlier_family = len(real) + 1 if (fam_raw == 0).any() else None
    fam_label = lambda f: "Small branches" if f == outlier_family else f"Family {f}"
    families = {}
    Zobs = np.where(imp.T, np.nan, Z)   # family profiles from observed values only, not imputed ones
    for f in sorted(set(fam)):
        zf = np.nan_to_num(np.nanmean(Zobs[fam == f], axis=0))
        zf[(~np.isnan(Zobs[fam == f])).sum(axis=0) < max(5, 0.25 * (fam == f).sum())] = 0   # too few observed: no claim
        top = np.argsort(-np.abs(zf))[:3]
        desc = ", ".join(PHRASE[FEATURES[i][0]][1 if zf[i] > 0 else 0] for i in top)
        idx = np.where(fam == f)[0]
        members = sorted(idx, key=lambda i: -np.nan_to_num(u.fame.values[i]))
        cc = u.region.values[idx]
        top_c = pd.Series(cc).value_counts().head(3)
        families[fam_label(f)] = dict(n=int(len(idx)), desc=desc, profile=[round(float(v), 3) for v in zf],
                                      ai=round(float(u.ai.values[idx].mean()), 4),
                                      regions=[[c, int(n)] for c, n in top_c.items()],
                                      members=[u.id[i] for i in members])
    D_feat = squareform(pdist(Z))
    iu = np.triu_indices(len(Z), 1)

    def knn_kept(D, k=10):
        def nn(Mx):
            Mx = Mx.copy(); np.fill_diagonal(Mx, np.inf); return np.argsort(Mx, axis=1)[:, :k]
        a, b = nn(D_feat), nn(D)
        return float(np.mean([len(set(a[i]) & set(b[i])) / k for i in range(len(D))]))
    methods = [("Bonsai tree (distance along branches)", D_tree), ("PCA, first 2 components", squareform(pdist(scores[:, :2]))),
               ("PCA, first 3 components", squareform(pdist(scores[:, :3]))), ("UMAP 2D", squareform(pdist(emb))), ("UMAP 3D", squareform(pdist(emb3)))]
    fidelity = [dict(method=m, rho=round(float(spearmanr(D_feat[iu], D[iu]).statistic), 3), knn=round(knn_kept(D), 3)) for m, D in methods]
    rankings = ranking_analysis(u, Z, scores, emb, emb3, D_feat, D_tree, fam, fam_label)
    place = u.place.to_numpy()

    def eta2(v):
        """Share of a score's variance that lies between places (1 = place alone sets it)."""
        m = v.mean()
        return round(float(sum((place == p).sum() * (v[place == p].mean() - m) ** 2 for p in set(place)) / ((v - m) ** 2).sum()), 3)

    def same_place(D, k=10):
        Mx = D.copy(); np.fill_diagonal(Mx, np.inf); nn = np.argsort(Mx, axis=1)[:, :k]
        return round(float(np.mean([(place[nn[i]] == place[i]).mean() for i in range(len(D))])), 3)
    shares = pd.Series(place).value_counts(normalize=True)
    place_check = dict(
        eta2={f"pc{j + 1}": eta2(scores[:, j]) for j in range(4)},
        eta2_measures={c: eta2(Z[:, i]) for i, (c, _, _) in enumerate(FEATURES)},
        same_place_expected=round(float(sum(shares ** 2)), 3),
        same_place={m: same_place(D) for m, D in [("All measures", D_feat), ("UMAP 2D", squareform(pdist(emb))), ("Bonsai tree", D_tree)]},
        family_places={fam_label(f): {p: int(((fam == f) & (place == p)).sum()) for p in REGION_NAME} for f in sorted(set(fam))},
        by_place={p: {c: (None if pd.isna(u[c][place == p].median()) else round(float(u[c][place == p].median()), 3)) for c, _, _ in FEATURES} for p in REGION_NAME},
    )
    near = {}
    for i, x in enumerate(leaves):
        near[x] = [leaves[j] for j in [j for j in np.argsort(D_tree[i]) if j != i][:5]]
    meta_b = pd.read_csv(folder / "metadata_bonsai.txt")
    n_internal = sum(1 for _ in _walk(tree)) - len(leaves)
    tree_stats = dict(leaves=len(leaves), internal=n_internal, total_length=round(float(sum(n["len"] for n in _walk(tree))), 3),
                      loglik=round(float(meta_b["finalLoglik"].iloc[0]), 1), seconds=round(float(meta_b["reconsTime"].iloc[0]), 1))
    out = dict(
        features=[dict(key=c, label=l, log=t in ("log", "log1p")) for c, t, l in FEATURES],
        pca=dict(explained=[round(float(e), 4) for e in pca.explained_variance_ratio_],
                 loadings=[{FEATURES[i][0]: round(float(comps[j, i]), 4) for i in range(len(FEATURES))} for j in range(4)],
                 corr=np.round(np.corrcoef(Z, rowvar=False), 3).tolist()),
        tree=tree, bonsai_folder=folder.name, newick=nwk, families=families, fidelity=fidelity, tree_stats=tree_stats, near=near,
        rankings=rankings, fame_source=u.fame_source.iloc[0], pairs=int(len(iu[0])), place_check=place_check,
        bonsai_version=(BOUT / "bonsai_version.txt").read_text().strip() if (BOUT / "bonsai_version.txt").exists() else "",
        imputed={u.id[i]: [FEATURES[f][0] for f in range(len(FEATURES)) if imp[f, i]] for i in range(len(u)) if imp[:, i].any()},
    )
    emb_df = pd.DataFrame({"id": u.id, "pc1": scores[:, 0], "pc2": scores[:, 1], "pc3": scores[:, 2],
                           "umap1": emb[:, 0], "umap2": emb[:, 1], "umap3d1": emb3[:, 0], "umap3d2": emb3[:, 1], "umap3d3": emb3[:, 2],
                           "family": [fam_label(f) for f in fam]}).round(4)
    emb_df.to_csv(DATA / "embeddings.csv", index=False)
    json.dump(out, open(DATA / "analysis.json", "w"))
    write_data_js(u, emb_df, out)
    print("PCA explained:", [round(e * 100, 1) for e in pca.explained_variance_ratio_[:5]])
    for j in range(3):
        L = sorted(out["pca"]["loadings"][j].items(), key=lambda kv: -abs(kv[1]))[:5]
        print(f"PC{j + 1}", L)
    for k2, v in families.items():
        print(k2, v["n"], v["desc"], v["ai"], v["regions"])
    for f in fidelity:
        print(f)
    print(tree_stats)
    R = rankings
    print("rankings n:", {r["key"]: r["n"] for r in R["list"]})
    print("AI vs world/Leiden standing:", R["corr"]["rank_ea"]["ai"], R["corr"]["rank_leiden"]["ai"], "PC1:", R["corr"]["rank_ea"]["pc1"], R["corr"]["rank_leiden"]["pc1"])
    print("place check:", place_check["eta2"], "same-place neighbours:", place_check["same_place"], "expected", place_check["same_place_expected"])
    print("place share of each measure's variance:", place_check["eta2_measures"])
    print("families by place:", place_check["family_places"])
    from scipy.stats import spearmanr as _sr
    print("AI correlates:", sorted(((c, round(float(_sr(u.ai, u[c], nan_policy="omit").statistic), 2)) for c, _, _ in FEATURES if c != "ai"), key=lambda kv: -abs(kv[1]))[:6])
    for k in R["know"]:
        print(k)
    for k, m in R["models"].items():
        print(k, {a: m[a] for a in ("n", "alpha", "r2", "rho", "mae")}, sorted(m["coef"].items(), key=lambda kv: -abs(kv[1]))[:6])
    nm = dict(zip(u.id, u.short))
    print("over (ea):", [(nm[o["id"]], o["rank"], o["pred"]) for o in R["over"]["rank_ea"][:6]])
    print("under (ea):", [(nm[o["id"]], o["rank"], o["pred"]) for o in R["under"]["rank_ea"][:6]])


def write_data_js(u, emb, analysis):
    fl = pd.read_csv(DATA / "fields.csv", dtype={"id": str, "narrow": str})
    by_u = {k: g.sort_values("share", ascending=False) for k, g in fl.groupby("id")}
    e = emb.set_index("id")
    num_cols = ["grads", "masters", "doctors", "ai", "physical", "women", "foreign", "phd_rate", "student_faculty",
                "breadth", "n_fields", "stem", "health", "arts_hums", "business", "education", "pubs", "top10", "fame",
                "sitelinks", "age", "founded", "leiden_p", "leiden_top10", "ai_narrow", "ai_broad"] + RANK_KEYS
    unis = []
    for _, r in u.iterrows():
        d = {c: (None if pd.isna(r[c]) else (round(float(r[c]), 4) if isinstance(r[c], (float, np.floating)) else (int(r[c]) if isinstance(r[c], (int, np.integer)) else r[c]))) for c in num_cols}
        for c in ["pc1", "pc2", "pc3", "umap1", "umap2", "umap3d1", "umap3d2", "umap3d3"]:
            d[c] = float(e.loc[r.id, c])
        d["family"] = e.loc[r.id, "family"]
        d["region"] = r.place
        d["control"] = r.control
        d["kind"] = r.kind
        d["pubs_est"], d["top10_est"] = bool(r.pubs_est), bool(r.top10_est)
        d["source"] = "proxy" if r.proxy else "grads"
        g = by_u.get(r.id)
        flds = [] if g is None else [[x.narrow, round(float(x.share), 4), round(float(x.ai), 4), round(float(x.physical), 1)] for x in g.itertuples() if x.share >= 0.005]
        unis.append(dict(id=r.id, name=r["name"], short=r["short"], local=r.local if isinstance(r.local, str) else "", place=r.place, place_name=REGION_NAME[r.place],
                         field_source=r.field_source,
                         city=r["where"] if isinstance(r["where"], str) else "", kind=r.kind, control=r.control,
                         campuses=int(r.campuses) if pd.notna(r.campuses) else 1,
                         rank_the=r.rank_the_printed, rank_arwu=r.rank_arwu_printed,
                         wiki=[r.enwiki, "en"] if isinstance(r.enwiki, str) and r.enwiki else None,
                         wikidata=r.wikidata if isinstance(r.wikidata, str) else "", dims=d, fields=flds))
    meta = dict(built="2026-12-25", proxy_sd=PROXY_SD, n=len(unis), regions=REGION_NAME, fields={n: I.narrow_name(n) for n in sorted(fl.narrow.unique())},
                fame_source=analysis["fame_source"],
                field_ai={c: round(float(v), 4) for c, v in fl.groupby("narrow").apply(lambda x: (x.share * x.ai).sum() / x.share.sum(), include_groups=False).items()})
    blob = dict(meta=meta, analysis=analysis, universities=unis)
    (ROOT / "data.js").write_text("window.UNIS = " + json.dumps(blob, separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8")
    print("data.js", round((ROOT / "data.js").stat().st_size / 1024), "KB")
    # a small file for the preview on the site's home page: AI exposure, fame, place, short name
    pv = [[x["dims"]["ai"], x["dims"]["fame"], x["dims"]["region"], x["short"]] for x in unis if x["dims"]["fame"]]
    (ROOT / "preview.js").write_text("window.ED_EA = " + json.dumps(dict(n=len(unis), fame=meta["fame_source"], pts=pv), separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8")


if __name__ == "__main__":
    {"prepare": prepare, "finish": finish}[sys.argv[1]]()
