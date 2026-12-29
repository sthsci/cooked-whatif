"""
One research field of the students channel: Claude's ratings of the places where it is done, the papers, and how the two compare.

    python3 scripts/build_field.py nk-cells      # -> nk-cells/data.js, nk-cells/index.html   (or: all, which also writes fields.js for the overview)

Ratings: four independent runs of Claude Opus 5.6 (<field>/data/ratings/, brief in rater_prompt.md), averaged.
Papers: <field>/data/places.csv, counted by fetch_fields.py. An empty count means the place is below the list OpenAlex returns (its top 200); counts.json has the smallest listed count.
ICC: how well one run alone would agree with another, two-way random effects.
Speciality: the twelve aspects of a place minus their mean, z-scored per aspect: what it is known for, given how good it is thought to be.
Map: UMAP of the speciality. Groups: k-means (k = 4) on it, named after the one or two aspects on which a group clearly stands out (CLEAR).
"""
import csv, json, os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.dont_write_bytecode = True
import warnings
from pathlib import Path
import numpy as np, pandas as pd
from fields import FIELDS, GROUPS, NAMES, SHORT, switch
from field_texts import TEXT
warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent; WORLD = ROOT.parent / "world" / "data" / "world.csv"
SEED, K, LOW = 0, 4, 30
CLEAR = .55   # a group is named after an aspect only if its members average this many standard deviations above all places
KINDS = {"university": 0, "hospital": 1, "institute": 2, "company": 3}
z = lambda d: (d - d.mean(0)) / d.std(0, ddof=0)
raw = lambda a, b: float(pd.Series(np.asarray(a, float)).corr(pd.Series(np.asarray(b, float)), "spearman"))
rho = lambda a, b: round(raw(a, b), 2)


def icc(X):
    "agreement of single runs for one aspect; X is runs by places"
    k, n = X.shape; g = X.mean(); r = X.mean(0); c = X.mean(1); MR = k * ((r - g) ** 2).sum() / (n - 1); MC = n * ((c - g) ** 2).sum() / (k - 1)
    ME = ((X - r - c[:, None] + g) ** 2).sum() / ((n - 1) * (k - 1)); return (MR - ME) / (MR + (k - 1) * ME + k * (MC - ME) / n)


def load(f):
    p = pd.read_csv(ROOT / f / "data" / "places.csv", keep_default_na=False).set_index("id"); A = [k for k, _, _ in FIELDS[f]["aspects"]]; cols = ["cracked"] + A + ["know"]
    R = [pd.read_csv(x).set_index("id") for x in sorted((ROOT / f / "data" / "ratings").glob("rater*.csv"))]
    for r in R:
        assert set(r.index) == set(p.index) and r.index.is_unique and list(r.columns) == cols and r.min().min() >= 0 and r.max().max() <= 100, f
    assert len(R) == 4, (f, len(R))
    return p, A, np.stack([r.loc[p.index].values for r in R]).astype(float)


def groups(S, A, labels):
    from sklearn.cluster import KMeans
    from scipy.optimize import linear_sum_assignment
    km = KMeans(K, n_init=50, random_state=SEED).fit(S); g = km.labels_; rng = np.random.default_rng(SEED); same = np.zeros(len(S)); N = 200
    for _ in range(N):
        b = KMeans(K, n_init=5, random_state=int(rng.integers(1e9))).fit(S[rng.integers(0, len(S), len(S))]).predict(S)
        c = np.array([[-(np.sum((g == i) & (b == j))) for j in range(K)] for i in range(K)]); _, m = linear_sum_assignment(c); same += np.array([m[i] for i in g]) == b
    order = np.argsort([-np.sum(g == i) for i in range(K)]); g = np.array([list(order).index(i) for i in g])
    out = []
    for i in range(K):
        c = S[g == i].mean(0); top = [labels[A[j]] for j in np.argsort(-c)[:2] if c[j] >= CLEAR] or ["No shared speciality"]
        out.append(dict(name=" · ".join(top), n=int(np.sum(g == i)), top=[A[j] for j in np.argsort(-c)[:3]]))
    return g, same / N, out


def rule(C, first, added, firms, f):
    r = C["rule"]; limit = f"at most {r['us']} in the United States and {r['other']} in any other country" if "us" in r else f"at most {r['country']} in any one country"
    t = f"Universities, hospitals and institutes with the most highly cited papers in the field, 2016–2025: {limit}, {first} in all (each has {r['cut']:,} or more)."
    if first < r["top"]: t += " OpenAlex names only the 200 institutions with the most; many of them are in China, so with the limit the list ended early."
    t += f" We added {added} by hand, because a discovery was made there or they lead a niche; each profile says why. Funders and umbrella bodies such as the CNRS are left out"
    if f == "ai-research": t += ". Companies are in, since much of the field happens there. We left out Anthropic, because Claude would be rating its own makers."
    elif firms: t += f", and so are companies, except {firms} that we added."
    else: t += ", and so are companies."
    if "us" not in r: t += " The first six fields on this site allowed 34 places in the United States and eight elsewhere, so compare their lists with care."
    return t


def east(p, m, T, low):
    """How Claude treats East Asia: points above or below the United States at the same number of highly cited papers (listed places only; a regression on their logarithm and the region), and the link between
    brilliance and highly cited papers among all other places."""
    ok = T.notna().values; r = np.where(p.country == "United States", "us", p.region)[ok]; R = [x for x in sorted(set(r)) if x != "us"]; D = np.column_stack([np.ones(ok.sum()), np.log(T[ok])] + [(r == x).astype(float) for x in R])
    o = p.region.values != "ea"; return round(float(np.linalg.lstsq(D, m[ok], rcond=None)[0][2 + R.index("ea")]), 1), rho(m[o], T.fillna(low / 2)[o])


def build(f, places):
    import umap
    d, t = FIELDS[f], TEXT[f]; p, A, X = load(f); n = len(p); M = X.mean(0); lab = {k: l for k, l, _ in d["aspects"]}
    C = json.loads((ROOT / f / "data" / "counts.json").read_text()); num = lambda s: pd.to_numeric(s, errors="coerce")
    wait = not C["topics"]   # the papers per place and per aspect are not counted yet: the page says so
    T, B = num(p.highly_cited), num(p.papers); W = M[:, 1:13]; S = z(W - W.mean(1, keepdims=True))
    xy = umap.UMAP(n_neighbors=12, min_dist=.35, random_state=SEED).fit_transform(S); xy = (xy - xy.min(0)) / (xy.max(0) - xy.min(0))
    g, keep, G = groups(S, A, lab); D = ((S[:, None] - S[None]) ** 2).sum(-1); np.fill_diagonal(D, 1e9); near = np.argsort(D, 1)[:, :5]
    ev = np.linalg.eigvalsh(np.corrcoef(M[:, :13].T))[::-1]
    N = {}; check = []
    for j, k in enumerate(A):
        if f"n_{k}" not in p: continue
        v = num(p[f"n_{k}"]); N[k] = v; lo = C["topics"][k]["smallest"]; full = v.fillna(lo / 2)
        den = num(p.inspire_papers) if C["topics"][k]["source"] == "inspire" else B; ok = den.notna() & v.notna()
        share = full / den; check.append([k, raw(M[:, 1 + j], full), raw(S[ok.values, j], share[ok]), C["topics"][k]["n"], lo, C["topics"][k]["source"], int(ok.sum())])
    top = T.fillna(C["highly_cited"]["smallest"] / 2)
    loose = json.loads((ROOT / "data" / "fields_queries.json").read_text())[f]["topics_within"] not in ("journals", "field")   # single subjects are counted beyond the field's own papers
    stats = dict(n=n, wait=wait, loose=loose, countries=p.country.nunique(), raters=len(X), low=int((M[:, 13] < LOW).sum()), within5=round(float((np.abs(X[:, :, :13] - M[None, :, :13]) <= 5).mean()), 4), level=round(float(ev[0] / ev.sum()), 3),
                 brilliant=rho(M[:, 0], top), brilliant_size=None if wait else rho(M[:, 0], B.fillna(C["papers"]["smallest"] / 2)), halo=rho(M[:, 13], M[:, 0]), know=rho(M[:, 13], top), size=None if wait else round(float(np.mean([c[1] for c in check])), 2), special=None if wait else round(float(np.mean([c[2] for c in check])), 2),
                 papers=C["papers"]["n"], top=C["highly_cited"]["n"], lowTop=C["highly_cited"]["smallest"], lowAll=C["papers"].get("smallest"), keep=round(float(keep.mean()), 2))
    stats["gap"], stats["rest"] = east(p, M[:, 0], T, C["highly_cited"]["smallest"]); g_ = stats["gap"]
    care = f"With the same number of highly cited papers, it rates places in East Asia about {abs(g_):.0f} points {'lower' if g_ < 0 else 'higher'} than places in the United States." if abs(g_) >= 4 else "In this field it treats places in East Asia and the United States alike, at the same number of highly cited papers; in most other fields it rates East Asia lower."
    check = [[c[0], round(c[1], 2), round(c[2], 2), *c[3:]] for c in check]; one = sorted(icc(X[:, :, j]) for j in range(13))
    stats["one"] = [round(float(np.median(one)), 2), round(float(one[0]), 2)]
    site = {r["ror"][-9:]: r["id"] for r in csv.DictReader(open(WORLD)) if r["ror"]}
    iv = lambda v: None if pd.isna(v) else int(v)
    also = lambda oa: {k: ids[oa] for k, ids in places.items() if k != f and oa in ids}
    U = [[i, r.place, r.includes, r.city, r.country, r.region, KINDS[r.kind], site.get(r.ror, ""), iv(T.iloc[q]), iv(B.iloc[q]), [round(float(x), 1) for x in M[q]], [int(x) for x in X[:, q, :13].min(0)], [int(x) for x in X[:, q, :13].max(0)],
          [iv(N[k].iloc[q]) if k in N else -1 for k in A], int(g[q]), round(float(keep[q]), 2), [round(float(x), 3) for x in xy[q]], [int(x) for x in near[q]], r.added_because, also(r.openalex), r.short] for q, (i, r) in enumerate(p.iterrows())]
    dinner = {k: v for k, v in json.loads((ROOT / "data" / "dinner.json").read_text()).items() if k in TEXT or k not in FIELDS}
    data = dict(key=f, name=d["name"], start=t["start"], names={k: v for k, v in NAMES.items() if k in TEXT}, who=d["who"], about=d["about"], aspects=[["cracked", "Technical brilliance", "freakishly good, the kind of person who " + d["cracked"]]] + [list(a) for a in d["aspects"]], stats=stats, check=check, groups=G, dinner=dinner, found=[list(x) for x in t["found"]], places=U)
    (ROOT / f / "data.js").write_text("/* built by scripts/build_field.py */\nwindow.FIELD = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
    added = p[p.added_because != ""]; assert t["start"] in p.index, f
    page = (ROOT / "scripts" / "field.html").read_text()
    sub = dict(care=care, key=f, name=d["name"], Who=d["who"][0].upper() + d["who"][1:], who=d["who"], about=d["about"], n=n, lede=t["lede"].replace("{n}", str(n)), lab_h=t["lab_h"], lab_sub=t["lab_sub"], lab_src=t["lab_src"], papers=t["papers"], rule=rule(C, n - len(added), len(added), (p.kind == "company").sum(), f),
               eg=p.short[t["start"]], extra=t.get("extra", ""), counted="We asked OpenAlex for the 200 institutions with the most papers on each question, so smaller counts show as “under” the last one listed. Counted in December 2026." + (" <b>Papers on single aspects are not counted yet</b>: OpenAlex allows a limited number of free questions a day. They will follow." if wait else ""), npapers=f"{C['papers']['n']:,}", ntop=f"{C['highly_cited']['n']:,}", low=C["highly_cited"]["smallest"],
               switch=switch(f, "../"), loose=" Single subjects are counted wherever they appear, so a place can have more papers on one subject than in the field." if loose else t.get("subjects", ""), checked=t.get("checked", ""), credit=t.get("credit", ""))
    for k, v in sub.items(): page = page.replace("{{" + k + "}}", str(v))
    assert "{{" not in page, page[page.index("{{"):][:60]
    (ROOT / f / "index.html").write_text(page)
    print(f, stats, f"one run alone: middle aspect {np.median(one):.2f}, lowest {one[0]:.2f}", [x["name"] for x in G], [(c[0], c[1], c[2]) for c in check], sep="\n  ")
    return data


if __name__ == "__main__":
    want = [k for k in FIELDS if k in TEXT] if sys.argv[1:] == ["all"] else sys.argv[1:]
    places = {k: {r["openalex"]: r["id"] for r in csv.DictReader(open(ROOT / k / "data" / "places.csv"))} for k in FIELDS if k in TEXT}
    if len(want) > 1:   # four at a time, one thread each
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(4) as pool: done = dict(zip(want, pool.map(build, want, [places] * len(want))))
    else: done = {f: build(f, places) for f in want}
    if sys.argv[1:] == ["all"]:
        # the overview: for each field its summary, and every place that is rated in three fields or more
        S = {}
        for f, d in done.items():
            for u in d["places"]:
                S.setdefault((u[1], u[4], u[5], u[7]), {})[f] = [u[0], u[10][0], u[10][13]]
        grp = {k: g for g, ks in GROUPS for k in ks}; F = [dict(key=f, name=d["name"], group=grp[f], short=SHORT[f][0], slim=SHORT[f][1], n=d["stats"]["n"], countries=d["stats"]["countries"], lab=TEXT[f]["lab_h"], top=[[u[0], u[1].split(",")[0]] for u in sorted(d["places"], key=lambda u: -u[10][0])[:5]]) for f, d in sorted(done.items(), key=lambda x: [k for _, ks in GROUPS for k in ks].index(x[0]))]
        many = sorted(([*k, v] for k, v in S.items() if len(v) >= 3), key=lambda r: (-len(r[4]), -np.mean([x[1] for x in r[4].values()])))
        (ROOT / "fields.js").write_text("/* built by scripts/build_field.py all */\nwindow.FIELDS = " + json.dumps(dict(fields=F, many=many), ensure_ascii=False, separators=(",", ":")) + ";\n")
        print("fields.js", len(many), "places in three fields or more")
        # the README's two tables
        t = (ROOT / "README.md").read_text(); q = lambda v: "to come" if v is None else f"{v:.2f}"
        one = ["| | Places (countries) | Papers 2016–2025 | Highly cited | Counted in | The model |", "|---|---|---|---|---|---|"] + [f"| [{d['name']}](https://sthsci.github.io/cooked-whatif/students/{f}/) | {d['stats']['n']} ({d['stats']['countries']}) | {d['stats']['papers']:,} | {d['stats']['top']:,} | {TEXT[f]['where']} | {TEXT[f]['model']} |" for f, d in done.items()]
        two = ["| | One run alone: middle, lowest aspect | Within five points | Brilliance and how well Claude knows a place | Brilliance and highly cited papers | An aspect and its papers | Speciality and share of papers | Stay in their group |", "|---|---|---|---|---|---|---|---|"] + [f"| {d['name']} | {q(s['one'][0])}, {q(s['one'][1])} | {s['within5']:.0%} | {q(s['halo'])} | {q(s['brilliant'])} | {q(s['size'])} | {q(s['special'])} | {s['keep']:.0%} |" for d in done.values() for s in [d["stats"]]]
        for k, rows in (("fields", one), ("checks", two)):
            i, j = t.index(f"<!-- {k} -->"), t.index(f"<!-- /{k} -->"); t = t[:i] + f"<!-- {k} -->\n" + "\n".join(rows) + "\n" + t[j:]
        (ROOT / "README.md").write_text(t)
