"""
The world pool for "Design your own world ranking": every university in the UK, EU and US editions, on the
measures the three share.

    python3 -I scripts/fetch_uk_wikidata.py                       # UK: Wikidata links (sitelinks, founding year, ROR)
    python3 -I ../us/scripts/fetch_openalex.py RORS.txt data/sources/openalex_uk_eu.csv   # OpenAlex for UK and EU
    python3 -I scripts/build_world.py                              # writes data/world.csv and data.js

Measures (each edition's own figures, made comparable where they differ):
- AI exposure and hands-on work: each edition's graduate-weighted Microsoft Research scores of typical graduate jobs.
- Research volume: papers 2021-2024 in the CWTS Leiden Ranking Open Edition 2026 (full counting) where Leiden covers the
  university; otherwise works OpenAlex records for 2021-2024, scaled to Leiden by the median ratio over universities both cover.
- Highly cited papers: Leiden's share of papers in the world's top 10%; otherwise OpenAlex two-year mean citedness,
  calibrated to it with a log-linear fit over universities both cover.
- Global profile: Wikipedia language editions with an article (Wikidata sitelinks).
- Age: years since the earliest founding year (Wikidata for the UK and US, ETER for the EU).
- Gender balance: distance of the share of women graduates from 50%.
- STEM, health and arts & humanities shares of graduates. STEM leaves out health, as in the EU and US editions
  (the UK edition's own STEM share counts medicine).
Left out: international students and size, which the UK open data used here (LEO) counts only for UK-domiciled graduates.
"""
import csv
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
TOP = ROOT.parent
YEAR = 2026
Z_CAP = 3.0

# key, column, transform, sign, label, word for the ranking's name, how to show the raw value
MEASURES = [
    ("research", "pubs", "log", 1, "Research volume", "Research Power", "papers"),
    ("impact", "top10", None, 1, "Highly cited papers", "Citation Impact", "pct1"),
    ("profile", "fame", "log", 1, "Global profile", "Global Profile", "langs"),
    ("low_ai", "ai", None, -1, "Low AI exposure", "Low AI Exposure", "ai"),
    ("hands_on", "physical", None, 1, "Hands-on work", "Hands-On Learning", "pct"),
    ("heritage", "age", "log", 1, "Age", "Heritage", "years"),
    ("balance", "women", "balance", 1, "Gender balance", "Balance", "women"),
    ("stem", "stem", None, 1, "STEM share", "STEM", "pct"),
    ("health", "health", None, 1, "Health share", "Health", "pct"),
    ("arts", "arts_hums", None, 1, "Arts & humanities share", "Culture", "pct"),
]


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def uk_rows():
    u = pd.read_csv(TOP / "universities" / "data" / "universities.csv", dtype={"ukprn": str})
    wd = pd.read_csv(ROOT / "data" / "sources" / "uk_wikidata.csv", dtype=str).fillna("").set_index("ukprn")
    sj = load_module(TOP / "universities" / "scripts" / "subjects.py", "uk_subjects")
    us = pd.read_csv(TOP / "universities" / "data" / "university_subjects.csv", dtype={"ukprn": str})
    stem_only = sj.STEM - sj.HEALTH
    tot = us.groupby("ukprn").share.sum()
    stem = (us[us.cah2.isin(stem_only)].groupby("ukprn").share.sum().reindex(tot.index).fillna(0) / tot)
    out = []
    for r in u.itertuples():
        w = wd.loc[r.ukprn] if r.ukprn in wd.index else None
        founded = int(w.founded) if w is not None and w.founded else None
        out.append(dict(id="uk:" + r.ukprn, ed="uk", src_id=r.ukprn, name=r.name, short=r.short, where=r.nation, country="United Kingdom",
                        ai=r.ai, physical=r.physical, women=r.women, stem=round(100 * float(stem.get(r.ukprn, 0)), 1),
                        health=r.health, arts_hums=r.arts_hums, fame=float(w.sitelinks) if w is not None and w.sitelinks else np.nan,
                        founded=founded, ror=w.ror if w is not None else "", leiden_p=np.nan, leiden_pp10=np.nan))
    return out


def eu_rows():
    u = pd.read_csv(TOP / "eu" / "data" / "universities.csv", dtype={"id": str, "ror": str})
    out = []
    for r in u.itertuples():
        out.append(dict(id="eu:" + r.id, ed="eu", src_id=r.id, name=r.name, short=r.short, where=r.country_name, country=r.country_name,
                        ai=r.ai, physical=r.physical, women=r.women, stem=r.stem, health=r.health, arts_hums=r.arts_hums,
                        fame=r.sitelinks, founded=None if pd.isna(r.founded) else int(r.founded),
                        ror=(r.ror if isinstance(r.ror, str) else "").rsplit("/", 1)[-1], leiden_p=r.leiden_p, leiden_pp10=r.leiden_pp10))
    return out


def us_rows():
    u = pd.read_csv(TOP / "us" / "data" / "universities.csv", dtype={"id": str, "ror": str})
    out = []
    for r in u.itertuples():
        out.append(dict(id="us:" + r.id, ed="us", src_id=r.id, name=r.name, short=r.short, where=r.state_name, country="United States",
                        ai=r.ai, physical=r.physical, women=r.women, stem=r.stem, health=r.health, arts_hums=r.arts_hums,
                        fame=r.fame, founded=None if pd.isna(r.founded) else int(r.founded),
                        ror=r.ror if isinstance(r.ror, str) else "", leiden_p=r.leiden_p, leiden_pp10=r.leiden_pp10))
    return out


# editions added later share one layout (data/universities.csv and data/sources/openalex.csv in their folder);
# key, folder, how to write the place
NEW_EDITIONS = [
    ("ca", "canada", lambda r: f"{r.province_name}, Canada"),
    ("anz", "anz", lambda r: r.where if r.country == "New Zealand" else f"{r.where}, Australia"),
    ("ea", "east-asia", lambda r: _place(r)),
    ("sa", "south-asia", lambda r: _place(r)),
    ("me", "middle-east", lambda r: _place(r)),
    ("eu", "switzerland", lambda r: f"{r.where}, Switzerland" if isinstance(r.where, str) and r.where else "Switzerland"),   # Switzerland belongs to the continental Europe region; its table is built on its own
    ("ea", "japan", lambda r: f"{r.where}, Japan" if isinstance(r.where, str) and r.where else "Japan"),   # Japan belongs to the East Asia region; its table is built on its own
]


def _place(r):
    return r.country if not isinstance(r.where, str) or not r.where or r.where == r.country else f"{r.where}, {r.country}"


def new_rows():
    out = []
    for ed, folder, place in NEW_EDITIONS:
        f = TOP / folder / "data" / "universities.csv"
        if not f.exists():
            continue
        u = pd.read_csv(f, dtype={"id": str, "ror": str})
        for r in u.itertuples():
            out.append(dict(id=f"{ed}:{r.id}", ed=ed, src_id=r.id, name=r.name, short=r.short, where=place(r),
                            country=getattr(r, "country", None) or {"ca": "Canada"}.get(ed, ""),
                            ai=r.ai, physical=r.physical, women=r.women, stem=r.stem, health=r.health, arts_hums=r.arts_hums,
                            fame=r.fame, founded=None if pd.isna(r.founded) else int(r.founded),
                            ror=(r.ror if isinstance(r.ror, str) else "").rsplit("/", 1)[-1], leiden_p=r.leiden_p, leiden_pp10=r.leiden_pp10,
                            field_source=getattr(r, "field_source", None) if isinstance(getattr(r, "field_source", None), str) else "graduates"))
    return out


def main():
    w = pd.DataFrame(uk_rows() + eu_rows() + us_rows() + new_rows())
    w["field_source"] = w.get("field_source", pd.Series(index=w.index, dtype=object)).fillna("graduates")
    # Leiden for the UK (the EU and US tables carry their own)
    lei = pd.read_csv(TOP / "eu" / "data" / "sources" / "leiden_open_2026_europe.csv", dtype={"ror": str})
    lei = lei[lei.country == "GB"].drop_duplicates("ror").set_index("ror")
    uk = (w.ed == "uk") & w.ror.isin(lei.index)
    w.loc[uk, "leiden_p"] = w.ror[uk].map(lambda x: float(str(lei.p[x]).replace(",", "")))
    w.loc[uk, "leiden_pp10"] = w.ror[uk].map(lambda x: float(lei.pp_top10[x]))
    # OpenAlex for everyone with a ROR
    oa_files = [ROOT / "data" / "sources" / "openalex_uk_eu.csv", TOP / "us" / "data" / "sources" / "openalex.csv"] + \
        [TOP / folder / "data" / "sources" / "openalex.csv" for _, folder, _ in NEW_EDITIONS]
    oa = pd.concat([pd.read_csv(f, dtype={"ror": str}) for f in oa_files if f.exists()]).drop_duplicates("ror").set_index("ror")
    w["oa_works"] = w.ror.map(oa.works_2021_2024)
    w["oa_cite"] = w.ror.map(oa.mean_citedness_2yr)
    both = w.leiden_p.notna() & (w.oa_works > 0)
    ratio = float(np.median(w.leiden_p[both] / w.oa_works[both]))
    w["pubs_est"] = w.leiden_p.isna() & (w.oa_works > 0)
    w["pubs"] = w.leiden_p.where(w.leiden_p.notna(), w.oa_works.where(w.oa_works > 0) * ratio).round(0)
    ok = w.leiden_pp10.notna() & (w.oa_cite > 0)
    b = np.polyfit(np.log(w.oa_cite[ok]), w.leiden_pp10[ok], 1)
    r_fit = float(np.corrcoef(np.log(w.oa_cite[ok]), w.leiden_pp10[ok])[0, 1])
    w["top10_est"] = w.leiden_pp10.isna() & (w.oa_cite > 0)
    est = pd.Series(np.polyval(b, np.log(w.oa_cite.where(w.oa_cite > 0))), index=w.index).clip(lower=1)
    w["top10"] = w.leiden_pp10.fillna(est).round(2)
    w["age"] = (YEAR - w.founded).clip(lower=1)
    print(f"{len(w)} universities: {w.ed.value_counts().to_dict()}; Leiden {int(w.leiden_p.notna().sum())}, "
          f"OpenAlex-estimated papers {int(w.pubs_est.sum())}; ratio {ratio:.3f}; top10 fit {b.round(2)} r {r_fit:.2f}")

    Z, miss = [], []
    for key, col, tr, sign, *_ in MEASURES:
        v = w[col].astype(float).to_numpy()
        if tr == "log":
            v = np.where(v > 0, np.log(np.where(v > 0, v, 1)), np.nan)
        elif tr == "balance":
            v = -np.abs(v - 50)
        z = np.clip(sign * (v - np.nanmean(v)) / np.nanstd(v), -Z_CAP, Z_CAP)
        miss.append(np.isnan(z))
        Z.append(np.where(np.isnan(z), 0.0, z))
        print(f"  {key:9} missing {int(np.isnan(z).sum()):3}  by edition {pd.Series(np.isnan(z)).groupby(w.ed.values).sum().to_dict()}")
    Z, miss = np.array(Z).T, np.array(miss).T
    w.drop(columns=[]).to_csv(ROOT / "data" / "world.csv", index=False)

    def num(v, nd=0):
        return None if v is None or (isinstance(v, float) and math.isnan(v)) else (round(float(v), nd) if nd else int(round(float(v))))
    unis = []
    for i, r in enumerate(w.itertuples()):
        unis.append(dict(id=r.id, ed=r.ed, src=r.src_id, name=r.name, short=r.short, where=r.where,
                         z=[round(float(x), 2) for x in Z[i]], miss=[j for j in range(len(MEASURES)) if miss[i, j]],
                         raw=[num(r.pubs), num(r.top10, 1), num(r.fame), num(r.ai, 3), num(r.physical, 1), num(r.age), num(r.women, 1),
                              num(r.stem, 1), num(r.health, 1), num(r.arts_hums, 1)],
                         est=[int(bool(r.pubs_est)), int(bool(r.top10_est))],
                         **({"px": 1} if r.field_source == "research proxy" else {})))
    counts = w.ed.value_counts().to_dict()
    blob = dict(built="2026-12-08", n=len(unis), counts=counts, z_cap=Z_CAP,
                measures=[dict(key=m[0], label=m[4], word=m[5], fmt=m[6]) for m in MEASURES],
                research=dict(ratio=round(ratio, 3), fit=[round(float(x), 3) for x in b], r=round(r_fit, 2),
                              leiden=int(w.leiden_p.notna().sum()), est=int(w.pubs_est.sum())),
                unis=unis)
    (ROOT / "data.js").write_text("window.WORLD = " + json.dumps(blob, separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8")
    print("data.js", round((ROOT / "data.js").stat().st_size / 1024), "KB")
    # who wins with every measure weighted equally, and with research alone
    for name, wt in [("equal", np.ones(len(MEASURES))), ("research+impact", np.array([1, 1] + [0] * 8)), ("profile", np.eye(len(MEASURES))[2]),
                     ("low AI", np.eye(len(MEASURES))[3])]:
        s = Z @ wt / wt.sum()
        top = np.argsort(-s)[:5]
        print(f"  {name:16}", ", ".join(f"{w.short.iloc[i]} ({w.ed.iloc[i]})" for i in top))


if __name__ == "__main__":
    main()
