"""
Puts the 60 universities added for the sciences on the scale of the first 285, in computer science and EEE.

    python3 scripts/link_added.py       # <subject>/data/ratings_285/ + ratings_added/ -> <subject>/data/ratings/

The four added runs rated the 60 new universities together with 40 from the first list (the anchors), without being told which
were which. Each added run is matched to the first runs on the anchors, aspect by aspect: same mean, same spread (linear
linking). Added run 1 then continues run 1, and so on. On the anchors the added runs agree with the first at 0.95 or more on most aspects.
"""
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parent.parent

for key in ("cs", "eee"):
    D = ROOT / key / "data"; first = [pd.read_csv(f).set_index("id") for f in sorted((D / "ratings_285").glob("rater*.csv"))]; added = [pd.read_csv(f).set_index("id") for f in sorted((D / "ratings_added").glob("rater*.csv"))]
    M = sum(first) / len(first); anchors = [i for i in added[0].index if i in M.index]; new = [i for i in added[0].index if i not in M.index]; assert (len(M), len(anchors), len(new)) == (285, 40, 60)
    order = pd.read_csv(ROOT / "data" / "universities.csv").id; r = []; (D / "ratings").mkdir(exist_ok=True)
    for n, (f, a) in enumerate(zip(first, added), 1):
        a = a[f.columns]; t, s = M.loc[anchors], a.loc[anchors]; L = (a.loc[new] - s.mean()) * (t.std() / s.std()) + t.mean(); r.append([np.corrcoef(s[c], t[c])[0, 1] for c in f])
        out = pd.concat([f, L.round().clip(0, 100).astype(int)]).loc[[i for i in order]]; out.to_csv(D / "ratings" / f"rater{n}.csv")
    r = np.mean(r, 0); print(key, "agreement on the anchors:", {c: round(float(v), 2) for c, v in zip(first[0], r)})
