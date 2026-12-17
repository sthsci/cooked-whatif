"""Tuition (domestic, full-time bachelor's, annual) for East Asia universities (region ea).

Run:  python3 -I world/scripts/tuition_ea.py <input_ea.csv> <raw_dir> <out_csv>

Sources
- Taiwan: MOE open data "大專校院學雜費收費基準" (data.gov.tw dataset 24726), per-college day-time bachelor's
  tuition+miscellaneous fee standards, per semester.  Institution level, matched on MOE school code (= id suffix).
- South Korea: KOSAF "대학별 평균등록금" file data (data.go.kr 3071171, April 2026 disclosure, annual average tuition).
  Matched on Korean name (ROR Korean labels + a few manual overrides).
- Hong Kong: HKSAR Government fee for UGC-funded undergraduate places (regulated).
- Macau: universities' own fee pages (constants below).
- Mainland China: provincial government tuition standards for public undergraduate programmes (constants below),
  national rule for military academies; graduate-only institutions left blank.
Downloads are cached in <raw_dir>; each source in its own directory.
"""
import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request

UA = {"User-Agent": "cooked-whatif-site/1.0"}

TW_URL = ("https://udb.moe.edu.tw/download/udata/static_file/114/"
          + urllib.parse.quote("校1-2.日間學士班以下學費、雜費收費基準.csv"))
KR_PAGE = "https://www.data.go.kr/data/3071171/fileData.do"


def get(url, data=None, cookies=None):
    hdr = dict(UA)
    if cookies:
        hdr["Cookie"] = cookies
    req = urllib.request.Request(url, data=data, headers=hdr)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(), r.headers


def cached(path, fetch):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(fetch())
        time.sleep(1)
    return path


def fetch_kr():
    """data.go.kr keyless file download (same calls the public page makes); stops if a CAPTCHA is requested."""
    body = urllib.parse.urlencode({
        "publicDataDetailPk": "uddi:97d765e1-4b57-4c8c-a179-d76d7ec5ce94", "publicDataPk": "3071171",
        "atchFileId": "", "fileDetailSn": "1", "publicDataTyCode": "PR0051"}).encode()
    raw, hdr = get("https://www.data.go.kr/tcs/dss/selectFileDataDownload.do", body)
    ck = "; ".join(c.split(";")[0] for c in hdr.get_all("Set-Cookie") or [])
    j = json.loads(raw)
    fid, sn = j["atchFileId"], j["fileDetailSn"]
    time.sleep(1)
    lim, _ = get("https://www.data.go.kr/cmm/cmm/check-limit.json",
                 urllib.parse.urlencode({"atchFileId": fid, "fileDetailSn": sn}).encode(), ck)
    if json.loads(lim).get("needCaptcha"):
        sys.exit("data.go.kr asks for a CAPTCHA; not bypassing it")
    time.sleep(1)
    raw, _ = get("https://www.data.go.kr/cmm/cmm/fileDownload.do?atchFileId=%s&fileDetailSn=%s" % (fid, sn),
                 cookies=ck)
    return raw


def num(s):
    s = (s or "").replace(",", "").strip()
    return float(s) if s else 0.0


# ---------------------------------------------------------------- Taiwan
def taiwan(raw_dir):
    p = cached(os.path.join(raw_dir, "tw_moe", "tw_fee_standards_111_114.csv"), lambda: get(TW_URL)[0])
    rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
    pre = "日間學制學士班學雜費收費基準-"
    general = ["醫學院", "工學院", "理農學院", "商學院", "文法學院", "其他"]
    out = {}
    for code in {r["學校統計處代碼"] for r in rows}:
        rs = [r for r in rows if r["學校統計處代碼"] == code]
        r = max(rs, key=lambda x: int(x["學年度"]))
        vals = [num(r[pre + c]) for c in general if num(r[pre + c]) > 0]
        used = "colleges excl. medicine/dentistry"
        if not vals:
            vals = [num(r[pre + c]) for c in ("醫學系", "牙醫學系") if num(r[pre + c]) > 0]
            used = "medicine/dentistry only"
        if not vals:
            continue
        sem = sum(vals) / len(vals)
        out[code] = dict(sem=sem, n=len(vals), used=used, year=int(r["學年度"]), pub=r["設立別"])
    return out


# ---------------------------------------------------------------- Korea
KR_OVERRIDE = {  # id -> (KOSAF name, note)
    "ea:KR-2748": ("가야대학교(김해)", ""),
    "ea:KR-35": ("경상국립대학교", "merged into Gyeongsang National University (2021); its figure"),
    "ea:KR-1": ("강원대학교", "integrated into Kangwon National University (2026); its figure"),
    "ea:KR-21": ("국립경국대학교", ""),
    "ea:KR-9": ("국립군산대학교", ""),
    "ea:KR-154": ("유원대학교", "U1 University = 유원대학교"),
    "ea:KR-239": ("중원대학교", ""),
    "ea:KR-37": ("한경국립대학교", "now Hankyong National University (한경국립대학교)"),
}


def korea(raw_dir, inp):
    p = cached(os.path.join(raw_dir, "kr_kosaf", "kosaf_avg_tuition_20260519.csv"), fetch_kr)
    txt = open(p, "rb").read()
    try:
        txt = txt.decode("utf-8-sig")
    except UnicodeDecodeError:
        txt = txt.decode("cp949")
    kos = {r["대학명"]: r for r in csv.DictReader(txt.splitlines()) if r["학제별"] == "대학"}
    out = {}
    for x in inp:
        if x["country"] != "South Korea":
            continue
        name, note = KR_OVERRIDE.get(x["id"], (None, ""))
        if name is None and x["ror"]:
            fp = cached(os.path.join(raw_dir, "ror_kr", x["ror"] + ".json"),
                        lambda: get("https://api.ror.org/v2/organizations/" + x["ror"])[0])
            ko = [n["value"] for n in json.load(open(fp)).get("names", []) if n.get("lang") == "ko"]
            hits = [k for k in ko if k in kos]
            name = hits[0] if hits else None
        if name in kos:
            out[x["id"]] = (num(kos[name]["평균등록금(원)"]), name, kos[name]["설립별"], note)
    return out


# ---------------------------------------------------------------- constants (opened pages)
HK = dict(tuition_local=47000, currency="HKD", year="2026/27", basis="regulated",
          source="HKSAR Government press release 20 Jun 2024",
          source_url="https://www.info.gov.hk/gia/general/202406/20/P2024062000250.htm",
          note="government-set tuition for UGC-funded full-time undergraduate places (HK$44,500 in 2025/26)")

MACAU = {
    "ea:MO-01r4q9n85": dict(tuition_local=37500, year="2026/27", basis="institution", source="UM Registry fee page",
                            source_url="https://reg.um.edu.mo/current-students/enrolment-and-examinations/tuition-and-other-fees-and-charges/",
                            note="Macao ID holders: MOP 150,000 per 4-year bachelor's, 8 semester instalments of 18,750"),
    "ea:MO-03jqs2n27": dict(tuition_local=41800, year="2027/28", basis="institution", source="MUST fee table (Macao residents)",
                            source_url="https://www.must.edu.mo/images/Admission/files/PreUBachelorFT_Macao_residents_en.pdf",
                            note="standard bachelor's fee for Macao residents; medicine, pharmacy, TCM and arts programmes higher; table for 2027/28 intake"),
    "ea:MO-02sf5td35": dict(tuition_local=37500, year="2024/25", basis="institution", source="MPU tuition fee page (archived)",
                            source_url="https://web.archive.org/web/20241212015132/https://www.mpu.edu.mo/student_corner/en/tuition_fees.php",
                            note="Macao students, 2024/25 intake: MOP 150,000 full bachelor's fee in 8 semester instalments of 18,750; current page not machine-readable"),
    "ea:MO-04gpd4q15": dict(tuition_local="", year="", basis="", source="", source_url="",
                            note="no figure: university admission/fee site refuses automated access (HTTP 403)"),
}

# Mainland China: provincial standards for public undergraduate tuition (pages opened in this task).
# Representative figure = mean of the humanities (文史) and science/engineering (理工) standards for ordinary public
# universities; ranges -> midpoint; benchmark used where universities may float above it.
def _p(fig, year, source, url, note):
    return dict(tuition_local=fig, year=year, basis="regulated", source=source, source_url=url,
                note=note + "; mean of humanities and science/engineering standards")


CN_PROV = {
    "Beijing": _p(5250, "2025/26", "BJTU 2025 fee publicity (Beijing standard)",
                  "https://bjtu.edu.cn/docs/2025-09/30ed4527ba2a43858c5396489cb26fe1.pdf",
                  "京价（收）字〔2000〕第217号 standard for key universities: general majors 5,000, science/engineering 5,500 "
                  "(art 10,000; medicine may differ)"),
    "Shanghai": _p(6750, "2024/25", "SJTU fee publicity 2024 (Shanghai standard)",
                   "https://www.jdcw.sjtu.edu.cn/xzsyxsfgs-2024-08-13.pdf",
                   "沪发改价调〔2023〕21号 benchmark for 2023+ entrants: humanities 6,500, science/engineering/sport 7,000 "
                   "(Double First-Class disciplines up to +10%; medicine 7,400; art 13,000)"),
    "Jiangsu": _p(5425, "2025/26", "NJFU 2025 fee publicity (Jiangsu standard)",
                  "https://nlcw.njfu.edu.cn/DFS//file/2025/11/13/20251113112514015kcd6wu.pdf",
                  "苏价费〔2014〕136号: humanities 5,200, science 5,500, engineering 5,800 (science/engineering midpoint 5,650); "
                  "advantage/first-class disciplines +10%"),
    "Shandong": _p(4500, "2025/26", "Shandong DRC notice 鲁发改价格〔2023〕559号",
                   "http://fgw.shandong.gov.cn/art/2023/7/24/art_333896_60682.html",
                   "maximum basic tuition for 2023-2025 entrants: humanities 4,000, science/engineering/economics/management 5,000; "
                   "Double First-Class or first-class programmes up to +20%, credit system up to +10%"),
    "Liaoning": _p(5000, "2022/23", "Liaoning Education Dept reply (辽发改收费〔2021〕78号)",
                   "https://jyt.ln.gov.cn/jyt/gk/zfxxgk/fdzdgknr/jyta/szxta/2021n/2023021714393929919/index.shtml",
                   "ceilings from autumn 2021 entrants: humanities 4,800, science/engineering 5,200 (medicine 5,800); "
                   "Double First-Class universities may float above"),
    "Hubei": dict(tuition_local=4250, year="2025/26", basis="regulated", source="Hubei public HE fee list (Gazette 2025 no.11)",
                  source_url="https://www.hubei.gov.cn/xxgk/gb/202506/W020250601389064797659.pdf",
                  note="general undergraduate majors 4,000 or 4,500 per year depending on institution; midpoint; "
                       "key majors up to +30% (art 9,000)"),
    "Sichuan": _p(5000, "2023/24", "Sichuan DRC notice 川发改价格规〔2023〕260号 (interpretation)",
                  "https://fgw.sc.gov.cn/sfgw/zcjdu/2023/6/9/7ce6e92d2c0948ed9e2028f45474a3b7.shtml",
                  "benchmark from autumn 2023 entrants: humanities/agriculture 4,800, science/engineering 5,200 "
                  "(medicine 5,800); quality-based float allowed"),
    "Shaanxi": _p(5500, "2021/22", "Shaanxi DRC notice 陕发改价格〔2021〕784号",
                  "https://sndrc.shaanxi.gov.cn/zfxxgk/zc/fgwj/sfzggwwj/2021/202304/t20230418_3148070.html",
                  "from autumn 2021 entrants: humanities 5,000, science/engineering 6,000 (medicine 6,500); "
                  "Double First-Class up to +10%, doctoral-granting up to +8%"),
    "Anhui": _p(5050, "2025/26", "Anhui Agricultural University 2025-26 fee publicity (皖发改价费〔2021〕348号)",
                "https://xwgk.ahau.edu.cn/info/1068/11079.htm",
                "provincial standard as charged at a provincial university: 4,900 (humanities/social science) and 5,200 "
                "(science/engineering); first-class programmes +15%, advantage +10%; college-level (学院) institutions may charge less"),
    "Henan": _p(4700, "2020/21", "Pingdingshan University repost of 豫发改收费〔2020〕456号",
                "https://cwc.pdsu.edu.cn/info/1141/1216.htm",
                "from autumn 2020 entrants: humanities 4,400, science/engineering 5,000 (medicine 5,500); Double First-Class "
                "up to +15%, degree-granting up to +10%; provincial government sites refused automated access"),
    "Chongqing": _p(5350, "2026/27", "Chongqing DRC notice 渝发改规范〔2025〕8号",
                    "https://fzggw.cq.gov.cn/zwgk/zfxxgkml/zcwj/xzgfxwj/sfzggwxzgfxwj/202511/t20251128_15198558.html",
                    "benchmark ceilings from autumn 2026 entrants: humanities 5,100, science/engineering 5,600 (medicine 6,400); "
                    "Double First-Class up to +10%, doctoral-granting up to +8%"),
    "Fujian": dict(tuition_local=4200, year="2024/25", basis="regulated", source="Fujian 2024 public education fee list",
                   source_url="http://jyt.fujian.gov.cn/jglb/cwc/xzsyxsf/202405/t20240522_6453345.htm",
                   note="general majors 4,200 at public universities with graduate programmes (闽价费〔2013〕176号); "
                        "universities may float up to +20% (central/211 universities +30%); medicine 5,200"),
    "Jilin": _p(4950, "2023/24", "Jilin DRC notice 吉发改价调联〔2023〕152号",
                "https://jldrc.jl.gov.cn/zcfg/jlzc/202303/t20230317_3612903.html",
                "ceilings from autumn 2023 entrants: humanities 4,600 / social science 4,800 (midpoint 4,700), science 5,000 / "
                "engineering 5,400 (midpoint 5,200); central universities up to +15%, first-class programmes +10%"),
}

_TJ = ("https://www.tj.gov.cn/zwgk/zfxxgkzl/fdzdgknr/xzsf/202205/t20220513_5881166.html")
_HN = ("https://hunan.gov.cn/hnszf/xxgk/wjk/szbm/szfzcbm_19689/sfzhggwyh_19690/gfxwj_19691/202111/21181116/files/"
       "d4c0fd9ed6314ba6bbce36ddc5424a4c.doc")
TJ_MUNI = _p(4900, "2022/23", "Tianjin administrative fee list 2022", _TJ,
             "municipal (市属) universities: humanities 4,400, science/engineering/foreign languages 5,400")
TJ_CENTRAL = _p(5500, "2022/23", "Tianjin administrative fee list 2022", _TJ,
                "central-ministry (部属) universities: humanities 5,200, science/engineering/foreign languages 5,800")
HN1 = _p(5900, "2021/22", "Hunan DRC notice 湘发改价费规〔2021〕646号", _HN,
         "class-1 public university (named in annex 1): humanities/science 5,300, engineering 6,500")
HN2 = _p(5200, "2021/22", "Hunan DRC notice 湘发改价费规〔2021〕646号", _HN,
         "class-2 public university (named in annex 1): humanities/science 4,500, engineering 5,900")

MILITARY = dict(note="military academy: cadets are serving personnel; no civilian tuition figure found")
GRAD_ONLY = dict(note="graduate-only institution (no bachelor's programmes)")
BJ_MUNI = dict(note="Beijing municipal university: the key-university standard (京价（收）字〔2000〕第217号) may not apply; "
                    "no own figure retrieved")

CN_SPECIAL = {  # id -> dict overriding the province rule
    "ea:CN-05d2yfz11": MILITARY, "ea:CN-00ms48f15": MILITARY, "ea:CN-05w21nn13": MILITARY, "ea:CN-04tavpn47": MILITARY,
    "ea:CN-00seraz22": MILITARY, "ea:CN-056vyez31": MILITARY, "ea:CN-05mgp8x93": MILITARY, "ea:CN-00mm1qk40": MILITARY,
    "ea:CN-04rj1td02": MILITARY,
    "ea:CN-05f5j6225": GRAD_ONLY, "ea:CN-04w5etv87": GRAD_ONLY, "ea:CN-042pgcv68": GRAD_ONLY,
    **{i: BJ_MUNI for i in ["ea:CN-013xs5b60", "ea:CN-037b1pp87", "ea:CN-013e0zm98", "ea:CN-005edt527",
                            "ea:CN-02yj0p855", "ea:CN-04xnqep60", "ea:CN-01nky7652", "ea:CN-025s55q11",
                            "ea:CN-01r5sf951"]},
    **{i: TJ_CENTRAL for i in ["ea:CN-012tb2g32", "ea:CN-01y1kjr75", "ea:CN-03je71k37"]},
    **{i: TJ_MUNI for i in ["ea:CN-02mh8wx89", "ea:CN-00xsr9m91", "ea:CN-00zbe0w13", "ea:CN-018rbtf37",
                            "ea:CN-05dfcz246", "ea:CN-05x2td559", "ea:CN-035gwtk09"]},
    "ea:CN-018hded08": dict(note="Hebei-owned university located in Tianjin: neither Tianjin tier clearly applies"),
    **{i: HN1 for i in ["ea:CN-00f1zfq44", "ea:CN-05htk5m33", "ea:CN-053w1zy07", "ea:CN-00xsfaz62"]},
    **{i: HN2 for i in ["ea:CN-03mqfn238", "ea:CN-03yph8055", "ea:CN-01dzed356", "ea:CN-02m9vrb24",
                        "ea:CN-04j3vr751", "ea:CN-02czw2k81", "ea:CN-056szk247", "ea:CN-011d8sm39"]},
    "ea:CN-01dyr7034": dict(CN_PROV["Shaanxi"], note=CN_PROV["Shaanxi"]["note"]
                            + "; Yan'an University is in Shaanxi (input location says Hunan)"),
    "ea:CN-0064kty71": dict(tuition_local=6455, year="2026/27", basis="institution", source="SYSU 2026 fee publicity",
                            source_url="https://xxgk.sysu.edu.cn/sites/default/files/2026-08/"
                                       "2026%E5%AD%A6%E5%B9%B4%E4%B8%AD%E5%B1%B1%E5%A4%A7%E5%AD%A6%E6%95%99%E8%82%B2"
                                       "%E6%94%B6%E8%B4%B9%E5%85%AC%E7%A4%BA%E8%A1%A8.pdf",
                            note="humanities 6,060, science/engineering/foreign languages 6,850 (粤发改价格〔2016〕367号, "
                                 "high-level university rate); mean"),
    "ea:CN-05hfa4n20": dict(tuition_local=6000, year="2025/26", basis="institution",
                            source="Westlake University 2025 admissions brochure",
                            source_url="https://www.westlake.edu.cn/news_events/westlakenews/zsdt/202505/t20250504_55229.shtml",
                            note="domestic undergraduates, all programmes"),
}
_GD = "https://site.gdupt.edu.cn/cwc/info/1007/3246.htm"
GD_DOC = _p(5870, "2016/17", "GDUPT repost of 粤发改价格〔2016〕367号", _GD,
            "doctoral-degree-granting public universities, from autumn 2016 entrants: humanities 5,510, "
            "science/engineering/foreign languages/sport 6,230; high-level universities and disciplines up to +10%")
CN_SPECIAL.update({i: GD_DOC for i in [
    "ea:CN-0530pts50", "ea:CN-01vy4gh70", "ea:CN-01vjw4z39", "ea:CN-02xe5ns62", "ea:CN-04azbjn80", "ea:CN-049tv2d57",
    "ea:CN-05v9jqt67", "ea:CN-01kq0pv72", "ea:CN-05ar8rn06", "ea:CN-00zat6v61", "ea:CN-03qb7bg95", "ea:CN-01a099706",
    "ea:CN-00fhc9y79"]})

CN_SECTOR_FIX = {"ea:CN-04fa2qd52": ("private", "Sanya University is a private (民办) university (input said public); "
                                                "no official fee figure retrieved")}
CN_BLANK_NOTE = {
    "Zhejiang": "credit-based fees (浙发改价格〔2020〕263号: 120 yuan per credit plus a 500-4,200 major fee); "
                "no official annual figure",
    "Guangdong": "粤发改价格〔2016〕367号 rate depends on degree-granting authority (mean 5,870 doctoral, 5,380 master's, "
                 "4,890 other); status not verified for this university",
}


def main(inp_path, raw_dir, out_path):
    inp = list(csv.DictReader(open(inp_path, encoding="utf-8")))
    tw = taiwan(raw_dir)
    kr = korea(raw_dir, inp)
    rows = []
    for x in inp:
        r = dict(id=x["id"], tuition_local="", currency="", year="", basis="", sector=x["sector"],
                 source="", source_url="", note="")
        c = x["country"]
        if c == "Taiwan":
            t = tw.get(x["id"].split("-")[1])
            r["currency"] = "TWD"
            if t:
                annual = round(2 * t["sem"])
                roc = t["year"]
                r.update(tuition_local=annual, year="%d/%02d" % (roc + 1911, (roc + 1912) % 100), basis="institution",
                         source="MOE Taiwan open data (data.gov.tw 24726)", source_url=TW_URL,
                         note="day bachelor's tuition+misc fee standard, mean of the per-college rates (%d; %s), per semester x2"
                              % (t["n"], t["used"]))
                if x["sector"] == "private":
                    r["note"] += ("; sticker price: since Feb 2024 MOE deducts NT$35,000/yr on the bill for domestic "
                                  "bachelor's students at private institutions (net %d)" % max(0, annual - 35000))
        elif c == "South Korea":
            r["currency"] = "KRW"
            k = kr.get(x["id"])
            if k:
                r.update(tuition_local=round(k[0]), year="2026/27", basis="institution",
                         source="KOSAF average tuition by university (data.go.kr 3071171)", source_url=KR_PAGE,
                         note="annual average tuition, April 2026 disclosure (Korean academic year 2026, Mar 2026-Feb 2027)"
                              + ("; " + k[3] if k[3] else ""))
        elif c == "Hong Kong":
            r.update(HK)
        elif c == "Macau":
            r.update(MACAU[x["id"]])
            r["currency"] = "MOP"
        elif c == "China":
            r["currency"] = "CNY"
            if x["id"] in CN_SECTOR_FIX:
                r["sector"], n = CN_SECTOR_FIX[x["id"]]
                r["note"] = n
            spec = CN_SPECIAL.get(x["id"])
            prov = x["where"].split(",")[0].strip()
            if spec:
                r.update(spec)
            elif r["sector"] == "public" and prov in CN_PROV:
                r.update(CN_PROV[prov])
            elif not r["note"]:
                r["note"] = CN_BLANK_NOTE.get(prov, "no official provincial tuition standard retrieved in this run")
        rows.append(r)
    cols = ["id", "tuition_local", "currency", "year", "basis", "sector", "source", "source_url", "note"]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    cnt = Counter((x["country"], r["basis"] or "blank") for x, r in zip(inp, rows))
    for k, v in sorted(cnt.items()):
        print(k, v)


if __name__ == "__main__":
    main(*sys.argv[1:4])
