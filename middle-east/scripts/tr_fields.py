"""
Turkey: bachelor's graduates by university and ISCED-F field, from YÖK's 2023-2024 higher-education yearbook.

Table 12 (2025_M012.xls) gives each university's associate and bachelor's graduates by academic unit (faculty,
school, conservatoire) and sex. Table 17 (2025_M017.xls) gives the country's bachelor's graduates by ISCED-F detailed
field. Each unit is put onto ISCED-F by hand below: a single field where the unit is one field (a medical school is
F0912), otherwise a pool of fields split in the national proportions of table 17 (an engineering faculty is split
like all of Turkey's engineering and ICT graduates). These are judgement calls made with Claude.

Left out: vocational schools (meslek yüksekokulu), which award associate degrees only, and the open-education
faculties (Anadolu's Açıköğretim, İktisat and İşletme faculties; the açık ve uzaktan eğitim/öğretim faculties of
Atatürk and İstanbul), whose mostly distance-learning graduates mix associate and bachelor's degrees and would swamp
those universities' campus graduates.
"""
import re
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parents[1]
M017 = HERE / "data/sources/raw/tr_yearbook_m017/2025_M017.xls"
UNITS = HERE / "data/sources/tr_yok_m012_units.csv"

# table 17's detailed rows: row index -> (ISCED-F code, start of the English name, as a check)
M017_ROWS = {
    5: ("F0612", "DATABASE"), 6: ("F0613", "SOFTWARE"), 8: ("F068", "INFORMATION AND COMMUNICATION"),
    11: ("F0511", "BIOLOGY"), 12: ("F0512", "BIOCHEMISTRY"), 14: ("F0522", "NATURAL ENVIRONMENTS"),
    16: ("F0531", "CHEMISTRY"), 17: ("F0532", "EARTH"), 18: ("F0533", "PHYSICS"), 20: ("F0541", "MATHEMATICS"),
    21: ("F0542", "STATISTICS"),
    24: ("F0111", "EDUCATION SCIENCE"), 25: ("F0112", "TRAINING FOR PRE-SCHOOL"), 26: ("F0113", "TEACHER TRAINING WITHOUT"),
    27: ("F0114", "TEACHER TRAINING WITH"),
    30: ("F1012", "DOMESTIC"), 31: ("F1013", ""), 32: ("F1014", "SPORTS"), 33: ("F1015", "TRAVEL"),
    35: ("F1022", "OCCUPATIONAL HEALTH"), 37: ("F1032", "PROTECTION"), 39: ("F104", "TRANSPORT"),
    42: ("F0411", "ACCOUNTING"), 43: ("F0412", "FINANCE"), 44: ("F0413", "MANAGEMENT"), 45: ("F0414", "MARKETING"),
    46: ("F0416", "WHOLESALE"), 48: ("F042", "LAW"),
    51: ("F0711", "CHEMICAL"), 52: ("F0712", "ENVIRONMENTAL"), 53: ("F0713", "ELECTRICITY"), 54: ("F0714", "ELECTRONICS"),
    55: ("F0715", "MECHANICS"), 56: ("F0716", "MOTOR"), 57: ("F0719", "EN"), 59: ("F0721", "FOOD"), 60: ("F0722", "MATERIALS"),
    61: ("F0723", "TEXTILES"), 62: ("F0724", "MINING"), 64: ("F0730", "ARCHITECTURE AND CONSTR"), 65: ("F0731", "ARCHITECTURE AND TOWN"),
    66: ("F0732", "BUILDING"), 68: ("F078", ""),
    71: ("F0911", "DENTAL"), 72: ("F0912", "MEDICINE"), 73: ("F0913", "NURSING"), 74: ("F0914", "MEDICAL DIAGNOSTICS"),
    75: ("F0915", "THERAPY"), 76: ("F0916", "PHARMACY"), 78: ("F0922", "CHILD CARE"), 79: ("F0923", "SOCIAL WORK"),
    82: ("F0211", "AUDIO-VISUAL"), 83: ("F0212", "FASHION"), 84: ("F0213", "FINE ARTS"), 85: ("F0214", "HANDICRAFTS"),
    86: ("F0215", "MUSIC"), 88: ("F0221", "RELIGION"), 89: ("F0222", "HISTORY"), 90: ("F0223", "PHILOSOPHY"),
    92: ("F0231", "LANGUAGE ACQUISITION"), 93: ("F0232", "LITERATURE"), 94: ("F0239", "LANGUAGES NOT"), 96: ("F028", ""),
    99: ("F0311", "ECONOMICS"), 100: ("F0312", "POLITICAL"), 101: ("F0313", "PSYCHOLOGY"), 102: ("F0314", "SOCIOLOGY"),
    104: ("F0321", "JOURNALISM AND REPORTING"), 105: ("F0322", "LIBRARY"), 107: ("F038", ""),
    110: ("F0811", "CROP"), 112: ("F082", "FORESTRY"), 114: ("F083", "FISHERIES"), 116: ("F084", "VETERINARY"),
}

ICT = ["F0612", "F0613", "F068"]
SCI = ["F0511", "F0512", "F0522", "F0531", "F0532", "F0533", "F0541", "F0542"]
ENG = ICT + ["F0711", "F0712", "F0713", "F0714", "F0715", "F0716", "F0719", "F0721", "F0722", "F0723", "F0724", "F0732", "F078"]
ARCH = ["F0731"]
DESIGN = ["F0211", "F0212", "F0213", "F0214", "F0215"]
HUM = ["F0222", "F0223", "F0231", "F0232", "F0239", "F0313", "F0314"]   # an arts (edebiyat) faculty: languages, history, philosophy, psychology, sociology, geography
EDU = ["F0111", "F0112", "F0113", "F0114"]
BUS = ["F0411", "F0412", "F0413", "F0414", "F0416"]
ECON_ADMIN = BUS + ["F0311", "F0312"]                                    # iktisadi ve idari bilimler: business, economics, public administration, international relations
HEALTH_SCI = ["F0913", "F0914", "F0915", "F0922", "F0923"]              # sağlık bilimleri: nursing, midwifery, physiotherapy, nutrition, child development, social work
TOURISM = ["F1013", "F1015"]
MARITIME = ["F104", "F0716"]

# first match wins: (regular expression on the Turkish unit name, one code or a pool of codes)
RULES = [
    (r"KAMPUSU", ENG),                                             # METU's Northern Cyprus campus: mostly engineering
    (r"MÜHENDİSLİK VE DOĞA|MÜHENDİSLİK VE FEN|DOĞA BİLİMLERİ VE MÜHENDİSLİK", ENG + SCI),
    (r"MÜHENDİSLİK[- ]?(VE )?MİMARLIK|MİMARLIK VE MÜHENDİSLİK", ENG + ARCH),
    (r"MÜHENDİSLİK|TEKNOLOJİ FAKÜLTESİ|TEKNİK EĞİTİM|MAKİNE|ELEKTRİK|KİMYA-METALURJİ|METALURJİ|İNŞAAT FAKÜLTESİ|DOĞA BİLİMLERİ, MİMARLIK", ENG),
    (r"BİLGİSAYAR|BİLİŞİM|YAZILIM|YAPAY ZEKA", ICT),
    (r"MADEN", "F0724"),
    (r"GEMİ|DENİZCİLİK|DENİZ BİLİMLERİ|DENİZ ULAŞTIRMA|ULAŞTIRMA|LOJİSTİK", MARITIME),
    (r"UÇAK|UZAY|HAVACILIK", ["F0716", "F104"]),
    (r"^MİMARLIK FAKÜLTESİ$", ARCH),
    (r"MİMARLIK|TASARIM", ARCH + DESIGN),
    (r"KONSERVATUVAR|MÜZİK|MUSİKİ|SAHNE", "F0215"),
    (r"GÜZEL SANATLAR|SANAT", DESIGN),
    (r"DİŞ HEKİMLİĞİ", "F0911"),
    (r"ECZACILIK", "F0916"),
    (r"\bTIP\b|TIP FAKÜLTESİ", "F0912"),
    (r"HEMŞİRELİK", "F0913"),
    (r"FİZİK TEDAVİ|FİZYOTERAPİ|REHABİLİTASYON", "F0915"),
    (r"SAĞLIK|YAŞAM BİLİMLERİ", HEALTH_SCI),
    (r"VETERİNER", "F084"),
    (r"SU ÜRÜNLERİ|SU BİLİMLERİ|BALIKÇILIK", "F083"),
    (r"ORMAN", "F082"),
    (r"ZİRAAT|TARIM", "F0811"),
    (r"HUKUK", "F042"),
    (r"İLAHİYAT|İSLAMİ|DİN", "F0221"),
    (r"SPOR|BEDEN EĞİTİMİ", "F1014"),
    (r"EĞİTİM", EDU),
    (r"TURİZM|OTELCİLİK|GASTRONOMİ", TOURISM),
    (r"İLETİŞİM|GAZETECİLİK", ["F0321", "F0211", "F0414"]),
    (r"YABANCI DİL|DİLLER|MÜTERCİM|TERCÜMANLIK", ["F0231", "F0232"]),
    (r"FEN[- ]EDEBİYAT|FEN VE EDEBİYAT|FEN-EDEBİYAT|SANAT VE BİLİM", SCI + HUM),
    (r"\bFEN\b|TEMEL BİLİMLER|DOĞA BİLİMLERİ|YER BİLİMLERİ", SCI),
    (r"İKTİSADİ VE İDARİ|İDARİ VE SOSYAL|SİYASAL|YÖNETİM BİLİMLERİ|İŞLETME VE YÖNETİM|İKTİSAT", ECON_ADMIN),
    (r"İŞLETME|TİCARİ|TİCARET|BANKACILIK|SİGORTACILIK|UYGULAMALI|MALİYE|MUHASEBE|FİNANS", BUS),
    (r"EDEBİYAT|İNSAN VE TOPLUM|İNSANİ|BEŞERİ|SOSYAL BİLİMLER|DİL VE TARİH|TOPLUM BİLİMLERİ|SOSYAL VE", HUM),
    (r"PSİKOLOJİ", "F0313"),
    (r"GÜVENLİK|POLİS|JANDARMA", "F1032"),
]


def national():
    df = pd.read_excel(M017, header=None)
    out = {}
    for i, (code, en) in M017_ROWS.items():
        name = str(df.iat[i, 0]).upper()
        assert en in name.split(" | ")[-1] or en in name, (i, code, name)
        out[code] = int(df.iat[i, 3])
    assert sum(out.values()) == int(df.iat[2, 3]), "detailed rows do not add up to the total"
    return out


def open_education(r):
    return "AÇIK" in r.unit or (r.university == "ANADOLU ÜNİVERSİTESİ" and r.unit in ("İKTİSAT FAKÜLTESİ", "İŞLETME FAKÜLTESİ"))


def unit_mix(unit, nat):
    for pat, target in RULES:
        if re.search(pat, unit):
            if isinstance(target, str):
                return {target: 1.0}, pat
            tot = sum(nat[c] for c in target)
            return {c: nat[c] / tot for c in target}, pat
    tot = sum(nat.values())
    return {c: n / tot for c, n in nat.items()}, None


def universities():
    """Per YÖK university name: bachelor's-level graduates (total, women), field mix {ISCED-F code: graduates},
    plus type and province; and the units that fell back to the national mix."""
    nat = national()
    u = pd.read_csv(UNITS)
    voc = u.unit.str.contains("MESLEK YÜKSEKOKULU")
    ope = u.apply(open_education, axis=1)
    b = u[~voc & ~ope & (u.t > 0)]
    out, fallback = {}, []
    for name, g in b.groupby("university"):
        mix = {}
        for r in g.itertuples():
            m, pat = unit_mix(r.unit, nat)
            if pat is None:
                fallback.append((name, r.unit, r.t))
            for c, w in m.items():
                mix[c] = mix.get(c, 0) + w * r.t
        out[name] = dict(grads=int(g.t.sum()), women=100 * g.f.sum() / g.t.sum(), mix=mix,
                         type=g.type.iloc[0], province=g.province.iloc[0], university_en=g.university_en.iloc[0],
                         all_grads=int(u[u.university == name].t.sum()),
                         open_grads=int(u[(u.university == name) & ope].t.sum()), voc_grads=int(u[(u.university == name) & voc].t.sum()))
    return out, fallback, dict(vocational=int(u[voc].t.sum()), open=int(u[ope].t.sum()), kept=int(b.t.sum()), all=int(u.t.sum()))


if __name__ == "__main__":
    out, fb, tot = universities()
    print(len(out), "universities;", tot)
    fbs = pd.DataFrame(fb, columns=["university", "unit", "t"])
    print("units on the national mix:", len(fbs), int(fbs.t.sum()))
    print(fbs.groupby("unit").t.sum().sort_values(ascending=False).head(40).to_string())
