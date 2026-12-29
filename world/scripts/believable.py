"""
How believable is a league table? World edition of the Bayesian model in ../../universities/scripts/believable.py,
over all 3,793 universities of the site (number_one.py).

Each university u has a latent standing theta_u, explained partly by our measures:
    theta_u = Z_u . beta + tau * eta_u,           beta ~ N(0, 0.5), tau ~ HalfNormal(0.5), eta_u ~ N(0, 1)
Each table t (THE 2027, ARWU 2025, Leiden 2026) sees the universities here it ranks as a noisy, linearly distorted copy:
    y_tu = a_t + b_t * (theta_u + nu_t * e_tu),   e_tu ~ N(0, 1),    a_THE = 0, b_THE = 1
    log nu_t ~ N(mu_nu, s_nu)
The thousands of eta_u are integrated out by hand (each university's one to three positions are jointly normal given the
rest), and theta_u is drawn from its exact conditional afterwards: the same model, but the sampler sees about 20 numbers
instead of 3,800, and tau, which is close to zero, mixes. (Until 29 December 2026 the eta_u were sampled: R-hat 1.13.)
y_tu is the normal score of u's position among the universities here that t ranks. With only three tables the
shared noise prior is loosely pinned down, so believable tables (fresh draws: theta plus noise nu_new ~ LogNormal(mu_nu,
s_nu)) vary more in how noisy they are than in the UK edition. 100 posterior draws are kept (200 in the other
editions), so the page's file stays under 2 MB.

    python3 -I scripts/believable.py      # writes believable-data.js (needs PyMC and Numba)
"""
import json
import os
import sys
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")          # one core for each of the four chains, and no more
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")  # sampling is compiled with Numba instead of a C toolchain
import numpy as np
import pymc as pm
import arviz as az
from scipy.stats import norm, rankdata, spearmanr

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import number_one as no  # noqa: E402

DRAWS_OUT = 100
CHAINS, TUNE, DRAWS = 4, 2000, 1000
# one of each pair of opposites
EXPLAIN = ["fame", "pubs", "top10", "low_ai", "hands_on", "balance", "stem", "arts", "health", "business", "heritage"]


def main():
    U, Z, missing = no.load()
    keys = [m[0] for m in no.MEASURES]
    X = Z[:, [keys.index(k) for k in EXPLAIN]]
    n, T = len(U), len(no.TABLES)
    ys, us, ts = [], [], []
    for t, (key, field, *_rest) in enumerate(no.TABLES):
        r = np.array([np.nan if u["dims"].get(field) is None else float(u["dims"][field]) for u in U])
        ok = np.where(~np.isnan(r))[0]
        ys.append(norm.ppf((rankdata(-r[ok]) - 0.5) / len(ok))); us.append(ok); ts.append(np.full(len(ok), t))
    y, u_idx, t_idx = np.concatenate(ys), np.concatenate(us), np.concatenate(ts)
    print(f"{n} universities, {len(set(u_idx))} ranked by at least one table, {len(y)} positions", flush=True)

    Y, SEEN = np.zeros((n, T)), np.zeros((n, T))
    Y[u_idx, t_idx], SEEN[u_idx, t_idx] = y, 1
    seen = np.where(SEEN.any(1))[0]
    Y, SEEN = Y[seen], SEEN[seen]

    with pm.Model():
        beta = pm.Normal("beta", 0, 0.5, shape=X.shape[1])
        tau = pm.HalfNormal("tau", 0.5)
        a_free = pm.Normal("a_free", 0, 1, shape=T - 1)
        logb_free = pm.Normal("logb_free", 0, 0.5, shape=T - 1)
        a = pm.math.concatenate([np.zeros(1), a_free])
        b = pm.math.exp(pm.math.concatenate([np.zeros(1), logb_free]))
        mu_nu = pm.Normal("mu_nu", -1, 1)
        s_nu = pm.HalfNormal("s_nu", 0.5)
        lognu = pm.Deterministic("lognu", mu_nu + s_nu * pm.Normal("z_nu", 0, 1, shape=T))
        nu = pm.Deterministic("nu", pm.math.exp(lognu))
        # z = (y - a) / b - X beta is normal with covariance tau^2 (all ones) + diag(nu^2) within a university
        z = (Y - a) / b - pm.math.dot(X[seen], beta)[:, None]
        prec = SEEN / nu ** 2
        W, S = prec.sum(1), (prec * z).sum(1)
        pm.Potential("y", -0.5 * (pm.math.log(1 + tau ** 2 * W) + (prec * z ** 2).sum(1) - tau ** 2 * S ** 2 / (1 + tau ** 2 * W)).sum()
                     - (SEEN.sum(0) * (pm.math.log(nu) + pm.math.log(b))).sum())
        pm.Deterministic("a", a)
        pm.Deterministic("b", b)
        idata = pm.sample(DRAWS, tune=TUNE, chains=CHAINS, cores=CHAINS, target_accept=0.98, random_seed=7, progressbar=False,
                          compile_kwargs={"mode": "NUMBA"})

    summ = az.summary(idata, var_names=["beta", "tau", "mu_nu", "s_nu", "nu"], round_to=3)
    rhat, ess = float(summ["r_hat"].max()), float(summ["ess_bulk"].min())
    div = int(idata.sample_stats["diverging"].sum())
    print(f"max R-hat {rhat:.3f}, min bulk ESS {ess:.0f}, divergences {div}")
    print(summ.sort_values("r_hat", ascending=False).head(6)[["mean", "sd", "ess_bulk", "r_hat"]].to_string())

    post = idata.posterior.stack(s=("chain", "draw"))
    S = post.sizes["s"]
    rng = np.random.default_rng(11)
    pick = rng.choice(S, DRAWS_OUT, replace=False)
    theta_d = np.empty((DRAWS_OUT, n))
    for d, s in enumerate(pick):
        g = lambda k: post[k].isel(s=s).values
        fit, tau, prec = X @ g("beta"), float(g("tau")), SEEN / g("nu") ** 2
        W, R = np.zeros(n), np.zeros(n)
        W[seen], R[seen] = prec.sum(1), (prec * ((Y - g("a")) / g("b") - fit[seen, None])).sum(1)
        shrink = tau ** 2 / (1 + tau ** 2 * W)
        theta_d[d] = fit + shrink * R + np.sqrt(shrink) * rng.standard_normal(n)
    nu_new = np.exp(rng.normal(post["mu_nu"].values[pick], post["s_nu"].values[pick]))
    beta_d = post["beta"].values.T
    nu_t = post["nu"].values.T

    sims = 20
    first = np.zeros(n)
    rho_sim = []
    for s in range(DRAWS_OUT):
        for _ in range(sims):
            first[np.argmax(theta_d[s] + nu_new[s] * rng.standard_normal(n))] += 1
        rho_sim.append(spearmanr(theta_d[s] + nu_new[s] * rng.standard_normal(n), theta_d[s])[0])
    first /= DRAWS_OUT * sims
    rho_sim = np.array(rho_sim)

    def believability(score):
        rc = np.array([spearmanr(score, theta_d[s])[0] for s in range(DRAWS_OUT)])
        return float((rc >= rho_sim).mean()), float(np.median(rc))

    recipes = no.uk.reconstruct(U, Z)
    print(f"believable tables agree with the shared standing at rho {np.median(rho_sim):.2f} "
          f"(90%: {np.quantile(rho_sim, .05):.2f}-{np.quantile(rho_sim, .95):.2f})")
    rebuilt = {}
    for t in no.TABLES:
        bel, rho = believability(Z @ recipes[t[0]]["w"])
        rebuilt[t[0]] = dict(believability=round(bel, 3), rho=round(rho, 3))
        print(f"  rebuilt {t[3]:7} rho {rho:.2f}  believability {bel:.0%}")
    lead = np.argsort(-first)[:8]
    print("honest chance of #1 (all 3,793):", ", ".join(f"{U[i]['short']} {first[i]:.1%}" for i in lead))

    labels = {m[0]: m[4] for m in no.MEASURES}
    blob = dict(
        built="2026-12-29",
        draws=DRAWS_OUT,
        theta=[[round(float(x), 2) for x in row] for row in theta_d],
        nu=[round(float(x), 4) for x in nu_new],
        first_all=[round(float(x), 4) for x in first],
        beta=[dict(key=k, label=labels[k], mean=round(float(beta_d[:, j].mean()), 3),
                   lo=round(float(np.quantile(beta_d[:, j], .05)), 3), hi=round(float(np.quantile(beta_d[:, j], .95)), 3),
                   p_pos=round(float((beta_d[:, j] > 0).mean()), 3)) for j, k in enumerate(EXPLAIN)],
        tables=[dict(key=t[0], short=t[3], nu=round(float(np.median(nu_t[:, j])), 3),
                     nu_lo=round(float(np.quantile(nu_t[:, j], .05)), 3), nu_hi=round(float(np.quantile(nu_t[:, j], .95)), 3),
                     **rebuilt[t[0]]) for j, t in enumerate(no.TABLES)],
        tau=round(float(post["tau"].values.mean()), 3),
        rho_sim=dict(median=round(float(np.median(rho_sim)), 3), lo=round(float(np.quantile(rho_sim, .05)), 3), hi=round(float(np.quantile(rho_sim, .95)), 3)),
        diagnostics=dict(max_rhat=round(rhat, 3), min_ess=round(ess), divergences=div, chains=CHAINS, draws=DRAWS),
    )
    (ROOT / "believable-data.js").write_text("window.BELIEVE_WORLD = " + json.dumps(blob, separators=(",", ":")) + ";\n", encoding="utf-8")
    print("beta (90% interval):")
    for d in sorted(blob["beta"], key=lambda d: -abs(d["mean"])):
        print(f"  {d['label']:28} {d['mean']:+.2f}  [{d['lo']:+.2f}, {d['hi']:+.2f}]  P(>0) {d['p_pos']:.2f}")
    print("table noise nu:", ", ".join(f"{t['short']} {t['nu']:.2f}" for t in blob["tables"]))


if __name__ == "__main__":
    main()
