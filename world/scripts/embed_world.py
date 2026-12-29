"""
Every university in the world pool on one map: PCA, UMAP and t-SNE of eleven measures (ten the regional editions share,
and the retraction rate), with tuition shown alongside but kept out of the distances, and profile groups two ways (k-means and a mixture model).

    python3 -I scripts/build_world.py     # data/world.csv (run first)
    python3 -I scripts/tuition_world.py   # data/tuition.csv (run before this)
    python3 -I scripts/retraction_index.py    # data/retraction_index.csv (run before this)
    NP=4 python3 -I scripts/groups_world.py   # data/groups.json (profile groups; heavy, best on a server)
    python3 -I scripts/embed_world.py     # data/atlas.csv, atlas.js, atlas-preview.js (home page)

The space (scripts/space_world.py, shared with the Bonsai tree): research volume (log papers), highly cited share,
global profile (log Wikipedia language editions), AI exposure, hands-on work, age (log years), share of women
graduates, the STEM, health and arts & humanities shares, and the retraction rate (log), each z-scored across the pool
and capped at +-3, then weighted by block (Multiple Factor Analysis) so that the five subject-mix measures, which largely move together,
count about as much as one measure. Tuition (log of US$ PPP + 1,000, data/tuition.csv) is shown on every card and can
colour the map, but takes no part in the distances: country explains 77% of it. For the maps and k-means, a missing
value counts as average (0); the mixture model treats it as unknown instead.

Outputs, in the order of data/world.csv (the same order as data.js):
- PCA (first four components), UMAP (n_neighbors 30, min_dist 0.35) and t-SNE (perplexity 40), all 2D, seed 7.
- How faithful each is: share of each university's 10 nearest neighbours (in the space) kept in 2D, and
  scikit-learn's trustworthiness at k = 10.
- Profile groups, two ways, from data/groups.json (scripts/groups_world.py, run before this): k-means, and a Student-t
  mixture fitted by extreme deconvolution with K by BIC. Both come with how often each university stays in its group
  when the grouping is refitted on bootstrap resamples; the mixture also with its model probability and a test of how
  typical each university is of its group. Groups are named here by fixed rules on their centres.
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
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE, trustworthiness
from sklearn.neighbors import NearestNeighbors

sys.path.insert(0, str(Path(__file__).resolve().parent))
from space_world import BLOCK_NAMES, FEATURES, KEYS, SPACE, SPACE_KEYS, load, space  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SEED, K_NN = 7, 10
SURE = 0.8  # "clearly in one group": in it in at least 80% of refits
K_LOOK, LOOK = 15, ["research", "impact", "stem", "health", "arts"]


# ---------------------------------------------------------------- describing groups

WORDS = {
    "research": ("more research", "less research"), "impact": ("more highly cited", "less cited"),
    "profile": ("better known", "less known"), "ai": ("higher AI exposure", "lower AI exposure"),
    "hands_on": ("more hands-on", "more desk-based"), "age": ("older", "younger"), "women": ("more women", "more men"),
    "stem": ("more STEM", "less STEM"), "health": ("more health", "less health"),
    "arts": ("more arts & humanities", "fewer arts & humanities"), "tuition": ("higher fees", "lower fees"),
    "retract": ("more retractions", "fewer retractions"),
}


def describe_group(c, labels):
    """The two or three most distinctive measures of a group's centre, in words."""
    order = np.argsort(-np.abs(c))
    parts = [WORDS[labels[i]][0 if c[i] > 0 else 1] for i in order[:3] if abs(c[i]) >= 0.3]
    return ", ".join(parts) if parts else "middle of the pool"


def name_group(c, labels, taken=()):
    """A plain name for a group's centre (z-scores of the eleven space measures), from the pattern of its measures;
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
        (v["profile"] > 0.3 and abs(v["stem"]) < 0.5 and v["research"] > -0.3, "Broad comprehensive universities"),
        (v["arts"] > 0.3 and v["research"] > -0.5, "Arts-leaning comprehensive universities"),
        (v["research"] < -0.8 and v["stem"] < -0.4, "Teaching-focused colleges"),
        (v["stem"] > 1.0, "Technical universities"),
        (v["arts"] > 1.0, "Arts and humanities colleges"),
        (v["research"] > 0.8 and v["profile"] > 0.8, "Famous research universities"),
        (v["research"] > 0.5, "Research universities"),
        (v["age"] < -0.4 and v["research"] > -0.2, "Younger comprehensive universities"),
        (v["age"] < -0.8 and v["research"] < -0.2, "Younger teaching universities"),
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


def grouping(w, sp, G, key):
    """One of the two groupings in data/groups.json, named and described for the atlas."""
    g = G[key]
    lab, same, K = np.array(g["labels"]), np.array(g["refit_same"]), g["k"]
    cent = np.array(g["centres"])                     # unweighted z-scores of the eleven space measures
    Zt = sp["Z"][:, KEYS.index("tuition")]
    proxy = w.field_source.isin(["research proxy", "publications (estimate)"]).to_numpy()   # both are estimates from papers
    groups, taken = [], []
    for k in range(K):
        mm, c = lab == k, np.zeros(len(KEYS))
        c[SPACE] = cent[k]
        c[KEYS.index("tuition")] = np.nanmean(Zt[mm])  # members' average fee, for comparison only
        name = name_group(cent[k], SPACE_KEYS, taken)
        taken.append(name)
        sure = mm & (same >= 100 * SURE)
        groups.append(dict(name=name, desc=describe_group(cent[k], SPACE_KEYS), n=int(mm.sum()), sure=int(sure.sum()),
                           est=round(float(proxy[mm].mean()), 2),  # share whose subject mix is estimated from research
                           centroid=[round(float(v), 2) for v in c],
                           eds={e: int(v) for e, v in w.ed[mm].value_counts().items()},
                           # best known among those that stay in the group; others if fewer than three do
                           examples=(w[sure].sort_values("fame", ascending=False).short.head(3).tolist() +
                                     w[mm & ~sure].sort_values("fame", ascending=False).short.tolist())[:3]))
        if key == "mix":
            groups[-1].update(weight=g["weights"][k], nu=g["nu"][k])
    summary = dict(k=K, starts=g["starts"], n_boot=G["n_boot"], stability=g["stability"], nmi_region=g["nmi_region"],
                   unsure=round(float(np.mean(same < 100 * SURE)), 3))
    out = dict(groups=groups, group=lab.tolist(), summary=summary,
               memb=[[int(a), int(s), int(b), int(t)] for a, s, b, t in zip(lab, same, g["refit_alt"], g["refit_alt_share"])])
    if key == "mix":
        prob, fit_p = np.array(g["prob"]), np.array(g["fit_p"])
        summary.update(criterion=g["criterion"], table=g["table"], k_icl=g["k_icl"], odd=g["odd"],
                       n_odd=int((fit_p < g["odd"]).sum()), unsure_model=round(float(np.mean(prob < SURE)), 3))
        out.update(prob=[int(round(100 * p)) for p in prob], odd=[int(i) for i in np.flatnonzero(fit_p < g["odd"])])
    return out


def group_columns(G, GR, key):
    """atlas.csv columns for one grouping: group, share of refits in it, the other group it went to most often."""
    g, names = GR[key], [x["name"] for x in GR[key]["groups"]]
    m = np.array(g["memb"])
    cols = {f"{key}_group": m[:, 0], f"{key}_group_name": [names[a] for a in m[:, 0]], f"{key}_refits_pct": m[:, 1],
            f"{key}_alt_name": [names[b] if t > 0 and b < len(names) else "" for b, t in zip(m[:, 2], m[:, 3])],
            f"{key}_alt_refits_pct": m[:, 3]}
    if key == "mix":
        cols["mix_prob_pct"] = g["prob"]
        cols["mix_fit_p"] = G["mix"]["fit_p"]
    return cols


def main():
    w = load()
    sp = space(w)
    X, Z = sp["X"], sp["Z"]
    Zfill = np.nan_to_num(Z, nan=0.0)
    n = len(w)

    pca = PCA(n_components=4, random_state=SEED).fit(X)
    P = pca.transform(X)
    R = corr_with(Z, P)                                # how each of the twelve measures goes with each axis
    # sign convention: PC1 points towards global profile, PC2 towards retractions, PC3 towards AI exposure, PC4 towards age
    for j, key in [(0, "profile"), (1, "retract"), (2, "ai"), (3, "age")]:
        if R[KEYS.index(key), j] < 0:
            P[:, j] *= -1
            R[:, j] *= -1

    import umap  # imported late: slow to load
    U = umap.UMAP(n_neighbors=30, min_dist=0.35, random_state=SEED).fit_transform(X)
    T = TSNE(n_components=2, perplexity=40, init="pca", learning_rate="auto", random_state=SEED).fit_transform(X)

    fid = {}
    for name, Y in [("pca", P[:, :2]), ("umap", U), ("tsne", T)]:
        fid[name] = dict(knn=round(knn_kept(X, Y), 3), trust=round(float(trustworthiness(X, Y, n_neighbors=K_NN)), 3))

    G = json.loads((ROOT / "data" / "groups.json").read_text())
    assert G["ids"] == w.id.tolist(), "data/groups.json is out of date: rerun scripts/groups_world.py"
    GR = {key: grouping(w, sp, G, key) for key in ("km", "mix")}

    # what the newest measure, the retraction rate, changes: neighbours in the same space without it (it is a block of its
    # own, so the other weights stay as they are), and how much of each measure the country alone explains
    ed = w.ed.to_numpy()
    near10 = lambda A: NearestNeighbors(n_neighbors=K_NN + 1).fit(A).kneighbors(A, return_distance=False)[:, 1:]
    old, now = near10(np.delete(X, SPACE_KEYS.index("retract"), axis=1)), near10(X)
    by_country = {k: 1 - np.nanvar(Z[:, j] - pd.Series(Z[:, j]).groupby(w.country.to_numpy()).transform("mean")) / np.nanvar(Z[:, j]) for j, k in enumerate(KEYS)}
    effect = dict(mix_without=round(float((ed[old] != ed[:, None]).mean()), 3),
                  kept=round(float(np.mean([len(set(a) & set(b)) / K_NN for a, b in zip(old, now)])), 3),
                  country=round(float(by_country["retract"]), 2), country_tuition=round(float(by_country["tuition"]), 2),
                  country_others=round(float(max(by_country[k] for k in SPACE_KEYS if k != "retract")), 2))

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

    ri = pd.read_csv(ROOT / "data" / "retraction_index.csv").set_index("id").loc[w.id]
    cell = lambda col, d: [None if pd.isna(v) else round(float(v), d) if d else int(v) for v in ri[col]]

    out = pd.DataFrame({"id": w.id, "ed": w.ed, "name": w.name,
                        "pc1": P[:, 0], "pc2": P[:, 1], "pc3": P[:, 2], "pc4": P[:, 3],
                        "umap1": U[:, 0], "umap2": U[:, 1], "tsne1": T[:, 0], "tsne2": T[:, 1],
                        **{c: v for key in ("km", "mix") for c, v in group_columns(G, GR, key).items()},
                        "nearest_abroad": [w.id.iat[j] if j >= 0 else "" for j in abroad],
                        "tuition_ppp": w.tuition_ppp, "retractions_per_10000": w.retract_rate, "fame_vs_lookalikes": hype})
    out.round(4).to_csv(ROOT / "data" / "atlas.csv", index=False)

    r3 = lambda a: [round(float(v), 3) for v in np.asarray(a).ravel()]
    Ps = P / np.percentile(np.abs(P[:, :2]), 99)
    wt = dict(zip(SPACE_KEYS, sp["wt"]))
    blob = dict(
        built="2026-12-29", n=n, ids=w.id.tolist(),
        features=[dict(key=k, label=l, space=bool(b), block=b, weight=round(float(wt[k]), 3) if b else 0)
                  for k, _, _, l, b in FEATURES],
        blocks={b: dict(name=BLOCK_NAMES[b], eig=round(v, 2)) for b, v in sp["lam"].items()},
        pca=dict(xy=r3(Ps), dims=4, var=r3(pca.explained_variance_ratio_), corr=[r3(R[:, j]) for j in range(4)]),
        umap=dict(xy=r3(scale(U))), tsne=dict(xy=r3(scale(T))),
        fidelity=fid, k_nn=K_NN,
        groupings=dict(default="km", order=["km", "mix"], agree=G["agree"],
                       km=dict(label="k-means", **GR["km"]), mix=dict(label="Mixture model", **GR["mix"])),
        near=near, abroad=abroad,
        mix=dict(observed=round(float(region_mix.mean()), 3), expected=round(expected, 3),
                 by_ed={e: round(float(region_mix[(w.ed == e).to_numpy()].mean()), 3) for e in share.index}),
        feat=[r3(Zfill[:, j]) for j in range(Z.shape[1])],
        tuition=dict(usd=[None if pd.isna(v) else int(v) for v in w.tuition_ppp],
                     basis=["" if pd.isna(b) else b[0] for b in w.basis]),  # i(nstitution), r(egulated), c(ountry)
        # retracted papers and papers published, 2015-2024, with the two rates per 10,000 (scripts/retraction_index.py)
        retr=dict(rate=cell("rate_per_10000", 2), copy=cell("plagiarism_duplication_per_10000", 2), n=cell("retracted", 0), papers=cell("papers_2015_2024", 0),
                  effect=effect),
        hype=dict(z=[None if np.isnan(v) else round(float(v), 3) for v in hype], look=look, k=K_LOOK, r2=round(r2, 3),
                  by=LOOK),
    )
    (ROOT / "atlas.js").write_text("window.ATLAS = " + json.dumps(blob, separators=(",", ":"), ensure_ascii=False) + ";\n")
    # a light copy for the home page preview: UMAP position, region and profile group of every university
    Us = scale(U)
    prev = dict(n=n, counts={k: int(v) for k, v in w.ed.value_counts().items()}, measures=len(SPACE),
                groups=[dict(name=g["name"], desc=g["desc"], n=g["n"]) for g in GR["km"]["groups"]],
                pts=[[round(float(x), 2), round(float(y), 2), e, int(gi)] for (x, y), e, gi in zip(Us, w.ed, GR["km"]["group"])])
    (ROOT / "atlas-preview.js").write_text("window.ED_ATLAS = " + json.dumps(prev, separators=(",", ":")) + ";\n")
    print(f"{n} universities; weights {dict((k, round(float(v), 3)) for k, v in wt.items())}")
    print(f"PCA var {np.round(pca.explained_variance_ratio_, 3)}")
    print("fidelity", fid)
    print(f"neighbours from another region: {region_mix.mean():.3f} (if region did not matter: {expected:.3f})",
          blob["mix"]["by_ed"])
    print("retraction rate:", effect, "| country explains", {k: round(float(v), 2) for k, v in by_country.items()})
    print(f"the two groupings agree at ARI {G['agree']}")
    for key in ("km", "mix"):
        print(key, GR[key]["summary"] if key == "km" else {k: v for k, v in GR[key]["summary"].items() if k != "table"})
        for g in GR[key]["groups"]:
            print(f"  {g['n']:4d} (sure {g['sure']:4d}, est {g['est']:.2f})  {g['name']:<40} {g['desc']:<55} e.g. {', '.join(g['examples'])}")
    print("correlations with the axes")
    for j in range(4):
        print(f"  PC{j + 1}", {k: round(float(v), 2) for k, v in zip(KEYS, R[:, j]) if abs(v) > .3})
    print(f"fame vs look-alikes: R2 {r2:.3f} (share of fame explained by the {K_LOOK} look-alikes)")
    print(f"atlas.js {len((ROOT / 'atlas.js').read_text()) // 1024} KB")


if __name__ == "__main__":
    main()
