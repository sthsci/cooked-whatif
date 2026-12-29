"""
The space the world atlas places universities in, shared by embed_world.py (PCA, UMAP, t-SNE, neighbours, profile
groups) and bonsai_world.py (the Bonsai tree), so that every view measures distance the same way.

Twelve measures are shown on each university's card. Eleven of them place it; tuition is shown, can colour the map and
drives the Fame & fees view, but takes no part in distances: country explains 77% of it, so inside the space it acted
as a label for the country rather than a property of the university. The retraction rate (scripts/retraction_index.py),
the newest of the eleven, is the next most tied to country (63%, against at most 38% for the other ten), but it
also differs widely between universities of one country, so it is in; world/README.md says what it changed.

Each measure is z-scored across the pool and capped at +-3. The eleven are then weighted by block, as in Multiple Factor
Analysis (Escofier & Pages): each measure in a block is divided by the square root of the largest eigenvalue of the
block's correlation matrix, so the main pattern of every block counts as much as a single measure. Without this the
five subject-mix measures, which largely move together (AI exposure is 93% predictable from the other measures),
would carry about half of every distance.

Every value also gets an error bar (in standard deviations of the pool, before weighting): 0.1 measured, 0.5
estimated (research figures from OpenAlex outside the Leiden Ranking, subject mix from the research proxy, a
country's typical fee), and no value at all where data are missing. A retraction rate comes with its own error bar, the
spread of the log rates that fit its count: next to nothing for a large university, most of a standard deviation for one
with few papers. It is rounded up to one of five steps (RETRACT_SD), so that universities can share an error-bar pattern.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
Z_CAP = 3.0
SD_MEASURED, SD_ESTIMATED = 0.1, 0.5
RETRACT_SD = np.array([0.1, 0.25, 0.5, 0.75, 1.0])

FEATURES = [  # key, column in world.csv, transform, label, block (None: shown but not part of the space)
    ("research", "pubs", "log", "Research volume", "research"),
    ("impact", "top10", None, "Highly cited papers", "research"),
    ("profile", "fame", "log", "Global profile", "profile"),
    ("ai", "ai", None, "AI exposure", "fields"),
    ("hands_on", "physical", None, "Hands-on work", "fields"),
    ("age", "age", "log", "Age", "age"),
    ("women", "women", None, "Women graduates", "women"),
    ("stem", "stem", None, "STEM share", "fields"),
    ("health", "health", None, "Health share", "fields"),
    ("arts", "arts_hums", None, "Arts & humanities", "fields"),
    ("retract", "retract_rate", "log", "Retraction rate", "retract"),
    ("tuition", "tuition_ppp", "log1k", "Tuition", None),
]
KEYS = [f[0] for f in FEATURES]
SPACE = [j for j, f in enumerate(FEATURES) if f[4]]          # column indexes of the eleven measures that place universities
SPACE_KEYS = [KEYS[j] for j in SPACE]
BLOCK_NAMES = {"research": "research (volume and highly cited share)", "profile": "global profile",
               "fields": "subject mix (AI exposure, hands-on work, STEM, health, arts & humanities)",
               "age": "age", "women": "women graduates", "retract": "retraction rate"}
FROM_PROXY = {"ai", "hands_on", "stem", "health", "arts"}  # from the field mix, so from the research proxy where used


def load():
    """world.csv with each university's tuition (US$ PPP) and its basis from data/tuition.csv, and its retraction rate
    (per 10,000 papers) with the standard deviation of the log rate from data/retraction_index.csv."""
    w = pd.read_csv(ROOT / "data" / "world.csv")
    w = w.merge(pd.read_csv(ROOT / "data" / "tuition.csv")[["id", "tuition_ppp", "basis"]], on="id", how="left")
    r = pd.read_csv(ROOT / "data" / "retraction_index.csv")[["id", "rate_per_10000", "log_rate_sd"]]
    return w.merge(r.rename(columns={"rate_per_10000": "retract_rate", "log_rate_sd": "retract_sd"}), on="id", how="left")


def zscores(w):
    """(n, 12) z-scores capped at +-3, NaN where a value is missing."""
    cols = []
    for _, col, tr, _, _ in FEATURES:
        v = w[col].astype(float).to_numpy()
        if tr == "log":
            v = np.log(np.where(v > 0, v, np.nan))
        elif tr == "log1k":
            v = np.log(v + 1000)
        cols.append(np.clip((v - np.nanmean(v)) / np.nanstd(v), -Z_CAP, Z_CAP))
    return np.column_stack(cols)


def error_bars(w, Z):
    """(n, 12) error bars in pool standard deviations; NaN where the value is missing."""
    sd = np.full(Z.shape, SD_MEASURED)
    proxy = w.field_source.isin(["research proxy", "publications (estimate)"]).to_numpy()   # both are estimates from papers
    for j, key in enumerate(KEYS):
        if key == "research":
            sd[w.pubs_est.astype(bool).to_numpy(), j] = SD_ESTIMATED
        elif key == "impact":
            sd[w.top10_est.astype(bool).to_numpy(), j] = SD_ESTIMATED
        elif key in FROM_PROXY:
            sd[proxy, j] = SD_ESTIMATED
        elif key == "retract":
            own = (w.retract_sd / np.nanstd(np.log(w.retract_rate))).to_numpy()
            sd[:, j] = RETRACT_SD[np.searchsorted(RETRACT_SD, np.nan_to_num(own)).clip(0, len(RETRACT_SD) - 1)]
        elif key == "tuition":
            sd[(w.basis == "country").to_numpy(), j] = SD_ESTIMATED
    sd[np.isnan(Z)] = np.nan
    return sd


def block_weights(Z):
    """One weight per space measure: 1 / sqrt(largest eigenvalue of its block's correlation matrix)."""
    C = pd.DataFrame(Z[:, SPACE], columns=SPACE_KEYS).corr()  # pairwise, over universities with both values
    wt, lam = np.ones(len(SPACE)), {}
    for blk in dict.fromkeys(FEATURES[j][4] for j in SPACE):
        ks = [KEYS[j] for j in SPACE if FEATURES[j][4] == blk]
        lam[blk] = float(np.linalg.eigvalsh(C.loc[ks, ks].to_numpy()).max())
        for k in ks:
            wt[SPACE_KEYS.index(k)] = 1 / np.sqrt(lam[blk])
    return wt, lam


def space(w):
    """Everything the views need: Z (all twelve, NaN = missing), SD (error bars), and for the eleven space measures the
    weights wt, the weighted coordinates X (missing counted as average, 0, for the maps) and miss (where missing)."""
    Z = zscores(w)
    SD = error_bars(w, Z)
    wt, lam = block_weights(Z)
    Zs = Z[:, SPACE]
    return dict(Z=Z, SD=SD, wt=wt, lam=lam, X=np.nan_to_num(Zs, nan=0.0) * wt, miss=np.isnan(Zs),
                Xs=Zs * wt, Ss=SD[:, SPACE] * wt)
