"""
Every university in the world pool on one map: PCA, UMAP and t-SNE of the ten measures the regional editions share,
plus tuition.

    python3 -I scripts/build_world.py     # data/world.csv (run first)
    python3 -I scripts/tuition_world.py   # data/tuition.csv (run before this)
    python3 -I scripts/embed_world.py     # data/atlas.csv, atlas.js, atlas-preview.js (home page)

Features (one row per university, 3,304 in all): research volume (log papers), highly cited share, global profile
(log Wikipedia language editions), AI exposure, hands-on work, age (log years), share of women graduates, and the
STEM, health and arts & humanities shares, and tuition (log of US$ PPP + 1,000, so free is finite; data/tuition.csv).
Each is z-scored across the pool and capped at +-3; a missing value counts
as average (0), as on the World #1 page. Women's share is used as it is here (not its distance from 50%), so a
mostly-women and a mostly-men university land apart.

Outputs, in the order of data/world.csv (the same order as data.js):
- PCA (first four components), UMAP (n_neighbors 30, min_dist 0.35) and t-SNE (perplexity 40), all 2D, seed 7.
- How faithful each is: share of each university's 10 nearest neighbours (in the ten measures) kept in 2D, and
  scikit-learn's trustworthiness at k = 10.
- Profile groups: k-means (k = 7) on the standardised measures, named from their centroids. They are a convenient
  partition, not natural clusters: silhouette scores are low (about 0.17) for any k from 5 to 10.
- Each university's three nearest neighbours overall, and its nearest neighbour in another region.
- Fame against look-alikes: each university's global profile (log Wikipedia language editions, z-scored) minus the
  average of the 15 universities most like it in research volume, highly cited share and the STEM, health and arts
  shares. Positive: better known than its look-alikes; negative: less known. Age and fees are left out on purpose.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE, trustworthiness
from sklearn.metrics import silhouette_score
from sklearn.neighbors import NearestNeighbors

ROOT = Path(__file__).resolve().parent.parent
Z_CAP, SEED, K_NN, K_GROUPS = 3.0, 7, 10, 7

FEATURES = [  # key, column, transform, label
    ("research", "pubs", "log", "Research volume"),
    ("impact", "top10", None, "Highly cited papers"),
    ("profile", "fame", "log", "Global profile"),
    ("ai", "ai", None, "AI exposure"),
    ("hands_on", "physical", None, "Hands-on work"),
    ("age", "age", "log", "Age"),
    ("women", "women", None, "Women graduates"),
    ("stem", "stem", None, "STEM share"),
    ("health", "health", None, "Health share"),
    ("arts", "arts_hums", None, "Arts & humanities"),
    ("tuition", "tuition_ppp", "log1k", "Tuition"),
]
K_LOOK, LOOK = 15, ["research", "impact", "stem", "health", "arts"]


def features(w):
    cols = []
    for key, col, tr, _ in FEATURES:
        v = w[col].astype(float).to_numpy()
        if tr == "log":
            v = np.log(np.where(v > 0, v, np.nan))
        elif tr == "log1k":
            v = np.log(v + 1000)
        z = np.clip((v - np.nanmean(v)) / np.nanstd(v), -Z_CAP, Z_CAP)
        cols.append(np.nan_to_num(z, nan=0.0))
    return np.column_stack(cols)


def knn_kept(X, Y, k=K_NN):
    a = NearestNeighbors(n_neighbors=k + 1).fit(X).kneighbors(X, return_distance=False)[:, 1:]
    b = NearestNeighbors(n_neighbors=k + 1).fit(Y).kneighbors(Y, return_distance=False)[:, 1:]
    return float(np.mean([len(set(p) & set(q)) / k for p, q in zip(a, b)]))


def scale(Y):
    """Centre on the median and scale so the 1st-99th percentile box spans about -1..1, to keep outliers in view."""
    Y = Y - np.median(Y, axis=0)
    s = np.percentile(np.abs(Y), 99, axis=0).max()
    return Y / s


def describe_group(c, labels):
    """The two or three most distinctive measures of a k-means centroid, in words."""
    words = {
        "research": ("more research", "less research"), "impact": ("more highly cited", "less cited"),
        "profile": ("better known", "less known"), "ai": ("higher AI exposure", "lower AI exposure"),
        "hands_on": ("more hands-on", "more desk-based"), "age": ("older", "younger"), "women": ("more women", "more men"),
        "stem": ("more STEM", "less STEM"), "health": ("more health", "less health"),
        "arts": ("more arts & humanities", "fewer arts & humanities"), "tuition": ("higher fees", "lower fees"),
    }
    order = np.argsort(-np.abs(c))
    parts = [words[labels[i]][0 if c[i] > 0 else 1] for i in order[:3] if abs(c[i]) >= 0.3]
    return ", ".join(parts) if parts else "middle of the pool"


def name_group(c, labels):
    """A plain name for a k-means centroid, from the pattern of its measures."""
    v = dict(zip(labels, c))
    rules = [
        (v["health"] > 1.5, "Medical and health universities"),
        (v["stem"] > 1.2, "Technical universities"),
        (v["arts"] > 1.2, "Arts and humanities colleges"),
        (v["research"] > 0.8 and v["profile"] > 0.8, "Famous research universities"),
        (v["age"] < -0.4 and v["research"] > -0.2, "Younger comprehensive universities"),
        (v["ai"] > 0.4 and v["research"] < -0.4, "Desk-based teaching universities"),
        (v["hands_on"] > 0.4 and v["research"] < -0.4, "Hands-on teaching universities"),
    ]
    d = describe_group(c, labels)
    return next((name for ok, name in rules if ok), d[:1].upper() + d[1:])  # not capitalize(): it lowercases "STEM"


def lookalike_fame(w, X, keys):
    """Fame (z of log Wikipedia languages, uncapped) minus the mean fame of the K_LOOK universities most like it in LOOK."""
    f = np.log(np.where(w.fame > 0, w.fame, np.nan))
    fz = (f - np.nanmean(f)) / np.nanstd(f)
    ok = np.flatnonzero(~np.isnan(fz))
    L = X[:, [keys.index(k) for k in LOOK]]
    idx = NearestNeighbors(n_neighbors=K_LOOK + 1).fit(L[ok]).kneighbors(L[ok], return_distance=False)[:, 1:]
    pred = fz[ok][idx].mean(axis=1)
    hype = np.full(len(w), np.nan)
    hype[ok] = fz[ok] - pred
    look = [[] for _ in range(len(w))]
    for r, i in enumerate(ok):
        look[i] = [int(ok[j]) for j in idx[r][:3]]
    r2 = 1 - np.nansum((fz[ok] - pred) ** 2) / np.nansum((fz[ok] - fz[ok].mean()) ** 2)
    return hype, look, float(r2)


def main():
    w = pd.read_csv(ROOT / "data" / "world.csv")
    t = pd.read_csv(ROOT / "data" / "tuition.csv")[["id", "tuition_ppp", "basis"]]
    w = w.merge(t, on="id", how="left")
    X = features(w)
    keys = [f[0] for f in FEATURES]
    n = len(w)

    pca = PCA(n_components=4, random_state=SEED).fit(X)
    P = pca.transform(X)
    # sign convention: PC1 points towards AI exposure, PC2 towards research volume, PC3 towards women, PC4 towards age
    for j, key in [(0, "ai"), (1, "research"), (2, "women"), (3, "age")]:
        if pca.components_[j][keys.index(key)] < 0:
            P[:, j] *= -1
            pca.components_[j] *= -1

    import umap  # imported late: slow to load
    U = umap.UMAP(n_neighbors=30, min_dist=0.35, random_state=SEED).fit_transform(X)
    T = TSNE(n_components=2, perplexity=40, init="pca", learning_rate="auto", random_state=SEED).fit_transform(X)

    fid = {}
    for name, Y in [("pca", P[:, :2]), ("umap", U), ("tsne", T)]:
        fid[name] = dict(knn=round(knn_kept(X, Y), 3), trust=round(float(trustworthiness(X, Y, n_neighbors=K_NN)), 3))

    # profile groups
    sil = {}
    for k in range(5, 11):
        lab = KMeans(n_clusters=k, n_init=20, random_state=SEED).fit_predict(X)
        sil[k] = round(float(silhouette_score(X, lab)), 3)
    km = KMeans(n_clusters=K_GROUPS, n_init=50, random_state=SEED).fit(X)
    # order groups by mean research volume, most research first
    order = np.argsort(-km.cluster_centers_[:, keys.index("research")])
    remap = {old: new for new, old in enumerate(order)}
    grp = np.array([remap[g] for g in km.labels_])
    cents = km.cluster_centers_[order]
    groups = []
    for g in range(K_GROUPS):
        m = grp == g
        eds = w.ed[m].value_counts()
        top = w[m].sort_values("fame", ascending=False).short.head(3).tolist()
        groups.append(dict(name=name_group(cents[g], keys), desc=describe_group(cents[g], keys), n=int(m.sum()), centroid=[round(float(v), 2) for v in cents[g]],
                           eds={k: int(v) for k, v in eds.items()}, examples=top))

    # neighbours in the ten measures
    nn = NearestNeighbors(n_neighbors=60).fit(X)
    dist, idx = nn.kneighbors(X)
    near, abroad = [], []
    region_mix = []
    for i in range(n):
        row = [j for j in idx[i] if j != i]
        near.append([int(j) for j in row[:3]])
        other = [j for j in row if w.ed.iat[j] != w.ed.iat[i]]
        abroad.append(int(other[0]) if other else -1)
        region_mix.append(np.mean([w.ed.iat[j] != w.ed.iat[i] for j in row[:K_NN]]))
    region_mix = np.array(region_mix)
    # what share of neighbours would come from another region if regions did not matter
    share = w.ed.value_counts(normalize=True)
    expected = float(1 - (share ** 2).sum())

    hype, look, r2 = lookalike_fame(w, X, keys)

    out = pd.DataFrame({"id": w.id, "ed": w.ed, "name": w.name,
                        "pc1": P[:, 0], "pc2": P[:, 1], "pc3": P[:, 2], "pc4": P[:, 3],
                        "umap1": U[:, 0], "umap2": U[:, 1], "tsne1": T[:, 0], "tsne2": T[:, 1],
                        "group": grp, "group_name": [groups[g]["name"] for g in grp],
                        "nearest_abroad": [w.id.iat[j] if j >= 0 else "" for j in abroad],
                        "tuition_ppp": w.tuition_ppp, "fame_vs_lookalikes": hype})
    out.round(4).to_csv(ROOT / "data" / "atlas.csv", index=False)

    r3 = lambda a: [round(float(v), 3) for v in np.asarray(a).ravel()]
    Ps = P / np.percentile(np.abs(P[:, :2]), 99)
    blob = dict(
        built="2026-12-17", n=n, ids=w.id.tolist(),
        features=[dict(key=k, label=l) for k, _, _, l in FEATURES],
        pca=dict(xy=r3(Ps), dims=4, var=r3(pca.explained_variance_ratio_), loadings=[r3(c) for c in pca.components_]),
        umap=dict(xy=r3(scale(U))), tsne=dict(xy=r3(scale(T))),
        fidelity=fid, k_nn=K_NN,
        groups=groups, group=grp.tolist(), silhouette=sil,
        near=near, abroad=abroad,
        mix=dict(observed=round(float(region_mix.mean()), 3), expected=round(expected, 3),
                 by_ed={e: round(float(region_mix[(w.ed == e).to_numpy()].mean()), 3) for e in share.index}),
        feat=[r3(X[:, j]) for j in range(X.shape[1])],
        tuition=dict(usd=[None if pd.isna(v) else int(v) for v in w.tuition_ppp],
                     basis=["" if pd.isna(b) else b[0] for b in w.basis]),  # i(nstitution), r(egulated), c(ountry)
        hype=dict(z=[None if np.isnan(v) else round(float(v), 3) for v in hype], look=look, k=K_LOOK, r2=round(r2, 3),
                  by=LOOK),
    )
    (ROOT / "atlas.js").write_text("window.ATLAS = " + json.dumps(blob, separators=(",", ":"), ensure_ascii=False) + ";\n")
    # a light copy for the home page preview: UMAP position, region and profile group of every university
    Us = scale(U)
    prev = dict(n=n, counts={k: int(v) for k, v in w.ed.value_counts().items()},
                groups=[dict(name=g["name"], desc=g["desc"], n=g["n"]) for g in groups],
                pts=[[round(float(x), 2), round(float(y), 2), e, int(gi)] for (x, y), e, gi in zip(Us, w.ed, grp)])
    (ROOT / "atlas-preview.js").write_text("window.ED_ATLAS = " + json.dumps(prev, separators=(",", ":")) + ";\n")
    print(f"{n} universities; PCA var {np.round(pca.explained_variance_ratio_, 3)}")
    print("fidelity", fid)
    print("silhouette by k", sil)
    print(f"neighbours from another region: {region_mix.mean():.3f} (if region did not matter: {expected:.3f})",
          blob["mix"]["by_ed"])
    for g in groups:
        print(f"  {g['n']:4d}  {g['name']:<55} {g['eds']}  e.g. {', '.join(g['examples'])}")
    print("loadings")
    for j in range(4):
        print(f"  PC{j + 1}", {k: round(float(v), 2) for k, v in zip(keys, pca.components_[j]) if abs(v) > .25})
    print(f"fame vs look-alikes: R2 {r2:.3f} (share of fame explained by the {K_LOOK} look-alikes)")
    o = np.argsort(np.nan_to_num(hype, nan=0))
    print("  most better known:", [w.short.iat[i] for i in o[::-1][:8]])
    print("  most less known:", [w.short.iat[i] for i in o[:8]])
    print(f"atlas.js {len((ROOT / 'atlas.js').read_text()) // 1024} KB")


if __name__ == "__main__":
    main()
