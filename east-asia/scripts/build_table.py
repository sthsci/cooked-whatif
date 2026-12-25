"""
Build the East Asia universities table (mainland China, Taiwan, South Korea, Hong Kong, Macau) from the education
ministries' and Hong Kong UGC's open data, the CWTS Leiden Ranking, ROR, Wikidata, OpenAlex and the world rankings.

    python3 -I scripts/build_table.py      # writes data/universities.csv, data/fields.csv

Universities:
  Taiwan       universities, universities of technology and universities of education (MOE 體系別 一般, 技職, 師範)
               with at least 300 bachelor's and master's graduates in 2024/25, or placed by THE, ARWU or Leiden.
  South Korea  four-year universities (KEDI 학제 대학교, 교육대학, 산업대학) with at least 300 bachelor's graduates
               in the 2026 survey, or placed by a ranking. Branch campuses (분교, such as Korea University Sejong or
               Hanyang ERICA) and second campuses are merged into their university, as the rankings, Wikidata and
               research counts treat them as one.
  Hong Kong    the eight UGC-funded universities.
  Mainland China and Macau
               every university in the CWTS Leiden Ranking Open Edition 2026 (at least about 800 papers in 2021-2024).
               Neither publishes open data on graduates by university and field, so their field mix is a proxy
               estimated from research output by field (world/scripts/research_proxy.py, see data/sources/proxy_cn.csv)
               and marked field_source = "research proxy". Women's share and size are not available: left missing.

Field mix: bachelor's graduates only, in all three places, because Korea's open data has no graduate-school
graduates. Taiwan's department codes are ISCED-F detailed fields; Korea's 121 KEDI fields and Hong Kong's 17 UGC
categories are mapped in scripts/isced_ea.py. Each ISCED-F field takes the EU edition's job mix, scored with
Microsoft's AI applicability score and physical-task share.
"""
import csv
import math
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
RAW = SRC / "raw"
UKSRC = ROOT.parent / "universities" / "data" / "sources"
sys.path.insert(0, str(ROOT / "scripts"))
import isced_ea as I  # noqa: E402

eu = I.eu
YEAR = 2026
BUSINESS = {"04"}
EDUCATION = {"01"}
PLACE_NAME = {"TW": "Taiwan", "KR": "South Korea", "HK": "Hong Kong", "CN": "China", "JP": "Japan", "MO": "Macau"}
MO_ROR = {"01r4q9n85", "03jqs2n27", "04gpd4q15", "02sf5td35"}
ARWU_BY_ROR = {"02drdmm93": "peking-union-medical-college"}  # ARWU ranks PUMC; Leiden joins it with CAMS
CN_PRIVATE = {"Westlake University", "Macau University of Science and Technology", "City University of Macau"}
TW_CITY = {"臺北市": "Taipei", "新北市": "New Taipei", "桃園市": "Taoyuan", "臺中市": "Taichung", "臺南市": "Tainan",
           "高雄市": "Kaohsiung", "基隆市": "Keelung", "新竹市": "Hsinchu", "新竹縣": "Hsinchu County", "苗栗縣": "Miaoli",
           "彰化縣": "Changhua", "南投縣": "Nantou", "雲林縣": "Yunlin", "嘉義市": "Chiayi", "嘉義縣": "Chiayi County",
           "屏東縣": "Pingtung", "宜蘭縣": "Yilan", "花蓮縣": "Hualien", "臺東縣": "Taitung", "澎湖縣": "Penghu",
           "金門縣": "Kinmen", "連江縣": "Lienchiang"}
KR_REGION = {"서울": "Seoul", "부산": "Busan", "대구": "Daegu", "인천": "Incheon", "광주": "Gwangju", "대전": "Daejeon",
             "울산": "Ulsan", "세종": "Sejong", "경기": "Gyeonggi", "강원": "Gangwon", "충북": "North Chungcheong",
             "충남": "South Chungcheong", "전북": "North Jeolla", "전남": "South Jeolla", "전남광주": "Gwangju & South Jeolla", "경북": "North Gyeongsang",
             "경남": "South Gyeongsang", "제주": "Jeju"}
TW_KIND = {"1": "University", "2": "University of technology", "3": "University of education"}
KR_KIND = {"대학교": "University", "교육대학": "University of education", "산업대학": "Industrial university"}
KR_PUBLIC = {"국립", "국립대법인", "특별법법인", "공립", "특별법국립"}
HK_ID = {"The University of Hong Kong": ("HKU", "02zhqgq86", "Pok Fu Lam"),
         "The Chinese University of Hong Kong": ("CUHK", "00t33hh48", "Sha Tin"),
         "The Hong Kong University of Science and Technology": ("HKUST", "00q4vv597", "Clear Water Bay"),
         "The Hong Kong Polytechnic University": ("PolyU", "0030zas98", "Hung Hom"),
         "City University of Hong Kong": ("CityU", "03q8dnn23", "Kowloon Tong"),
         "Hong Kong Baptist University": ("HKBU", "0145fw131", "Kowloon Tong"),
         "Lingnan University": ("LingU", "0563pg902", "Tuen Mun"),
         "The Education University of Hong Kong": ("EdUHK", "000t0f062", "Tai Po")}
# short names for the best-known universities; the rest drop "National" and "University"
SHORT = {"National Taiwan University": "NTU", "National Tsing Hua University": "NTHU", "National Cheng Kung University": "NCKU",
         "National Yang Ming Chiao Tung University": "NYCU", "National Chengchi University": "NCCU",
         "National Taiwan Normal University": "NTNU", "National Central University": "NCU", "National Sun Yat-sen University": "NSYSU",
         "National Chung Hsing University": "NCHU", "National Taiwan University of Science and Technology": "Taiwan Tech",
         "National Taipei University of Technology": "Taipei Tech", "National Taipei University": "NTPU",
         "National Chung Cheng University": "CCU", "National Dong Hwa University": "NDHU", "National Chi Nan University": "NCNU",
         "Taipei Medical University": "TMU", "Kaohsiung Medical University": "KMU", "China Medical University": "CMU (Taichung)",
         "Seoul National University": "SNU", "Korea Advanced Institute of Science and Technology": "KAIST", "KAIST": "KAIST",
         "Pohang University of Science and Technology": "POSTECH", "Sungkyunkwan University": "SKKU",
         "Ulsan National Institute of Science and Technology": "UNIST", "Gwangju Institute of Science and Technology": "GIST",
         "Daegu Gyeongbuk Institute of Science and Technology": "DGIST", "Korea University": "Korea U",
         "Hankuk University of Foreign Studies": "HUFS", "Ewha Womans University": "Ewha",
         "Korea National University of Education": "KNUE", "Korea Institute of Energy Technology": "KENTECH",
         "Seoul National University of Science and Technology": "SeoulTech", "University of Seoul": "U of Seoul",
         "Pusan National University": "PNU", "Kyungpook National University": "KNU", "Chonnam National University": "CNU (Gwangju)",
         "Chungnam National University": "CNU (Daejeon)", "Jeonbuk National University": "JBNU", "Chungbuk National University": "CBNU",
         "Gyeongsang National University": "GNU", "Kangwon National University": "KNU (Gangwon)",
         "University of Hong Kong": "HKU", "The University of Hong Kong": "HKU", "Chinese University of Hong Kong": "CUHK",
         "The Chinese University of Hong Kong": "CUHK", "Hong Kong University of Science and Technology": "HKUST",
         "Hong Kong Polytechnic University": "PolyU", "City University of Hong Kong": "CityU",
         "Hong Kong Baptist University": "HKBU", "Lingnan University": "Lingnan", "The Education University of Hong Kong": "EdUHK",
         "Education University of Hong Kong": "EdUHK",
         "Peking University": "PKU", "Tsinghua University": "Tsinghua", "Fudan University": "Fudan",
         "Shanghai Jiao Tong University": "SJTU", "Zhejiang University": "ZJU", "University of Science and Technology of China": "USTC",
         "Nanjing University": "Nanjing U", "Harbin Institute of Technology": "HIT", "Huazhong University of Science and Technology": "HUST",
         "Sun Yat-sen University": "SYSU", "Beijing Normal University": "BNU", "East China Normal University": "ECNU",
         "Southern University of Science and Technology": "SUSTech", "Beijing Institute of Technology": "BIT",
         "Beihang University": "Beihang", "Xi'an Jiaotong University": "XJTU", "Renmin University of China": "Renmin",
         "University of Chinese Academy of Sciences": "UCAS", "University of Macau": "UM (Macau)",
         "Macau University of Science and Technology": "MUST", "Macao Polytechnic University": "MPU", "City University of Macau": "CityU Macau",
         "University of Electronic Science and Technology of China": "UESTC", "China University of Mining and Technology": "CUMT"}
# Wikidata matches made by hand where the ministry's name differs from every Wikidata label (filled in after a first run)
WD_FIX = {}


def num(s):
    return pd.to_numeric(s.astype(str).str.replace(",", "").str.strip(), errors="coerce").fillna(0)


def norm(s):
    s = unicodedata.normalize("NFKC", str(s)).replace("臺", "台").lower()
    return re.sub(r"[\s·・ㆍ\-()（）'’.,&]", "", s)


def strip_public(s):
    return re.sub(r"^(國立|国立|私立|市立|台北市立|臺北市立|국립|도립|시립)", "", s)


def short(name):
    if name in SHORT:
        return SHORT[name]
    s = re.sub(r"^(The |National )", "", name)
    s = re.sub(r" (University|College)$", "", s)
    return s


# ---------------------------------------------------------------- per-place readers: returns list of dicts with a field mix
def taiwan():
    g = pd.read_csv(RAW / "tw_graduates" / "graduates.csv", encoding="utf-8-sig", dtype=str)
    year = g.學年度.max()
    g = g[g.學年度 == year].copy()
    g["m"], g["f"] = num(g.上學年畢業生人數_男), num(g.上學年畢業生人數_女)
    g["n"] = g.m + g.f
    g["lvl"] = g.等級別.str[0].map({"B": "B", "C": "B", "M": "M", "D": "D"})
    g["code"] = g.科系代碼.map(I.tw_code)
    g["city"] = g.縣市名稱.str.replace(r"^\d+\s*", "", regex=True)
    st = pd.read_csv(RAW / "tw_students" / "students.csv", encoding="utf-8-sig", dtype=str)
    st["sid"] = st.學校代碼.str.zfill(4)
    st_year = st.學年度.max()
    students = st[st.學年度 == st_year].assign(n=lambda d: num(d.總計)).groupby("sid").n.sum()
    fo = pd.read_csv(RAW / "tw_foreign" / "foreign_students.csv", encoding="utf-8-sig", dtype=str)
    control = fo.drop_duplicates("學校統計處代碼", keep="last").set_index("學校統計處代碼").設立別
    foreign = fo[fo.學年度 == st_year].assign(n=lambda d: num(d.外國學生小計)).groupby("學校統計處代碼").n.sum()
    ra = pd.read_csv(RAW / "tw_ratio" / "ratio.csv", encoding="utf-8-sig", dtype=str)
    ra = ra[ra.學年度 == ra.學年度.max()]
    ratio = pd.Series(num(ra["日間生師比(%)"]).values, index=ra.學校統計處代碼)
    out = []
    for sid, d in g.groupby("學校代碼"):
        b = d[d.lvl == "B"]
        nb, nm, nd = b.n.sum(), d[d.lvl == "M"].n.sum(), d[d.lvl == "D"].n.sum()
        if nb == 0:
            continue
        name = d.學校名稱.iloc[0]
        ctrl = control.get(sid)
        out.append(dict(id=f"TW-{sid}", place="TW", local=name, kind=TW_KIND.get(d.體系別.iloc[0][0], "University"),
                        control="Public" if (ctrl == "公立" if ctrl else re.match(r"^(國立|市立|臺北市立|高雄市立)", name)) else "Private",
                        where=TW_CITY.get(d.city.mode().iloc[0], d.city.mode().iloc[0]), grads=nb, masters=nm, doctors=nd,
                        sel=nb + nm, mix=b.groupby("code").n.sum().to_dict(), women=100 * b.f.sum() / nb,
                        foreign=100 * foreign.get(sid, 0) / students[sid] if students.get(sid, 0) > 0 else np.nan,
                        phd_rate=100 * nd / (nb + nm), student_faculty=ratio.get(sid, np.nan) or np.nan))
    print(f"Taiwan: graduates of academic year {int(year) - 1} (ROC), {len(out)} institutions with bachelor's graduates")
    return out


def korea():
    k = pd.read_csv(RAW / "kr_kedi_grads" / "part1.csv", encoding="cp949")
    rnd = k.조사회차.max()
    k = k[(k.조사회차 == rnd) & k.학제.isin(KR_KIND)].copy()
    base = lambda s: re.sub(r"\s*(\(.*\)|세종캠퍼스|미래캠퍼스)$", "", str(s)).strip()
    k["base"] = k.학교명.map(base)
    e = pd.read_csv(RAW / "kr_enrol" / "file.bin", encoding="utf-8-sig", dtype=str)
    e = e[e.학교종류.isin(KR_KIND) & (e.공시연도 == e.공시연도.max())].copy()
    e["base"] = e.학교명.map(base)
    e = e[e.base.isin(set(k.base))]
    for c in ["재학생_계_정원내", "재학생_계_정원외", "재학생_여_정원내", "재학생_여_정원외"]:
        e[c] = num(e[c])
    out = []
    for nm, d in k.groupby("base"):
        mix = {}
        for f, n in d.groupby("소계열").졸업자.sum().items():
            for c, w in I.as_mix(I.KR[f]).items():
                mix[c] = mix.get(c, 0) + w * n
        nb = d.졸업자.sum()
        if nb == 0:
            continue
        ed = e[e.base == nm]
        main = ed[ed.본분교명.str.contains("본교", na=False)] if ed.본분교명.str.contains("본교", na=False).any() else ed
        tot = ed.재학생_계_정원내.sum() + ed.재학생_계_정원외.sum()
        fem = ed.재학생_여_정원내.sum() + ed.재학생_여_정원외.sum()
        out.append(dict(id=f"KR-{main.학교코드.mode().iloc[0]}" if len(main) else f"KR-{nm}", place="KR", local=nm,
                        kind=KR_KIND[d.학제.mode().iloc[0]],
                        control="Public" if len(main) and main.설립구분.mode().iloc[0] in KR_PUBLIC else "Private",
                        where=KR_REGION.get(main.지역.mode().iloc[0], "") if len(main) else "",
                        grads=nb, masters=np.nan, doctors=np.nan, sel=nb, mix=mix,
                        women=100 * fem / tot if tot else np.nan, foreign=np.nan, phd_rate=np.nan, student_faculty=np.nan,
                        campuses=d.groupby(["학교명", "본분교"]).ngroups))
    print(f"Korea: KEDI survey {rnd}, {len(out)} four-year institutions with graduates")
    return out


def hong_kong():
    import json
    load = lambda n: pd.DataFrame(json.loads((RAW / n / "rows.json").read_text()))
    g = load("hk_graduates")
    g = g[g.Academic_Year == g.Academic_Year.max()]
    sx = load("hk_enrol_sex")
    sx = sx[(sx.Academic_Year == sx.Academic_Year.max()) & (sx.Level_of_study_EN == "Undergraduate")]
    og = load("hk_enrol_origin")
    og = og[og.Academic_Year == og.Academic_Year.max()]
    out = []
    for u, (abbr, ror, where) in HK_ID.items():
        d = g[g.University_EN == u]
        ug = d[d.Level_of_study_EN == "Undergraduate"]
        mix = {}
        for f, n in ug.groupby("Academic_Programme_Category_EN").Number_of_Graduates_Headcount.sum().items():
            for c, w in I.as_mix(I.HK[f]).items():
                mix[c] = mix.get(c, 0) + w * n
        nb = ug.Number_of_Graduates_Headcount.sum()
        tpg = d[d.Level_of_study_EN == "Taught Postgraduate"].Number_of_Graduates_Headcount.sum()
        rpg = d[d.Level_of_study_EN == "Research Postgraduate"].Number_of_Graduates_Headcount.sum()
        s = sx[sx.University_EN == u]
        o = og[og.University_EN == u]
        out.append(dict(id=f"HK-{abbr}", place="HK", local=d.University_TC.iloc[0], kind="University", control="Public",
                        where=where, grads=nb, masters=tpg, doctors=rpg, sel=nb, mix=mix,
                        women=100 * s[s.Sex_EN == "Female"].Student_Enrolment_Headcount.sum() / s.Student_Enrolment_Headcount.sum(),
                        foreign=100 * o[o.Place_of_Origin_EN != "Local student"].Student_Enrolment_Headcount.sum() / o.Student_Enrolment_Headcount.sum(),
                        phd_rate=100 * rpg / (nb + tpg), student_faculty=np.nan, ror_fixed=ror, en_fixed=u))
    print(f"Hong Kong: UGC graduates {g.Academic_Year.max()}, enrolment {sx.Academic_Year.max()}")
    return out


def cn_kind(name):
    """Type of a mainland Chinese or Macau university, read from its English name (China's own classification is not open)."""
    n = name.lower()
    if re.search(r"normal|teachers|education", n):
        return "University of education"
    if re.search(r"medic|pharma|traditional chinese|health|stomatolog", n):
        return "Medical university"
    if re.search(r"agricultur|forestry|ocean university|fisheries", n):
        return "Agriculture and forestry university"
    if re.search(r"technology|polytechnic|engineering|petroleum|mining|geoscience|aeronaut|astronaut|electronic|telecom|"
                 r"chemical|jiaotong|maritime|architecture|metallurg|energy|power|textile|science and technology", n):
        return "Science and engineering university"
    return "University"


def load_proxy():
    """Field-mix proxy for universities without graduate data, written by world/scripts/research_proxy.py --apply."""
    path = SRC / "proxy_cn.csv"
    if not path.exists():
        raise SystemExit(f"{path} is missing: run world/scripts/research_proxy.py --apply on the Chinese universities first")
    px = pd.read_csv(path, dtype=str)
    key = next(c for c in ("ror", "key", "leiden_id") if c in px)
    px = px.rename(columns={key: "key"}).set_index("key")
    for c in px.columns:
        if c not in ("note", "calibration", "source", "name"):
            px[c] = pd.to_numeric(px[c], errors="coerce")
    fcols = [f"f{k}" for k in eu.BROAD if f"f{k}" in px]
    tot = px[fcols].sum(axis=1)
    if (tot > 1.5).all():     # shares given in %, as the edition stores them
        px[fcols] = px[fcols].div(tot, axis=0)
    return px


def china(lei, ror_cn, proxy):
    out = []
    for ror, r in lei[lei.country.isin(["CN", "MO"])].iterrows():
        meta = ror_cn.loc[ror] if ror in ror_cn.index else None
        key = ror if ror in proxy.index else (str(r.leiden_id) if str(r.leiden_id) in proxy.index else None)
        if key is None:
            raise SystemExit(f"no field-mix proxy for {r['name']} ({ror})")
        x = proxy.loc[key]
        place = "MO" if ror in MO_ROR else "CN"
        name = meta.name_en if meta is not None and meta.name_en else r["name"]
        out.append(dict(id=f"{place}-{ror}", place=place, local=meta.name_zh if meta is not None and meta.name_zh else "",
                        kind=cn_kind(name), control="Private" if name in CN_PRIVATE else "Public",
                        where="Macau" if place == "MO" else (meta.province if meta is not None else ""),
                        city=meta.city if meta is not None else "",
                        grads=np.nan, masters=np.nan, doctors=np.nan, sel=np.nan, mix=None,
                        proxy=dict(ai=float(x.ai), physical=float(x.physical),
                                   broad={k: float(x[f"f{k}"]) for k in eu.BROAD if f"f{k}" in x and pd.notna(x[f"f{k}"])}),
                        women=np.nan, foreign=np.nan, phd_rate=np.nan, student_faculty=np.nan, ror_fixed=ror, en_fixed=name))
    print(f"Mainland China and Macau: {len(out)} universities in the Leiden Ranking, field mix from the research proxy")
    return out


def main():
    ai = {r["SOC Code"]: float(r["ai_applicability_score"]) for r in csv.DictReader(open(UKSRC / "microsoft_ai_applicability_scores_v1.1.csv"))}
    ph = {r["soc2018"]: float(r["physical_share"]) for r in csv.DictReader(open(UKSRC / "microsoft_physical_share.csv"))}
    occ_ai = {k: np.mean([ai[c] for c in codes]) for k, (_, codes) in eu.OCC.items()}
    occ_ph = {k: np.mean([ph[c] for c in codes]) * 100 for k, (_, codes) in eu.OCC.items()}
    score = {}
    for code in eu.FIELD:
        m = eu.mix(code)
        score[code] = (sum(w * occ_ai[k] for k, w in m.items()), sum(w * occ_ph[k] for k, w in m.items()))

    wd = pd.read_csv(SRC / "wikidata.csv", dtype=str).fillna("")
    wd["sl"] = pd.to_numeric(wd.sitelinks, errors="coerce").fillna(0)
    wd = wd.sort_values("sl", ascending=False)
    index = {}
    for _, w in wd.iterrows():
        for n in w.names.split("|"):
            for key in {norm(n), norm(strip_public(n))}:
                index.setdefault((w.place, key), w)
    by_qid = wd.set_index("wikidata")
    by_ror = wd[wd.ror != ""].drop_duplicates("ror").set_index("ror")
    oa_path = SRC / "openalex.csv"
    oa = pd.read_csv(oa_path, dtype={"ror": str}).drop_duplicates("ror").set_index("ror") if oa_path.exists() else None
    the = pd.read_csv(SRC / "the_wur_2027_ea.csv", dtype=str)
    the = the[the["rank"] != "Reporter"]
    the["slug"] = the.url.str.rsplit("/", n=1).str[-1]
    arwu = pd.read_csv(SRC / "arwu_2025_ea.csv", dtype=str)
    lei = pd.read_csv(SRC / "leiden_open_2026_ea.csv", dtype={"ror": str})
    lei["ror"] = lei.ror.str.zfill(9)  # the Leiden registry spreadsheet stores all-digit ROR IDs as numbers
    lei = lei.drop_duplicates("ror").set_index("ror")
    # names without "(SKKU)", "(Seoul campus)", "(Taichung)" or a trailing "Hong Kong"
    ename = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\bthe\b|\(.*?\)|(?<=university) hong kong$", "", str(s).lower().replace("&", "and")))
    # names are matched within a place (Soochow University is both in Suzhou and in Taipei); ranking IDs anywhere
    the_by = {**{(pl, ename(n)): r for n, pl, r in zip(the.name, the.place, the["rank"])}, **dict(zip(the.slug, the["rank"]))}
    arwu_by = {**{(pl, ename(n)): r for n, pl, r in zip(arwu.name, arwu.place, arwu["rank"])}, **{s.lower(): r for s, r in zip(arwu.slug, arwu["rank"])}}

    ror_cn = pd.read_csv(SRC / "ror_cn.csv", dtype=str).fillna("").set_index("ror")
    rows, fields_out, unmatched, shares = [], [], [], {}
    for u in taiwan() + korea() + hong_kong() + china(lei, ror_cn, load_proxy()):
        # Wikidata: by ROR for Hong Kong, mainland China and Macau, by local name (with and without 國立/국립) elsewhere
        if u["place"] in ("HK", "CN", "MO"):
            w = by_ror.loc[u["ror_fixed"]] if u["ror_fixed"] in by_ror.index else None
        elif u["local"] in WD_FIX:
            w = by_qid.loc[WD_FIX[u["local"]]]
        else:
            w = index.get((u["place"], norm(u["local"])))
            if w is None:
                w = index.get((u["place"], norm(strip_public(u["local"]))))
        if w is None:
            unmatched.append((u["place"], u["local"] or u.get("en_fixed"), u["grads"]))
        name = u.get("en_fixed") or (w.name_en if w is not None and w.name_en else (w.enwiki if w is not None and w.enwiki else u["local"]))
        name = re.sub(r"^The (University of Hong Kong|Chinese University|Hong Kong|Education University)", r"\1", name) if u["place"] == "HK" else name
        ror = u.get("ror_fixed") or (w.ror if w is not None else "")
        keys = [k for k in ([w.the_id] if w is not None and w.the_id else []) + [(u["place"], ename(name))] if k]
        rk_the = next((the_by[k] for k in keys if k in the_by), "")
        keys = [k for k in ([ARWU_BY_ROR[ror]] if ror in ARWU_BY_ROR else []) + ([w.arwu_id.lower()] if w is not None and w.arwu_id else []) + [(u["place"], ename(name))] if k]
        rk_arwu = next((arwu_by[k] for k in keys if k in arwu_by), "")
        in_leiden = bool(ror) and ror in lei.index
        ranked = bool(rk_the or rk_arwu or in_leiden)
        if not (u["sel"] >= 300 or ranked or u["place"] in ("HK", "CN", "MO")):
            continue
        if u.get("proxy"):
            # research proxy: AI exposure and hands-on work as estimated, broad fields for the shares; the card lists
            # the broad fields, each with its generic job mix
            a, p = u["proxy"]["ai"], u["proxy"]["physical"]
            bshare = {k: v for k, v in u["proxy"]["broad"].items() if v > 0}
            for b, s in sorted(bshare.items(), key=lambda kv: -kv[1]):
                c = I.GENERIC[b]
                fields_out.append(dict(id=u["id"], narrow=b + "x", field=eu.BROAD[b], share=round(s, 4), ai=round(score[c][0], 4), physical=round(score[c][1], 1)))
        else:
            tot = sum(u["mix"].values())
            share = {c: n / tot for c, n in u["mix"].items() if n > 0}
            shares[u["id"]] = share
            a = sum(s * score[c][0] for c, s in share.items())
            p = sum(s * score[c][1] for c, s in share.items())
            bshare = {}
            for c, s in share.items():
                bshare[eu.broad_of(c)] = bshare.get(eu.broad_of(c), 0) + s
            fam = {}
            for c, s in share.items():
                f = fam.setdefault(I.narrow_of(c), [0, 0, 0])
                f[0] += s; f[1] += s * score[c][0]; f[2] += s * score[c][1]
            for n3, (s, sa, sp) in sorted(fam.items(), key=lambda kv: -kv[1][0]):
                fields_out.append(dict(id=u["id"], narrow=n3, field=I.narrow_name(n3), share=round(s, 4), ai=round(sa / s, 4), physical=round(sp / s, 1)))
        ent = -sum(s * math.log(s) for s in bshare.values() if s > 0)
        # founding year: the earliest in Wikidata; for universities formed (by merger or a change of status) since 1990,
        # their oldest predecessor's, so that National Yang Ming Chiao Tung (2021) does not count as five years old
        founded = int(w.founded) if w is not None and w.founded else None
        if founded is None and u["place"] in ("CN", "MO") and ror_cn.established.get(ror):
            founded = int(float(ror_cn.established[ror]))  # ROR's founding year where Wikidata has none
        if w is not None and w.founded_pred and (founded is None or founded >= 1990):
            founded = min(int(w.founded_pred), founded or 9999)
        rows.append(dict(
            id=u["id"], name=name, local=u["local"], place=u["place"], country=PLACE_NAME[u["place"]], where=u["where"],
            field_source="research proxy" if u.get("proxy") else "graduates",
            lat=w.lat if w is not None else "", lon=w.lon if w is not None else "", kind=u["kind"], control=u["control"],
            founded=founded, ror=ror, wikidata=w.wikidata if w is not None else "", enwiki=w.enwiki if w is not None else "",
            grads=int(u["grads"]) if pd.notna(u["grads"]) else np.nan, masters=u["masters"], doctors=u["doctors"],
            ai=round(a, 4), physical=round(p, 1), women=round(u["women"], 1) if pd.notna(u["women"]) else np.nan,
            foreign=round(u["foreign"], 1) if pd.notna(u["foreign"]) else np.nan,
            phd_rate=round(u["phd_rate"], 1) if pd.notna(u["phd_rate"]) else np.nan,
            student_faculty=u["student_faculty"], breadth=round(math.exp(ent), 2), n_fields=sum(1 for v in bshare.values() if v >= 0.02),
            stem=round(100 * sum(v for k, v in bshare.items() if k in eu.STEM), 1),
            health=round(100 * sum(v for k, v in bshare.items() if k in eu.HEALTH), 1),
            arts_hums=round(100 * sum(v for k, v in bshare.items() if k in eu.ARTS_HUMS), 1),
            business=round(100 * sum(v for k, v in bshare.items() if k in BUSINESS), 1),
            education=round(100 * sum(v for k, v in bshare.items() if k in EDUCATION), 1),
            openalex_works=oa.works_2021_2024.get(ror, np.nan) if oa is not None and ror else np.nan,
            openalex_cite=oa.mean_citedness_2yr.get(ror, np.nan) if oa is not None and ror else np.nan,
            leiden_p=float(str(lei.p[ror]).replace(",", "")) if in_leiden else np.nan,
            leiden_top10=float(str(lei.p_top10[ror]).replace(",", "")) if in_leiden else np.nan,
            leiden_pp10=float(lei.pp_top10[ror]) if in_leiden else np.nan,
            fame=float(w.sitelinks) if w is not None and w.sitelinks else np.nan,
            age=YEAR - founded if founded else np.nan,
            rank_the=rk_the, rank_arwu=rk_arwu, campuses=u.get("campuses", 1),
            **{f"f{k}": round(100 * bshare.get(k, 0), 1) for k in eu.BROAD},
        ))
    u = pd.DataFrame(rows)
    if unmatched:
        print("not matched to Wikidata:", unmatched)
    # ranked institutions that did not find a university here
    print("THE matched", (u.rank_the != "").sum(), "of", len(the), "| ARWU", (u.rank_arwu != "").sum(), "of", len(arwu),
          "| Leiden", u.leiden_p.notna().sum(), "of", len(lei))
    names_the = {ename(n) for n in u.name}
    wd_the = set(by_qid.reindex(u.wikidata[u.wikidata != ""]).the_id.dropna())
    miss = the[~the.slug.isin(wd_the) & ~the.name.map(ename).isin(names_the)]
    print("THE not matched:", list(zip(miss.name, miss.place, miss["rank"])))
    wd_arwu = {s.lower() for s in by_qid.reindex(u.wikidata[u.wikidata != ""]).arwu_id.dropna()}
    miss = arwu[~arwu.slug.str.lower().isin(wd_arwu) & ~arwu.name.map(ename).isin(names_the)]
    print("ARWU not matched:", list(zip(miss.name, miss.place, miss["rank"])))
    print("Leiden not matched:", list(lei[~lei.index.isin(set(u.ror))].name))
    # papers: Leiden where it covers the university, else OpenAlex scaled to Leiden by the median ratio of the two
    both = u.leiden_p.notna() & (u.openalex_works > 0)
    if both.sum() >= 10:
        ratio = float(np.median(u.leiden_p[both] / u.openalex_works[both]))
        u["pubs_est"] = u.leiden_p.isna() & u.openalex_works.notna()
        u["pubs"] = u.leiden_p.fillna(u.openalex_works * ratio).round(0)
        ok = u.leiden_pp10.notna() & (u.openalex_cite > 0)
        b = np.polyfit(np.log(u.openalex_cite[ok]), u.leiden_pp10[ok], 1)
        u["top10_est"] = u.leiden_pp10.isna() & (u.openalex_cite > 0)
        est = pd.Series(np.polyval(b, np.log(u.openalex_cite.where(u.openalex_cite > 0))), index=u.index).clip(lower=1)
        u["top10"] = u.leiden_pp10.fillna(est).round(2)
        print(f"papers ratio Leiden/OpenAlex {ratio:.3f}; top10 fit {b.round(2)}, r = {np.corrcoef(np.log(u.openalex_cite[ok]), u.leiden_pp10[ok])[0, 1]:.2f}")
    else:
        u["pubs_est"], u["pubs"], u["top10_est"], u["top10"] = False, u.leiden_p, False, u.leiden_pp10
    u["n_pubs"] = u.leiden_p.fillna(u.openalex_works)
    u["rank_leiden"] = u.leiden_top10.rank(ascending=False, method="min")
    # short names, unique
    u["short"] = u.name.map(short)
    dup = u.short.duplicated(keep=False)
    u.loc[dup, "short"] = u.short[dup] + " (" + u.place[dup] + ")"
    dup = u.short.duplicated(keep=False)
    u.loc[dup, "short"] = u.short[dup] + " " + u.id[dup]
    print("by place:", u.place.value_counts().to_dict(), "| public:", u.groupby("place").control.apply(lambda s: (s == "Public").sum()).to_dict())
    print("AI by place:", u.groupby("place").ai.describe()[["mean", "min", "max"]].round(3).to_dict("index"))
    # how much field detail matters: every field replaced by its narrow (3-digit) or broad (2-digit) field's generic mix
    def at(level, c):
        if level == "narrow":
            return next((k for k in ("F" + c[1:4], "F" + c[1:4] + "0") if k in eu.FIELD), I.GENERIC[c[1:3]])
        return I.GENERIC[c[1:3]]
    for level in ("narrow", "broad"):
        u[f"ai_{level}"] = u.id.map(lambda i: sum(s * score[at(level, c)][0] for c, s in shares[i].items()) if i in shares else np.nan)
        rho = {p: round(float(d.ai.rank().corr(d[f"ai_{level}"].rank())), 3) for p, d in u[u.id.isin(shares)].groupby("place")}
        print(f"AI exposure recomputed at the {level} field level: Spearman rho with the detailed score {rho}; "
              f"overall {u[u.id.isin(shares)].ai.rank().corr(u[u.id.isin(shares)][f'ai_{level}'].rank()):.3f}")
    u.to_csv(ROOT / "data" / "universities.csv", index=False)
    pd.DataFrame(fields_out).to_csv(ROOT / "data" / "fields.csv", index=False)
    (ROOT / "data" / "ror_list.txt").write_text("\n".join(sorted(set(u.ror[u.ror != ""]))) + "\n")
    print(f"{len(u)} universities; ROR {(u.ror != '').sum()}; founded {u.founded.notna().sum()}; fame {u.fame.notna().sum()}")


if __name__ == "__main__":
    main()
