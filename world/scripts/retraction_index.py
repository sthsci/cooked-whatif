"""
The retraction index: retracted papers per 10,000 published, for every atlas university, with small universities pulled towards the typical level.

    python3 scripts/retraction_index.py      # data/retractions.csv + data/sources/openalex_papers.csv -> data/retraction_index.csv, retractions-data.js

Counts: how many papers were retracted comes from OpenAlex, which marks retracted papers and counts all others the same way (fetch_papers.py), less those
with a forged affiliation. The reasons come from Retraction Watch (retractions.py), which lists about two thirds of them; where it lists more, its count is
used. In a random sample of 590 papers OpenAlex marks (December 2026), 72% were in Retraction Watch, 19% more say "retracted" in their title, 5% say
"withdrawn" (mostly accepted papers pulled before publication) and 3% carry no mark. All 100 sampled papers from Retraction Watch were marked.

Model: retracted ~ Poisson(papers x rate), and the logs of the rates are spread normally across universities. The middle and width of that spread are
fitted to all universities at once (maximum likelihood), separately for each group of reasons and with and without Hindawi's mass retractions. The
index is the middle (posterior median) of the rates that fit both a university's own count and that spread; the range is the middle 90%. This is
the model Sanity uses for gene counts (Breda, Zavolan & van Nimwegen, Nature Biotechnology, 2021), so its log rates and their error bars can go
straight into the Bonsai tree (scripts/space_world.py). A gamma spread, the usual choice, fits much worse (printed below).
Universities with fewer than MIN_PAPERS papers are listed without a rate. retractions/page.js repeats the same sums for every reason.
"""
import csv, importlib.util, json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import gammaln
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent
MIN_PAPERS = 500
spec = importlib.util.spec_from_file_location("retractions", Path(__file__).resolve().parent / "retractions.py"); R0 = importlib.util.module_from_spec(spec); spec.loader.exec_module(R0)
WORLD = [54372, 56610139]      # articles and reviews of 2015-2024 in OpenAlex, December 2026: marked as retracted, all
EDS = ["eu", "na", "anz", "ea", "sa", "me", "af", "sam"]
T = np.linspace(-6, 6, 121)


def posterior(r, n, mu, s):
    """Per university: log marginal likelihood, then the median, 5% and 95% points and standard deviation of its log rate."""
    v = s * s; x = np.log((r + .5) / (n + .5 * np.exp(-mu)))
    for _ in range(60):      # Newton steps to the peak of a density with one peak
        e = n * np.exp(x); x = x + np.clip((r - e - (x - mu) / v) / (e + 1 / v), -2, 2)
    sd = 1 / np.sqrt(n * np.exp(x) + 1 / v); X = x[:, None] + sd[:, None] * T
    L = r[:, None] * (np.log(n)[:, None] + X) - n[:, None] * np.exp(X) - gammaln(r + 1)[:, None] - (X - mu) ** 2 / (2 * v) - np.log(s * np.sqrt(2 * np.pi))
    top = L.max(1); p = np.exp(L - top[:, None]); tot = p.sum(1); c = (np.cumsum(p, 1) - p / 2) / tot[:, None]
    q = np.array([np.interp([.5, .05, .95], a, b) for a, b in zip(c, X)]).T; m = (p * X).sum(1) / tot
    return top + np.log(tot * (T[1] - T[0]) * sd), *q, np.sqrt((p * (X - m[:, None]) ** 2).sum(1) / tot)


def prior(r, n):
    m = minimize(lambda t: -posterior(r, n, t[0], np.exp(t[1]))[0].sum(), [np.log(max(r.sum(), 1) / n.sum()) - .5, .2], method="Nelder-Mead", options=dict(xatol=1e-5, fatol=1e-4))
    return [float(m.x[0]), float(np.exp(m.x[1]))], -float(m.fun)


def gamma_fit(r, n):
    """The same with a gamma spread (negative binomial counts), for comparison only."""
    f = lambda t: -np.sum(gammaln(r + np.exp(t[0])) - gammaln(np.exp(t[0])) - gammaln(r + 1) + np.exp(t[0]) * (t[1] - np.log(n + np.exp(t[1]))) + r * np.log(n / (n + np.exp(t[1]))))
    return -float(min((minimize(f, [np.log(a), np.log(a * n.sum() / max(r.sum(), 1))], method="Nelder-Mead", options=dict(maxiter=4000)) for a in (.3, 1, 3)), key=lambda m: m.fun).fun)


def spread():
    """How concentrated each university's retractions are among its own authors (retraction_authors.py), and the line
       they are read against. The share has a floor built into it: the more retracted papers a university has, the
       harder it is for any five people to be on many of them, so the line is the share expected at that number of
       papers, and what the page reads is how far above or below it a university sits. No person appears here."""
    f = ROOT / "data" / "retraction_authors.csv"
    if not f.exists():
        print("no data/retraction_authors.csv: the concentration section will be empty")
        return [], []
    rows = [[r["id"], int(r["papers"]), int(r["authors"]), int(r["top1"]), int(r["top5"])] for r in csv.DictReader(open(f, encoding="utf-8"))]
    x = np.log10([r[1] for r in rows]); y = np.array([r[4] for r in rows], float)
    b, a = np.polyfit(x, y, 1)
    res = y - (a + b * x)
    print(f"concentration: {len(rows)} universities, median five-author share {np.median(y):.0f}%, "
          f"line {a:.1f} {b:+.1f} x log10(papers), spread of the residuals {res.std():.1f} points")
    return rows, [round(float(a), 2), round(float(b), 2), round(float(res.std()), 2)]


def main():
    U = R0.universities(); R = {x["id"]: x for x in csv.DictReader(open(ROOT / "data" / "retractions.csv"))}
    S = json.loads((ROOT / "data" / "retractions_summary.json").read_text()); keys = ["retracted"] + [k for k, _ in S["groups"]]
    papers, marked = {}, {}
    for x in csv.DictReader(open(ROOT / "data" / "sources" / "openalex_papers.csv")):
        papers[x["counts_for"]] = papers.get(x["counts_for"], 0) + int(x["papers_2015_2024"]); marked[x["counts_for"]] = marked.get(x["counts_for"], 0) + int(x["marked_retracted"])
    n = np.array([papers.get(u["ror"], 0) if u["ror"] else 0 for u in U], float); oa = np.array([marked.get(u["ror"], 0) if u["ror"] else 0 for u in U], float); ok = n >= MIN_PAPERS
    # Retraction Watch has not been read yet for the universities added since (retractions.py, link_retractions.py): their reasons are
    # unknown, not zero, so they take no part in fitting the reasons and get no rate for them
    get = lambda u, k: float(R.get(u["id"], {}).get(k, 0) or 0)
    X = {k: np.array([get(u, k) for u in U]) for k in keys + [k + "_h" for k in keys]}; pri = {}
    known = X["retracted"].copy(); X["retracted"] = np.maximum(oa - np.array([get(u, "forged") for u in U]), known)
    read = np.array([u["id"] in R for u in U])
    if not read.all():
        print(f"{int((~read).sum())} universities are not in data/retractions.csv yet: no reasons for them")
    for k in keys:
        pri[k] = []
        for c in (X[k], X[k] - X[k + "_h"]):
            f = ok if k == "retracted" and c is X[k] else ok & read
            p, ll = prior(c[f], n[f]); pri[k].append(p); print(f"{k:10s} typical {np.exp(p[0]) * 1e4:6.2f} per 10,000, spread {p[1]:.2f} | log-likelihood {ll:9.1f}, gamma instead {gamma_fit(c[f], n[f]):9.1f}")
    full = lambda v: (lambda a: (a.__setitem__(ok, v), a)[1])(np.full(len(U), np.nan)); r = X["retracted"]
    _, m, lo, hi, sd = (full(v) for v in posterior(r[ok], n[ok], *pri["retracted"][0])); copy = full(posterior(X["copy"][ok], n[ok], *pri["copy"][0])[1]); rate, lo, hi, copy = (np.exp(v) * 1e4 for v in (m, lo, hi, copy))
    copy[~read] = np.nan
    with open(ROOT / "data" / "retraction_index.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["id", "name", "country", "papers_2015_2024", "retracted", "in_retraction_watch", *keys[1:], "in_hindawi_journals", "rate_per_10000", "range_low", "range_high", "log_rate_sd", "plagiarism_duplication_per_10000"])
        for i, u in enumerate(U):
            w.writerow([u["id"], u["name"], u["country"], int(n[i]), int(r[i]), *([int(known[i]), *[int(X[k][i]) for k in keys[1:]], int(X["retracted_h"][i])] if read[i] else [""] * (len(keys) + 1)), *(["" if np.isnan(v[i]) else round(float(v[i]), 3) for v in (rate, lo, hi, sd, copy)] if ok[i] else [""] * 5)])
    rows = [[u["id"], u["name"], u["short"] if u["short"] != u["name"] else 0, u["ed"], u["country"], int(n[i]), *[int(X[k][i]) for k in keys], *[int(X[k + "_h"][i]) for k in keys]] for i, u in enumerate(U)]
    big = ok & read & (n >= 5000)
    conc, fit = spread()
    meta = dict(years=S["years"], min=MIN_PAPERS, keys=keys, labels=dict(S["groups"]), prior={k: [[round(v, 6) for v in p] for p in q] for k, q in pri.items()}, summary=S, conc=conc, fit=fit,
                known=[int(v) for v in known], unread=[int(i) for i in np.where(~read)[0]], agree=round(float(spearmanr(known[big] / n[big], r[big] / n[big])[0]), 2), world=WORLD)
    (ROOT / "retractions-data.js").write_text("window.RETRACTIONS=" + json.dumps(dict(meta=meta, unis=rows), ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    mu, s = pri["retracted"][0]; zero = np.exp(posterior(np.zeros(int(ok.sum())), n[ok], mu, s)[0]).sum()
    print("universities with a rate", int(ok.sum()), "of", len(U), "| overall per 10,000", round(r[ok].sum() / n[ok].sum() * 1e4, 2), "| median", round(float(np.median(rate[ok])), 2), "| with no retraction", int((r[ok] == 0).sum()), "expected by the model", round(float(zero)))
    print("Retraction Watch's counts against these: rho", round(spearmanr(known[ok & read], r[ok & read])[0], 3), "| rates, 5,000+ papers", round(spearmanr(known[big] / n[big], r[big] / n[big])[0], 3), "| totals", int(known[ok & read].sum()), int(r[ok & read].sum()), "| larger at", int((known > oa)[ok].sum()), "universities")
    d = np.where(read, np.log2((known + 5) / (r + 5)), 0); o = np.argsort(d); print("least covered by Retraction Watch:", [(U[i]["name"], int(known[i]), int(r[i])) for i in o[:20]])
    top = [i for i in np.argsort(-np.nan_to_num(rate)) if ok[i]]; print("highest:", [(U[i]["name"], U[i]["country"], int(r[i]), int(n[i]), round(float(rate[i]), 1)) for i in top[:25]])
    for e in EDS:
        k = ok & np.array([u["ed"] == e for u in U]); print(e, int(k.sum()), "pooled", round(r[k].sum() / n[k].sum() * 1e4, 2), "median", round(float(np.median(rate[k])), 2))


if __name__ == "__main__":
    main()
