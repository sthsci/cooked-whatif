"""
Build data/universities.csv and data/fields.csv for the Middle East edition.

Universities: every university in Turkey, Iran, Israel, Egypt and the Arab states of West Asia in the CWTS Leiden
Ranking Open Edition 2026 (Cyprus is in the EU edition). Field mix: Turkey from YÖK's 2023-2024 graduates by
university and academic unit (scripts/tr_fields.py); everywhere else, no open data on graduates by university and
field was found, so the field mix is estimated from the university's research output by world/scripts/research_proxy.py
(Leiden's five main fields, spread over the 11 ISCED-F broad fields, plus name keywords) and marked as estimated.
"""
import csv
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "sources"
COOKED = ROOT.parent
sys.path.insert(0, str(COOKED / "eu" / "scripts"))
sys.path.insert(0, str(COOKED / "east-asia" / "scripts"))
sys.path.insert(0, str(ROOT / "scripts"))
import fields as eu  # noqa: E402
import isced_ea as I  # noqa: E402
import tr_fields  # noqa: E402
import trnorm  # noqa: E402

UKSRC = COOKED / "universities" / "data" / "sources"
YEAR = 2026
COUNTRY_NAME = {"TR": "Turkey", "IR": "Iran", "IL": "Israel", "SA": "Saudi Arabia", "AE": "United Arab Emirates",
                "QA": "Qatar", "KW": "Kuwait", "OM": "Oman", "BH": "Bahrain", "YE": "Yemen", "IQ": "Iraq", "JO": "Jordan",
                "LB": "Lebanon", "SY": "Syria", "PS": "Palestine", "EG": "Egypt"}
REGION_OF = {"TR": "TR", "IR": "IR", "IL": "IL", "EG": "EG", **{c: "GULF" for c in ("SA", "AE", "QA", "KW", "OM", "BH", "YE")},
             **{c: "LEV" for c in ("IQ", "JO", "LB", "SY", "PS")}}
REGIONS = {"TR": "Turkey", "IR": "Iran", "IL": "Israel", "GULF": "Arabian Peninsula (Gulf states and Yemen)",
           "LEV": "Iraq and the Levant", "EG": "Egypt"}
LOCAL_LANG = {"TR": "tr", "IR": "fa", "IL": "he"}  # Arabic elsewhere
BUSINESS, EDUCATION = {"04"}, {"01"}
# Leiden registry name -> YÖK name, where the names differ too much to match automatically
TR_FIX = {"Abant İzzet Baysal University": "BOLU ABANT İZZET BAYSAL ÜNİVERSİTESİ",
          "Bilkent University": "İHSAN DOĞRAMACI BİLKENT ÜNİVERSİTESİ",
          "Namık Kemal University": "TEKİRDAĞ NAMIK KEMAL ÜNİVERSİTESİ"}
# where Wikidata's location is a district, a second campus or missing
WHERE_FIX = {"05fnp1145": "Cairo", "03qxff017": "Jerusalem", "05vf56z40": "Tehran"}
WHERE_BY_NAME = {"Academic Center for Education, Culture and Research, Tehran": "Tehran", "Al-Furat Al-Awsat Technical University": "Kufa",
                 "American University of the Middle East": "Egaila", "Iranshahr University": "Iranshahr",
                 "Lorestan University of Medical Sciences": "Khorramabad", "University of Sadat City": "Sadat City"}
# THE or ARWU name -> the name here, where the two differ too much to match automatically
RANK_ALIAS = {"KFUPM": "King Fahd University of Petroleum and Minerals",
              "Kashan University of Medical Sciences and Health Services": "Kashan University of Medical Sciences",
              "Al-Nahrain University": "Nahrain University", "Bolu Abant Izzet Baysal University": "Abant İzzet Baysal University",
              "Tekirdağ Namık Kemal University": "Namık Kemal University",
              "Al-Imam Mohammad Ibn Saud Islamic University": "Imam Mohammad Ibn Saud Islamic University"}


def tr_title(s):
    """'ABDULLAH GÜL ÜNİVERSİTESİ' -> 'Abdullah Gül Üniversitesi', with Turkish dotted and dotless i."""
    low = s.replace("I", "ı").replace("İ", "i").lower()
    up = lambda c: {"i": "İ", "ı": "I"}.get(c, c.upper())
    return re.sub(r"(^|[\s\-(/])(\w)", lambda m: m.group(1) + up(m.group(2)), low)


SHORT_FIX = {"King Fahd University of Petroleum and Minerals": "KFUPM", "King Abdullah University of Science and Technology": "KAUST",
             "Technion - Israel Institute of Technology": "Technion", "Salahaddin University-Erbil": "Salahaddin",
             "Middle East Technical University": "METU", "Academic Center for Education, Culture and Research, Tehran": "ACECR Tehran",
             "Ben-Gurion University of the Negev": "Ben-Gurion", "Jordan University of Science & Technology": "JUST",
             "Arab Academy for Science, Technology & Maritime Transport": "Arab Academy (AASTMT)",
             "Gorgan University of Agricultural Sciences and Natural Resources": "Gorgan Agri. & Nat. Res.",
             "Higher Institute for Engineering, 6 October City": "Higher Inst. Eng., 6 October",
             "University of Social Welfare and Rehabilitation Sciences": "Social Welfare & Rehab. Sci.",
             "American University of the Middle East": "AUM (Kuwait)", "Applied Science Private University, Jordan": "Applied Science Private",
             "University of Business and Technology, Saudi Arabia": "UBT (Saudi Arabia)", "Social Sciences University of Ankara": "Social Sci. Ankara"}


def short(name):
    if name in SHORT_FIX:
        return SHORT_FIX[name]
    s = re.sub(r"^(The )", "", name)
    s = re.sub(r" (University|Üniversitesi)$", "", s)
    s = re.sub(r" University of Medical Sciences?( and Health Services)?", " Med. Sci.", s)
    s = re.sub(r"^(Shahid \w+) University of (\w+)$", r"\1 (\2)", s)
    s = s.replace(" University of Medical Sciences", " Med. Sci.").replace(" University of Medical Sciences and Health Services", " Med. Sci.")
    s = re.sub(r" University of (Science and Technology|Technology)$", lambda m: " Univ. Sci. & Tech." if "Science" in m.group(1) else " Univ. Tech.", s)
    s = re.sub(r"^University of ", "", s)
    s = re.sub(r" University$", "", s)
    s = s.replace("Islamic Azad University", "Azad").replace("Technical University", "Tech.").replace("Institute of Technology", "Inst. Tech.")
    return s.strip()


def clean_place(s):
    s = re.sub(r"\b(Governorate|Province|Region|District|Emirate|Municipality|County|Muhafazah)\b", "", s or "")
    s = re.sub(r"^(Emirate of|Municipality of)\s+", "", s)
    return " ".join(s.replace(" of ", " ").split()).strip(" ,") if s else ""


def scores():
    ai = {r["SOC Code"]: float(r["ai_applicability_score"]) for r in csv.DictReader(open(UKSRC / "microsoft_ai_applicability_scores_v1.1.csv"))}
    ph = {r["soc2018"]: float(r["physical_share"]) for r in csv.DictReader(open(UKSRC / "microsoft_physical_share.csv"))}
    occ_ai = {k: np.mean([ai[c] for c in codes]) for k, (_, codes) in eu.OCC.items()}
    occ_ph = {k: np.mean([ph[c] for c in codes]) * 100 for k, (_, codes) in eu.OCC.items()}
    out = {}
    for code in eu.FIELD:
        m = eu.mix(code)
        out[code] = (sum(w * occ_ai[k] for k, w in m.items()), sum(w * occ_ph[k] for k, w in m.items()))
    return out


def main():
    score = scores()
    reg = pd.read_csv(SRC / "leiden_registry_me.csv", dtype=str)
    reg["name"] = reg.name.str.replace("\xa0", " ").str.strip()
    wd = pd.read_csv(SRC / "wikidata.csv", dtype=str).fillna("").drop_duplicates("ror").set_index("ror")
    lei = pd.read_csv(SRC / "leiden_open_2026_me.csv", dtype={"ror": str}).drop_duplicates("ror").set_index("ror")
    # Leiden's ranking list leaves out universities with very few papers (here the Social Sciences University of
    # Ankara); the World edition's copy of Leiden's full table has them
    full = pd.read_csv(COOKED / "world/data/sources/leiden_fields_2026.csv", dtype={"ror": str}).dropna(subset=["ror"]).drop_duplicates("ror").set_index("ror")
    extra = full.loc[[r for r in reg.ror if r not in lei.index and r in full.index], ["leiden_id", "name", "country", "p", "p_top10", "pp_top10"]]
    lei = pd.concat([lei, extra])
    oa = pd.read_csv(SRC / "openalex.csv", dtype={"ror": str}).drop_duplicates("ror").set_index("ror")
    px = pd.read_csv(SRC / "proxy_me.csv", dtype={"ror": str}).drop_duplicates("ror").set_index("ror")
    the = pd.read_csv(SRC / "the_wur_2027_me.csv", dtype=str)
    the = the[the["rank"] != "Reporter"]
    the["slug"] = the.url.str.rsplit("/", n=1).str[-1]
    arwu = pd.read_csv(SRC / "arwu_2025_me.csv", dtype=str)
    ename = lambda s: re.sub(r"[^a-z0-9]", "", trnorm.norm(re.sub(r"[\u2013\u2014-]", " ", re.sub(r"\(.*?\)", "", str(s)))))
    the_by = {**{ename(RANK_ALIAS.get(n, n)): r for n, r in zip(the.name, the["rank"])}, **dict(zip(the.slug, the["rank"]))}
    arwu_by = {**{ename(RANK_ALIAS.get(n, n)): r for n, r in zip(arwu.name, arwu["rank"])}, **{s.lower(): r for s, r in zip(arwu.slug, arwu["rank"])}}

    tr, fallback, tr_tot = tr_fields.universities()
    tr_idx = {}
    for n, d in tr.items():
        for k in {trnorm.norm(n), trnorm.norm(d["university_en"])}:
            tr_idx[k] = n
    stud = students()

    rows, fields_out, used_tr = [], [], set()
    for r in reg.itertuples():
        ror, cc = r.ror, r.country
        w = wd.loc[ror] if ror in wd.index else None
        rid = f"{cc}-{ror}"
        name = r.name
        local = ""
        if w is not None:
            local = w[f"label_{LOCAL_LANG.get(cc, 'ar')}"]
        rec = dict(id=rid, name=name, ror=ror, iso=cc, country=COUNTRY_NAME[cc], region=REGION_OF[cc], control="",
                   wikidata=w.wikidata if w is not None else "", enwiki=w.enwiki if w is not None else "")
        g = None
        if cc == "TR":
            key = TR_FIX.get(name) or next((tr_idx[k] for k in [trnorm.norm(x) for x in (name, w.label if w is not None else "", w.label_tr if w is not None else "") if x] if k in tr_idx), None)
            if key is None:
                raise SystemExit(f"Turkish university not found in YÖK table 12: {name}")
            if key in used_tr:
                raise SystemExit(f"YÖK university matched twice: {key}")
            used_tr.add(key)
            g = tr[key]
            local = tr_title(key)
            rec.update(control="Public" if g["type"] == "DEVLET" else "Foundation", where=tr_title(g["province"]),
                       grads=g["grads"], women=round(g["women"], 1), yok_name=key,
                       students=stud.get(key, {}).get("t", np.nan), women_students=stud.get(key, {}).get("women", np.nan))
        else:
            city = w.city if w is not None else ""
            where = WHERE_FIX.get(ror) or WHERE_BY_NAME.get(name) or (clean_place(city) if city and not re.search(r"District|Governorate|Province|Region", city) else clean_place(w.region if w is not None else ""))
            rec.update(where=where or clean_place(city), grads=np.nan, women=np.nan)
        rec["local"] = local
        p = px.loc[ror] if ror in px.index else None
        rec["ai_proxy"] = float(p.ai) if p is not None and pd.notna(p.ai) else np.nan
        rec["physical_proxy"] = float(p.physical) if p is not None and pd.notna(p.physical) else np.nan
        if g is not None:
            tot = sum(g["mix"].values())
            share = {c: n / tot for c, n in g["mix"].items() if n > 0}
            a = sum(s * score[c][0] for c, s in share.items())
            ph = sum(s * score[c][1] for c, s in share.items())
            bshare = {}
            for c, s in share.items():
                bshare[eu.broad_of(c)] = bshare.get(eu.broad_of(c), 0) + s
            fam = {}
            for c, s in share.items():
                f = fam.setdefault(I.narrow_of(c), [0, 0, 0])
                f[0] += s; f[1] += s * score[c][0]; f[2] += s * score[c][1]
            for n3, (s, sa, sp) in sorted(fam.items(), key=lambda kv: -kv[1][0]):
                fields_out.append(dict(id=rid, code=n3, field=I.narrow_name(n3), share=round(s, 4), ai=round(sa / s, 4), physical=round(sp / s, 1)))
            rec["field_source"] = "graduates"
            rec["ai_broad"] = sum(s * score[I.GENERIC[b]][0] for b, s in bshare.items())
        else:
            if p is None or pd.isna(p.ai):
                raise SystemExit(f"no research proxy for {name} ({ror})")
            a, ph = float(p.ai), float(p.physical)
            bshare = {k: float(p[f"f{k}"]) / 100 for k in eu.BROAD}
            s0 = sum(bshare.values())
            bshare = {k: v / s0 for k, v in bshare.items()}
            for b, s in sorted(bshare.items(), key=lambda kv: -kv[1]):
                if s > 0:
                    c = I.GENERIC[b]
                    fields_out.append(dict(id=rid, code=b, field=eu.BROAD[b], share=round(s, 4), ai=round(score[c][0], 4), physical=round(score[c][1], 1)))
            rec["field_source"] = "research proxy"
            rec["ai_broad"] = np.nan
        ent = -sum(s * math.log(s) for s in bshare.values() if s > 0)
        founded = int(w.founded) if w is not None and w.founded else None
        keys = [k for k in ([w.the_id] if w is not None and w.the_id else []) + [ename(name), ename(w.label) if w is not None else ""] if k]
        rk_the = next((the_by[k] for k in keys if k in the_by), "")
        keys = [k for k in ([w.arwu_id.lower()] if w is not None and w.arwu_id else []) + [ename(name), ename(w.label) if w is not None else ""] if k]
        rk_arwu = next((arwu_by[k] for k in keys if k in arwu_by), "")
        in_lei = ror in lei.index
        rec.update(
            ai=round(a, 4), physical=round(ph, 1), breadth=round(math.exp(ent), 2),
            stem=round(100 * sum(v for k, v in bshare.items() if k in eu.STEM), 1),
            health=round(100 * sum(v for k, v in bshare.items() if k in eu.HEALTH), 1),
            arts_hums=round(100 * sum(v for k, v in bshare.items() if k in eu.ARTS_HUMS), 1),
            business=round(100 * sum(v for k, v in bshare.items() if k in BUSINESS), 1),
            education=round(100 * sum(v for k, v in bshare.items() if k in EDUCATION), 1),
            **{f"f{k}": round(100 * bshare.get(k, 0), 1) for k in eu.BROAD},
            founded=founded, age=YEAR - founded if founded else np.nan,
            fame=float(w.sitelinks) if w is not None and w.sitelinks else np.nan,
            leiden_p=float(lei.p[ror]) if in_lei else np.nan, leiden_top10=float(lei.p_top10[ror]) if in_lei else np.nan,
            leiden_pp10=float(lei.pp_top10[ror]) if in_lei else np.nan,
            openalex_works=oa.works_2021_2024.get(ror, np.nan), openalex_cite=oa.mean_citedness_2yr.get(ror, np.nan),
            rank_the=rk_the, rank_arwu=rk_arwu,
        )
        rows.append(rec)
    u = pd.DataFrame(rows)
    # papers: Leiden; for the one university Leiden does not list, OpenAlex scaled to Leiden by the median ratio
    both = u.leiden_p.notna() & (u.openalex_works > 0)
    ratio = float(np.median(u.leiden_p[both] / u.openalex_works[both]))
    u["pubs_est"] = u.leiden_p.isna() & u.openalex_works.notna()
    u["pubs"] = u.leiden_p.fillna(u.openalex_works * ratio).round(0)
    ok = u.leiden_pp10.notna() & (u.openalex_cite > 0)
    b = np.polyfit(np.log(u.openalex_cite[ok]), u.leiden_pp10[ok], 1)
    u["top10_est"] = u.leiden_pp10.isna() & (u.openalex_cite > 0)
    est = pd.Series(np.polyval(b, np.log(u.openalex_cite.where(u.openalex_cite > 0))), index=u.index).clip(lower=1)
    u["top10"] = u.leiden_pp10.fillna(est).round(2)
    u["n_pubs"] = u.leiden_p.fillna(u.openalex_works)
    print(f"papers ratio Leiden/OpenAlex {ratio:.3f}; top10 fit {b.round(2)}, r = {np.corrcoef(np.log(u.openalex_cite[ok]), u.leiden_pp10[ok])[0, 1]:.2f}; estimated: {list(u.name[u.pubs_est])}")
    u["rank_leiden"] = u.leiden_top10.rank(ascending=False, method="min")
    u["short"] = u.name.map(short)
    dup = u.short.duplicated(keep=False)
    u.loc[dup, "short"] = u.short[dup] + " (" + u.iso[dup] + ")"
    dup = u.short.duplicated(keep=False)
    u.loc[dup, "short"] = u.name[dup]
    assert not u.short.duplicated().any(), u.short[u.short.duplicated()].tolist()

    print("by country:", u.iso.value_counts().to_dict())
    print("field source:", u.field_source.value_counts().to_dict(), "| YÖK:", tr_tot, "| units on the national mix:", len(fallback), sum(f[2] for f in fallback))
    print("THE matched", (u.rank_the != "").sum(), "of", len(the), "| ARWU", (u.rank_arwu != "").sum(), "of", len(arwu))
    names = {ename(n) for n in u.name} | {ename(x) for x in wd.label} | {ename(x) for x in RANK_ALIAS}
    miss = the[~the.slug.isin(set(wd.the_id)) & ~the.name.map(ename).isin(names)]
    print("THE not matched:", list(zip(miss.name, miss.country, miss["rank"]))[:40])
    miss = arwu[~arwu.slug.str.lower().isin({s.lower() for s in wd.arwu_id}) & ~arwu.name.map(ename).isin(names)]
    print("ARWU not matched:", list(zip(miss.name, miss.country, miss["rank"])))
    t = u[u.iso == "TR"]
    from scipy.stats import spearmanr
    print(f"Turkey, graduates vs research proxy: AI r {np.corrcoef(t.ai, t.ai_proxy)[0, 1]:.2f}, rho {spearmanr(t.ai, t.ai_proxy).statistic:.2f}; "
          f"hands-on r {np.corrcoef(t.physical, t.physical_proxy)[0, 1]:.2f}; broad-field AI rho {spearmanr(t.ai, t.ai_broad).statistic:.3f}")
    ws = t.women_students.notna()
    print(f"Turkey, women among graduates vs among students (2024-25): r {np.corrcoef(t.women[ws], t.women_students[ws])[0, 1]:.2f}, n {ws.sum()}")
    print("AI by region:", u.groupby("region").ai.describe()[["count", "mean", "min", "max"]].round(3).to_dict("index"))
    print("where:", {c: sorted(set(g["where"]))[:14] for c, g in u[u.iso != "TR"].groupby("iso")})
    print("empty where:", list(u.name[u["where"].fillna("") == ""]))
    u.to_csv(ROOT / "data" / "universities.csv", index=False)
    pd.DataFrame(fields_out).to_csv(ROOT / "data" / "fields.csv", index=False)
    # the World edition's contract: bare ROR, Leiden and OpenAlex measures
    print(f"{len(u)} universities; founded {u.founded.notna().sum()}; fame {u.fame.notna().sum()}; Leiden {u.leiden_p.notna().sum()}")


def students():
    """Cross-check only: YÖK student numbers 2024-2025 (downloaded by hand), women among bachelor's, master's and
    doctoral students (TOPLAM rows)."""
    p = ROOT / "data/sources/raw/yok_ogrenci_user/ogrenci_sayilari.xls"
    if not p.exists():
        return {}
    df = pd.read_excel(p, header=None)
    out = {}
    for _, r in df.iloc[4:].iterrows():
        if str(r[4]).strip() != "TOPLAM":
            continue
        f = sum(float(r[c]) for c in (9, 12, 15))
        t = sum(float(r[c]) for c in (10, 13, 16))
        out[" ".join(str(r[1]).split())] = dict(t=t, women=100 * f / t if t else np.nan)
    return out


if __name__ == "__main__":
    main()
