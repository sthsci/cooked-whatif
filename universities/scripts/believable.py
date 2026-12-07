"""
How believable is a league table? A Bayesian model of what the six real tables agree on.

Model (PyMC). Each university u has a latent standing theta_u, explained partly by our measures:
    theta_u = Z_u . beta + tau * eta_u,           beta ~ N(0, 0.5), tau ~ HalfNormal(0.5), eta_u ~ N(0, 1)
Each table t (CUG, Guardian, Times, QS, THE, ARWU) sees the universities it ranks as a noisy, linearly distorted copy:
    y_tu = a_t + b_t * (theta_u + nu_t * e_tu),   e_tu ~ N(0, 1)
where y_tu is the normal score of u's position among the UK universities t ranks. a and b absorb each table's own
scale and coverage (world tables only rank the stronger UK universities); b_CUG = 1 and a_CUG = 0 fix the scale.
nu_t is the table's own noise relative to the shared standing, and the tables' noise levels share a prior:
    log nu_t ~ N(mu_nu, s_nu)        (non-centred too: there are only six tables)
A "believable league table" is then a fresh draw: theta (from the posterior) plus noise nu_new ~ LogNormal(mu_nu, s_nu).

The page uses posterior draws of theta and nu_new to score any recipe: its believability is the share of believable
tables that agree with the shared standing less than the recipe's ranking does (Spearman rho, within the field), and
a university's honest odds are how often a believable table puts it first.

    python3 scripts/believable.py      # writes believable-data.js
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")  # sampling is compiled with Numba instead of a C toolchain
import numpy as np
import pymc as pm
import arviz as az
from scipy.stats import norm, rankdata, spearmanr

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import number_one as no  # noqa: E402

DRAWS_OUT = 200
CHAINS, TUNE, DRAWS = 4, 2500, 1500
# measures that explain the shared standing (one of each pair of opposites)
# (pay after 1 year is left out: pay after 5 years and pay growth already carry it, and all three together make a ridge)
EXPLAIN = ["entry", "nss", "ref_gpa", "research_power", "fame", "pay5", "pay_growth", "premium", "work_study5",
           "further_study1", "polar4_q1", "low_ai", "hands_on", "big", "breadth", "balance", "stem", "arts", "health"]


def main():
    U, Z, missing = no.load()
    keys = [m[0] for m in no.MEASURES]
    X = Z[:, [keys.index(k) for k in EXPLAIN]]
    n, T = len(U), len(no.TABLES)
    ys, us, ts, ranks = [], [], [], []
    for t, (key, field, *_rest) in enumerate(no.TABLES):
        r = np.array([np.nan if u["dims"].get(field) is None else float(u["dims"][field]) for u in U])
        ok = np.where(~np.isnan(r))[0]
        y = norm.ppf((rankdata(-r[ok]) - 0.5) / len(ok))
        ys.append(y); us.append(ok); ts.append(np.full(len(ok), t)); ranks.append(r)
    y, u_idx, t_idx = np.concatenate(ys), np.concatenate(us), np.concatenate(ts)

    with pm.Model() as model:
        beta = pm.Normal("beta", 0, 0.5, shape=X.shape[1])
        tau = pm.HalfNormal("tau", 0.5)
        # non-centred: a university's posterior spread is about as wide as tau, and this mixes far better than centred
        eta = pm.Normal("eta", 0, 1, shape=n)
        theta = pm.Deterministic("theta", pm.math.dot(X, beta) + tau * eta)
        a_free = pm.Normal("a_free", 0, 1, shape=T - 1)
        logb_free = pm.Normal("logb_free", 0, 0.5, shape=T - 1)
        a = pm.math.concatenate([np.zeros(1), a_free])
        b = pm.math.exp(pm.math.concatenate([np.zeros(1), logb_free]))
        mu_nu = pm.Normal("mu_nu", -1, 1)
        s_nu = pm.HalfNormal("s_nu", 0.5)
        lognu = pm.Deterministic("lognu", mu_nu + s_nu * pm.Normal("z_nu", 0, 1, shape=T))  # non-centred: only six tables
        nu = pm.Deterministic("nu", pm.math.exp(lognu))
        pm.Normal("y", a[t_idx] + b[t_idx] * theta[u_idx], b[t_idx] * nu[t_idx], observed=y)
        idata = pm.sample(DRAWS, tune=TUNE, chains=CHAINS, cores=1, target_accept=0.98, random_seed=7, progressbar=False,
                          compile_kwargs={"mode": "NUMBA"})

    summ = az.summary(idata, var_names=["beta", "tau", "mu_nu", "s_nu", "nu"], round_to=3)
    rhat, ess = float(summ["r_hat"].max()), float(summ["ess_bulk"].min())
    div = int(idata.sample_stats["diverging"].sum())
    if div:
        dv = idata.sample_stats["diverging"].values.ravel().astype(bool)
        for v in ["tau", "mu_nu", "s_nu"]:
            x = idata.posterior[v].values.ravel()
            print(f"  {v}: divergent mean {x[dv].mean():.3f} vs all {x.mean():.3f}")
    print(f"max R-hat {rhat:.3f}, min bulk ESS {ess:.0f}, divergences {div}")
    print(summ.sort_values("r_hat", ascending=False).head(6)[["mean", "sd", "ess_bulk", "r_hat"]].to_string())

    post = idata.posterior.stack(s=("chain", "draw"))
    S = post.sizes["s"]
    rng = np.random.default_rng(11)
    pick = rng.choice(S, DRAWS_OUT, replace=False)
    theta_d = post["theta"].values.T[pick]                                  # DRAWS_OUT x n
    nu_new = np.exp(rng.normal(post["mu_nu"].values[pick], post["s_nu"].values[pick]))
    beta_d = post["beta"].values.T                                          # S x P
    nu_t = post["nu"].values.T                                              # S x T

    # believable tables, all UK: chance of #1 and how close they sit to the shared standing
    sims = 20
    first = np.zeros(n)
    rho_sim = []
    for s in range(DRAWS_OUT):
        for _ in range(sims):
            yy = theta_d[s] + nu_new[s] * rng.standard_normal(n)
            first[np.argmax(yy)] += 1
        rho_sim.append(spearmanr(theta_d[s] + nu_new[s] * rng.standard_normal(n), theta_d[s])[0])
    first /= DRAWS_OUT * sims
    rho_sim = np.array(rho_sim)

    def believability(score):
        rc = np.array([spearmanr(score, theta_d[s])[0] for s in range(DRAWS_OUT)])
        return float((rc >= rho_sim).mean()), float(np.median(rc))

    recipes = no.reconstruct(U, Z)
    print(f"believable tables agree with the shared standing at rho {np.median(rho_sim):.2f} "
          f"(90%: {np.quantile(rho_sim, .05):.2f}-{np.quantile(rho_sim, .95):.2f})")
    rebuilt = {}
    for t in no.TABLES:
        bel, rho = believability(Z @ recipes[t[0]]["w"])
        rebuilt[t[0]] = dict(believability=round(bel, 3), rho=round(rho, 3))
        print(f"  rebuilt {t[3]:9} rho {rho:.2f}  believability {bel:.0%}")
    lead = np.argsort(-first)[:8]
    print("honest chance of #1 (all UK):", ", ".join(f"{U[i]['short']} {first[i]:.1%}" for i in lead))

    labels = {m[0]: m[4] for m in no.MEASURES}
    labels["big"] = "Size"
    blob = dict(
        built="2026-12-06",
        draws=DRAWS_OUT,
        theta=[[round(float(x), 3) for x in row] for row in theta_d],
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
    (ROOT / "believable-data.js").write_text("window.BELIEVE = " + json.dumps(blob, separators=(",", ":")) + ";\n", encoding="utf-8")
    print("beta (90% interval):")
    for d in sorted(blob["beta"], key=lambda d: -abs(d["mean"])):
        print(f"  {d['label']:26} {d['mean']:+.2f}  [{d['lo']:+.2f}, {d['hi']:+.2f}]  P(>0) {d['p_pos']:.2f}")
    print("table noise nu:", ", ".join(f"{t['short']} {t['nu']:.2f}" for t in blob["tables"]))


if __name__ == "__main__":
    main()
