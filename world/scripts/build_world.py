"""
The world pool for "Design your own world ranking": every university on the site, on the measures its tables share.
scripts/regions.py says which tables there are and which region each university is in.

    python3 -I scripts/fetch_uk_wikidata.py                       # UK: Wikidata links (sitelinks, founding year, ROR)
    python3 -I ../us/scripts/fetch_openalex.py RORS.txt data/sources/openalex_uk_eu.csv   # OpenAlex for UK, EU, Norway, Serbia, Kosovo, Montenegro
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
Also written to world.csv, but not part of the design-your-own page: the shares of business & law and of education.
Left out: international students and size, which the UK open data used here (LEO) counts only for UK-domiciled graduates.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
TOP = ROOT.parent
sys.path.insert(0, str(TOP / "scripts"))
from regions import TABLES, load as load_module, region_of  # noqa: E402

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


def uk_rows():
    u = pd.read_csv(TOP / "universities" / "data" / "universities.csv", dtype={"ukprn": str})
    wd = pd.read_csv(ROOT / "data" / "sources" / "uk_wikidata.csv", dtype=str).fillna("").set_index("ukprn")
    sj = load_module("universities/scripts/subjects.py", "uk_subjects")
    us = pd.read_csv(TOP / "universities" / "data" / "university_subjects.csv", dtype={"ukprn": str})
    stem_only = sj.STEM - sj.HEALTH
    tot = us.groupby("ukprn").share.sum()
    part = lambda codes: us[us.cah2.isin(codes)].groupby("ukprn").share.sum().reindex(tot.index).fillna(0) / tot
    stem, business, education = part(stem_only), part({"CAH16-01", "CAH17-01"}), part({"CAH22-01"})
    out = []
    for r in u.itertuples():
        w = wd.loc[r.ukprn] if r.ukprn in wd.index else None
        founded = int(w.founded) if w is not None and w.founded else None
        out.append(dict(id="uk:" + r.ukprn, folder="universities", src_id=r.ukprn, name=r.name, short=r.short, where=r.nation, country="United Kingdom",
                        ai=r.ai, physical=r.physical, women=r.women, stem=round(100 * float(stem.get(r.ukprn, 0)), 1),
                        health=r.health, arts_hums=r.arts_hums, business=round(100 * float(business.get(r.ukprn, 0)), 1),
                        education=round(100 * float(education.get(r.ukprn, 0)), 1), fame=float(w.sitelinks) if w is not None and w.sitelinks else np.nan,
                        founded=founded, ror=w.ror if w is not None else "", leiden_p=np.nan, leiden_pp10=np.nan))
    return out


def place(r):
    """Where it is, in a few words: 'Lagos, Nigeria', 'Ontario, Canada', or only the country."""
    country, spot = getattr(r, "country", None), getattr(r, "where", None)
    if hasattr(r, "province_name"):
        return f"{r.province_name}, Canada"
    if country == "New Zealand":
        return spot
    return country if not isinstance(spot, str) or not spot or spot == country else f"{spot}, {country}"


def rows_of(prefix, folder):
    """The other tables: ETER's layout (country_name, sitelinks), the US and Canadian ones, and the one all later tables share."""
    f = TOP / folder / "data" / "universities.csv"
    u = pd.read_csv(f, dtype={"id": str, "ror": str}, keep_default_na=False, na_values=[""])
    out = []
    for r in u.itertuples():
        where, country = ((r.country_name, r.country_name) if hasattr(r, "country_name") else (r.state_name, "United States") if prefix == "us"
                          else (place(r), "Canada" if prefix == "ca" else r.country))
        source = getattr(r, "field_source", None)
        estimate = lambda k: getattr(r, k, None) if folder.endswith("/leiden") and pd.isna(r.leiden_p) else None
        out.append(dict(id=f"{prefix}:{r.id}", folder=folder, src_id=r.id, name=r.name, short=r.short, where=where, country=country,
                        ai=r.ai, physical=r.physical, women=r.women, stem=r.stem, health=r.health, arts_hums=r.arts_hums, business=r.business,
                        education=getattr(r, "education", r.f01), fame=r.sitelinks if hasattr(r, "sitelinks") else r.fame,
                        founded=None if pd.isna(r.founded) else int(r.founded),
                        ror=(r.ror if isinstance(r.ror, str) else "").rsplit("/", 1)[-1], leiden_p=r.leiden_p, leiden_pp10=r.leiden_pp10,
                        field_source=source if isinstance(source, str) else "graduates", own_pubs=estimate("pubs"), own_top10=estimate("top10")))
    return out


def main():
    w = pd.DataFrame([r for prefix, folder in TABLES for r in (uk_rows() if prefix == "uk" else rows_of(prefix, folder))])
    w.insert(1, "ed", w.id.map(region_of))
    order = list(dict.fromkeys(region_of(p + ":") for p, _ in TABLES))
    w = w.sort_values("ed", key=lambda c: c.map(order.index), kind="stable").reset_index(drop=True)
    assert w.id.is_unique, w.id[w.id.duplicated()].tolist()
    twice = w[(w.ror.fillna("") != "") & w.ror.duplicated(keep=False)]
    if len(twice):
        print("same ROR twice:", twice[["id", "name", "ror"]].values.tolist())
    w["field_source"] = w.get("field_source", pd.Series(index=w.index, dtype=object)).fillna("graduates")
    printed = load_module("world/scripts/number_one.py", "number_one").printed_ranks
    ranks = {(f, k): v for f, g in w.groupby("folder") for k, v in printed(f, dict(zip(g.src_id, g["name"]))).items()}
    w["rank_the"], w["rank_arwu"] = zip(*[ranks[k] for k in zip(w.folder, w.src_id)])
    # Leiden for the UK (the EU and US tables carry their own)
    lei = pd.read_csv(TOP / "eu" / "data" / "sources" / "leiden_open_2026_europe.csv", dtype={"ror": str})
    lei = lei[lei.country == "GB"].drop_duplicates("ror").set_index("ror")
    uk = (w.folder == "universities") & w.ror.isin(lei.index)
    w.loc[uk, "leiden_p"] = w.ror[uk].map(lambda x: float(str(lei.p[x]).replace(",", "")))
    w.loc[uk, "leiden_pp10"] = w.ror[uk].map(lambda x: float(lei.pp_top10[x]))
    # OpenAlex for everyone with a ROR
    oa_files = [ROOT / "data" / "sources" / "openalex_uk_eu.csv"] + [TOP / folder / "data" / "sources" / "openalex.csv" for _, folder in TABLES]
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
    # OpenAlex sees far more small journals than Leiden in Russia and its neighbours, and somewhat more in Africa: the countries
    # added last carry estimates made with their own region's ratio (world/scripts/openalex_extra.py)
    mine = w.own_pubs.notna()
    w.loc[mine, "pubs"], w.loc[mine, "pubs_est"] = w.own_pubs[mine].astype(float).round(0), True
    mine = w.own_top10.notna()
    w.loc[mine, "top10"], w.loc[mine, "top10_est"] = w.own_top10[mine].astype(float).round(2), True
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
    w.drop(columns=["own_pubs", "own_top10"]).to_csv(ROOT / "data" / "world.csv", index=False)

    def num(v, nd=0):
        return None if v is None or (isinstance(v, float) and math.isnan(v)) else (round(float(v), nd) if nd else int(round(float(v))))
    unis = []
    for i, r in enumerate(w.itertuples()):
        unis.append(dict(id=r.id, ed=r.ed, name=r.name, short=r.short, where=r.where,
                         z=[round(float(x), 2) for x in Z[i]], miss=[j for j in range(len(MEASURES)) if miss[i, j]],
                         raw=[num(r.pubs), num(r.top10, 1), num(r.fame), num(r.ai, 3), num(r.physical, 1), num(r.age), num(r.women, 1),
                              num(r.stem, 1), num(r.health, 1), num(r.arts_hums, 1)],
                         est=[int(bool(r.pubs_est)), int(bool(r.top10_est))],
                         **({"px": 1} if r.field_source in ("research proxy", "publications (estimate)") else {})))
    counts = w.ed.value_counts().to_dict()
    blob = dict(built="2026-12-29", n=len(unis), counts=counts, z_cap=Z_CAP,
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
