"""
Build the Australia and New Zealand universities table.

    python3 -I scripts/build_table.py      # writes data/universities.csv, data/fields.csv

Universities (scripts/unis.py): Australia's "Australian University" providers on the TEQSA National Register and New
Zealand's eight universities. The Australian University of Theology is left out: the 2025 completions count it with
the non-university providers.

Graduates: bachelor's and postgraduate coursework completions (all citizenships).
  Australia: Department of Education, Award Course Completions 2025 pivot table, read by scripts/read_au_pivot.py.
    Broad field of education only (12 ASCED broad fields); a combined course counts half to each of its two fields.
    "Postgraduate research" completions give doctorates per 100 graduates (they include research master's).
  New Zealand: Education Counts, students completing qualifications 2025 (tables COM.21, COM.24, COM.25), read by
    scripts/read_nz_com.py: levels "Bachelors degrees 7", "Graduate certificates/diplomas 7", "Honours & postgrad.
    cert/dips. 8" and "Masters 9" (Masters includes research master's); "Doctorates 10" for doctorates. Each broad
    field is split into narrow fields in the proportions of the university's own domestic graduates in TEC's
    post-study outcomes data (graduates 2020-2023, degree and postgraduate levels, scripts/read_nz_tec.py).

AI exposure and hands-on work: each narrow field gets the job mix of scripts/asced.py, scored with Microsoft's AI
applicability score and physical-task share, as in the other editions. An Australian broad field stands for a typical
mix of its narrow fields (asced.BROAD_MIX), so differences inside a broad field are invisible in Australia.
"""
import csv
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
UKSRC = ROOT.parent / "universities" / "data" / "sources"
sys.path.insert(0, str(ROOT / "scripts"))
import asced  # noqa: E402
import unis  # noqa: E402

YEAR = 2026
eu = asced.eu
STATES = {**unis.STATES, "NZ": "New Zealand"}
REGION = {s: s for s in STATES}
SKIP = {"PRV12010"}  # Australian University of Theology: no separate completions (see above)
PRIVATE = {"PRV12072", "PRV12170", "PRV12209", "PRV12015", "PRV12135"}  # Bond, Notre Dame, Torrens, Avondale, Divinity
# university groups, as recorded in Wikidata (member of, P463), December 2026
ALLIANCE = {
    "Group of Eight": {"Q127990", "Q15574", "Q319078", "Q487556", "Q598841", "Q734764", "Q866012", "Q1517021"},
    "Australian Technology Network": {"Q15576", "Q1057890", "Q1145497", "Q1145731"},
    "Innovative Research Universities": {"Q15575", "Q536512", "Q1064071", "Q1141452", "Q1202292", "Q1375146", "Q1478723"},
    "Regional Universities Network": {"Q1053985", "Q1121200", "Q1278780", "Q1423677", "Q1814435", "Q978124"},
}
NAME = {"PRV12145": "RMIT University", "PRV12073": "CQUniversity", "PRV12152": "Victoria University (Melbourne)",
        "NZ-Q1150437": "Victoria University of Wellington"}
SHORT = {
    "PRV12002": "ANU", "PRV12003": "Canberra", "PRV12008": "ACU", "PRV12015": "Avondale", "PRV12018": "Charles Sturt",
    "PRV12032": "Macquarie", "PRV12043": "Southern Cross", "PRV12054": "UNE", "PRV12055": "UNSW", "PRV12056": "Newcastle",
    "PRV12057": "Sydney", "PRV12060": "UTS", "PRV12061": "Western Sydney", "PRV12062": "Wollongong", "PRV12069": "Charles Darwin",
    "PRV12072": "Bond", "PRV12073": "CQU", "PRV12076": "Griffith", "PRV12077": "James Cook", "PRV12079": "QUT", "PRV12080": "UQ",
    "PRV12081": "UniSQ", "PRV12082": "UniSC", "PRV12097": "Flinders", "PRV12105": "Adelaide", "PRV12107": "UniSA",
    "PRV12110": "Tasmania", "PRV12124": "Deakin", "PRV12132": "La Trobe", "PRV12135": "Divinity", "PRV12140": "Monash",
    "PRV12145": "RMIT", "PRV12148": "Swinburne", "PRV12150": "Melbourne", "PRV12151": "Federation", "PRV12152": "VU (Melbourne)",
    "PRV12158": "Curtin", "PRV12160": "Edith Cowan", "PRV12163": "Murdoch", "PRV12169": "UWA", "PRV12170": "Notre Dame",
    "PRV12209": "Torrens", "NZ-Q492467": "Auckland", "NZ-Q758659": "AUT", "NZ-Q606140": "Waikato", "NZ-Q1134606": "Massey",
    "NZ-Q1150437": "Victoria (Wellington)", "NZ-Q432475": "Canterbury", "NZ-Q1048626": "Lincoln", "NZ-Q1201513": "Otago",
}
CITY = {"Wallumattagal Campus": "Sydney", "Kensington Campus Sydney": "Sydney", "University Of Melbourne": "Melbourne",
        "Acton": "Canberra", "Bruce": "Canberra", "Sandy Bay": "Hobart", "Crawley": "Perth", "Bentley": "Perth", "Murdoch": "Perth",
        "Joondalup": "Perth", "Bundoora": "Melbourne", "Hawthorn": "Melbourne", "Clayton": "Melbourne", "Footscray": "Melbourne",
        "Box Hill": "Melbourne", "Ultimo": "Sydney", "North Sydney": "Sydney", "Bedford Park": "Adelaide", "Casuarina": "Darwin",
        "Robina": "Gold Coast", "Southport": "Gold Coast", "North Rockhampton": "Rockhampton", "East Lismore": "Lismore",
        "Callaghan": "Newcastle", "Mount Helen": "Ballarat", "Surry Hills": "Sydney", "Sippy Downs": "Sunshine Coast",
        "Fremantle": "Fremantle", "Cooranbong": "Cooranbong"}
# a broad field that a specialist university fills with one narrow field (otherwise the typical mix stands in)
AU_NARROW = {"PRV12135": {"09": {"0917": 1.0}}}  # University of Divinity: theology (philosophy and religious studies)
PIVOT_ID = {"CQUniversity": "PRV12073", "RMIT University": "PRV12145", "Victoria University": "PRV12152"}
AU_COURSEWORK = ("Bachelor", "Postgraduate other")
NZ_COURSEWORK = ("Bachelors degrees 7", "Graduate certificates/ diplomas 7", "Honours & postgrad. cert/dips. 8", "Masters 9")
NZ_PROVIDER = {"University of Auckland": "NZ-Q492467", "Auckland University of Technology": "NZ-Q758659",
               "University of Waikato": "NZ-Q606140", "Massey University": "NZ-Q1134606",
               "Victoria University of Wellington": "NZ-Q1150437", "University of Canterbury": "NZ-Q432475",
               "Lincoln University": "NZ-Q1048626", "University of Otago": "NZ-Q1201513"}
NZ_TEC = {"7001": "NZ-Q492467", "7002": "NZ-Q606140", "7003": "NZ-Q1134606", "7004": "NZ-Q1150437", "7005": "NZ-Q432475",
          "7006": "NZ-Q1048626", "7007": "NZ-Q1201513", "7008": "NZ-Q758659"}
# ranked entries whose names and Wikidata identifiers do not match the list: ranking slug -> id
THE_ID, ARWU_ID = {}, {}


def key(s):
    s = re.sub(r"\(.*?\)", "", str(s).lower().replace("&", "and"))
    return re.sub(r"[^a-z]", "", re.sub(r"^\s*the\s+", "", s))


BROAD_CODE = {key(n): c for c, n in asced.BROAD.items()}


def broad_code(name):
    return BROAD_CODE.get(key(name))


def main():
    u0 = unis.load()
    u0 = u0[~u0.id.isin(SKIP)].reset_index(drop=True)
    wd = pd.read_csv(SRC / "wikidata.csv", dtype=str).fillna("").set_index("wikidata")
    oa = pd.read_csv(SRC / "openalex.csv", dtype={"ror": str}).drop_duplicates("ror").set_index("ror")
    the = pd.read_csv(SRC / "the_wur_2027_anz.csv", dtype=str)
    arwu = pd.read_csv(SRC / "arwu_2025_anz.csv", dtype=str).fillna("")
    lei = pd.read_csv(SRC / "leiden_open_2026_anz.csv", dtype={"ror": str}).drop_duplicates("ror").set_index("ror")
    ai = {r["SOC Code"]: float(r["ai_applicability_score"]) for r in csv.DictReader(open(UKSRC / "microsoft_ai_applicability_scores_v1.1.csv"))}
    ph = {r["soc2018"]: float(r["physical_share"]) for r in csv.DictReader(open(UKSRC / "microsoft_physical_share.csv"))}
    occ_ai = {k: np.mean([ai[c] for c in codes]) for k, (_, codes) in asced.OCC.items()}
    occ_ph = {k: np.mean([ph[c] for c in codes]) * 100 for k, (_, codes) in asced.OCC.items()}
    class Score(dict):
        def __missing__(self, c):
            isced, m = asced.resolve(c)
            self[c] = (isced, sum(w * occ_ai[k] for k, w in m.items()), sum(w * occ_ph[k] for k, w in m.items()))
            return self[c]
    score = Score()

    # ---- Australia: completions by institution, level, citizenship, gender and broad field
    au = pd.read_csv(SRC / "au_completions_2025.csv")
    by_name = {key(n): i for i, n in zip(u0.id, u0.teqsa_name) if n}
    by_name.update({key(n): i for i, n in zip(u0.id, u0.name)})
    au["id"] = [PIVOT_ID.get(n) or by_name.get(key(n)) for n in au.Institution]
    miss = sorted(set(au.Institution[au.id.isna()]))
    print("pivot institutions not in the list:", miss)
    au = au[au.id.notna()]
    grads, comp = {}, {}
    for i, g in au.groupby("id"):
        cw = g[g["Detailed Course Level"].isin(AU_COURSEWORK)]
        n = cw.completions.sum()
        fb = {}
        for r in cw.itertuples(index=False):
            p, s = broad_code(r[5]), broad_code(r[6])
            if p is None:
                continue
            if s and s != p:
                fb[p] = fb.get(p, 0) + r.completions / 2
                fb[s] = fb.get(s, 0) + r.completions / 2
            else:
                fb[p] = fb.get(p, 0) + r.completions
        grads[i] = dict(grads=n, bachelors=cw[cw["Detailed Course Level"] == "Bachelor"].completions.sum(),
                        masters=cw[cw["Detailed Course Level"] == "Postgraduate other"].completions.sum(),
                        phd_grads=g[g["Detailed Course Level"] == "Postgraduate research"].completions.sum(),
                        women_n=cw[cw.Gender == "Female"].completions.sum(), foreign_n=cw[cw.Citizenship == "Overseas"].completions.sum())
        # a broad field alone: the typical mix of its narrow fields
        comp[i] = {(b, nar): v * w for b, v in fb.items() for nar, w in AU_NARROW.get(i, {}).get(b, asced.BROAD_MIX[b]).items()}

    # ---- New Zealand: COM tables (all students, 2025) and TEC narrow fields (domestic, 2020-2023)
    nz = pd.read_csv(SRC / "nz_com_universities_2025.csv")
    nz["id"] = nz.provider.map(NZ_PROVIDER)
    tec = pd.read_csv(SRC / "nz_tec_universities.csv", dtype=str)
    tec = tec[(tec["Outcome year"] == "Year 1") & (tec["NZSCED level"] == "Narrow")
              & tec["Graduation level"].isin(["Degrees/Graduate Diplomas", "Post graduate"])].copy()
    tec["id"] = tec["Provider name"].str[:4].map(NZ_TEC)
    tec["nar"] = tec["Narrow NZSCED"].str[:4]
    tec["n"] = pd.to_numeric(tec["Total count of graduates"], errors="coerce").fillna(0)
    tec_n = tec.groupby(["id", "nar"]).n.sum()
    nz_broad_only = {}
    for i, g in nz.groupby("id"):
        cw = g[g.level.isin(NZ_COURSEWORK)]
        t21, t24, t25 = cw[cw.table == "COM.21"], cw[cw.table == "COM.24"], cw[(cw.table == "COM.25") & (cw.key != "Total")]
        n = t21[t21.key == "Total"].completions.sum()
        doc = g[(g.table == "COM.21") & (g.key == "Total") & (g.level == "Doctorates 10")].completions.sum()
        grads[i] = dict(grads=n, bachelors=t21[(t21.key == "Total") & (t21.level == "Bachelors degrees 7")].completions.sum(),
                        masters=n - t21[(t21.key == "Total") & (t21.level == "Bachelors degrees 7")].completions.sum(),
                        phd_grads=doc, women_n=t24[t24.key == "Female"].completions.sum(),
                        foreign_n=t21[t21.key == "International"].completions.sum())
        fb = t25.assign(b=t25.key.map(broad_code)).groupby("b").completions.sum()
        assert set(t25.key.map(broad_code)) <= set(asced.BROAD), set(t25.key)
        comp[i], nz_broad_only[i] = {}, {}
        own = tec_n[i] if i in tec_n.index.get_level_values(0) else pd.Series(dtype=float)
        for b, v in fb.items():
            if v <= 0:
                continue
            mine = own[[n_ for n_ in own.index if n_[:2] == b]]
            mine = mine[mine > 0]
            mix = (mine / mine.sum()).to_dict() if mine.sum() >= 20 else asced.BROAD_MIX[b]
            for nar, w in mix.items():
                comp[i][(b, nar)] = comp[i].get((b, nar), 0) + v * w
            for nar, w in asced.BROAD_MIX[b].items():
                nz_broad_only[i][(b, nar)] = v * w

    # ---- rankings: THE and ARWU by Wikidata identifier, then by name; Leiden by ROR
    the["slug"] = the.url.str.rsplit("/", n=1).str[-1]
    norm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\bthe\b", "", str(s).lower().replace("&", "and")))
    the_by = {**{norm(n): (r, n) for n, r in zip(the.name, the["rank"])}, **{s: (r, n) for n, s, r in zip(the.name, the.slug, the["rank"])}}
    arwu_by = {**{norm(n): (r, n) for n, r in zip(arwu.name, arwu["rank"])},
               **{s.lower(): (r, n) for n, s, r in zip(arwu.name, arwu.slug, arwu["rank"]) if s}}
    matched = set()

    rows, fields_out = [], []

    def profile(c):
        tot = sum(c.values())
        sh = {k: v / tot for k, v in c.items()}
        a = sum(s * score[n][1] for (b, n), s in sh.items())
        p = sum(s * score[n][2] for (b, n), s in sh.items())
        return sh, a, p

    for x in u0.itertuples():
        if x.id not in grads:
            print("no graduates:", x.id, x.name)
            continue
        G = grads[x.id]
        sh, a, p = profile(comp[x.id])
        bshare, ishare = {}, {}
        for (b, n), s in sh.items():
            bshare[b] = bshare.get(b, 0) + s
            ib = asced.broad_of(score[n][0])
            ishare[ib] = ishare.get(ib, 0) + s
        ent = -sum(s * math.log(s) for s in bshare.values() if s > 0)
        for b in sorted(bshare, key=lambda b: -bshare[b]):
            s = bshare[b]
            sa = sum(v * score[n][1] for (bb, n), v in sh.items() if bb == b)
            sp = sum(v * score[n][2] for (bb, n), v in sh.items() if bb == b)
            fields_out.append(dict(id=x.id, asced2=b, field=asced.BROAD[b], share=round(s, 4), ai=round(sa / s, 4), physical=round(sp / s, 1)))
        w = wd.loc[x.wikidata] if x.wikidata in wd.index else None
        ror = x.ror
        name = NAME.get(x.id) or re.sub(r"\s*\((Australia|New Zealand)\)$", "", x.name)
        rk_the = (the_by.get(w.the_id) if w is not None and w.the_id else None) or the_by.get(norm(name)) or the_by.get(norm(x.name))
        rk_arwu = (arwu_by.get(w.arwu_id.lower()) if w is not None and w.arwu_id else None) or arwu_by.get(norm(name)) or arwu_by.get(norm(x.name))
        matched |= {("THE", rk_the[1])} if rk_the else set()
        matched |= {("ARWU", rk_arwu[1])} if rk_arwu else set()
        rk_the, rk_arwu = rk_the and rk_the[0], rk_arwu and rk_arwu[0]
        in_leiden = bool(ror) and ror in lei.index
        founded = int(w.founded) if w is not None and w.founded else None
        n = G["grads"]
        group = next((k for k, v in ALLIANCE.items() if x.wikidata in v), "Unaligned" if x.country == "Australia" else "New Zealand")
        rows.append(dict(
            id=x.id, name=name, teqsa_name=x.teqsa_name, city=CITY.get(x.city, x.city), state=x.state, state_name=STATES[x.state],
            where=STATES[x.state], region=REGION[x.state], country=x.country, group=group, go8=int(x.go8),
            control="Private" if x.id in PRIVATE else "Public", founded=founded, ror=ror, wikidata=x.wikidata,
            enwiki=w.enwiki if w is not None else "",
            grads=int(n), bachelors=int(G["bachelors"]), masters=int(G["masters"]), phd_grads=int(G["phd_grads"]),
            ai=round(a, 4), physical=round(p, 1), women=round(100 * G["women_n"] / n, 1), foreign=round(100 * G["foreign_n"] / n, 1),
            phd_rate=round(100 * G["phd_grads"] / n, 1), breadth=round(math.exp(ent), 2), n_fields=sum(1 for v in bshare.values() if v >= 0.02),
            stem=round(100 * sum(v for k, v in ishare.items() if k in eu.STEM), 1),
            health=round(100 * sum(v for k, v in ishare.items() if k in eu.HEALTH), 1),
            arts_hums=round(100 * sum(v for k, v in ishare.items() if k in eu.ARTS_HUMS), 1),
            business=round(100 * sum(v for k, v in ishare.items() if k in asced.cip.BUSINESS), 1),
            field_level="narrow (TEC, domestic) within broad" if x.country == "New Zealand" else "broad",
            ai_broad_only=round(profile(nz_broad_only[x.id])[1], 4) if x.id in nz_broad_only else round(a, 4),
            openalex_works=oa.works_2021_2024.get(ror, np.nan) if ror else np.nan,
            openalex_cite=oa.mean_citedness_2yr.get(ror, np.nan) if ror else np.nan,
            leiden_p=float(str(lei.p[ror]).replace(",", "")) if in_leiden else np.nan,
            leiden_top10=float(str(lei.p_top10[ror]).replace(",", "")) if in_leiden else np.nan,
            leiden_pp10=float(lei.pp_top10[ror]) if in_leiden else np.nan,
            fame=float(w.sitelinks) if w is not None and w.sitelinks else np.nan,
            age=YEAR - founded if founded else np.nan,
            rank_the=rk_the or "", rank_arwu=rk_arwu or "",
            **{f"f{k}": round(100 * bshare.get(k, 0), 1) for k in asced.BROAD},
        ))
    u = pd.DataFrame(rows)
    print("THE entries not matched:", [(n, r) for n, r in zip(the.name, the["rank"]) if ("THE", n) not in matched])
    print("ARWU entries not matched:", [(n, r) for n, r in zip(arwu.name, arwu["rank"]) if ("ARWU", n) not in matched])
    # papers: Leiden where it covers the university, else OpenAlex scaled to Leiden by the median ratio of the two
    both = u.leiden_p.notna() & (u.openalex_works > 0)
    ratio = float(np.median(u.leiden_p[both] / u.openalex_works[both]))
    u["pubs_est"] = u.leiden_p.isna() & u.openalex_works.notna()
    u["pubs"] = u.leiden_p.fillna(u.openalex_works * ratio).round(0)
    # highly cited share: Leiden, else OpenAlex two-year citedness calibrated to it (log-linear fit)
    ok = u.leiden_pp10.notna() & (u.openalex_cite > 0)
    b = np.polyfit(np.log(u.openalex_cite[ok]), u.leiden_pp10[ok], 1)
    u["top10_est"] = u.leiden_pp10.isna() & (u.openalex_cite > 0)
    est = pd.Series(np.polyval(b, np.log(u.openalex_cite.where(u.openalex_cite > 0))), index=u.index).clip(lower=2)
    u["top10"] = u.leiden_pp10.fillna(est).round(2)
    u["n_pubs"] = u.leiden_p.fillna(u.openalex_works)
    u["rank_leiden"] = u.leiden_top10.rank(ascending=False, method="min")
    print(f"{len(u)} universities (AU {(u.country == 'Australia').sum()}, NZ {(u.country == 'New Zealand').sum()}); "
          f"THE {(u.rank_the != '').sum()}/{len(the)}, ARWU {(u.rank_arwu != '').sum()}/{len(arwu)}, "
          f"Leiden {u.leiden_p.notna().sum()}/{len(lei)}; papers ratio Leiden/OpenAlex {ratio:.2f}; "
          f"top10 fit {b.round(2)}, r = {np.corrcoef(np.log(u.openalex_cite[ok]), u.leiden_pp10[ok])[0, 1]:.2f}")
    u["short"] = u.id.map(SHORT).fillna(u.name)
    assert not u.short.duplicated().any()

    # sanity checks on the coarse fields
    from scipy.stats import spearmanr
    z = u[u.country == "New Zealand"]
    print(f"NZ, narrow fields vs broad fields only: Spearman {spearmanr(z.ai, z.ai_broad_only)[0]:.2f}, "
          f"mean |difference| {np.mean(np.abs(z.ai - z.ai_broad_only)):.4f} (spread of AI exposure across all: sd {u.ai.std():.4f})")
    nzmix = tec.groupby("nar").n.sum()
    for bcode, mix in asced.BROAD_MIX.items():
        obs = nzmix[[k for k in nzmix.index if k[:2] == bcode]]
        if obs.sum() < 100:
            continue
        obs = obs / obs.sum()
        a_obs = sum(v * score[k][1] for k, v in obs.items() if k in score) / sum(v for k, v in obs.items() if k in score)
        print(f"  broad {bcode} {asced.BROAD[bcode][:28]:28s} AI as assumed {score[bcode][1]:.3f}, with NZ graduates' narrow mix {a_obs:.3f}")
    u.to_csv(ROOT / "data" / "universities.csv", index=False)
    pd.DataFrame(fields_out).query("id in @u.id").to_csv(ROOT / "data" / "fields.csv", index=False)
    print(u.groupby(["country", "group"]).size().to_string())
    print("missing: fame", u.fame.isna().sum(), "age", u.age.isna().sum(), "pubs", u.pubs.isna().sum(), "top10", u.top10.isna().sum())
    print(u.sort_values("ai")[["short", "ai", "physical", "women", "foreign", "phd_rate", "stem", "health", "arts_hums", "business", "grads"]].to_string())


if __name__ == "__main__":
    main()
