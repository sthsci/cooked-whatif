"""
Programme maps for universities other than Imperial: Cambridge, Oxford and the University of London.

Each programme is placed by
  → AI exposure: the Microsoft Research AI-applicability score of its graduates' typical jobs. A course title is
    matched to one or more of the 35 CAH2 subject groups (rules below), each subject brings its job mix from
    universities/scripts/subjects.py, and research degrees add a share of academic jobs (MRes 15%, doctorate 35%).
  ↑ Typical pay: what that university's own graduates in those subjects earn five years after graduating
    (DfE LEO 2022-23, first-degree graduates). Where LEO hides a subject, the national figure for the subject
    is scaled by the university's overall pay premium, and the card says so.

The University of London page maps each member institution's subject groups instead of single courses.

    python3 scripts/programmes.py cambridge|oxford|london|all
"""
import csv
import json
import math
import re
import statistics
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
UNI = ROOT / "universities"
sys.path.insert(0, str(UNI / "scripts"))
import subjects as sj  # noqa: E402

# ---------------------------------------------------------------- jobs and subjects
_ai = {r["SOC Code"]: float(r["ai_applicability_score"]) for r in csv.DictReader(open(UNI / "data/sources/microsoft_ai_applicability_scores_v1.1.csv"))}
OCC_AI = {k: statistics.mean(_ai[c] for c in codes) for k, (_, codes) in sj.OCC.items()}
SUBJ = pd.read_csv(UNI / "data/subjects.csv").set_index("cah2")
UNIS = pd.read_csv(UNI / "data/universities.csv", dtype={"ukprn": str}).set_index("ukprn")
USUBJ = pd.read_csv(UNI / "data/university_subjects.csv", dtype={"ukprn": str})
ACADEMIC_SHARE = {"UG": 0.0, "PGT": 0.0, "MRES": 0.15, "PGR": 0.35}
_imp = json.loads(re.sub(r"^window\.COOKED = |;\s*$", "", (ROOT / "imperial/data.js").read_text(encoding="utf-8")))
IMP_META = _imp["meta"]

# ---------------------------------------------------------------- title -> subject rules
NATSCI = {"CAH03-01": .33, "CAH07-02": .2, "CAH07-01": .2, "CAH26-01": .08, "CAH10-03": .05, "CAH04-01": .05, "CAH02-05": .09}
# whole-title patterns that settle the mix at once
WHOLE = [
    (r"natural sciences", NATSCI),
    (r"human,? social,? and political sciences?", {"CAH15-01": .4, "CAH15-03": .4, "CAH04-01": .2}),
    (r"philosophy,? politics,? and economics", {"CAH20-02": 1, "CAH15-03": 1, "CAH15-02": 1}),
    (r"psychology,? philosophy,? and linguistics", {"CAH04-01": 1, "CAH20-02": 1, "CAH19-04": 1}),
    (r"environment,? law,? and economics", {"CAH26-01": 1, "CAH16-01": 1, "CAH15-02": 1}),
    (r"land economy", {"CAH13-01": .4, "CAH15-02": .4, "CAH16-01": .2}),
    (r"^design$", {"CAH13-01": .5, "CAH25-01": .5}),
    (r"^classics( \(.*\))?$", {"CAH19-04": .5, "CAH20-01": .5}),
    (r"^pgce\b", {"CAH22-01": 1}),
    (r"anglo-saxon,? norse,? and celtic", {"CAH19-02": .5, "CAH20-01": .5}),
    (r"fine art", {"CAH25-01": 1}),
    (r"digital humanities", {"CAH11-01": .3, "CAH19-01": .35, "CAH20-01": .35}),
    (r"biomedical sciences?", {"CAH02-05": .6, "CAH03-01": .4}),
    (r"^medicine( \(graduate course\)| \(graduate.entry\))?$|graduate.entry medicine|clinical medicine$", {"CAH01-01": 1}),
    (r"^human sciences$", {"CAH03-01": .4, "CAH15-01": .4, "CAH04-01": .2}),
    (r"magister juris|bachelor of civil law|^civil law$", {"CAH16-01": 1}),
]
# phrases removed from the title before single words are read
PHRASES = [
    (r"\bclassics\b", {"CAH19-04": .5, "CAH20-01": .5}),
    (r"english language and literature|english literature", {"CAH19-01": 1}),
    (r"healthy planet", {"CAH26-01": 1}),
    (r"chemical engineering( and biotechnology)?", {"CAH10-01": .8, "CAH03-01": .2}),
    (r"history of art|art history|history of design", {"CAH25-01": 1}),
    (r"history and philosophy of science", {"CAH20-01": .5, "CAH20-02": .5}),
    (r"modern and medieval languages|modern languages|medieval languages", {"CAH19-04": 1}),
    (r"public health|global health|epidemiology|health economics|health data", {"CAH02-05": 1}),
    (r"machine learning|artificial intelligence|\bai\b|neuroai|intelligent systems|data science|computer science|computational|cyber", {"CAH11-01": 1}),
    (r"international relations|international studies|public policy|international development|global governance", {"CAH15-03": 1}),
    (r"development studies", {"CAH15-02": .4, "CAH15-03": .3, "CAH15-01": .3}),
    (r"political economy", {"CAH15-02": .5, "CAH15-03": .5}),
    (r"economic and social history|economic history", {"CAH20-01": .6, "CAH15-02": .4}),
    (r"social anthropology|social and cultural anthropology|medical anthropology", {"CAH15-01": 1}),
    (r"biological anthropology|human evolution", {"CAH03-01": 1}),
    (r"earth sciences?|polar studies|ocean", {"CAH26-01": 1}),
    (r"real estate|built environment|urban|planning", {"CAH13-01": 1}),
    (r"sustainability leadership|sustainable business", {"CAH17-01": 1}),
    (r"social work|social care", {"CAH15-04": 1}),
    (r"music|musicology", {"CAH25-02": 1}),
    (r"film|screen|media|journalism", {"CAH24-01": 1}),
]
WORDS = [
    (r"veterinary", "CAH05-01"),
    (r"pharmacolog|pharmac|toxicolog|drug", "CAH02-02"),
    (r"nursing|midwifery", "CAH02-04"),
    (r"medicine|medical|clinical|genomic|oncolog|cancer|neuroscien|surg|haematolog|paediatric|obstetric|psychiatr|radiolog|"
     r"immunolog|infecti|translational|ophthalm|cardio|metabol|health|anaesthe|ageing|dementia|\\bmental|musculoskeletal|orthopaed|rheumat", "CAH02-05"),
    (r"biolog|bioscien|biochem|genetic|zoolog|plant|ecolog|evolution|molecular|cell|biotech|bioinformatic|physiolog|"
     r"development and neuro|\\bstem\\b|organism|microbio|virolog|conservation|biodiversity|wildlife|life science", "CAH03-01"),
    (r"psycholog|cognitive|behavioural|brain|psychodynamic|counselling|psychotherap", "CAH04-01"),
    (r"agricultur|crop|food|forestry", "CAH06-01"),
    (r"physics|astronom|astrophys|cosmolog|quantum|photonic|nuclear|particle|fusion|plasma|superconduct", "CAH07-01"),
    (r"(?<!bio)chemi", "CAH07-02"),
    (r"material|metallurg|nano|2d", "CAH10-03"),
    (r"math|statistic|probabilit|actuar", "CAH09-01"),
    (r"engineer|turbomachin|robotic|energy|fluid|aerosol|manufactur|infrastructure|sensor|autonomous", "CAH10-01"),
    (r"comput|software|informatic|digital", "CAH11-01"),
    (r"architect|construction", "CAH13-01"),
    (r"sociolog|anthropolog|social polic|criminolog|gender|demograph|migration|social science|socio", "CAH15-01"),
    (r"economi", "CAH15-02"),
    (r"politic|government|diplomac|diplomatic|governance|policy|security", "CAH15-03"),
    (r"\blaw\b|legal|\bllm\b|jurisprud|\blaws\b|criminal justice|human rights", "CAH16-01"),
    (r"business|management|\bmba\b|entrepreneur|leadership|marketing|strategy|innovation|finance|financial|accounting|"
     r"fintech|organisation|enterprise|coach", "CAH17-01"),
    (r"english|literature|writing|poetry", "CAH19-01"),
    (r"celtic|norse|anglo-saxon", "CAH19-02"),
    (r"language|linguistic|french|german|italian|spanish|portuguese|russian|slavonic|chinese|japanese|korean|arabic|hebrew|"
     r"persian|turkish|middle east|east asian|asian|african|latin american|south asian|translation(?!al)|latin\b|greek|"
     r"egyptolog|assyriolog|sanskrit|oriental|area studies|european studies|american studies|jewish studies|islamic|yiddish|tibetan", "CAH19-04"),
    (r"histor|archaeolog|ancient|medieval|classical|heritage|byzantine|late antique|museum", "CAH20-01"),
    (r"philosoph|theolog|religio|divinity|ethic|buddhis|christian|bibl", "CAH20-02"),
    (r"educat|teach|pedagog|learning|\bedd\b", "CAH22-01"),
    (r"\bart\b|\barts\b|design|curat", "CAH25-01"),
    (r"theatre|drama|performance|dance", "CAH25-02"),
    (r"geograph|environment|climate|geolog|geophys|glaciolog|water|nature|sustainab|planetary|landscape", "CAH26-01"),
    (r"sport|exercise", "CAH03-02"),
]


def classify(title, fallback=None):
    """Title -> {cah2: weight}. Returns (mix, how) where how is 'title' or 'department'."""
    t = title.lower().replace("&", " and ")
    for pat, mix in WHOLE:
        if re.search(pat, t):
            return norm(mix), "title"
    found = {}
    for pat, mix in PHRASES:
        if re.search(pat, t):
            for k, w in mix.items():
                found[k] = found.get(k, 0) + w
            t = re.sub(pat, " ", t)
    for pat, code in WORDS:
        if re.search(pat, t) and code not in found:
            found[code] = 1.0
    if found:
        return norm(found), "title"
    if fallback:
        return norm(fallback), "department"
    return {"CAH23-01": 1.0}, "none"


def norm(d):
    s = sum(d.values())
    return {k: v / s for k, v in d.items()}


def job_mix(subjects, level):
    jobs = {}
    for s, w in subjects.items():
        m = sj.M[s]
        tot = sum(m.values())
        for k, v in m.items():
            jobs[k] = jobs.get(k, 0) + w * v / tot
    a = ACADEMIC_SHARE[level]
    if a:
        jobs = {k: v * (1 - a) for k, v in jobs.items()}
        jobs["lecturer"] = jobs.get("lecturer", 0) + a
    return jobs


def pay_for(ukprn, subjects):
    """Share-weighted 5-year median pay of the university's own graduates in these subjects."""
    us = USUBJ[USUBJ.ukprn == ukprn].set_index("cah2").pay5
    prem = UNIS.loc[ukprn, "premium"]
    prem = 0.0 if pd.isna(prem) else prem / 100
    total, est = 0.0, []
    for s, w in subjects.items():
        v = us.get(s)
        if v is None or pd.isna(v):
            nat = SUBJ.loc[s, "national_pay5"]
            v = UNIS.loc[ukprn, "pay5"] if pd.isna(nat) else nat * (1 + prem)  # no national figure: the university's overall pay
            est.append(s)
        total += w * v
    return round(total), est


def programme(pid, title, award, level, dept, group, url, subjects, how, ukprn):
    jobs = job_mix(subjects, level)
    x = sum(w * OCC_AI[k] for k, w in jobs.items())
    y, est = pay_for(ukprn, subjects)
    top = sorted(jobs.items(), key=lambda kv: -kv[1])[:10]
    return dict(id=pid, title=title, awards=[award] if award else [], dept=dept, depts=[dept] if dept else [], faculty=group,
                url=url, level=level, ids=[pid], x=round(x, 4), y=y, mix=[[k, round(w, 4)] for k, w in top],
                subjects=[[s, round(w, 3)] for s, w in sorted(subjects.items(), key=lambda kv: -kv[1])],
                how=how, est=est)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def write(folder, meta, progs):
    used = {k for p in progs for k, _ in p["mix"]}
    occ = {k: dict(key=k, label=sj.OCC[k][0], x=round(OCC_AI[k], 4)) for k in sorted(used)}
    counts = {lv: sum(p["level"] == lv for p in progs) for lv in ("UG", "PGT", "MRES", "PGR")}
    meta = dict(meta, built="2026-12-06", ukMedianPay=IMP_META["ukMedianPay"], medianAI=IMP_META["medianAI"], aiAll=IMP_META["aiAll"], counts=counts,
                subjects={s: SUBJ.loc[s, "subject"] for s in sorted({s for p in progs for s, _ in p["subjects"]})})
    blob = dict(meta=meta, occupations=occ, references=_imp["references"], programmes=progs)
    out = ROOT / folder
    (out / "data").mkdir(parents=True, exist_ok=True)
    (out / "data.js").write_text("window.COOKED = " + json.dumps(blob, separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8")
    json.dump(dict(meta={k: v for k, v in meta.items() if k != "aiAll"}, programmes=progs), open(out / "data/programmes.json", "w"), indent=1, ensure_ascii=False)
    by = {}
    for p in progs:
        by[p["how"]] = by.get(p["how"], 0) + 1
    print(f"{folder}: {len(progs)} programmes {counts}; subjects from {by}; pay estimated for {sum(bool(p['est']) for p in progs)}")


# ---------------------------------------------------------------- Cambridge
CAM_UKPRN = "10007788"
CAM_SCHOOL = {  # first two letters of a postgraduate course code -> School
    "ah": "Arts & Humanities", "am": "Arts & Humanities", "cl": "Arts & Humanities", "dv": "Arts & Humanities", "el": "Arts & Humanities",
    "mm": "Arts & Humanities", "mu": "Arts & Humanities", "ph": "Arts & Humanities",
    "aa": "Humanities & Social Sciences", "ec": "Humanities & Social Sciences", "ed": "Humanities & Social Sciences", "hi": "Humanities & Social Sciences",
    "hp": "Humanities & Social Sciences", "lw": "Humanities & Social Sciences", "po": "Humanities & Social Sciences", "le": "Humanities & Social Sciences",
    "nu": "Humanities & Social Sciences", "bl": "Biological Sciences", "cv": "Clinical Medicine", "pc": "Physical Sciences", "ma": "Physical Sciences",
    "ea": "Physical Sciences", "eg": "Technology", "cs": "Technology", "bm": "Technology", "ie": "Technology", "ic": "Continuing Education",
}
CAM_DEPT_SUBJ = {  # department code (or school prefix) -> subject, when the title says nothing
    "ed": {"CAH22-01": 1}, "eg": {"CAH10-01": 1}, "am": {"CAH19-04": 1}, "bm": {"CAH17-01": 1}, "hi": {"CAH20-01": 1},
    "aaar": {"CAH20-01": 1}, "aasa": {"CAH15-01": 1}, "aaso": {"CAH15-01": 1}, "aaba": {"CAH03-01": 1}, "aahs": {"CAH15-01": 1},
    "ahar": {"CAH13-01": 1}, "ahha": {"CAH25-01": 1}, "ahah": {"CAH13-01": .5, "CAH25-01": .5},
    "elel": {"CAH19-01": 1}, "elas": {"CAH19-02": .5, "CAH20-01": .5}, "lele": {"CAH13-01": .4, "CAH15-02": .4, "CAH16-01": .2},
    "lepp": {"CAH15-03": 1}, "pcph": {"CAH07-01": 1}, "pcas": {"CAH07-01": 1}, "pcch": {"CAH07-02": 1}, "pccd": {"CAH07-02": 1},
    "pcmm": {"CAH10-03": 1}, "cv": {"CAH02-05": 1}, "cvvt": {"CAH05-01": 1}, "bl": {"CAH03-01": 1}, "blpy": {"CAH04-01": 1},
    "blph": {"CAH02-02": 1}, "blpa": {"CAH02-05": 1}, "blfr": {"CAH04-01": 1}, "maam": {"CAH09-01": .7, "CAH07-01": .3},
    "mapm": {"CAH09-01": 1}, "ec": {"CAH15-02": 1}, "mm": {"CAH19-04": 1}, "lw": {"CAH16-01": 1}, "lwcr": {"CAH15-01": 1},
    "popi": {"CAH15-03": 1}, "pogs": {"CAH15-01": 1}, "podv": {"CAH15-02": .4, "CAH15-03": .3, "CAH15-01": .3}, "pola": {"CAH19-04": 1},
    "poaf": {"CAH19-04": 1}, "poas": {"CAH19-04": 1}, "cs": {"CAH11-01": 1}, "cl": {"CAH19-04": .5, "CAH20-01": .5},
    "ph": {"CAH20-02": 1}, "hp": {"CAH20-01": .5, "CAH20-02": .5}, "dv": {"CAH20-02": 1}, "mu": {"CAH25-02": 1}, "ea": {"CAH26-01": 1},
    "nu": {"CAH15-01": 1}, "ie": {"CAH11-01": .4, "CAH15-01": .3, "CAH20-02": .3},
}
SUBJ_SCHOOL = {"CAH01-01": "Clinical Medicine", "CAH02-05": "Clinical Medicine", "CAH05-01": "Biological Sciences", "CAH03-01": "Biological Sciences",
               "CAH04-01": "Biological Sciences", "CAH07-01": "Physical Sciences", "CAH07-02": "Physical Sciences", "CAH09-01": "Physical Sciences",
               "CAH26-01": "Physical Sciences", "CAH10-01": "Technology", "CAH11-01": "Technology", "CAH13-01": "Arts & Humanities",
               "CAH25-01": "Arts & Humanities", "CAH25-02": "Arts & Humanities", "CAH19-01": "Arts & Humanities", "CAH19-02": "Arts & Humanities",
               "CAH19-04": "Arts & Humanities", "CAH20-02": "Arts & Humanities", "CAH20-01": "Humanities & Social Sciences",
               "CAH15-01": "Humanities & Social Sciences", "CAH15-02": "Humanities & Social Sciences", "CAH15-03": "Humanities & Social Sciences",
               "CAH16-01": "Humanities & Social Sciences", "CAH22-01": "Humanities & Social Sciences", "CAH17-01": "Technology"}


def cam_level(r):
    a, q, m = r["award"], r["qualification"], r["mode"]
    if r["id"].startswith("ug-"):
        return "UG"
    if re.search(r"PhD|EdD|BusD|DPhil", a) or q == "Doctoral" or a == "MD":
        return "PGR"
    if a in ("MRes", "MLitt", "MCHIR") or (q == "Master's" and m == "Research"):
        return "MRES"
    return "PGT"


def build_cambridge():
    rows = list(csv.DictReader(open(ROOT / "cambridge/data/sources/cambridge_courses.csv", encoding="utf-8")))
    progs = []
    for r in rows:
        if r["award"].lower().startswith("pre-degree"):
            continue
        lv = cam_level(r)
        code = r["dept_code"]
        fb = CAM_DEPT_SUBJ.get(code) or CAM_DEPT_SUBJ.get(code[:2])
        title = re.sub(r"\s+(full|part)-time$", "", r["title"])
        if lv != "UG" and re.fullmatch(r"medicine", title.lower()):
            title_for_rules = "clinical research"
        else:
            title_for_rules = title
        subjects, how = classify(title_for_rules, fb)
        primary = max(subjects, key=subjects.get)
        group = CAM_SCHOOL.get(code[:2]) if code else SUBJ_SCHOOL.get(primary, "Humanities & Social Sciences")
        dept = r["dept"] or ("Undergraduate Tripos" if lv == "UG" else "")
        pid = slug(f"{title} {r['award']}")
        progs.append(programme(pid, title, r["award"], lv, dept, group or "Other", r["url"], subjects, how, CAM_UKPRN))
    merged = {}
    for p in progs:  # full-time and part-time versions of one course become one mark
        key = (p["title"], p["awards"][0] if p["awards"] else "", p["level"])
        if key in merged:
            merged[key]["urls"] = merged[key].get("urls", [merged[key]["url"]]) + [p["url"]]
        else:
            merged[key] = p
    progs = list(merged.values())
    seen = {}
    for p in progs:  # unique ids
        n = seen.get(p["id"], 0)
        seen[p["id"]] = n + 1
        if n:
            p["id"] += f"-{n + 1}"
            p["ids"] = [p["id"]]
    meta = dict(slug="cambridge", uni="University of Cambridge", short="Cambridge", ukprn=CAM_UKPRN,
                groups=["Arts & Humanities", "Humanities & Social Sciences", "Biological Sciences", "Clinical Medicine", "Physical Sciences",
                        "Technology", "Continuing Education"],
                groupLabel="All Schools", site="cam.ac.uk",
                levels={"UG": "Undergraduate", "PGT": "Taught master's & diplomas", "MRES": "Research master's", "PGR": "Doctoral"},
                source="University of Cambridge undergraduate and postgraduate course finders, read on 6 December 2026")
    write("cambridge", meta, progs)


# ---------------------------------------------------------------- Oxford
OX_UKPRN = "10007774"
HUM, MPLS, MED, SOC, CE = "Humanities", "Mathematical, Physical & Life Sciences", "Medical Sciences", "Social Sciences", "Continuing Education"
OX_DIV = {  # department -> division, as the University groups them
    "Faculty of Asian and Middle Eastern Studies": HUM, "Faculty of Classics": HUM, "Faculty of English Language and Literature": HUM,
    "Faculty of History": HUM, "Faculty of Linguistics, Philology and Phonetics": HUM, "Faculty of Medieval and Modern Languages": HUM,
    "Faculty of Music": HUM, "Faculty of Philosophy": HUM, "Faculty of Theology and Religion": HUM, "History of Art department": HUM,
    "Humanities Interdisciplinary Courses": HUM, "Ruskin School of Art": HUM,
    "Department of Biology": MPLS, "Department of Chemistry": MPLS, "Department of Computer Science": MPLS, "Department of Earth Sciences": MPLS,
    "Department of Engineering Science": MPLS, "Department of Materials": MPLS, "Department of Physics": MPLS, "Department of Statistics": MPLS,
    "Mathematical Institute": MPLS, "Doctoral Training Centre (Mathematical, Physical and Life Sciences)": MPLS,
    "Department of Biochemistry": MED, "Department of Experimental Psychology": MED, "Department of Oncology": MED, "Department of Paediatrics": MED,
    "Department of Pharmacology": MED, "Department of Physiology, Anatomy & Genetics": MED, "Department of Psychiatry": MED,
    "Doctoral Training Centre (Medical Sciences)": MED, "Nuffield Department of Clinical Medicine": MED, "Nuffield Department of Clinical Neurosciences": MED,
    "Nuffield Department of Orthopaedics, Rheumatology and Musculoskeletal Sciences": MED, "Nuffield Department of Population Health": MED,
    "Nuffield Department of Primary Care Health Sciences": MED, "Nuffield Department of Surgical Sciences": MED,
    "Nuffield Department of Women's & Reproductive Health": MED, "Oxford Neuroscience": MED, "Radcliffe Department of Medicine": MED,
    "Sir William Dunn School of Pathology": MED,
    "Blavatnik School of Government": SOC, "Department of Economics": SOC, "Department of Education": SOC, "Department of International Development": SOC,
    "Department of Politics and International Relations": SOC, "Department of Social Policy and Intervention": SOC, "Department of Sociology": SOC,
    "Faculty of Law": SOC, "Oxford Internet Institute": SOC, "Oxford School of Global and Area Studies": SOC, "Saïd Business School": SOC,
    "School of Anthropology and Museum Ethnography": SOC, "School of Archaeology": SOC, "School of Geography and the Environment": SOC,
    "Oxford Lifelong Learning": CE,
}
OX_DEPT_SUBJ = {  # department -> subject, when the title says nothing
    "Faculty of Asian and Middle Eastern Studies": {"CAH19-04": 1}, "Faculty of Classics": {"CAH19-04": .5, "CAH20-01": .5},
    "Faculty of English Language and Literature": {"CAH19-01": 1}, "Faculty of History": {"CAH20-01": 1},
    "Faculty of Linguistics, Philology and Phonetics": {"CAH19-04": 1}, "Faculty of Medieval and Modern Languages": {"CAH19-04": 1},
    "Faculty of Music": {"CAH25-02": 1}, "Faculty of Philosophy": {"CAH20-02": 1}, "Faculty of Theology and Religion": {"CAH20-02": 1},
    "History of Art department": {"CAH25-01": 1}, "Ruskin School of Art": {"CAH25-01": 1},
    "Department of Biology": {"CAH03-01": 1}, "Department of Chemistry": {"CAH07-02": 1}, "Department of Computer Science": {"CAH11-01": 1},
    "Department of Earth Sciences": {"CAH26-01": 1}, "Department of Engineering Science": {"CAH10-01": 1}, "Department of Materials": {"CAH10-03": 1},
    "Department of Physics": {"CAH07-01": 1}, "Department of Statistics": {"CAH09-01": 1}, "Mathematical Institute": {"CAH09-01": 1},
    "Doctoral Training Centre (Mathematical, Physical and Life Sciences)": {"CAH07-01": .3, "CAH03-01": .3, "CAH11-01": .2, "CAH09-01": .2},
    "Department of Biochemistry": {"CAH03-01": 1}, "Department of Experimental Psychology": {"CAH04-01": 1}, "Department of Pharmacology": {"CAH02-02": 1},
    "Department of Physiology, Anatomy & Genetics": {"CAH03-01": .5, "CAH02-05": .5}, "Doctoral Training Centre (Medical Sciences)": {"CAH02-05": 1},
    "Blavatnik School of Government": {"CAH15-03": 1}, "Department of Economics": {"CAH15-02": 1}, "Department of Education": {"CAH22-01": 1},
    "Department of International Development": {"CAH15-02": .4, "CAH15-03": .3, "CAH15-01": .3},
    "Department of Politics and International Relations": {"CAH15-03": 1}, "Department of Social Policy and Intervention": {"CAH15-01": 1},
    "Department of Sociology": {"CAH15-01": 1}, "Faculty of Law": {"CAH16-01": 1}, "Oxford Internet Institute": {"CAH15-01": .5, "CAH11-01": .5},
    "Oxford School of Global and Area Studies": {"CAH19-04": .5, "CAH15-03": .5}, "Saïd Business School": {"CAH17-01": 1},
    "School of Anthropology and Museum Ethnography": {"CAH15-01": 1}, "School of Archaeology": {"CAH20-01": 1},
    "School of Geography and the Environment": {"CAH26-01": 1},
}
OX_UG_DIV = {  # undergraduate courses whose division the subject rule would get wrong
    "Biochemistry (Molecular and Cellular)": MED, "Earth Sciences (Geology)": MPLS, "Philosophy, Politics and Economics (PPE)": SOC,
    "Human Sciences": SOC, "History and Economics": HUM, "History and Politics": HUM,
}
SUBJ_DIV = {"CAH01-01": MED, "CAH02-05": MED, "CAH02-02": MED, "CAH04-01": MED, "CAH03-01": MPLS, "CAH07-01": MPLS, "CAH07-02": MPLS,
            "CAH09-01": MPLS, "CAH10-01": MPLS, "CAH10-03": MPLS, "CAH11-01": MPLS, "CAH26-01": SOC, "CAH15-01": SOC, "CAH15-02": SOC,
            "CAH15-03": SOC, "CAH16-01": SOC, "CAH17-01": SOC, "CAH22-01": SOC, "CAH20-01": HUM, "CAH20-02": HUM, "CAH19-01": HUM,
            "CAH19-04": HUM, "CAH25-01": HUM, "CAH25-02": HUM}


def ox_split(title):
    """'MSc in Advanced Computer Science' -> ('MSc', 'Advanced Computer Science')."""
    m = re.match(r"^((?:Executive |Postgraduate |Advanced )?[A-Z][A-Za-z.]*(?: (?:by|of|in)? ?(?:Research|Studies|Certificate|Diploma))?)"
                 r"(?: \+ (?:MSc|MPhil|DPhil))? in (.+)$", title)
    if m and len(m.group(1).split()) <= 4:
        return title[:len(title) - len(m.group(2)) - 4].strip(), m.group(2).strip()
    return "", title


def ox_level(r, award):
    if r["stage"] == "UG":
        return "UG"
    t, ct = r["title"], r["course_type"]
    if re.search(r"DPhil|EngD|DClinPsych|Doctor|\bCDT\b|\bDTP\b|\bIDLA\b", t) or "Doctorate" in ct:
        return "PGR"
    if re.search(r"by Research|MLitt|MRes", award) or "Research - Master" in ct:
        return "MRES"
    return "PGT"


def build_oxford():
    rows = list(csv.DictReader(open(ROOT / "oxford/data/sources/oxford_courses.csv", encoding="utf-8")))
    progs = []
    for r in rows:
        if r["stage"] == "UG":
            award, subject_title = r["award"], r["title"]
        else:
            award, subject_title = ox_split(r["title"])
            award = award or r["title"]  # MBA, BCL, Master of Public Policy: the title is the award
        lv = ox_level(r, award)
        depts = [d for d in r["dept"].split("; ") if d]
        fb = next((OX_DEPT_SUBJ[d] for d in depts if d in OX_DEPT_SUBJ), None)
        if fb is None and depts and OX_DIV.get(depts[0]) == MED:
            fb = {"CAH02-05": 1}
        subjects, how = classify(subject_title, fb)
        primary = max(subjects, key=subjects.get)
        group = next((OX_DIV[d] for d in depts if d in OX_DIV), None) or OX_UG_DIV.get(r["title"]) or SUBJ_DIV.get(primary, SOC)
        if any(d == "Oxford Lifelong Learning" for d in depts):
            group = CE
        dept = "; ".join(depts) if depts else ("Undergraduate courses" if lv == "UG" else "")
        p = programme(r["id"], r["title"], award, lv, dept, group, r["url"], subjects, how, OX_UKPRN)
        p["depts"] = depts or ([dept] if dept else [])
        progs.append(p)
    meta = dict(slug="oxford", uni="University of Oxford", short="Oxford", ukprn=OX_UKPRN,
                groups=[HUM, MPLS, MED, SOC, CE], groupLabel="All divisions", site="ox.ac.uk",
                levels={"UG": "Undergraduate", "PGT": "Taught master's, diplomas & certificates", "MRES": "Research master's", "PGR": "Doctoral"},
                source="University of Oxford undergraduate course listing and graduate course finder, read on 6 December 2026")
    write("oxford", meta, progs)


# ---------------------------------------------------------------- University of London
UOL = ["University College London", "King's College London", "London School of Economics", "Queen Mary University of London",
       "City St George's, University of London", "St George's, University of London", "Royal Holloway, University of London",
       "Goldsmiths, University of London", "Birkbeck, University of London", "SOAS University of London", "Royal Veterinary College",
       "Royal Central School of Speech and Drama"]
# the key each member's own page sits under (london/<key>/), in the order of UOL; the same keys as assets/nav.js
MEMBER_KEYS = ["ucl", "kcl", "lse", "qmul", "city-st-georges", "st-georges", "royal-holloway",
               "goldsmiths", "birkbeck", "soas", "rvc", "central"]
FAMILY_SLOT = {}  # subject family -> one of the four colour slots the page draws
for s in SUBJ.index:
    if s in sj.HEALTH:
        FAMILY_SLOT[s] = "PGR"
    elif s in sj.STEM:
        FAMILY_SLOT[s] = "UG"
    elif s in sj.ARTS_HUMS:
        FAMILY_SLOT[s] = "MRES"
    else:
        FAMILY_SLOT[s] = "PGT"


def member_rows(name, min_share=0.02):
    """One member institution's subject groups, as programmes."""
    uk = UNIS.index[UNIS.name == name]
    assert len(uk) == 1, name
    uk = uk[0]
    short = UNIS.loc[uk, "short"]
    progs = []
    for r in USUBJ[(USUBJ.ukprn == uk) & (USUBJ.share >= min_share)].itertuples():
        p = programme(slug(f"{short} {r.subject}"), f"{r.subject} at {short}", f"{round(r.share * 100)}% of graduates", "UG", name, name,
                      "", {r.cah2: 1.0}, "LEO subject group", uk)
        p["level"] = FAMILY_SLOT[r.cah2]
        p["share"] = round(float(r.share), 4)
        p["inst"] = short
        progs.append(p)
    return uk, short, progs


LEVELS = {"UG": "Science & engineering", "PGT": "Social sciences, law & business", "MRES": "Arts & humanities", "PGR": "Medicine & health"}
LEVELS_SHORT = {"UG": "Science", "PGT": "Social", "MRES": "Arts", "PGR": "Health"}


def build_member(key, name, min_share=0.02):
    """A page of its own for one member of the University of London: it is a university in its own right."""
    uk, short, progs = member_rows(name, min_share)
    meta = dict(slug=f"london-{key}", uni=name, short=short, groups=[name], groupLabel=name, site="",
                levels=LEVELS, levelShort=LEVELS_SHORT, member=key,
                source=f"DfE LEO graduate outcomes 2022-23: every subject group with at least {round(min_share * 100)}% of {short}'s graduates")
    write(f"london/{key}", meta, progs)


def build_london(min_share=0.02):
    progs = []
    for name in UOL:
        uk = UNIS.index[UNIS.name == name]
        assert len(uk) == 1, name
        uk = uk[0]
        short = UNIS.loc[uk, "short"]
        for r in USUBJ[(USUBJ.ukprn == uk) & (USUBJ.share >= min_share)].itertuples():
            subjects = {r.cah2: 1.0}
            p = programme(slug(f"{short} {r.subject}"), f"{r.subject} at {short}", f"{round(r.share * 100)}% of graduates", "UG", name, name,
                          "", subjects, "LEO subject group", uk)
            p["level"] = FAMILY_SLOT[r.cah2]
            p["share"] = round(float(r.share), 4)
            p["inst"] = short
            progs.append(p)
    meta = dict(slug="london", uni="University of London", short="University of London",
                groups=UOL, groupLabel="All member institutions", site="",
                levels={"UG": "Science & engineering", "PGT": "Social sciences, law & business", "MRES": "Arts & humanities", "PGR": "Medicine & health"},
                levelShort={"UG": "Science", "PGT": "Social", "MRES": "Arts", "PGR": "Health"},
                source="DfE LEO graduate outcomes 2022-23: each member institution's subject groups with at least 2% of its graduates")
    write("london", meta, progs)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("cambridge", "all"):
        build_cambridge()
    if which in ("oxford", "all") and (ROOT / "oxford/data/sources/oxford_courses.csv").exists():
        build_oxford()
    if which in ("london", "all"):
        build_london()
        for key, name in zip(MEMBER_KEYS, UOL):
            build_member(key, name)
