"""Puts the tables of imperial/data/rebrand/ into imperial/new-logo-data.js and works out the page's main numbers a second time,
with other methods than the page uses (random draws instead of grids and formulas). Run from the repository root: python3 imperial/scripts/rebrand.py"""
import csv, json, math
from pathlib import Path
import numpy as np

D = Path(__file__).resolve().parents[1] / "data" / "rebrand"
read = lambda n: list(csv.DictReader(open(D / n, encoding="utf-8")))
cases, apps, pet, ranks = read("rebrands.csv"), read("applications.csv"), read("petition.csv"), read("ranks.csv")
series = {}
for r in apps: series.setdefault("Imperial, own count" if "own" in r["definition"] else r["university"], {})[int(r["cycle_year"])] = int(r["applications"])
out = dict(
    cases=[[r["university"], int(r["year"]), r["change"], int(r["signatures"]) if r["signatures"] else None, r["outcome"], r["left_out_because"], r["url"]] for r in cases],
    apps={k: [v[y] for y in range(2014, 2026)] for k, v in series.items()},
    petition=[[int(r["day"]), int(r["signatures"])] for r in pet],
    ranks={k: [[int(r["edition"]), int(r["rank"])] for r in ranks if r["ranking"] == k] for k in ("QS", "THE")})
(D.parents[1] / "new-logo-data.js").write_text("/* made by imperial/scripts/rebrand.py from imperial/data/rebrand/ */\nwindow.LOGO = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")

rng = np.random.default_rng(7); q = lambda v: np.round(np.quantile(v, [.05, .5, .95]), 3)
# 1. the newspaper's poll: draw the share by Metropolis steps
def poll(k, x=247, n=289, m=60000):
    f = lambda p: x * math.log(k * p / (k * p + 1 - p)) + (n - x) * math.log((1 - p) / (k * p + 1 - p)) if 0 < p < 1 else -1e9
    p, l, S = .7, f(.7), []
    for _ in range(m):
        c = p + rng.normal(0, .06); lc = f(c)
        if math.log(rng.random()) < lc - l: p, l = c, lc
        S.append(p)
    return np.array(S[2000:])
for k in (1, 3, 5.9): s = poll(k); print("poll, keener by", k, q(s), "majority", round(float((s > .5).mean()), 3))
# 2. signatures and giving way: Metropolis on the logistic regression
u = [r for r in cases if not r["left_out_because"]]; x = np.log10([float(r["signatures"]) for r in u]) - 3.5
for name, y in (("withdrawn or changed", [r["outcome"] != "kept" for r in u]), ("withdrawn", [r["outcome"] == "withdrawn" for r in u])):
    y = np.array(y, float); f = lambda t: float((y * (e := t[0] + t[1] * x) - np.logaddexp(0, e)).sum() - (t @ t) / (2 * 2.5 ** 2)); t = np.zeros(2); l = f(t); S = []
    for _ in range(80000):
        c = t + rng.normal(0, [.45, .9]); lc = f(c)
        if math.log(rng.random()) < lc - l: t, l = c, lc
        S.append(t)
    S = np.array(S[4000:]); print(name, len(u), int(y.sum()), "at 8,140:", q(1 / (1 + np.exp(-(S[:, 0] + S[:, 1] * (math.log10(8140) - 3.5))))), "slope above 0:", round(float((S[:, 1] > 0).mean()), 4))
# 3. applications: the regression with draws of its two coefficients and its scatter
def gap(target, peers, m=200000):
    g = lambda v: np.diff(np.log(np.array(v, float))); G, Pm = g(target), np.mean([g(p) for p in peers], 0); X = np.c_[np.ones(10), Pm[:10] - Pm[:10].mean()]; V = np.linalg.inv(X.T @ X); b = V @ X.T @ G[:10]; e = G[:10] - X @ b
    s = np.sqrt(e @ e / rng.chisquare(8, m)); B = b + rng.multivariate_normal([0, 0], V, m) * s[:, None]; new = B @ np.array([1, Pm[10] - Pm[:10].mean()]) + rng.normal(0, 1, m) * s
    return np.exp(G[10] - new) - 1
P = {k: v for k, v in out["apps"].items() if not k.startswith("Imperial")}
for n, v in (("Imperial", out["apps"]["Imperial"]), ("Imperial, own count", out["apps"]["Imperial, own count"])): e = gap(v, list(P.values())); print(n, "against forecast", q(e), "below", round(float((e < 0).mean()), 3))
for n, v in P.items(): print("  for comparison,", n, q(gap(v, [w for k, w in P.items() if k != n])))
