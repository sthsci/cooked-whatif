"""
The atlas's profile groups, two ways, in the weighted eleven-measure space of scripts/space_world.py. The atlas shows
both and lets readers switch between them.

k-means: K = 7, 50 starts, on the weighted measures with a missing value counted as average (as in the maps).
  Seven matches the mixture's choice below; k-means has no likelihood to choose K with.
Mixture: Student-t groups with full covariances, fitted by extreme deconvolution. Each university's measures are its
  true profile plus noise of known size (0.1 standard deviations where measured, 0.5 where estimated, a retraction rate's own error bar, weighted like
  the measures), and a missing value is marginalised out exactly (the E-step works per pattern of known measures and
  error bars). Heavy tails, with degrees of freedom estimated per group (1 to 200), let an unusual university sit in
  a group without bending it. K by BIC over 2..12, 6 seeded starts each.
  Approximation: the latent weight u scales the noise along with the group spread, x | u ~ N(m, (V + S) / u), which
  keeps EM closed-form. After Peel & McLachlan (Statistics and Computing, 2000) for t mixtures and Bovy, Hogg &
  Roweis (Annals of Applied Statistics, 2011) for extreme deconvolution.
  How typical each university is of its group: Mahalanobis distance d2 over its d known measures against
  F(d, nu): d2 / d ~ F(d, nu) for a multivariate t. p < 0.01 marks it as unlike most of its group.

Both are refitted on the same N_BOOT bootstrap resamples. Each refit labels every university; its groups are matched
to the full fit's by overlap (Hungarian), and each university keeps the share of refits that put it in its full-fit
group, with the other group it went to most often. Stability: mean adjusted Rand index of refits against the full
fit. k-means groups are ordered by research volume; mixture groups are matched to them by overlap, so that similar
groups share a colour.

    NP=4 python3 -I scripts/groups_world.py    # data/groups.json; about 15 minutes on 4 cores, one thread each
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from multiprocessing import Pool  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy.optimize import brentq, linear_sum_assignment  # noqa: E402
from scipy.special import digamma, gammaln, logsumexp  # noqa: E402
from scipy.stats import f as f_dist  # noqa: E402
from sklearn.cluster import KMeans  # noqa: E402
from sklearn.metrics import adjusted_rand_score as ari  # noqa: E402
from sklearn.metrics import normalized_mutual_info_score as nmi  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from space_world import SPACE, SPACE_KEYS, load, space  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
NP = int(os.environ.get("NP", 4))
SEED, K_KMEANS, KM_STARTS = 7, 7, 50
K_RANGE = range(2, int(os.environ.get("KMAX", 12)) + 1)
STARTS, BOOT_STARTS, N_BOOT = int(os.environ.get("STARTS", 6)), 2, int(os.environ.get("NBOOT", 50))
OUT = Path(os.environ.get("GROUPS_OUT", ROOT / "data" / "groups.json"))  # env overrides are for quick tests only
REG, NU_RANGE, ITERS, TOL, ODD = 1e-3, (1.0, 200.0), 500, 1e-6, 0.01

w = load()
sp = space(w)
XS, SS = sp["Xs"], sp["Ss"]          # weighted measures and error bars; NaN where missing
OBS = ~np.isnan(XS)
assert np.isfinite(SS[OBS]).all() and OBS.any(1).all()
XK = sp["X"]                          # gaps as average, for k-means
N, D = XS.shape
BOOT = [np.random.default_rng(SEED + b).integers(0, N, N) for b in range(N_BOOT)]


# ---------------------------------------------------------------- Student-t mixture, extreme deconvolution

def patterns(X, S):
    """Universities that share which measures are known and their error bars: (rows, known dims, noise variances)."""
    obs = ~np.isnan(X)
    _, pid = np.unique(np.round(np.where(obs, S, -1.0), 9), axis=0, return_inverse=True)
    pid = pid.ravel()
    out = []
    for p in range(pid.max() + 1):
        rows = np.flatnonzero(pid == p)
        o = np.flatnonzero(obs[rows[0]])
        out.append((rows, o, S[rows[0], o] ** 2))
    return out


def estep(X, pats, f, post=True):
    """Membership probabilities, log-likelihood, the t weights u and E[log u], and (post) each university's
    deconvolved profile under each group with its covariance per pattern; d2 and d for the typicality test."""
    alpha, m, V, nu = f["alpha"], f["m"], f["V"], f["nu"]
    n, K = len(X), len(alpha)
    lp, u, elu, d2a, dd = np.empty((n, K)), np.empty((n, K)), np.empty((n, K)), np.empty((n, K)), np.empty(n)
    bb, Bp = (np.empty((n, K, D)), []) if post else (None, None)
    for rows, o, s2 in pats:
        do = len(o)
        T = V[:, o][:, :, o] + np.diag(s2)[None]
        Ti = np.linalg.inv(T)
        ld = np.linalg.slogdet(T)[1]
        r = X[rows][:, o][:, None, :] - m[None][:, :, o]
        d2 = np.einsum("nkd,kde,nke->nk", r, Ti, r)
        lp[rows] = (gammaln((nu + do) / 2) - gammaln(nu / 2) - do / 2 * np.log(nu * np.pi))[None] \
            - 0.5 * ld[None] - (nu + do)[None] / 2 * np.log1p(d2 / nu[None])
        u[rows] = (nu + do)[None] / (nu[None] + d2)
        elu[rows] = digamma((nu + do) / 2)[None] - np.log((nu[None] + d2) / 2)
        d2a[rows], dd[rows] = d2, do
        if post:
            G = V[:, :, o] @ Ti
            bb[rows] = m[None] + np.einsum("kdf,nkf->nkd", G, r)
            Bp.append(V - G @ V[:, o, :])
    lp += np.log(np.clip(alpha, 1e-300, None))[None]
    ll = logsumexp(lp, axis=1)
    return dict(q=np.exp(lp - ll[:, None]), L=float(ll.sum()), u=u, elu=elu, bb=bb, Bp=Bp, d2=d2a, d=dd)


def t_fit(X, S, K, seed):
    pats = patterns(X, S)
    X0 = np.nan_to_num(X)
    lab = KMeans(n_clusters=K, n_init=1, random_state=seed).fit_predict(X0)
    f = dict(alpha=(np.bincount(lab, minlength=K) + 1.0) / (len(X) + K),
             m=np.stack([X0[lab == k].mean(0) if (lab == k).any() else X0.mean(0) for k in range(K)]),
             V=np.stack([np.cov(X0[lab == k].T) + .05 * np.eye(D) if (lab == k).sum() > D else np.cov(X0.T) for k in range(K)]),
             nu=np.full(K, 10.0))
    prev = -np.inf
    for it in range(ITERS):
        e = estep(X, pats, f)
        if e["L"] - prev < TOL * len(X):
            break
        prev = e["L"]
        q, u = e["q"], e["u"]
        qs = q.sum(0) + 1e-12
        wt = q * u
        m = np.einsum("nk,nkd->kd", wt, e["bb"]) / (wt.sum(0)[:, None] + 1e-12)
        db = e["bb"] - m[None]
        Sk = np.einsum("nk,nkd,nke->kde", wt, db, db)
        for (rows, _, _), B in zip(pats, e["Bp"]):
            Sk += q[rows].sum(0)[:, None, None] * B
        nu = f["nu"].copy()
        for k in range(K):
            c = 1 + float((q[:, k] * (e["elu"][:, k] - u[:, k])).sum() / qs[k])
            g = lambda v: np.log(v / 2) - digamma(v / 2) + c  # noqa: E731
            nu[k] = NU_RANGE[1] if g(NU_RANGE[1]) > 0 else NU_RANGE[0] if g(NU_RANGE[0]) < 0 else brentq(g, *NU_RANGE)
        f = dict(alpha=qs / len(X), m=m, V=Sk / qs[:, None, None] + REG * np.eye(D), nu=nu)
    e = estep(X, pats, f, post=False)
    npar = K * (D + D * (D + 1) / 2) + (K - 1) + K
    ent = -float(np.sum(e["q"] * np.log(np.clip(e["q"], 1e-300, None))))
    bic = -2 * e["L"] + npar * np.log(len(X))
    return dict(f, L=e["L"], bic=bic, icl=bic + 2 * ent, iters=it + 1)


# ---------------------------------------------------------------- jobs (one thread each)

PATS = patterns(XS, SS)


def job_select(a):
    K, s = a
    return K, s, t_fit(XS, SS, K, SEED + 101 * s)


def job_boot_mix(a):
    K, b = a
    idx = BOOT[b]
    f = min((t_fit(XS[idx], SS[idx], K, SEED + 101 * s) for s in range(BOOT_STARTS)), key=lambda r: r["bic"])
    return b, estep(XS, PATS, f, post=False)["q"].argmax(1)


def job_boot_km(b):
    idx = BOOT[b]
    return b, KMeans(K_KMEANS, n_init=KM_STARTS, random_state=SEED).fit(XK[idx]).predict(XK)


# ---------------------------------------------------------------- refits: how often each university stays put

def match(ref, lab, K):
    """Relabel lab so its groups line up with ref's (most overlap)."""
    C = np.zeros((K, max(K, lab.max() + 1)))
    np.add.at(C, (ref, lab), 1)
    r, c = linear_sum_assignment(-C)
    mp = np.full(C.shape[1], -1)
    mp[c] = r
    out = mp[lab]
    return np.where(out < 0, K, out)      # a refit group with no counterpart: "elsewhere"


def refits(ref, labs, K):
    """Per university: share of refits in its full-fit group, and the other group it went to most often."""
    M = np.stack([match(ref, lab, K) for lab in labs])          # (B, n)
    cnt = np.stack([(M == k).sum(0) for k in range(K + 1)], 1)  # (n, K+1)
    same = cnt[np.arange(len(ref)), ref]
    other = cnt.copy()
    other[np.arange(len(ref)), ref] = -1
    other[:, K] = -1
    alt = other.argmax(1)
    return dict(same=np.round(100 * same / len(labs)).astype(int), alt=alt,
                alt_share=np.round(100 * cnt[np.arange(len(ref)), alt] / len(labs)).astype(int),
                stability=[float(ari(ref, lab)) for lab in labs])


def stab(s):
    return dict(mean=round(float(np.mean(s)), 3), min=round(float(np.min(s)), 3), max=round(float(np.max(s)), 3), n=len(s))


def main():
    t0 = time.time()
    ed = w.ed.values
    research = SPACE_KEYS.index("research")
    Zs = sp["Z"][:, SPACE]
    with Pool(NP) as pool:
        # k-means: the full fit, groups ordered by research volume (most first)
        km = KMeans(K_KMEANS, n_init=KM_STARTS, random_state=SEED).fit(XK)
        order = np.argsort(-km.cluster_centers_[:, research])
        km_lab = np.argsort(order)[km.labels_]
        km_boot = dict(pool.imap_unordered(job_boot_km, range(N_BOOT)))
        km_ref = refits(km_lab, [km_boot[b] for b in range(N_BOOT)], K_KMEANS)
        print(f"k-means done ({time.time() - t0:.0f}s): stability {stab(km_ref['stability'])}", flush=True)
        # mixture: K by BIC
        fits = {}
        for K, s, f in pool.imap_unordered(job_select, [(K, s) for K in K_RANGE for s in range(STARTS)]):
            if K not in fits or f["bic"] < fits[K]["bic"]:
                fits[K] = f
        K = min(fits, key=lambda k: fits[k]["bic"])
        print(f"mixture K by BIC: {K} ({time.time() - t0:.0f}s); " +
              ", ".join(f"{k}: {fits[k]['bic']:.0f}" for k in sorted(fits)), flush=True)
        f = fits[K]
        e = estep(XS, PATS, f, post=False)
        raw = e["q"].argmax(1)
        # match the mixture's groups to the k-means groups by overlap, so similar groups share a colour
        C = np.zeros((K_KMEANS, K))
        np.add.at(C, (km_lab, raw), 1)
        r, c = linear_sum_assignment(-C)
        rest = [g for g in np.argsort(-f["m"][:, research]) if g not in set(c)]
        perm = np.array(list(c[np.argsort(r)]) + rest)                # new index -> raw index
        inv = np.argsort(perm)
        mix_lab = inv[raw]
        q = e["q"][:, perm]
        mix_boot = dict(pool.imap_unordered(job_boot_mix, [(K, b) for b in range(N_BOOT)]))
    mix_ref = refits(mix_lab, [mix_boot[b] for b in range(N_BOOT)], K)
    top2 = np.argsort(-q, axis=1)[:, :2]
    d2 = e["d2"][np.arange(N), raw]
    fit_p = f_dist.sf(d2 / e["d"], e["d"], f["nu"][raw])
    print(f"mixture done ({time.time() - t0:.0f}s): stability {stab(mix_ref['stability'])}", flush=True)

    km_cent = np.stack([np.nanmean(Zs[km_lab == k], 0) for k in range(K_KMEANS)])  # typical member, gaps skipped
    out = dict(
        built=time.strftime("%Y-%m-%d"), n=N, ids=w.id.tolist(), measures=SPACE_KEYS, n_boot=N_BOOT,
        agree=round(float(ari(km_lab, mix_lab)), 3),
        km=dict(k=K_KMEANS, starts=KM_STARTS, labels=km_lab.tolist(), centres=np.round(km_cent, 3).tolist(),
                refit_same=km_ref["same"].tolist(), refit_alt=km_ref["alt"].tolist(), refit_alt_share=km_ref["alt_share"].tolist(),
                stability=stab(km_ref["stability"]), nmi_region=round(float(nmi(ed, km_lab)), 3)),
        mix=dict(k=int(K), starts=STARTS, criterion="BIC", k_icl=int(min(fits, key=lambda k: fits[k]["icl"])),
                 table=[dict(k=int(k), bic=round(fits[k]["bic"], 1), icl=round(fits[k]["icl"], 1)) for k in sorted(fits)],
                 labels=mix_lab.tolist(), centres=np.round(f["m"][perm] / sp["wt"], 3).tolist(),
                 weights=np.round(f["alpha"][perm], 4).tolist(), nu=np.round(f["nu"][perm], 1).tolist(),
                 prob=np.round(q[np.arange(N), mix_lab], 3).tolist(), prob_alt=top2[:, 1].tolist(),
                 prob_alt_p=np.round(q[np.arange(N), top2[:, 1]], 3).tolist(),
                 fit_p=np.round(fit_p, 5).tolist(), odd=ODD,
                 refit_same=mix_ref["same"].tolist(), refit_alt=mix_ref["alt"].tolist(), refit_alt_share=mix_ref["alt_share"].tolist(),
                 stability=stab(mix_ref["stability"]), nmi_region=round(float(nmi(ed, mix_lab)), 3)),
    )
    OUT.write_text(json.dumps(out, separators=(",", ":")))
    for key in ("km", "mix"):
        g = out[key]
        print(f"{key}: K={g['k']} stability {g['stability']} region NMI {g['nmi_region']} sizes "
              f"{np.bincount(g['labels']).tolist()} clearly in one group (80%+ of refits) {np.mean(np.array(g['refit_same']) >= 80):.0%}")
    print(f"agreement (ARI) {out['agree']}; mixture unlike their group: {int((fit_p < ODD).sum())}; total {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
