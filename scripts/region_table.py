"""
The table behind a region's page (Europe, North America, Africa): the universities of world.csv in that region, with what
their own table says about place, fields of study and rankings, in the layout of the Middle East's table.

    python3 -I scripts/region_table.py eu|na|af prepare     # writes <folder>/data/universities.csv, fields.csv, bonsai_input/
    BONSAI_DIR=… PYTHON=… scripts/run_region_bonsai.sh <folder>
    python3 -I scripts/region_table.py eu|na|af finish      # PCA, UMAP, reads the Bonsai tree, writes <folder>/data.js

The analysis is the Middle East's (middle-east/scripts/analyse.py), with the share of women added where most countries publish it.
A country's own page (universities/, eu/, us/, canada/) has the measures only that country publishes.
"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from regions import REGIONS, load  # noqa: E402

BUILT = "2026-12-29"
group = lambda codes, key: {c: key for c in codes.split()}
# the parts of each region: (names, country code -> part)
PARTS = {
    "eu": ({"UKI": "UK & Ireland", "N": "Nordics & Baltics", "W": "Western Europe", "S": "Southern Europe", "C": "Central Europe & the Balkans",
            "E": "Russia, Ukraine & neighbours"},
           {**group("GB IE", "UKI"), **group("DK EE FI IS LV LT NO SE", "N"), **group("AT BE CH DE FR LI LU MC NL", "W"), **group("AD CY ES GR IT MT PT SM", "S"),
            **group("AL BA BG CZ HR HU ME MK PL RO RS SI SK XK", "C"), **group("AM AZ BY GE MD RU UA", "E")}),
    "na": ({"NE": "US Northeast", "MW": "US Midwest", "S": "US South", "W": "US West", "CA": "Canada", "MX": "Mexico"}, {"CA": "CA", "MX": "MX"}),
    # the five parts of Africa in the United Nations' M49 list
    "af": ({"N": "Northern Africa", "W": "Western Africa", "M": "Central Africa", "E": "Eastern Africa", "S": "Southern Africa"},
           {**group("DZ EG LY MA SD TN", "N"), **group("BF BJ CI CV GH GM GN LR ML MR NE NG SL SN TG", "W"), **group("AO CD CF CG CM GA GQ TD", "M"),
            **group("BI DJ ET KE MG MU MW MZ RW SC SO SS TZ UG ZM ZW", "E"), **group("BW LS NA SZ ZA", "S")}),
    # South America: Brazil on its own, because it holds more than half of the continent's universities
    "sam": ({"BR": "Brazil", "AN": "Andean countries", "SC": "Southern Cone", "GU": "The Guianas"},
            {**group("BR", "BR"), **group("BO CO EC PE VE", "AN"), **group("AR CL PY UY", "SC"), **group("GF GY SR", "GU")}),
}
COLS = ("id name ror iso country nation region control where local grads ai physical women breadth stem health arts_hums business education pubs pubs_est top10 "
        "top10_est n_pubs fame age founded leiden_p leiden_top10 ai_proxy students women_students rank_the rank_arwu rank_leiden field_source enwiki "
        "wikidata short").split()
read = lambda f, **k: pd.read_csv(ROOT / f, dtype={c: str for c in ("id", "ukprn", "ror", "cip2", "broad", "narrow", "code", "rank_the", "rank_arwu", "local")},
                                  keep_default_na=False, na_values=[""], **k)
text = lambda v: v if isinstance(v, str) else ""


def details(folder):
    """What only a university's own table knows, by the id it has there; and its fields of study: [code, name, share, AI, hands-on]."""
    out, fields = {}, {}
    if folder == "universities":
        wd = read("world/data/sources/uk_wikidata.csv").set_index("ukprn")
        lei = pd.read_csv(ROOT / "eu/data/sources/leiden_open_2026_europe.csv", dtype=str).drop_duplicates("ror").set_index("ror")
        hands = read("universities/data/subjects.csv").set_index("cah2").physical
        js = (ROOT / "universities" / "data.js").read_text(encoding="utf-8")
        wiki = {u["id"]: u.get("wiki") for u in json.loads(js[js.index("{"):js.rindex("}") + 1])["universities"]}
        for r in read("universities/data/universities.csv").itertuples():
            w = wd.loc[r.ukprn] if r.ukprn in wd.index else None
            ror = text(w.ror) if w is not None else ""
            out[r.ukprn] = dict(iso="GB", country="United Kingdom", where=r.region if r.nation == "England" else r.nation, local="", control="", grads=r.grads,
                                breadth=r.breadth, enwiki=wiki.get(r.ukprn) or "", wikidata=text(w.wikidata) if w is not None else "",
                                leiden_top10=float(lei.p_top10[ror].replace(",", "")) if ror in lei.index else None)
        for r in read("universities/data/university_subjects.csv").itertuples():
            fields.setdefault(r.ukprn, []).append([r.cah2, r.subject, r.share, r.ai, hands.get(r.cah2)])
        return out, fields
    u = read(f"{folder}/data/universities.csv")
    eter = "country_name" in u.columns
    broad = read(f"{folder}/data/fields.csv").set_index(["country", "broad"]) if eter else None
    for r in u.itertuples():
        d = dict(grads=r.grads, breadth=r.breadth, enwiki=text(getattr(r, "enwiki", "")), wikidata=text(r.wikidata), leiden_top10=r.leiden_top10,
                 control=text(getattr(r, "control", "")), where=text(getattr(r, "where", None) or getattr(r, "city", None)), local=text(getattr(r, "local", None) or getattr(r, "local_name", None)))
        if folder == "us":
            d.update(iso=f"US-{r.state}", country=r.state_name, nation="United States", part=r.region)
        elif folder == "canada":
            d.update(iso=f"CA-{r.province}", country=r.province_name, nation="Canada", part="CA", where="")
        elif eter:
            d.update(iso=r.country, country=r.country_name, control={True: "Public", False: "Private"}.get(r.public, ""))
            for j in range(11):
                share = getattr(r, f"f{j:02d}")
                if share and share > 0:
                    b = broad.loc[(r.country if (r.country, f"{j:02d}") in broad.index else "EU27_2020", f"{j:02d}")]
                    fields.setdefault(r.id, []).append([f"{j:02d}", b.field, share / 100, b.ai, b.physical])
        else:
            d.update(iso=getattr(r, "iso", None) or r.place, country=r.country)
        d["local"] = "" if d["local"] == r.name else d["local"]
        out[r.id] = d
    if not eter:
        for r in read(f"{folder}/data/fields.csv").rename(columns=dict(cip2="code", narrow="code")).itertuples():
            fields.setdefault(r.id, []).append([("C" if folder in ("us", "canada") else "") + r.code, r.field, r.share, r.ai, r.physical])
    return out, fields


def table(key):
    w = pd.read_csv(ROOT / "world" / "data" / "world.csv", dtype={"src_id": str, "ror": str, "rank_the": str, "rank_arwu": str}, keep_default_na=False, na_values=[""])
    w = w[w.ed == key]
    names, part_of = PARTS[key]
    rows, fl = [], []
    for folder, g in w.groupby("folder", sort=False):
        own, fields = details(folder)
        for r in g.itertuples():
            d = own[r.src_id]
            rows.append({**{c: None for c in COLS}, **{c: getattr(r, c) for c in ("id", "name", "short", "ror", "ai", "physical", "women", "stem", "health", "arts_hums",
                        "business", "education", "pubs", "pubs_est", "top10", "top10_est", "fame", "age", "founded", "leiden_p", "rank_the", "rank_arwu")},
                        **{k: v for k, v in d.items() if k != "part"}, "nation": d.get("nation", d["country"]), "region": d.get("part") or part_of[d["iso"]],
                        "n_pubs": r.pubs, "field_source": "research proxy" if r.field_source in ("research proxy", "publications (estimate)") else r.field_source})
            fl += [dict(id=r.id, code=c, field=n, share=round(float(s), 4), ai=a, physical=p) for c, n, s, a, p in fields.get(r.src_id, [])]
    u = pd.DataFrame(rows, columns=COLS).sort_values(["country", "name"], kind="stable").reset_index(drop=True)
    u["rank_leiden"] = u.leiden_top10.rank(method="min", ascending=False)
    assert u.id.is_unique and u.region.isin(names).all()
    data = ROOT / REGIONS[key][2] / "data"
    data.mkdir(parents=True, exist_ok=True)
    u.to_csv(data / "universities.csv", index=False)
    pd.DataFrame(fl).to_csv(data / "fields.csv", index=False)
    without = sorted(set(u.id) - {f["id"] for f in fl})
    print(REGIONS[key][0], len(u), "universities;", u.region.value_counts().to_dict(), "| field mix", u.field_source.value_counts().to_dict(),
          "| THE", int(u.rank_the.notna().sum()), "ARWU", int(u.rank_arwu.notna().sum()), "| without fields:", without[:8], "| women missing", int(u.women.isna().sum()))
    return u


def analysis(key):
    """The Middle East's analysis, set to this region."""
    A = load("middle-east/scripts/analyse.py", "analyse_region")
    folder = ROOT / REGIONS[key][2]
    A.ROOT, A.DATA, A.BIN, A.BOUT = folder, folder / "data", folder / "data" / "bonsai_input", folder / "data" / "bonsai_output"
    A.REGION_NAME, A.BUILT, A.DROP = PARTS[key][0], BUILT, ()
    u = pd.read_csv(folder / "data" / "universities.csv", usecols=["iso", "country"], keep_default_na=False)
    A.bt = SimpleNamespace(REGIONS=A.REGION_NAME, COUNTRY_NAME=dict(zip(u.iso, u.country)))
    if key not in ("af", "sam"):   # neither edition publishes the share of women
        A.FEATURES = [*A.FEATURES[:6], ("women", None, "Women among graduates"), *A.FEATURES[6:]]
    return A


if __name__ == "__main__":
    key, step = sys.argv[1:3]
    if step == "prepare":
        table(key)
    A = analysis(key)
    {"prepare": A.prepare, "finish": A.finish}[step]()
