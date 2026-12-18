"""
Every university in the world pool on one map: PCA, UMAP and t-SNE of the ten measures the regional editions share,
with tuition shown alongside but kept out of the distances, and profile groups from a mixture model.

    python3 -I scripts/build_world.py     # data/world.csv (run first)
    python3 -I scripts/tuition_world.py   # data/tuition.csv (run before this)
    python3 -I scripts/embed_world.py     # data/atlas.csv, atlas.js, atlas-preview.js (home page)

The space (scripts/space_world.py, shared with the Bonsai tree): research volume (log papers), highly cited share,
global profile (log Wikipedia language editions), AI exposure, hands-on work, age (log years), share of women
graduates, and the STEM, health and arts & humanities shares, each z-scored across the pool and capped at +-3, then
weighted by block (Multiple Factor Analysis) so that the five subject-mix measures, which largely move together,
count about as much as one measure. Tuition (log of US$ PPP + 1,000, data/tuition.csv) is shown on every card and can
colour the map, but takes no part in the distances: country explains 77% of it. For the maps, a missing value counts
as average (0); the profile groups treat it as unknown instead.

Outputs, in the order of data/world.csv (the same order as data.js):
- PCA (first four components), UMAP (n_neighbors 30, min_dist 0.35) and t-SNE (perplexity 40), all 2D, seed 7.
- How faithful each is: share of each university's 10 nearest neighbours (in the space) kept in 2D, and
  scikit-learn's trustworthiness at k = 10.
- Profile groups: a Gaussian mixture fitted by extreme deconvolution (Bovy, Hogg & Roweis 2011). Each university's
  measures are taken as its true profile plus noise of known size (its error bars: 0.1 measured, 0.5 estimated, a
  missing value marginalised out), and true profiles as drawn from K groups, each a full-covariance Gaussian.
  K is chosen by BIC (ICL reported too), from 6 seeded starts for each K. Every university gets a probability of
  belonging to each group; the top two are kept. Those probabilities are relative, so each university is also tested
  against its most likely group (Mahalanobis distance against a chi-square, p < 0.01 marks it as unlike most of the group).
  Stability: refits on bootstrap resamples, compared by adjusted
  Rand index. Agreement with the k-means groups used before (k = 7 on the eleven unweighted measures) is reported.
- Each university's three nearest neighbours in the space, and its nearest neighbour in another region.
- Fame against look-alikes: each university's global profile (log Wikipedia language editions, z-scored) minus the
  average of the 15 universities most like it in research volume, highly cited share and the STEM, health and arts
  shares (unweighted z-scores). Positive: better known than its look-alikes; negative: less known. Age and fees are
  left out on purpose.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import logsumexp
from scipy.stats import chi2
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE, trustworthiness
from sklearn.metrics import adjusted_rand_score
from sklearn.neighbors import NearestNeighbors

sys.path.insert(0, str(Path(__file__).resolve().parent))
from space_world import BLOCK_NAMES, FEATURES, KEYS, SPACE, SPACE_KEYS, load, space  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SEED, K_NN = 7, 10
K_RANGE, STARTS, N_BOOT, SURE, ODD = range(2, 13), 6, 10, 0.8, 0.01
MISSING_VAR = 1e4  # error variance for a missing value: so large that it is marginalised out
K_LOOK, LOOK = 15, ["research", "impact", "stem", "health", "arts"]


# ---------------------------------------------------------------- the mixture model (extreme deconvolution)

def xd_fit(X, var, K, seed, iters=600, tol=1e-6, reg=1e-3, cov="full"):
    """EM for a mixture of K full-covariance Gaussians observed with known diagonal noise var (n, d).
    Universities share their noise pattern with many others (14 patterns in all), so each E-step inverts one
    matrix per pattern and group rather than one per university."""
    n, d = X.shape
    pat, pid = np.unique(var, axis=0, return_inverse=True)
    rows = [np.flatnonzero(pid.ravel() == p) for p in range(len(pat))]
    km = KMeans(n_clusters=K, n_init=1, random_state=seed).fit(X)
    alpha = np.bincount(km.labels_, minlength=K) / n
    m = km.cluster_centers_.copy()
    V = np.stack([np.cov(X[km.labels_ == k].T) + 0.05 * np.eye(d) if (km.labels_ == k).sum() > d else np.eye(d)
                  for k in range(K)])
    prev = -np.inf
    for it in range(iters):
        logp, VTis, Bs = np.empty((n, K)), [], []
        for p, idx in enumerate(rows):
            T = V + np.diag(pat[p])[None]
            Ti = np.linalg.inv(T)
            _, ld = np.linalg.slogdet(T)
            diff = X[idx][:, None, :] - m[None]
            logp[idx] = np.log(alpha)[None] - 0.5 * (np.einsum("nkd,kde,nke->nk", diff, Ti, diff) + ld[None] + d * np.log(2 * np.pi))
            VTis.append(V @ Ti)
            Bs.append(V - VTis[-1] @ V)
        ll = logsumexp(logp, axis=1)
        q = np.exp(logp - ll[:, None])
        L = float(ll.sum())
        if L - prev < tol * n:
            break
        prev = L
        bb, Bsum = np.empty((n, K, d)), np.zeros((K, d, d))
        for p, idx in enumerate(rows):
            bb[idx] = m[None] + np.einsum("kdf,nkf->nkd", VTis[p], X[idx][:, None, :] - m[None])
            Bsum += np.einsum("nk,kde->kde", q[idx], Bs[p])
        qs = q.sum(0)
        alpha = qs / n
        m = np.einsum("nk,nkd->kd", q, bb) / qs[:, None]
        db = bb - m[None]
        S_k = np.einsum("nk,nkd,nke->kde", q, db, db) + Bsum
        if cov == "tied":      # one covariance shared by every group: groups differ only in where they sit
            V = np.repeat((S_k.sum(0) / n)[None], K, axis=0) + reg * np.eye(d)
        elif cov == "diag":    # each group its own spread per measure, no correlations within a group
            V = np.stack([np.diag(np.diag(S_k[k]) / qs[k]) for k in range(K)]) + reg * np.eye(d)
        else:                  # each group its own full covariance
            V = S_k / qs[:, None, None] + reg * np.eye(d)
    npar = {"full": K * (d + d * (d + 1) / 2), "diag": K * 2 * d, "tied": K * d + d * (d + 1) / 2}[cov] + (K - 1)
    bic = -2 * L + npar * np.log(n)
    ent = -float(np.sum(q * np.log(np.clip(q, 1e-300, None))))
    return dict(L=L, bic=bic, icl=bic + 2 * ent, alpha=alpha, m=m, V=V, q=q, iters=it + 1)


def xd_predict(f, X, var):
    """Membership probabilities of new points under a fitted mixture."""
    n, d = X.shape
    logp = np.empty((n, len(f["alpha"])))
    for i in range(n):
        T = f["V"] + np.diag(var[i])[None]
        diff = X[i][None] - f["m"]
        _, ld = np.linalg.slogdet(T)
        logp[i] = np.log(f["alpha"]) - 0.5 * (np.einsum("kd,kde,ke->k", diff, np.linalg.inv(T), diff) + ld)
    return np.exp(logp - logsumexp(logp, axis=1)[:, None])


def best_fit(X, var, K, starts=STARTS, cov="full"):
    return max((xd_fit(X, var, K, s, cov=cov) for s in range(starts)), key=lambda f: f["L"])


# ---------------------------------------------------------------- describing groups

WORDS = {
    "research": ("more research", "less research"), "impact": ("more highly cited", "less cited"),
    "profile": ("better known", "less known"), "ai": ("higher AI exposure", "lower AI exposure"),
    "hands_on": ("more hands-on", "more desk-based"), "age": ("older", "younger"), "women": ("more women", "more men"),
    "stem": ("more STEM", "less STEM"), "health": ("more health", "less health"),
    "arts": ("more arts & humanities", "fewer arts & humanities"), "tuition": ("higher fees", "lower fees"),
}


def describe_group(c, labels):
    """The two or three most distinctive measures of a group's centre, in words."""
    order = np.argsort(-np.abs(c))
    parts = [WORDS[labels[i]][0 if c[i] > 0 else 1] for i in order[:3] if abs(c[i]) >= 0.3]
    return ", ".join(parts) if parts else "middle of the pool"


def name_group(c, labels, taken=()):
    """A plain name for a group's centre (z-scores of the ten space measures), from the pattern of its measures;
    the first rule that fits and whose name is not yet taken."""
    v = dict(zip(labels, c))
    rules = [
        (v["health"] > 1.5, "Medical and health universities"),
        (v["arts"] > 0.8 and v["research"] < -0.5, "Arts and social science colleges"),
        (v["hands_on"] > 0.6 and v["research"] < -0.5, "Hands-on teaching universities"),
        (v["stem"] > 0.6 and v["arts"] < -0.5 and v["health"] < -0.4, "Technical and specialist universities"),
        (v["stem"] > 0.6 and v["research"] > 0.2, "STEM-leaning research universities"),
        (v["profile"] > 0.5 and v["age"] > 0.4, "Older, well-known universities"),
        (v["arts"] > 0.3 and v["profile"] > 0, "Arts-strong comprehensive universities"),
        (v["stem"] > 1.0, "Technical universities"),
        (v["arts"] > 1.0, "Arts and humanities colleges"),
        (v["research"] > 0.8 and v["profile"] > 0.8, "Famous research universities"),
        (v["research"] > 0.5, "Research universities"),
        (v["age"] < -0.4 and v["research"] > -0.2, "Younger comprehensive universities"),
        (v["ai"] > 0.4 and v["research"] < -0.3, "Desk-based teaching universities"),
        (v["hands_on"] > 0.4 and v["research"] < -0.3, "Hands-on teaching universities"),
        (v["research"] < -0.3, "Teaching universities"),
    ]
    d = describe_group(c, labels)
    return next((name for ok, name in rules if ok and name not in taken), d[:1].upper() + d[1:])  # not capitalize(): it lowercases "STEM"


def lookalike_fame(w, Z, keys):
    """Fame (z of log Wikipedia languages, uncapped) minus the mean fame of the K_LOOK universities most like it in LOOK."""
    f = np.log(np.where(w.fame > 0, w.fame, np.nan))
    fz = (f - np.nanmean(f)) / np.nanstd(f)
    ok = np.flatnonzero(~np.isnan(fz))
    L = Z[:, [keys.index(k) for k in LOOK]]
    idx = NearestNeighbors(n_neighbors=K_LOOK + 1).fit(L[ok]).kneighbors(L[ok], return_distance=False)[:, 1:]
    pred = fz[ok][idx].mean(axis=1)
    hype = np.full(len(w), np.nan)
    hype[ok] = fz[ok] - pred
    look = [[] for _ in range(len(w))]
    for r, i in enumerate(ok):
        look[i] = [int(ok[j]) for j in idx[r][:3]]
    r2 = 1 - np.nansum((fz[ok] - pred) ** 2) / np.nansum((fz[ok] - fz[ok].mean()) ** 2)
    return hype, look, float(r2)


# ---------------------------------------------------------------- maps

def knn_kept(X, Y, k=K_NN):
    a = NearestNeighbors(n_neighbors=k + 1).fit(X).kneighbors(X, return_distance=False)[:, 1:]
    b = NearestNeighbors(n_neighbors=k + 1).fit(Y).kneighbors(Y, return_distance=False)[:, 1:]
    return float(np.mean([len(set(p) & set(q)) / k for p, q in zip(a, b)]))


def scale(Y):
    """Centre on the median and scale so the 1st-99th percentile box spans about -1..1, to keep outliers in view."""
    Y = Y - np.median(Y, axis=0)
    s = np.percentile(np.abs(Y), 99, axis=0).max()
    return Y / s


def corr_with(Z, P):
    """Correlation of each measure (NaN = missing, skipped) with each column of P."""
    out = np.zeros((Z.shape[1], P.shape[1]))
    for i in range(Z.shape[1]):
        ok = ~np.isnan(Z[:, i])
        for j in range(P.shape[1]):
            out[i, j] = np.corrcoef(Z[ok, i], P[ok, j])[0, 1]
    return out


def fit_groups(w, sp):
    """The mixture model: K by BIC, membership probabilities, stability, and the groups described."""
    Xs, Ss = sp["Xs"], sp["Ss"]
    X = np.nan_to_num(Xs, nan=0.0)
    var = np.where(np.isnan(Xs), MISSING_VAR, Ss ** 2)
    fits = {}
    for K in K_RANGE:
        fits[K] = best_fit(X, var, K)
        print(f"  K={K:2d} BIC {fits[K]['bic']:9.1f}  ICL {fits[K]['icl']:9.1f}", flush=True)
    K = min(fits, key=lambda k: fits[k]["bic"])
    f = fits[K]
    # how typical each university is of its most likely group: its Mahalanobis distance to the group's centre (group
    # spread plus its own error bars; missing values drop out) against a chi-square with one degree per known measure.
    # A university unlike every group still gets a high probability for the one that fits it least badly; this flags it.
    g0 = f["q"].argmax(1)
    d2 = np.array([(X[i] - f["m"][g0[i]]) @ np.linalg.solve(f["V"][g0[i]] + np.diag(var[i]), X[i] - f["m"][g0[i]]) for i in range(len(X))])
    typical = chi2.sf(d2, (~np.isnan(Xs)).sum(1))
    # groups ordered by research volume, most research first
    order = np.argsort(-f["m"][:, SPACE_KEYS.index("research")])
    q = f["q"][:, order]
    m = f["m"][order] / sp["wt"]                      # back to unweighted z-scores
    top2 = np.argsort(-q, axis=1)[:, :2]
    p2 = np.take_along_axis(q, top2, axis=1)
    lab = top2[:, 0]
    # stability: refit on bootstrap resamples, label everyone with the refit, compare with the full fit
    rng = np.random.default_rng(SEED)
    boot = []
    for _ in range(N_BOOT):
        idx = rng.integers(0, len(X), len(X))
        fb = best_fit(X[idx], var[idx], K, starts=3)
        boot.append(adjusted_rand_score(lab, xd_predict(fb, X, var).argmax(1)))
    # agreement with the k-means groups used until this rebuild (k = 7 on the eleven unweighted measures)
    old = KMeans(n_clusters=7, n_init=50, random_state=SEED).fit_predict(np.nan_to_num(sp["Z"], nan=0.0))
    ari_old = adjusted_rand_score(old, lab)
    # describe: deconvolved centres for the ten space measures; for tuition, the membership-weighted average fee
    Zt = sp["Z"][:, KEYS.index("tuition")]
    proxy = (w.field_source == "research proxy").to_numpy()
    okt = ~np.isnan(Zt)
    groups, taken = [], []
    for g in range(K):
        c11 = np.zeros(len(KEYS))
        c11[SPACE] = m[g]
        c11[KEYS.index("tuition")] = np.sum(q[okt, g] * Zt[okt]) / np.sum(q[okt, g])
        name = name_group(m[g], SPACE_KEYS, taken)
        taken.append(name)
        mm = lab == g
        groups.append(dict(name=name, desc=describe_group(m[g], SPACE_KEYS), n=int(mm.sum()),
                           sure=int((mm & (p2[:, 0] >= SURE)).sum()), weight=round(float(f["alpha"][order][g]), 3),
                           est=round(float(proxy[mm].mean()), 2),  # share whose subject mix is estimated from research
                           centroid=[round(float(v), 2) for v in c11],
                           eds={k: int(v) for k, v in w.ed[mm].value_counts().items()},
                           examples=w[mm & (p2[:, 0] >= SURE)].sort_values("fame", ascending=False).short.head(3).tolist()))
    summary = dict(method="extreme-deconvolution Gaussian mixture", k=K, criterion="BIC", sure=SURE, starts=STARTS,
                   table=[dict(k=k, bic=round(fits[k]["bic"], 1), icl=round(fits[k]["icl"], 1)) for k in fits],
                   k_icl=min(fits, key=lambda k: fits[k]["icl"]),
                   unsure=round(float(np.mean(p2[:, 0] < SURE)), 3),
                   stability=dict(mean=round(float(np.mean(boot)), 3), min=round(float(np.min(boot)), 3),
                                  max=round(float(np.max(boot)), 3), n=N_BOOT),
                   ari_kmeans=round(float(ari_old), 3))
    summary["odd"] = ODD
    summary["n_odd"] = int((typical < ODD).sum())
    return groups, lab, top2, p2, summary, typical


def main():
    w = load()
    sp = space(w)
    X, Z = sp["X"], sp["Z"]
    Zfill = np.nan_to_num(Z, nan=0.0)
    n = len(w)

    pca = PCA(n_components=4, random_state=SEED).fit(X)
    P = pca.transform(X)
    R = corr_with(Z, P)                                # how each of the eleven measures goes with each axis
    # sign convention: PC1 points towards global profile, PC2 towards AI exposure, PC3 towards research volume, PC4 towards age
    for j, key in [(0, "profile"), (1, "ai"), (2, "research"), (3, "age")]:
        if R[KEYS.index(key), j] < 0:
            P[:, j] *= -1
            R[:, j] *= -1

    import umap  # imported late: slow to load
    U = umap.UMAP(n_neighbors=30, min_dist=0.35, random_state=SEED).fit_transform(X)
    T = TSNE(n_components=2, perplexity=40, init="pca", learning_rate="auto", random_state=SEED).fit_transform(X)

    fid = {}
    for name, Y in [("pca", P[:, :2]), ("umap", U), ("tsne", T)]:
        fid[name] = dict(knn=round(knn_kept(X, Y), 3), trust=round(float(trustworthiness(X, Y, n_neighbors=K_NN)), 3))

    print("profile groups (mixture model):")
    groups, grp, top2, p2, mix, typical = fit_groups(w, sp)

    # neighbours in the space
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

    hype, look, r2 = lookalike_fame(w, Zfill, KEYS)

    out = pd.DataFrame({"id": w.id, "ed": w.ed, "name": w.name,
                        "pc1": P[:, 0], "pc2": P[:, 1], "pc3": P[:, 2], "pc4": P[:, 3],
                        "umap1": U[:, 0], "umap2": U[:, 1], "tsne1": T[:, 0], "tsne2": T[:, 1],
                        "group": grp, "group_name": [groups[g]["name"] for g in grp], "group_p": p2[:, 0],
                        "group2": top2[:, 1], "group2_name": [groups[g]["name"] for g in top2[:, 1]], "group2_p": p2[:, 1],
                        "group_fit_p": typical,
                        "nearest_abroad": [w.id.iat[j] if j >= 0 else "" for j in abroad],
                        "tuition_ppp": w.tuition_ppp, "fame_vs_lookalikes": hype})
    out.round(4).to_csv(ROOT / "data" / "atlas.csv", index=False)

    r3 = lambda a: [round(float(v), 3) for v in np.asarray(a).ravel()]
    Ps = P / np.percentile(np.abs(P[:, :2]), 99)
    wt = dict(zip(SPACE_KEYS, sp["wt"]))
    blob = dict(
        built="2026-12-18", n=n, ids=w.id.tolist(),
        features=[dict(key=k, label=l, space=bool(b), block=b, weight=round(float(wt[k]), 3) if b else 0)
                  for k, _, _, l, b in FEATURES],
        blocks={b: dict(name=BLOCK_NAMES[b], eig=round(v, 2)) for b, v in sp["lam"].items()},
        pca=dict(xy=r3(Ps), dims=4, var=r3(pca.explained_variance_ratio_), corr=[r3(R[:, j]) for j in range(4)]),
        umap=dict(xy=r3(scale(U))), tsne=dict(xy=r3(scale(T))),
        fidelity=fid, k_nn=K_NN,
        groups=groups, group=grp.tolist(), mixture=mix,
        memb=[[int(a), int(round(100 * pa)), int(b), int(round(100 * pb))] for (a, b), (pa, pb) in zip(top2, p2)],
        odd=[int(i) for i in np.flatnonzero(typical < ODD)],  # unlike most of their group (fit p < ODD)
        near=near, abroad=abroad,
        mix=dict(observed=round(float(region_mix.mean()), 3), expected=round(expected, 3),
                 by_ed={e: round(float(region_mix[(w.ed == e).to_numpy()].mean()), 3) for e in share.index}),
        feat=[r3(Zfill[:, j]) for j in range(Z.shape[1])],
        tuition=dict(usd=[None if pd.isna(v) else int(v) for v in w.tuition_ppp],
                     basis=["" if pd.isna(b) else b[0] for b in w.basis]),  # i(nstitution), r(egulated), c(ountry)
        hype=dict(z=[None if np.isnan(v) else round(float(v), 3) for v in hype], look=look, k=K_LOOK, r2=round(r2, 3),
                  by=LOOK),
    )
    (ROOT / "atlas.js").write_text("window.ATLAS = " + json.dumps(blob, separators=(",", ":"), ensure_ascii=False) + ";\n")
    # a light copy for the home page preview: UMAP position, region and profile group of every university
    Us = scale(U)
    prev = dict(n=n, counts={k: int(v) for k, v in w.ed.value_counts().items()}, measures=len(SPACE),
                groups=[dict(name=g["name"], desc=g["desc"], n=g["n"]) for g in groups],
                pts=[[round(float(x), 2), round(float(y), 2), e, int(gi)] for (x, y), e, gi in zip(Us, w.ed, grp)])
    (ROOT / "atlas-preview.js").write_text("window.ED_ATLAS = " + json.dumps(prev, separators=(",", ":")) + ";\n")
    print(f"{n} universities; weights {dict((k, round(float(v), 3)) for k, v in wt.items())}")
    print(f"PCA var {np.round(pca.explained_variance_ratio_, 3)}")
    print("fidelity", fid)
    print(f"neighbours from another region: {region_mix.mean():.3f} (if region did not matter: {expected:.3f})",
          blob["mix"]["by_ed"])
    print(f"unlike their group (fit p < {ODD}): {mix['n_odd']}:", w.short[typical < ODD].tolist()[:40])
    print(f"mixture: K={mix['k']} by BIC (ICL picks {mix['k_icl']}); unsure {mix['unsure']:.0%}; "
          f"bootstrap ARI {mix['stability']}; ARI with the old k-means groups {mix['ari_kmeans']}")
    for g in groups:
        print(f"  {g['n']:4d} (sure {g['sure']:4d})  {g['name']:<38} {g['desc']:<55} {g['eds']}  e.g. {', '.join(g['examples'])}")
        print("        ", {k: v for k, v in zip(KEYS, g["centroid"]) if abs(v) >= 0.3})
    print("correlations with the axes")
    for j in range(4):
        print(f"  PC{j + 1}", {k: round(float(v), 2) for k, v in zip(KEYS, R[:, j]) if abs(v) > .3})
    print(f"fame vs look-alikes: R2 {r2:.3f} (share of fame explained by the {K_LOOK} look-alikes)")
    print(f"atlas.js {len((ROOT / 'atlas.js').read_text()) // 1024} KB")


if __name__ == "__main__":
    main()
