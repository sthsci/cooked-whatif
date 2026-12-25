"""
High-dimensional analysis of EU universities: features, uncertainties, PCA, UMAP, and Bonsai input/output.

    python3 scripts/analyse.py prepare      # writes data/bonsai_input/ (features + error bars)
    (run Bonsai: scripts/run_bonsai.sh)
    python3 scripts/analyse.py finish       # PCA, UMAP, reads the Bonsai tree, writes data.js

Same method as the UK edition (../universities/scripts/analyse.py). Features are z-scored across
institutions after trimming the most extreme 1% at each end. Each value gets a standard deviation
(in z units): sampling error from the number of graduates, students or papers behind it, an allowance
for assumptions (the field-to-job mixes behind AI exposure, estimated values), and a very wide error
bar where a value is missing and had to be imputed. Bonsai uses these error bars; PCA and UMAP use
the (imputed) values.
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
import eter  # noqa: E402
import fields as fd  # noqa: E402

YEAR = 2026
# feature: (column, transform, label)
FEATURES = [
    ("ai", None, "AI exposure"),
    ("physical", None, "Hands-on work"),
    ("women", None, "Women among graduates"),
    ("foreign", None, "International graduates"),
    ("erasmus_out", None, "Erasmus students abroad"),
    ("phd_rate", None, "Doctorates per 100 graduates"),
    ("breadth", None, "Field breadth"),
    ("stem", None, "STEM share"),
    ("health", None, "Health share"),
    ("arts_hums", None, "Arts & humanities share"),
    ("business", None, "Business & law share"),
    ("pubs", "log", "Research output (papers)"),
    ("top10", None, "Highly cited papers"),
    ("intl_copub", None, "International co-authorship"),
    ("industry_copub", None, "Industry co-authorship"),
    ("eu_projects", "log1p", "EU research projects"),
    ("student_staff", "log", "Students per academic staff"),
    ("fame", "log", "Fame (Wikipedia)"),
    ("size", "log", "Size (graduates)"),
    ("age", "log", "Age"),
]
PHRASE = {"ai": ("less AI exposure", "more AI exposure"), "physical": ("more desk-based", "more hands-on"),
          "women": ("fewer women", "more women"), "foreign": ("fewer international graduates", "more international graduates"),
          "erasmus_out": ("fewer Erasmus students abroad", "more Erasmus students abroad"),
          "phd_rate": ("fewer doctorates", "more doctorates"), "breadth": ("more specialist", "broader field range"),
          "stem": ("less STEM", "more STEM"), "health": ("less health", "more health"),
          "arts_hums": ("fewer arts & humanities", "more arts & humanities"), "business": ("less business & law", "more business & law"),
          "pubs": ("less research", "more research"), "top10": ("fewer highly cited papers", "more highly cited papers"),
          "intl_copub": ("less international co-authorship", "more international co-authorship"),
          "industry_copub": ("less industry co-authorship", "more industry co-authorship"),
          "eu_projects": ("fewer EU projects", "more EU projects"), "student_staff": ("fewer students per staff", "more students per staff"),
          "fame": ("less famous", "more famous"), "size": ("smaller", "bigger"), "age": ("younger", "older")}
MODEL_SD = {"ai": 0.3, "physical": 0.3, "breadth": 0.1, "fame": 0.1, "size": 0.02, "age": 0.02, "pubs": 0.05,
            "student_staff": 0.15, "eu_projects": 0.05}  # in z units, on top of sampling error
ESTIMATE_SD = 0.5   # extra, for values estimated a second way (field mix from papers, ETER citation share)
IMPUTED_SD = 5.0    # effectively "unknown" for Bonsai
FLOOR_SD = 0.05
TRIM = (1, 99)      # percentiles

REGION = {**{c: "N" for c in ["DK", "EE", "FI", "IE", "LV", "LT", "SE"]},
          **{c: "W" for c in ["AT", "BE", "CH", "FR", "DE", "LU", "NL"]},   # Switzerland sits with western Europe
          **{c: "S" for c in ["CY", "GR", "HR", "IT", "MT", "PT", "SI", "ES"]},
          **{c: "E" for c in ["BG", "CZ", "HU", "PL", "RO", "SK"]}}

# rankings, compared with the analysis but never fed into it: key, label, short label, scope
RANKINGS = [
    ("rank_eu", "World rankings, position among EU universities (THE and ARWU)", "World, EU position", "eu"),
    ("rank_the", "THE World University Rankings 2027", "THE", "eu"),
    ("rank_arwu", "Academic Ranking of World Universities (ARWU) 2025", "ARWU", "eu"),
    ("rank_leiden", "CWTS Leiden Ranking Open Edition 2026, EU position by highly cited papers", "Leiden", "leiden"),
]
RANK_KEYS = [r[0] for r in RANKINGS]
HEAD = ("rank_eu", "rank_leiden")


def load():
    u = pd.read_csv(DATA / "universities.csv", dtype={"id": str})
    pv = DATA / "sources" / "wikipedia_pageviews.csv"
    u["fame_source"] = "sitelinks"
    if pv.exists():
        w = pd.read_csv(pv, dtype={"eter_id": str}).drop_duplicates("eter_id").set_index("eter_id")
        if u.id.isin(w.index).mean() > 0.98:
            u["fame"] = u.id.map(pd.to_numeric(w.views, errors="coerce"))
            u["wiki_titles"] = u.id.map(w.titles)
            u["fame_source"] = "pageviews"
    if u.fame_source.iloc[0] == "sitelinks":  # number of Wikipedia language editions with an article
        u["fame"] = u.sitelinks
        wd = pd.read_csv(DATA / "sources" / "wikidata.csv", dtype=str).fillna("").drop_duplicates("eter_id").set_index("eter_id")
        def titles(r):
            if r.id not in wd.index:
                return ""
            w = wd.loc[r.id]
            return json.dumps({l: w[f"wiki_{l}"] for l in ["en"] + eter.LANGS[r.country] if w.get(f"wiki_{l}")}, ensure_ascii=False)
        u["wiki_titles"] = u.apply(titles, axis=1)
    u["size"] = u.grads
    u["age"] = (YEAR - u.founded).clip(lower=1)
    u["region"] = u.country.map(REGION)
    # highly cited share: Leiden PP(top 10%) where Leiden ranks the institution, else ETER's own share calibrated to it
    ok = u.leiden_pp10.notna() & u.top10.notna()
    b = np.polyfit(u.top10[ok], u.leiden_pp10[ok], 1)
    u["top10_est"] = u.leiden_pp10.isna() & u.top10.notna()
    u["top10"] = u.leiden_pp10.fillna(pd.Series(np.polyval(b, u.top10), index=u.index)).where(u.leiden_pp10.notna() | u.top10.notna())
    # papers: where ETER has no bibliometrics (recently merged French universities), scale Leiden's paper count
    both = u.pubs.notna() & u.leiden_p.notna()
    ratio = float((u.pubs[both] / u.leiden_p[both]).median())
    u["pubs_est"] = u.pubs.isna() & u.leiden_p.notna()
    u["pubs"] = u.pubs.fillna(u.leiden_p * ratio)
    u["n_pubs"] = u.leiden_p.fillna(u.pubs)
    # rankings: positions among the EU institutions here (1 = top)
    u["rank_the"] = u.the_rank
    u["rank_arwu"] = u.arwu_rank
    u["rank_eu"] = np.log(u[["the_rank", "arwu_rank"]]).mean(axis=1).rank(method="min")
    u["rank_leiden"] = u.leiden_rank
    return u


def matrices(u):
    X, S, imputed = [], [], []
    g = u.grads.clip(lower=1).to_numpy(float)
    field_est = (u.field_source != "graduates").to_numpy()
    for col, tr, _ in FEATURES:
        raw = u[col].astype(float).to_numpy()
        v = raw.copy()
        miss = np.isnan(v) | ((tr == "log") & (v <= 0))
        v = np.where(miss, np.nan, v)
        if tr == "log":
            v = np.log(v)
        elif tr == "log1p":
            v = np.log1p(v)
        lo, hi = np.nanpercentile(v, TRIM)
        v = np.clip(v, lo, hi)
        med = np.nanmedian(v)
        v = np.where(np.isnan(v), med, v)
        mu, sd = v.mean(), v.std()
        z = (v - mu) / sd
        p = raw / 100
        binom = lambda n: np.sqrt(np.clip(p * (1 - p), 1e-4, None) / np.clip(n, 1, None)) * 100 / sd
        se = np.zeros_like(z)
        if col in ("women", "foreign", "phd_rate"):
            se = binom(g)
        elif col in ("stem", "health", "arts_hums", "business"):
            se = binom(g)
            se = np.where(field_est, np.sqrt(se ** 2 + ESTIMATE_SD ** 2), se)
        elif col == "erasmus_out":
            se = binom(u.students.clip(lower=1).to_numpy(float))
        elif col in ("top10", "intl_copub", "industry_copub"):
            se = binom(u.n_pubs.fillna(100).to_numpy(float))
            if col == "top10":
                se = np.where(u.top10_est.to_numpy(), np.sqrt(se ** 2 + ESTIMATE_SD ** 2), se)
        elif col == "pubs":
            se = np.where(u.pubs_est.to_numpy(), 0.15, 0)
        elif col == "eu_projects":
            se = 1 / np.sqrt(np.nan_to_num(raw) + 1) / sd
        elif col in ("ai", "physical", "breadth"):
            se = np.where(field_est, ESTIMATE_SD, 0)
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
    """How the rankings line up with the 20 measures, PCA, UMAP and the Bonsai tree."""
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
    pictures = [("All 20 measures, no reduction", D_feat), ("PCA, first 2 components", squareform(pdist(scores[:, :2]))),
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

    # ridge model of the position from the 20 standardised measures, scored out of sample (20-fold)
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
        a = rank["rank_eu"][sel]; a = a[~np.isnan(a)]
        b = rank["rank_leiden"][sel]; b = b[~np.isnan(b)]
        families[fam_label(f)] = dict(n=int(len(a)), eu_med=float(np.median(a)) if len(a) else None,
                                      eu_q1=float(np.percentile(a, 25)) if len(a) else None,
                                      eu_q3=float(np.percentile(a, 75)) if len(a) else None,
                                      leiden_n=int(len(b)), leiden_med=float(np.median(b)) if len(b) else None,
                                      leiden_q1=float(np.percentile(b, 25)) if len(b) else None,
                                      leiden_q3=float(np.percentile(b, 75)) if len(b) else None)
    per = {}
    for i, x in enumerate(u.id):
        vals = [preds["rank_eu"][i], tree_nb["rank_eu"][i], preds["rank_leiden"][i], tree_nb["rank_leiden"][i]]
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
    for f in sorted(set(fam)):
        zf = Z[fam == f].mean(axis=0)
        top = np.argsort(-np.abs(zf))[:3]
        desc = ", ".join(PHRASE[FEATURES[i][0]][1 if zf[i] > 0 else 0] for i in top)
        idx = np.where(fam == f)[0]
        members = sorted(idx, key=lambda i: -np.nan_to_num(u.fame.values[i]))
        cc = u.country.values[idx]
        top_c = pd.Series(cc).value_counts().head(3)
        families[fam_label(f)] = dict(n=int(len(idx)), desc=desc, profile=[round(float(v), 3) for v in zf],
                                      ai=round(float(u.ai.values[idx].mean()), 4),
                                      countries=[[c, int(n)] for c, n in top_c.items()],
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
        rankings=rankings, fame_source=u.fame_source.iloc[0], pairs=int(len(iu[0])),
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
        print(k2, v["n"], v["desc"], v["ai"], v["countries"])
    for f in fidelity:
        print(f)
    print(tree_stats)
    R = rankings
    print("rankings n:", {r["key"]: r["n"] for r in R["list"]})
    print("AI vs EU/Leiden standing:", R["corr"]["rank_eu"]["ai"], R["corr"]["rank_leiden"]["ai"], "PC1:", R["corr"]["rank_eu"]["pc1"], R["corr"]["rank_leiden"]["pc1"])
    for k in R["know"]:
        print(k)
    for k, m in R["models"].items():
        print(k, {a: m[a] for a in ("n", "alpha", "r2", "rho", "mae")}, sorted(m["coef"].items(), key=lambda kv: -abs(kv[1]))[:6])
    nm = dict(zip(u.id, u.short))
    print("over (eu):", [(nm[o["id"]], o["rank"], o["pred"]) for o in R["over"]["rank_eu"][:6]])
    print("under (eu):", [(nm[o["id"]], o["rank"], o["pred"]) for o in R["under"]["rank_eu"][:6]])


def write_data_js(u, emb, analysis):
    fl = pd.read_csv(DATA / "fields.csv", dtype={"broad": str})
    fl["broad"] = fl.broad.str.zfill(2)
    by_cf = {(r.country, r.broad): r for r in fl.itertuples()}
    e = emb.set_index("id")
    num_cols = ["grads", "students", "ai", "physical", "women", "foreign", "erasmus_out", "phd_rate", "breadth", "n_fields",
                "stem", "health", "arts_hums", "business", "pubs", "top10", "intl_copub", "industry_copub", "eu_projects", "erc",
                "student_staff", "fame", "sitelinks", "age", "founded", "leiden_p", "leiden_top10"] + RANK_KEYS
    unis = []
    for _, r in u.iterrows():
        d = {c: (None if pd.isna(r[c]) else (round(float(r[c]), 4) if isinstance(r[c], (float, np.floating)) else (int(r[c]) if isinstance(r[c], (int, np.integer)) else r[c]))) for c in num_cols}
        for c in ["pc1", "pc2", "pc3", "umap1", "umap2", "umap3d1", "umap3d2", "umap3d3"]:
            d[c] = float(e.loc[r.id, c])
        d["family"] = e.loc[r.id, "family"]
        d["region"] = r.region
        d["country"] = r.country
        d["alliance"] = "In an alliance" if isinstance(r.alliance, str) and r.alliance.strip() else "No alliance"
        geo = r.country if (r.country, "01") in by_cf else "EU27_2020"
        mix = sorted([(f"{i:02d}", float(r[f"f{i:02d}"])) for i in range(11) if r[f"f{i:02d}"] > 0], key=lambda x: -x[1])
        flds = [[b, round(s / 100, 4), round(float(by_cf[(geo, b)].ai), 4) if (geo, b) in by_cf else None] for b, s in mix]
        titles = json.loads(r.wiki_titles) if isinstance(r.wiki_titles, str) and r.wiki_titles.startswith("{") else {}
        wiki = [titles["en"], "en"] if "en" in titles else next(([t, l] for l, t in titles.items()), None)
        unis.append(dict(id=r.id, name=r["name"], short=r["short"], local=r.local_name if r.local_name != r["name"] else "",
                         country=r.country, country_name=r.country_name, city=r.city if isinstance(r.city, str) else "",
                         category=r.category, alliance=r.alliance if isinstance(r.alliance, str) else "",
                         wiki=wiki, wikidata=r.wikidata if isinstance(r.wikidata, str) else "",
                         field_source=r.field_source, dims=d, fields=flds))
    countries = {c: eter.COUNTRY[c] for c in sorted(u.country.unique(), key=lambda c: eter.COUNTRY[c])}
    meta = dict(built="2026-12-25", n=len(unis), countries=countries, regions=REGION,
                fields={b: fd.BROAD[b] for b in sorted(fd.BROAD)},
                country_fields={c: {r.broad: [round(float(r.ai), 4), round(float(r.physical), 1)] for r in fl[fl.country == c].itertuples()} for c in list(countries) + ["EU27_2020"]},
                fame_source=analysis["fame_source"])
    blob = dict(meta=meta, analysis=analysis, universities=unis)
    (ROOT / "data.js").write_text("window.UNIS = " + json.dumps(blob, separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8")
    print("data.js", round((ROOT / "data.js").stat().st_size / 1024), "KB")
    # a small file for the preview on the site's home page: AI exposure, fame, region, short name
    pv = [[x["dims"]["ai"], x["dims"]["fame"], x["dims"]["region"], x["short"]] for x in unis if x["dims"]["fame"]]
    (ROOT / "preview.js").write_text("window.ED_EU = " + json.dumps(dict(n=len(unis), fame=meta["fame_source"], pts=pv), separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8")


if __name__ == "__main__":
    {"prepare": prepare, "finish": finish}[sys.argv[1]]()
