"""
A field mix for universities with no open graduate data by field, estimated from their research output.

Mainland China, much of South and Southeast Asia and the Middle East publish no graduates by university and field,
which the other editions use to score AI exposure. This estimates the mix from what a university publishes, using
the CWTS Leiden Ranking Open Edition 2026 (CC0): papers 2021-2024 in Leiden's five main fields (social sciences and
humanities; biomedical and health sciences; physical sciences and engineering; life and earth sciences; mathematics
and computer science), from leiden_fields.py. Every university in the new editions is in Leiden by construction.

1. From research to graduates. Each Leiden field's share of a university's papers is spread over the eleven ISCED-F
   broad fields of graduates by a matrix A (each column sums to 1), and blended with the average graduate mix
   (weight lam). A and lam are fitted by least squares to the universities in the EU, US, Canada and East Asia
   editions that have both real graduate mixes and Leiden figures. A absorbs the very different publication rates
   per graduate: medicine publishes far more per graduate than business or teacher training.
2. Scores. Each ISCED-F broad field gets an AI exposure and hands-on score, fitted by non-negative least squares to
   the same universities' graduate-based scores (which come from each field's typical jobs, Microsoft's AI
   applicability score and physical-task share, as in every edition). A university's proxy score is its estimated
   graduate mix times these, put on the graduate scale with a linear fit made on out-of-edition predictions.
3. Validation. Leave-one-edition-out: everything is fitted without one edition and tested on it. The UK and ANZ
   editions (no ISCED broad shares, so never used for fitting) are tested on AI exposure only.

    python3 -I scripts/research_proxy.py --fit                     # data/research_proxy.json, with the report
    python3 -I scripts/research_proxy.py --apply RORS.txt OUT.csv  # one bare ROR (or Leiden id) per line

Output columns (--apply): ror, leiden_id, name_leiden, p (Leiden papers), ai, physical, stem (ISCED 05-08, as the
EU edition), health (09), arts_hums (02), business (04), f00..f10 (estimated graduate shares by ISCED broad
field, %), ai_raw and physical_raw (before the linear fit), field_source ("research proxy"). A ROR that Leiden does
not list gets a row with p empty and no scores.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize, nnls
from scipy.stats import pearsonr, spearmanr

ROOT = Path(__file__).resolve().parent.parent
BROADS = [f"{k:02d}" for k in range(11)]
LF = ["p_ssh", "p_bmh", "p_pse", "p_les", "p_mcs"]
LF_NAME = ["Social sciences and humanities", "Biomedical and health sciences", "Physical sciences and engineering",
           "Life and earth sciences", "Mathematics and computer science"]
SOURCE = ROOT / "data" / "sources" / "leiden_fields_2026.csv"

# Words in a university's English name (as Leiden writes it) that say what it teaches, which the single
# social-sciences-and-humanities field cannot. Two classes are common enough among the fitting universities to be
# fitted (medicine, technology). The others ("Normal University", "University of Finance and Economics", "Foreign
# Studies University" and so on) are rare in Europe and North America, so their graduate mixes are set by judgement
# (made with Claude, like the job mixes in eu/scripts/fields.py): each adds that mix with weight KW_STRENGTH, about
# as much as the whole research mix, so it moves a university roughly halfway towards it.
KW_STRENGTH = 1.0
KEYWORDS = {
    "medicine": (r"medic|health sci|pharma|dental|dentist|nursing|traditional chinese medicine|\bhealth\b", None),
    "technology": (r"technolog|polytechn|engineering|\btechnical|\btech\b|petroleum|mining|geoscien|aeronaut|astronaut|aviation|railway|maritime|electric power|posts and telecom|textile", None),
    "education": (r"\bnormal\b|education university|university of education|teacher|pedagog", {"01": .7, "02": .1, "03": .1, "05": .1}),
    "agriculture": (r"agricult|forestry|veterinar|fisheries", {"08": .6, "05": .2, "07": .1, "04": .1}),
    "business": (r"financ|econom|business|commerce|accounting|\bmanagement\b", {"04": .7, "03": .2, "06": .1}),
    "languages": (r"foreign (?:studies|languages)|international studies|language", {"02": .7, "03": .1, "04": .1, "01": .1}),
    "law": (r"\blaw\b|political science", {"04": .7, "03": .3}),
    "arts": (r"fine arts|\barts (?:university|academy|institute)|university of (?:the )?arts|music|conservator|film|theatre|drama", {"02": .9, "01": .1}),
    "religion": (r"theolog|divinity|religious studies|seminary", {"02": .7, "01": .2, "03": .1}),
    "sport": (r"\bsport|physical education", {"10": .6, "01": .3, "09": .1}),
}
FITTED_KW = [k for k, (_, m) in KEYWORDS.items() if m is None]


def leiden(extra=None):
    d = pd.read_csv(SOURCE, dtype={"leiden_id": str, "ror": str}).fillna({"ror": ""})
    if extra:   # universities Leiden leaves out, with their papers by field counted in OpenAlex (scripts/openalex_extra.py)
        d = pd.concat([d, pd.read_csv(extra, dtype={"leiden_id": str, "ror": str}).fillna({"ror": "", "leiden_id": ""})], ignore_index=True)
    R = d[LF].to_numpy(float)
    d["fsum"] = R.sum(axis=1)
    return d, R / np.where(R.sum(axis=1, keepdims=True) > 0, R.sum(axis=1, keepdims=True), 1)


def keywords(names):
    low = pd.Series(names).fillna("").str.lower()
    return np.column_stack([low.str.contains(rx, regex=True).to_numpy(float) for rx, _ in KEYWORDS.values()])


def softcols(X):
    E = np.exp(X - X.max(axis=0, keepdims=True))
    return E / E.sum(axis=0, keepdims=True)


def predict(R, K, A, W, lam, prior):
    """Research shares R (n x 5) and name keywords K (n x classes) -> estimated graduate broad mix (n x 11)."""
    P = R @ A.T + K @ W
    P = P / P.sum(axis=1, keepdims=True)
    return (1 - lam) * P + lam * prior


NA, NW = len(BROADS) * len(LF), len(FITTED_KW) * len(BROADS)
W_FIXED = np.array([[KW_STRENGTH * (m or {}).get(b, 0.0) for b in BROADS] for _, m in KEYWORDS.values()])


def unpack(x):
    A = softcols(x[:NA].reshape(len(BROADS), len(LF)))
    W = W_FIXED.copy()
    Wf = np.logaddexp(0, x[NA:NA + NW]).reshape(len(FITTED_KW), len(BROADS))   # softplus: keywords only add
    for r, k in enumerate(FITTED_KW):
        W[list(KEYWORDS).index(k)] = Wf[r]
    return A, W, 1 / (1 + np.exp(-x[-1]))


def fit_mix(R, K, G, use_keywords=True):
    prior = G.mean(axis=0)

    def loss(x):
        A, W, lam = unpack(x)
        if not use_keywords:
            W = W * 0
        return float(((predict(R, K, A, W, lam, prior) - G) ** 2).sum()) + 1e-3 * float((x[:NA] ** 2).sum()) + 1e-2 * float(np.logaddexp(0, x[NA:NA + NW]).sum())
    x0 = np.zeros(NA + NW + 1)
    x0[NA:NA + NW] = -3.0
    x0[-1] = -2.0
    r = minimize(loss, x0, method="L-BFGS-B", options={"maxiter": 3000})
    A, W, lam = unpack(r.x)
    if not use_keywords:
        W = W * 0
    return A, W, float(lam), prior


def fit_scores(G, y):
    """Broad-field scores b >= 0 with G @ b ~ y."""
    b, _ = nnls(G, y)
    return b


def shares(P):
    B = P * 100
    return dict(stem=B[:, 5:9].sum(axis=1), health=B[:, 9], arts_hums=B[:, 2], business=B[:, 4], B=B)


def validation_set():
    d, R = leiden()
    v = pd.read_csv(ROOT / "data" / "sources" / "proxy_validation_graduates.csv", dtype={"ror": str})
    v = v[v.ror.fillna("") != ""].merge(d[["ror", "leiden_id", "p", "fsum", "name"]].rename(columns={"name": "name_leiden"}).assign(i=range(len(d))), on="ror", how="inner")
    v = v[v.fsum > 0].reset_index(drop=True)
    G = v[[f"f{b}" for b in BROADS]].fillna(0).to_numpy(float)
    G = G / G.sum(axis=1, keepdims=True)
    return v, R[v.i.to_numpy()], keywords(v.name_leiden), G


def metrics(x, y, nd):
    ok = np.isfinite(x) & np.isfinite(y)
    return dict(r=round(float(pearsonr(x[ok], y[ok])[0]), 2), rho=round(float(spearmanr(x[ok], y[ok])[0]), 2),
                mae=round(float(np.abs(x[ok] - y[ok]).mean()), nd), sd_true=round(float(np.std(y[ok])), nd))


def do_fit():
    v, R, K, G = validation_set()
    use_kw = "--no-keywords" not in sys.argv
    eds = sorted(v.ed.unique())
    out = pd.DataFrame(index=v.index, columns=["ai_raw", "physical_raw", "stem", "health", "arts_hums", "business"], dtype=float)
    for ed in eds:
        tr, te = (v.ed != ed).to_numpy(), (v.ed == ed).to_numpy()
        A, W, lam, prior = fit_mix(R[tr], K[tr], G[tr], use_kw)
        ba, bp = fit_scores(G[tr], v.ai[tr].to_numpy()), fit_scores(G[tr], v.physical[tr].to_numpy())
        P = predict(R[te], K[te], A, W, lam, prior)
        out.loc[te, "ai_raw"], out.loc[te, "physical_raw"] = P @ ba, P @ bp
        s = shares(P)
        for c in ["stem", "health", "arts_hums", "business"]:
            out.loc[te, c] = s[c]
    cal = {c: [float(x) for x in np.polyfit(out[f"{c}_raw"].astype(float), v[c].astype(float), 1)[::-1]] for c in ["ai", "physical"]}
    for c in ["ai", "physical"]:
        out[c] = cal[c][0] + cal[c][1] * out[f"{c}_raw"]
    rep = {"n_fit": int(len(v)), "by_edition": {}, "all": {}}
    for ed in eds:
        m = (v.ed == ed).to_numpy()
        rep["by_edition"][ed] = {"n": int(m.sum()), **{c: metrics(out.loc[m, c].to_numpy(float), v.loc[m, c].to_numpy(float), 4 if c == "ai" else 1)
                                                      for c in ["ai", "physical", "stem", "health", "arts_hums", "business"]}}
    rep["all"] = {c: metrics(out[c].to_numpy(float), v[c].to_numpy(float), 4 if c == "ai" else 1)
                  for c in ["ai", "physical", "stem", "health", "arts_hums", "business"]}
    # final model on everything
    A, W, lam, prior = fit_mix(R, K, G, use_kw)
    ba, bp = fit_scores(G, v.ai.to_numpy()), fit_scores(G, v.physical.to_numpy())
    # held out entirely: the UK and ANZ editions (AI exposure only)
    d, Rall = leiden()
    ho = pd.read_csv(ROOT / "data" / "sources" / "proxy_validation_heldout.csv", dtype={"ror": str})
    ho["ror"] = ho.ror.fillna("").str.replace("https://ror.org/", "", regex=False)
    ho = ho[ho.ror != ""].merge(d[["ror", "fsum", "name"]].rename(columns={"name": "name_leiden"}).assign(i=range(len(d))), on="ror", how="inner")
    ho = ho[ho.fsum > 0]
    if len(ho):
        a = cal["ai"][0] + cal["ai"][1] * (predict(Rall[ho.i.to_numpy()], keywords(ho.name_leiden), A, W, lam, prior) @ ba)
        for ed in ["uk", "anz"]:
            m = (ho.ed == ed).to_numpy()
            if m.sum() > 5:
                rep["by_edition"][ed + " (held out)"] = {"n": int(m.sum()), "ai": metrics(a[m], ho.ai[m].to_numpy(float), 4)}
    rep["A"] = {LF_NAME[j]: {b: round(float(A[i, j]), 3) for i, b in enumerate(BROADS) if A[i, j] >= 0.02} for j in range(len(LF))}
    rep["keywords"] = {k: {b: round(float(W[i, j]), 2) for j, b in enumerate(BROADS) if W[i, j] >= 0.05} for i, k in enumerate(KEYWORDS)}
    rep["keyword_counts_in_fit"] = {k: int(K[:, i].sum()) for i, k in enumerate(KEYWORDS)}
    rep["lam"] = round(lam, 3)
    rep["broad_ai"] = {b: round(float(x), 3) for b, x in zip(BROADS, ba)}
    rep["broad_physical"] = {b: round(float(x), 1) for b, x in zip(BROADS, bp)}
    rep["calibration"] = cal
    model = dict(A=A.tolist(), W=W.tolist(), keywords={k: rx for k, (rx, _) in KEYWORDS.items()}, lam=lam, prior=prior.tolist(), broad_ai=ba.tolist(), broad_physical=bp.tolist(), cal=cal, report=rep)
    (ROOT / "data" / "research_proxy.json").write_text(json.dumps(model, indent=1))
    for ed, r in rep["by_edition"].items():
        print(f"{ed:16} n={r['n']:4}  " + "  ".join(f"{c} r {m['r']} rho {m['rho']}" for c, m in r.items() if c != "n"))
    print("all             " + "  ".join(f"{c} r {m['r']} rho {m['rho']} mae {m['mae']} (sd {m['sd_true']})" for c, m in rep["all"].items()))
    print("keywords", json.dumps(rep["keywords"]), "\ncounts in fit", rep["keyword_counts_in_fit"])


def do_apply(src, dst, extra=None):
    model = json.loads((ROOT / "data" / "research_proxy.json").read_text())
    d, R = leiden(extra)
    keys = [l.strip().replace("https://ror.org/", "") for l in open(src) if l.strip()]
    by_ror = {r: i for i, r in enumerate(d.ror) if r}
    by_id = {r: i for i, r in enumerate(d.leiden_id)}
    rows = []
    A, W, prior = np.array(model["A"]), np.array(model["W"]), np.array(model["prior"])
    assert model["keywords"] == {k: rx for k, (rx, _) in KEYWORDS.items()}, "keyword classes changed since the fit: rerun --fit"
    ba, bp, cal = np.array(model["broad_ai"]), np.array(model["broad_physical"]), model["cal"]
    for k in keys:
        i = by_ror.get(k, by_id.get(k))
        if i is None or d.fsum.iat[i] <= 0:
            rows.append(dict(ror=k, leiden_id="", name_leiden="", p=None))
            continue
        P = predict(R[i:i + 1], keywords([d.name.iat[i]]), A, W, model["lam"], prior)
        s = shares(P)
        a, p = float((P @ ba)[0]), float((P @ bp)[0])
        row = dict(ror=d.ror.iat[i] or k, leiden_id=d.leiden_id.iat[i], name_leiden=d.name.iat[i], p=d.p.iat[i],
                   ai=round(cal["ai"][0] + cal["ai"][1] * a, 4), physical=round(cal["physical"][0] + cal["physical"][1] * p, 1),
                   stem=round(float(s["stem"][0]), 1), health=round(float(s["health"][0]), 1), arts_hums=round(float(s["arts_hums"][0]), 1),
                   business=round(float(s["business"][0]), 1), ai_raw=round(a, 4), physical_raw=round(p, 1))
        for j, b in enumerate(BROADS):
            row[f"f{b}"] = round(float(s["B"][0, j]), 1)
        row["field_source"] = "research proxy"
        rows.append(row)
    pd.DataFrame(rows).to_csv(dst, index=False)
    n = sum(1 for r in rows if r.get("p") is not None)
    print(f"{n} of {len(rows)} scored from Leiden fields; {len(rows) - n} not in Leiden")


if __name__ == "__main__":
    if "--fit" in sys.argv:
        do_fit()
    elif "--apply" in sys.argv:
        i = sys.argv.index("--apply")
        do_apply(sys.argv[i + 1], sys.argv[i + 2], sys.argv[sys.argv.index("--extra") + 1] if "--extra" in sys.argv else None)
    else:
        print(__doc__)
