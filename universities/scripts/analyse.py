"""
High-dimensional analysis: features, uncertainties, PCA, UMAP, and Bonsai input/output.

    python3 scripts/analyse.py prepare      # writes data/bonsai_input/ (features + error bars)
    (run Bonsai: scripts/run_bonsai.sh)
    python3 scripts/analyse.py finish       # PCA, UMAP, reads the Bonsai tree, writes data.js

Features are z-scored across universities. Each value also gets a standard deviation (in the same
z units) describing how sure we are of it: sampling error from the number of graduates or survey
responses where we can compute it, an allowance for the subject-to-job assumptions behind the AI
and hands-on measures, and a very wide error bar where a value is missing and had to be imputed.
Bonsai uses these error bars; PCA and UMAP use the (imputed) values.
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
BIN = DATA / "bonsai_input"
BOUT = DATA / "bonsai_output"

# feature: (column, transform, label)
FEATURES = [
    ("ai", None, "AI exposure"),
    ("physical", None, "Hands-on work"),
    ("pay1", "log", "Pay after 1 year"),
    ("pay5", "log", "Pay after 5 years"),
    ("pay_growth", None, "Pay growth, years 1 to 5"),
    ("premium", None, "Pay premium over subject mix"),
    ("work_study5", None, "In work or study after 5 years"),
    ("further_study1", None, "Further study after 1 year"),
    ("women", None, "Women among graduates"),
    ("polar4_q1", None, "From low-participation areas"),
    ("entry", None, "Entry grades"),
    ("breadth", None, "Subject breadth"),
    ("stem", None, "STEM share"),
    ("health", None, "Health share"),
    ("arts_hums", None, "Arts & humanities share"),
    ("nss", None, "Student satisfaction"),
    ("ref_gpa", None, "Research quality (REF GPA)"),
    ("research_power", "log", "Research power"),
    ("fame", "log", "Fame (Wikipedia views)"),
    ("size", "log", "Size (graduates)"),
]
PHRASE = {"ai": ("less AI exposure", "more AI exposure"), "physical": ("more desk-based", "more hands-on"),
          "pay1": ("lower early pay", "higher early pay"), "pay5": ("lower pay at 5 years", "higher pay at 5 years"),
          "pay_growth": ("flatter pay growth", "steeper pay growth"), "premium": ("pay below subject mix", "pay above subject mix"),
          "work_study5": ("fewer in work or study", "more in work or study"), "further_study1": ("fewer go on studying", "more go on studying"),
          "women": ("fewer women", "more women"), "polar4_q1": ("fewer from low-participation areas", "more from low-participation areas"),
          "entry": ("lower entry grades", "higher entry grades"), "breadth": ("more specialist", "broader subject range"),
          "stem": ("less STEM", "more STEM"), "health": ("less health", "more health"), "arts_hums": ("fewer arts & humanities", "more arts & humanities"),
          "nss": ("less satisfied students", "more satisfied students"), "ref_gpa": ("lower research GPA", "higher research GPA"),
          "research_power": ("less research", "more research"), "fame": ("less famous", "more famous"), "size": ("smaller", "bigger")}
MODEL_SD = {"ai": 0.3, "physical": 0.3, "breadth": 0.1, "premium": 0.15, "pay_growth": 0.15, "ref_gpa": 0.15,
            "research_power": 0.1, "fame": 0.1, "size": 0.02}  # in z units, on top of sampling error
IMPUTED_SD = 5.0   # effectively "unknown" for Bonsai
FLOOR_SD = 0.05

# league tables, compared with the analysis but never fed into it
# key, column in rankings_wikipedia.csv (None = built here), label, short label, scope
RANKINGS = [
    ("rank_uk", None, "UK league tables, average position", "UK average", "uk"),
    ("rank_cug", "Complete", "Complete University Guide 2027", "Complete Guide", "uk"),
    ("rank_guardian", "The_Guardian", "Guardian University Guide 2027", "Guardian", "uk"),
    ("rank_times", "Times/Sunday_Times", "Times & Sunday Times Good University Guide 2027", "Times", "uk"),
    ("rank_world", None, "World rankings, position among UK universities (QS and THE)", "World, UK position", "world"),
    ("rank_qs", "QS_W", "QS World University Rankings 2027", "QS", "world"),
    ("rank_the", "THE_W", "THE World University Rankings 2026", "THE", "world"),
    ("rank_arwu", "ARWU_W", "Academic Ranking of World Universities (ARWU) 2026", "ARWU", "world"),
]
RANK_KEYS = [r[0] for r in RANKINGS]


def rank_number(s):
    """'12', '12=', '=12', '12th' -> 12; a band '151–200' -> its midpoint; '1501+' -> 1501."""
    nums = [float(x) for x in re.findall(r"\d+", str(s or ""))]
    if not nums:
        return np.nan
    return (nums[0] + nums[1]) / 2 if len(nums) >= 2 else nums[0]


def load_rankings(u):
    r = pd.read_csv(DATA / "sources" / "rankings_wikipedia.csv", dtype=str).fillna("").set_index("ukprn")
    for key, col, *_ in RANKINGS:
        if col:
            u[key] = u.ukprn.map(r[col].map(rank_number)).astype(float)
    nat = u[["rank_cug", "rank_guardian", "rank_times"]]
    u["rank_uk"] = nat.mean(axis=1).where(nat.notna().sum(axis=1) >= 2).rank(method="min")
    u["rank_world"] = np.log(u[["rank_qs", "rank_the"]]).mean(axis=1).rank(method="min")
    return u


def load():
    u = pd.read_csv(DATA / "universities.csv", dtype={"ukprn": str})
    w = pd.read_csv(DATA / "sources" / "wikipedia_pageviews.csv", dtype={"ukprn": str})
    u = u.merge(w[["ukprn", "wikipedia_title", "views_12m"]], on="ukprn", how="left")
    u["fame"] = pd.to_numeric(u.views_12m, errors="coerce")
    u["size"] = u.grads
    u["research_power"] = u.ref_gpa * u.ref_fte
    # sample sizes for sampling errors
    leo = pd.read_csv(DATA / "sources" / "dfe_leo_2022-23_provider_subject.csv", dtype=str)
    leo = leo[(leo.cah2_code == "Total") & (leo.provider_type == "HEI") & (leo.ukprn != "Total")].drop_duplicates(["ukprn", "YAG"])
    for c in ["grads", "grads_earnings_include", "earnings_LQ", "earnings_UQ", "earnings_median"]:
        leo[c] = pd.to_numeric(leo[c], errors="coerce")
    for yag in (1, 5):
        x = leo[leo.YAG == str(yag)].set_index("ukprn")
        u[f"n{yag}"] = u.ukprn.map(x.grads)
        u[f"ne{yag}"] = u.ukprn.map(x.grads_earnings_include)
        u[f"iqr{yag}"] = u.ukprn.map(np.log(x.earnings_UQ) - np.log(x.earnings_LQ))
    nss = pd.read_csv(DATA / "sources" / "ofs_nss_2026_provider_all_undergraduates.csv", dtype=str)
    nss["r"] = pd.to_numeric(nss.Responses, errors="coerce")
    u["nss_n"] = u.ukprn.map(nss[nss.Question.str.startswith("Theme")].groupby("UKPRN").r.mean())
    return load_rankings(u)


def matrices(u):
    X, S, imputed = [], [], []
    for col, tr, _ in FEATURES:
        v = u[col].astype(float).to_numpy()
        miss = np.isnan(v) | (tr == "log") & (v <= 0)
        v = np.where(miss, np.nan, v)
        if tr == "log":
            v = np.log(v)
        med = np.nanmedian(v)
        v = np.where(np.isnan(v), med, v)
        mu, sd = v.mean(), v.std()
        z = (v - mu) / sd
        # sampling error in raw units, then in z units
        se = np.zeros_like(z)
        p = u[col].astype(float).to_numpy() / 100
        if col in ("work_study5",):
            se = np.sqrt(np.clip(p * (1 - p), 1e-4, None) / u.n5.clip(lower=1)) * 100 / sd
        elif col in ("further_study1", "women", "polar4_q1"):
            se = np.sqrt(np.clip(p * (1 - p), 1e-4, None) / u.n1.clip(lower=1)) * 100 / sd
        elif col in ("stem", "health", "arts_hums"):
            se = np.sqrt(np.clip(p * (1 - p), 1e-4, None) / (3 * u.n1.clip(lower=1))) * 100 / sd
        elif col == "nss":
            se = np.sqrt(np.clip(p * (1 - p), 1e-4, None) / u.nss_n.fillna(50).clip(lower=10)) * 100 / sd
        elif col in ("pay1", "pay5"):
            y = 1 if col == "pay1" else 5
            # SE of a median ~ 1.253 * sigma / sqrt(n), sigma ~ IQR / 1.349 (on the log scale)
            se = 1.253 * (u[f"iqr{y}"].fillna(0.6) / 1.349) / np.sqrt(u[f"ne{y}"].fillna(50).clip(lower=10)) / sd
        elif col == "entry":
            se = 60 / np.sqrt(u.n1.clip(lower=10)) / sd
        se = np.sqrt(np.asarray(se, dtype=float) ** 2 + MODEL_SD.get(col, 0) ** 2)
        se = np.where(miss, IMPUTED_SD, np.maximum(se, FLOOR_SD))
        X.append(z); S.append(se); imputed.append(miss)
    return np.array(X), np.array(S), np.array(imputed)


def prepare():
    u = load()
    X, S, imp = matrices(u)
    BIN.mkdir(parents=True, exist_ok=True)
    np.savetxt(BIN / "features.txt", X, delimiter="\t", fmt="%.6f")
    np.savetxt(BIN / "standard_deviations.txt", S, delimiter="\t", fmt="%.6f")
    (BIN / "cellID.txt").write_text("\n".join(u.ukprn) + "\n")
    (BIN / "geneID.txt").write_text("\n".join(c for c, _, _ in FEATURES) + "\n")
    print("Bonsai input:", X.shape, "imputed cells:", int(imp.sum()))


def read_bonsai():
    final = sorted(BOUT.glob("final_bonsai*"))
    if not final:
        raise SystemExit("No Bonsai result in data/bonsai_output (run scripts/run_bonsai.sh)")
    f = final[-1]
    edges = pd.read_csv(f / "edgeInfo.txt", sep="\t", header=None, names=["a", "b", "len"])
    verts = pd.read_csv(f / "vertInfo.txt", sep="\t")
    nwk = next(f.glob("*.nwk")).read_text().strip()
    return f, edges, verts, nwk


def tree_json(edges, verts):
    """Root the Bonsai tree at its root vertex (vertInd 0) and return a nested dict."""
    cols = list(edges.columns)
    a, b, ln = cols[0], cols[1], cols[2]
    name = dict(zip(verts.iloc[:, verts.columns.get_loc("vertInd")], verts["vertName"]))
    adj = {}
    for _, e in edges.iterrows():
        adj.setdefault(int(e[a]), []).append((int(e[b]), float(e[ln])))
        adj.setdefault(int(e[b]), []).append((int(e[a]), float(e[ln])))
    root = 0 if 0 in adj else min(adj)

    def build(v, parent, length):
        kids = [build(c, v, l) for c, l in adj[v] if c != parent]
        node = {"id": int(v), "len": round(length, 5)}
        nm = str(name.get(v, ""))
        if not kids:
            node["leaf"] = nm
        else:
            node["children"] = kids
        return node
    sys.setrecursionlimit(10000)
    return build(root, None, 0.0)


def leaf_distances(tree, leaves):
    """Patristic distances between leaves along the tree."""
    depth, path = {}, {}
    def walk(n, d, anc):
        anc = anc + [n["id"]]
        dist = d + n["len"]
        depth[n["id"]] = dist
        if "leaf" in n:
            path[n["leaf"]] = anc
        for c in n.get("children", []):
            walk(c, dist, anc)
    walk(tree, 0.0, [])
    idx = {l: i for i, l in enumerate(leaves)}
    D = np.zeros((len(leaves), len(leaves)))
    for i, x in enumerate(leaves):
        for j in range(i + 1, len(leaves)):
            y = leaves[j]
            px, py = path[x], path[y]
            k = 0
            while k < min(len(px), len(py)) and px[k] == py[k]:
                k += 1
            lca = px[k - 1]
            D[i, j] = D[j, i] = depth[px[-1]] + depth[py[-1]] - 2 * depth[lca]
    return D


def _walk(n):
    yield n
    for c in n.get("children", []):
        yield from _walk(c)


def clade_families(tree, leaves, k=7, min_size=6):
    """Cut the Bonsai tree into clades, top-down: keep splitting the biggest clade into its child
    clades; child branches with fewer than min_size universities go to an 'outliers' group (0)."""
    def leafset(n):
        return [n["leaf"]] if "leaf" in n else [x for c in n["children"] for x in leafset(c)]
    clades, outliers = [tree], []
    while len(clades) < k:
        splittable = [c for c in clades if "children" in c]
        if not splittable:
            break
        big = max(splittable, key=lambda c: len(leafset(c)))
        clades.remove(big)
        for c in big["children"]:
            (clades if len(leafset(c)) >= min_size else outliers).append(c)
    lab = {}
    for i, c in enumerate(clades, start=1):
        for x in leafset(c):
            lab[x] = i
    for c in outliers:
        for x in leafset(c):
            lab[x] = 0
    return np.array([lab[x] for x in leaves])


def ranking_analysis(u, Z, scores, emb, emb3, D_feat, D_tree, fam, fam_label):
    """How the league tables line up with the 20 measures, PCA, UMAP and the Bonsai tree."""
    from scipy.spatial.distance import pdist, squareform
    from scipy.stats import spearmanr
    from sklearn.linear_model import Ridge, RidgeCV
    from sklearn.model_selection import LeaveOneOut, cross_val_predict
    measures = [c for c, _, _ in FEATURES] + ["pc1", "pc2", "pc3"]
    M = {c: u[c].astype(float).to_numpy() for c, _, _ in FEATURES}
    for j in range(3):
        M[f"pc{j + 1}"] = scores[:, j]
    rank = {k: u[k].astype(float).to_numpy() for k in RANK_KEYS}
    standing = {k: -v for k, v in rank.items()}  # higher = placed higher in the table

    def rho(a, b):
        ok = ~np.isnan(a) & ~np.isnan(b)
        return round(float(spearmanr(a[ok], b[ok]).statistic), 3) if ok.sum() >= 8 else None

    corr = {k: {m: rho(standing[k], M[m]) for m in measures} for k in RANK_KEYS}
    agree = {a: {b: rho(standing[a], standing[b]) for b in RANK_KEYS} for a in RANK_KEYS}

    # how much of the table each picture already "knows": predict a university's position from its
    # 5 nearest ranked neighbours in that picture, then compare with its real position
    def knn_pred(D, y, k=5):
        ok = np.where(~np.isnan(y))[0]
        pred = np.full(len(y), np.nan)
        for i in ok:
            d = D[i, ok].copy()
            d[ok == i] = np.inf
            pred[i] = y[ok[np.argsort(d)[:k]]].mean()
        return pred
    one = lambda col: squareform(pdist(Z[:, [c for c, _, _ in FEATURES].index(col)][:, None]))
    pictures = [("All 20 measures, no reduction", D_feat), ("PCA, first 2 components", squareform(pdist(scores[:, :2]))),
                ("PCA, first 3 components", squareform(pdist(scores[:, :3]))), ("UMAP 2D", squareform(pdist(emb))),
                ("UMAP 3D", squareform(pdist(emb3))), ("Bonsai tree", D_tree),
                ("AI exposure alone", one("ai")), ("Entry grades alone", one("entry"))]
    know = []
    for name, D in pictures:
        row = dict(method=name)
        for k in ("rank_uk", "rank_world"):
            row[k] = rho(knn_pred(D, rank[k]), rank[k])
        know.append(row)
    tree_nb = {k: knn_pred(D_tree, rank[k]) for k in ("rank_uk", "rank_world")}

    # a ridge model of the position from the 20 standardised measures, scored leave-one-out
    models, preds, over, under = {}, {}, {}, {}
    for k in ("rank_uk", "rank_world"):
        y = rank[k]
        ok = ~np.isnan(y)
        alpha = float(RidgeCV(alphas=np.logspace(-2, 3, 40)).fit(Z[ok], y[ok]).alpha_)
        loo = cross_val_predict(Ridge(alpha=alpha), Z[ok], y[ok], cv=LeaveOneOut())
        loo = np.clip(loo, 1, ok.sum())
        fit = Ridge(alpha=alpha).fit(Z[ok], y[ok])
        r2 = 1 - ((y[ok] - loo) ** 2).sum() / ((y[ok] - y[ok].mean()) ** 2).sum()
        # coefficient in places per standard deviation; positive = lifts a university up the table
        coef = {FEATURES[i][0]: round(float(-fit.coef_[i]), 2) for i in range(len(FEATURES))}
        models[k] = dict(n=int(ok.sum()), alpha=round(alpha, 2), r2=round(float(r2), 3), rho=rho(-loo, -y[ok]),
                         mae=round(float(np.mean(np.abs(y[ok] - loo))), 1), coef=coef)
        p = np.full(len(y), np.nan)
        p[ok] = loo
        preds[k] = p
        res = y - p  # negative = placed higher than its profile predicts
        idx = np.where(ok)[0]
        o = idx[np.argsort(res[idx])]
        over[k] = [dict(id=u.ukprn[i], rank=int(y[i]), pred=round(float(p[i]), 1)) for i in o[:10]]
        under[k] = [dict(id=u.ukprn[i], rank=int(y[i]), pred=round(float(p[i]), 1)) for i in o[::-1][:10]]

    families = {}
    for f in sorted(set(fam)):
        sel = fam == f
        r_uk = rank["rank_uk"][sel]
        r_uk = r_uk[~np.isnan(r_uk)]
        r_w = rank["rank_world"][sel]
        r_w = r_w[~np.isnan(r_w)]
        families[fam_label(f)] = dict(n=int(len(r_uk)), uk_med=float(np.median(r_uk)) if len(r_uk) else None,
                                      uk_q1=float(np.percentile(r_uk, 25)) if len(r_uk) else None,
                                      uk_q3=float(np.percentile(r_uk, 75)) if len(r_uk) else None,
                                      world_n=int(len(r_w)), world_med=float(np.median(r_w)) if len(r_w) else None)
    per = {}
    for i, x in enumerate(u.ukprn):
        vals = [preds["rank_uk"][i], tree_nb["rank_uk"][i], preds["rank_world"][i], tree_nb["rank_world"][i]]
        if not all(np.isnan(v) for v in vals):
            per[x] = [None if np.isnan(v) else round(float(v), 1) for v in vals]
    return dict(
        list=[dict(key=k, label=l, short=sh, scope=sc, n=int((~np.isnan(rank[k])).sum())) for k, _, l, sh, sc in RANKINGS],
        measures=measures, corr=corr, agree=agree, know=know, models=models, over=over, under=under,
        families=families, per=per, retrieved="2026-12-06",
    )


def finish():
    from sklearn.decomposition import PCA
    from sklearn.cluster import AgglomerativeClustering
    import umap
    u = load()
    X, S, imp = matrices(u)
    Z = X.T  # universities x features
    pca = PCA(n_components=min(10, Z.shape[1])).fit(Z)
    comps = pca.components_.copy()
    for j in range(comps.shape[0]):  # biggest loading positive
        if comps[j, np.argmax(np.abs(comps[j]))] < 0:
            comps[j] *= -1
    scores = Z @ comps.T
    emb = umap.UMAP(n_neighbors=12, min_dist=0.25, random_state=42, metric="euclidean").fit_transform(Z)
    emb3 = umap.UMAP(n_components=3, n_neighbors=12, min_dist=0.25, random_state=42).fit_transform(Z)
    folder, edges, verts, nwk = read_bonsai()
    tree = tree_json(edges, verts)
    leaves = list(u.ukprn)
    D_tree = leaf_distances(tree, leaves)
    fam_raw = clade_families(tree, leaves, k=7, min_size=6)
    fam = fam_raw
    # order families by mean AI exposure so the labels read sensibly (0 = small outlying branches, kept last)
    real = sorted({f for f in fam if f > 0}, key=lambda f: u.ai.values[fam == f].mean())
    fam = np.array([real.index(f) + 1 if f > 0 else len(real) + 1 for f in fam])
    outlier_family = len(real) + 1 if (fam_raw == 0).any() else None
    # describe each family by the measures where its average z-score stands out most
    fam_label = lambda f: "Small branches" if f == outlier_family else f"Family {f}"
    families = {}
    for f in sorted(set(fam)):
        zf = Z[fam == f].mean(axis=0)
        top = np.argsort(-np.abs(zf))[:3]
        desc = ", ".join(PHRASE[FEATURES[i][0]][1 if zf[i] > 0 else 0] for i in top)
        idx = np.where(fam == f)[0]
        members = sorted(idx, key=lambda i: -(u.fame.values[i] if u.fame.values[i] == u.fame.values[i] else 0))
        families[fam_label(f)] = dict(n=int(len(idx)), desc=desc, profile=[round(float(v), 3) for v in zf],
                                      ai=round(float(u.ai.values[idx].mean()), 4), pay5=float(np.nanmedian(u.pay5.values[idx])),
                                      members=[u.ukprn[i] for i in members])
    # how faithfully each 2D/3D picture keeps the real distances between universities in all 20 measures
    from scipy.spatial.distance import pdist, squareform
    from scipy.stats import spearmanr
    D_feat = squareform(pdist(Z))
    iu = np.triu_indices(len(Z), 1)
    def knn_kept(D, k=10):
        def nn(M):
            M = M.copy(); np.fill_diagonal(M, np.inf); return np.argsort(M, axis=1)[:, :k]
        a, b = nn(D_feat), nn(D)
        return float(np.mean([len(set(a[i]) & set(b[i])) / k for i in range(len(D))]))
    methods = [("Bonsai tree (distance along branches)", D_tree), ("PCA, first 2 components", squareform(pdist(scores[:, :2]))),
               ("PCA, first 3 components", squareform(pdist(scores[:, :3]))), ("UMAP 2D", squareform(pdist(emb))), ("UMAP 3D", squareform(pdist(emb3)))]
    fidelity = [dict(method=m, rho=round(float(spearmanr(D_feat[iu], D[iu]).statistic), 3), knn=round(knn_kept(D), 3)) for m, D in methods]
    rankings = ranking_analysis(u, Z, scores, emb, emb3, D_feat, D_tree, fam, fam_label)
    near = {}
    for i, x in enumerate(leaves):
        order_i = [j for j in np.argsort(D_tree[i]) if j != i][:5]
        near[x] = [leaves[j] for j in order_i]
    meta_b = pd.read_csv(folder / "metadata_bonsai.txt")
    n_internal = sum(1 for _ in _walk(tree)) - len(leaves)
    tree_stats = dict(leaves=len(leaves), internal=n_internal, total_length=round(float(sum(n["len"] for n in _walk(tree))), 3),
                      loglik=round(float(meta_b["finalLoglik"].iloc[0]), 1), seconds=round(float(meta_b["reconsTime"].iloc[0]), 1))
    out = dict(
        features=[dict(key=c, label=l, log=t == "log") for c, t, l in FEATURES],
        pca=dict(explained=[round(float(e), 4) for e in pca.explained_variance_ratio_],
                 loadings=[{FEATURES[i][0]: round(float(comps[j, i]), 4) for i in range(len(FEATURES))} for j in range(4)],
                 corr=np.round(np.corrcoef(Z, rowvar=False), 3).tolist()),
        tree=tree, bonsai_folder=folder.name, newick=nwk, families=families, fidelity=fidelity, tree_stats=tree_stats, near=near,
        rankings=rankings,
        bonsai_version=(BOUT / "bonsai_version.txt").read_text().strip() if (BOUT / "bonsai_version.txt").exists() else "",
        imputed={u.ukprn[i]: [FEATURES[f][0] for f in range(len(FEATURES)) if imp[f, i]] for i in range(len(u)) if imp[:, i].any()},
    )
    emb_df = pd.DataFrame({"ukprn": u.ukprn, "pc1": scores[:, 0], "pc2": scores[:, 1], "pc3": scores[:, 2],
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
        print(k2, v["n"], v["desc"], v["ai"], v["pay5"])
    for f in fidelity:
        print(f)
    print(tree_stats)
    R = rankings
    print("rankings n:", {r["key"]: r["n"] for r in R["list"]})
    print("AI vs UK/world standing:", R["corr"]["rank_uk"]["ai"], R["corr"]["rank_world"]["ai"], "PC1:", R["corr"]["rank_uk"]["pc1"], R["corr"]["rank_world"]["pc1"])
    for k in R["know"]:
        print(k)
    for k, m in R["models"].items():
        print(k, {a: m[a] for a in ("n", "alpha", "r2", "rho", "mae")}, sorted(m["coef"].items(), key=lambda kv: -abs(kv[1]))[:6])
    print("over (uk):", [(u.loc[u.ukprn == o["id"], "short"].iloc[0], o["rank"], o["pred"]) for o in R["over"]["rank_uk"][:6]])
    print("under (uk):", [(u.loc[u.ukprn == o["id"], "short"].iloc[0], o["rank"], o["pred"]) for o in R["under"]["rank_uk"][:6]])
    print({f: (v["n"], v["uk_med"]) for f, v in R["families"].items()})


def write_data_js(u, emb, analysis):
    subj = pd.read_csv(DATA / "university_subjects.csv", dtype={"ukprn": str})
    subjects = pd.read_csv(DATA / "subjects.csv")
    e = emb.set_index("ukprn")
    num_cols = ["grads", "ai", "physical", "pay1", "pay3", "pay5", "pay_growth", "premium", "work_study5", "further_study1",
                "women", "polar4_q1", "entry", "breadth", "n_subjects", "stem", "health", "arts_hums", "nss", "ref_gpa",
                "ref_fte", "ref_4star", "research_power", "fame"] + RANK_KEYS
    unis = []
    for _, r in u.iterrows():
        d = {c: (None if pd.isna(r[c]) else (round(float(r[c]), 4) if isinstance(r[c], float) else r[c])) for c in num_cols}
        for c in ["pc1", "pc2", "pc3", "umap1", "umap2", "umap3d1", "umap3d2", "umap3d3"]:
            d[c] = float(e.loc[r.ukprn, c])
        d["family"] = e.loc[r.ukprn, "family"]
        d["nation"] = r.nation
        d["russell"] = "Russell Group" if r.russell else "Other universities"
        s = subj[subj.ukprn == r.ukprn]
        unis.append(dict(id=r.ukprn, name=r["name"], short=r["short"], region=r.region, wiki=r.wikipedia_title if isinstance(r.wikipedia_title, str) else "",
                         dims=d, subjects=[[x.cah2, round(float(x.share), 4), None if pd.isna(x.pay5) else int(x.pay5)] for x in s.itertuples()]))
    meta = dict(built="2026-12-06", n=len(unis),
                subjects={x.cah2: dict(name=x.subject, ai=x.ai, physical=x.physical, pay5=None if pd.isna(x.national_pay5) else int(x.national_pay5)) for x in subjects.itertuples()},
                sources=dict(
                    leo="Department for Education, LEO graduate outcomes provider level data, tax year 2022-23 (Open Government Licence v3.0).",
                    nss="Office for Students, National Student Survey 2026 (Open Government Licence v3.0).",
                    ref="REF 2021 results, quality profiles (UKRI/Research England).",
                    ai="Tomlinson et al., Working with AI, data v1.1, github.com/microsoft/working-with-ai (CC BY 4.0).",
                    wiki="Wikimedia pageviews API, English Wikipedia, user views Nov 2025 to Oct 2026.",
                    rankings="League-table positions as recorded in each university's Wikipedia rankings box (Complete University Guide 2027, Guardian 2027, Times/Sunday Times 2027, QS 2027, THE 2026, ARWU 2026), retrieved 6 December 2026.",
                    bonsai="Bonsai (de Groot, Morillo Leonardo, Pachkov & van Nimwegen), github.com/dhdegroot/Bonsai-data-representation (CC BY-NC 4.0)."))
    blob = dict(meta=meta, analysis=analysis, universities=unis)
    (ROOT / "data.js").write_text("window.UNIS = " + json.dumps(blob, separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8")
    print("data.js", round((ROOT / "data.js").stat().st_size / 1024), "KB")


if __name__ == "__main__":
    {"prepare": prepare, "finish": finish}[sys.argv[1]]()
