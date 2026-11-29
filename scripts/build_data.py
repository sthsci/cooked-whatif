"""
Build data.js (and data/programmes.json) for the map.

    python3 scripts/build_data.py

Inputs (all in data/sources/):
  * microsoft_ai_applicability_scores_v1.1.csv  - Tomlinson et al., "Working with AI" (CC BY 4.0)
  * ons_ashe_2026p_table14_7a_fulltime.json     - ONS ASHE 2026 provisional, Table 14.7a, full-time
                                                  gross annual pay by SOC 2020 (Open Government Licence v3.0)
  * imperial_course_finder_2027.json            - Imperial's public course finder, scraped Nov 2026
Assumptions: scripts/mapping.py
"""
import csv
import json
import re
import statistics
import sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import mapping as mp  # noqa: E402

SRC = ROOT / "data" / "sources"

# ------------------------------------------------------------------ sources
ai = {r["SOC Code"]: (r["title"], float(r["ai_applicability_score"]))
      for r in csv.DictReader(open(SRC / "microsoft_ai_applicability_scores_v1.1.csv", encoding="utf-8"))}
ashe = json.load(open(SRC / "ons_ashe_2026p_table14_7a_fulltime.json", encoding="utf-8"))
ashe.pop("_source", None)
courses = json.load(open(SRC / "imperial_course_finder_2027.json", encoding="utf-8"))

UK_MEDIAN_PAY = ashe["All employees"]["median"]
MEDIAN_AI = statistics.median(s for _, s in ai.values())


def uk_pay(code):
    """Full-time median for a SOC 2020 unit group, falling back to its minor group
    (3-digit) and then sub-major group (2-digit) when ONS suppresses the estimate."""
    for c in (code, code[:3], code[:2]):
        v = ashe.get(c)
        if v and v["median"]:
            return v["median"], c, v["desc"]
    raise KeyError(code)


def ai_score(codes):
    missing = [c for c in codes if c not in ai]
    if missing:
        raise KeyError(f"No AI applicability score for {missing}")
    return sum(ai[c][1] for c in codes) / len(codes)


# ------------------------------------------------------------------ occupations
occ = OrderedDict()
for key, (label, us, uk) in mp.OCCUPATIONS.items():
    pay, used, desc = uk_pay(uk)
    occ[key] = dict(key=key, label=label, x=round(ai_score(us), 4), y=round(pay),
                    us=[dict(code=c, title=ai[c][0], score=round(ai[c][1], 4)) for c in us],
                    uk=dict(code=uk, used=used, desc=desc, median=round(pay)))

refs = []
for label, (us, uk) in mp.REFERENCE_JOBS.items():
    pay, used, desc = uk_pay(uk)
    refs.append(dict(label=label, x=round(ai_score(us), 4), y=round(pay), uk=desc, ukCode=used,
                     us=", ".join(ai[c][0] for c in us)))

# ------------------------------------------------------------------ faculties
FACULTY = {
    "Engineering": ["aeronautics", "bioengineering", "chemical engineering", "civil and environmental engineering",
                    "computing", "dyson school of design engineering", "earth science and engineering",
                    "electrical and electronic engineering", "materials", "mechanical engineering",
                    "rca school of design", "hamlyn centre for medical robotics"],
    "Natural Sciences": ["chemistry", "life sciences", "mathematics", "physics", "centre for environmental policy",
                         "grantham institute"],
    "Medicine": ["brain sciences", "immunology and inflammation", "infectious disease",
                 "infectious disease epidemiology", "metabolism, digestion and reproduction", "surgery and cancer",
                 "national heart and lung institute", "school of public health", "school of medicine",
                 "institute of global health innovation", "nhs digital academy", "pears cumbria school of medicine"],
    "Business School": ["imperial business school"],
    "Languages & Communication": ["science communication unit", "centre for languages, culture and communication"],
}


def norm_dept(d):
    return re.sub(r"^department of ", "", d.strip().lower())


def faculty_of(dept):
    n = norm_dept(dept)
    for fac, names in FACULTY.items():
        if n in names:
            return fac
    raise KeyError(dept)


def pretty_dept(d):
    small = {"and", "of", "for", "in"}
    words = d.strip().split()
    out = []
    for i, w in enumerate(words):
        lw = w.lower()
        if lw in ("nhs", "rca"):
            out.append(lw.upper())
        elif i and lw in small:
            out.append(lw)
        else:
            out.append(lw[:1].upper() + lw[1:])
    return " ".join(out)


PRIMARY_DEPT = {  # where the course finder lists several departments
    "applications-innovation": "department of computing",
    "cleantech-innovation": "dyson school of design engineering",
    "digital-health-leadership": "department of surgery and cancer",
    "health-policy": "institute of global health innovation",
    "responsible-mining-metals-finance": "department of earth science and engineering",
    "sustainable-energy-futures": "department of mechanical engineering",
    "medical-biosciences-management": "school of medicine",
    "mathematics-computer-science-meng": "department of computing",
    "mathematics-computer-science-beng": "department of computing",
    "mathematics-computer-science-ai-meng": "department of computing",
    "mathematics-computer-science-ai-beng": "department of computing",
    "bacterial-pathogenesis-infection": "department of infectious disease",
    "molecular-basis-of-human-disease": "department of metabolism, digestion and reproduction",
    "epidemiology-evolution-control-infectious-diseases": "school of public health",
    "respiratory-cardiovascular-science": "national heart and lung institute",
    "innovation-design-engineering": "dyson school of design engineering",
    "medical-robotics": "hamlyn centre for medical robotics",
    "clinical-robotics-ai": "hamlyn centre for medical robotics",
    "computational-biomedicine-brain-sciences": "department of brain sciences",
    "computational-biomedicine-genomics": "national heart and lung institute",
}


def clean_title(t):
    t = re.sub(r"^(MSc|BSc)\s+", "", t)
    t = re.sub(r"\s*\((MSc|PG Dip)\)\s*$", "", t)
    t = re.sub(r"\s+(MRes|MSc)$", "", t)
    t = t.replace("(MBBS 4YFT)", "").replace("–", "-").strip()
    return re.sub(r"\s+", " ", t)


# ------------------------------------------------------------------ programmes
def resolve_mix(key):
    if key in mp.M:
        base = dict(mp.M[key])
    elif key in mp.VARIANTS:
        parent, tilt = mp.VARIANTS[key]
        share, tmix = mp.TILTS[tilt]
        base = {k: v * (1 - share) for k, v in mp.M[parent].items()}
        for k, v in tmix.items():
            base[k] = base.get(k, 0) + v * share
    else:
        raise KeyError(f"No career mix for {key}")
    total = sum(base.values())
    if abs(total - 1) > 0.011:
        print(f"  note: mix for {key} sums to {total:.3f}; normalising", file=sys.stderr)
    for k in base:
        if k not in occ:
            raise KeyError(f"{key}: unknown occupation {k}")
    return {k: v / total for k, v in sorted(base.items(), key=lambda kv: -kv[1])}


def place(mixd):
    x = sum(w * occ[k]["x"] for k, w in mixd.items())
    y = sum(w * occ[k]["y"] for k, w in mixd.items())
    return round(x, 4), round(y)


LEVEL = {"Undergraduate": "UG", "Postgraduate taught": "PGT"}
progs = []
ug_groups = OrderedDict()
for c in courses:
    slug = c["url"].rstrip("/").split("/")[-1]
    if slug in mp.SKIP:
        continue
    title = clean_title(c["title"])
    depts = c["depts"]
    primary = PRIMARY_DEPT.get(slug, depts[0])
    rec = dict(id=slug, title=title, awards=c["quals"], dept=pretty_dept(primary),
               depts=[pretty_dept(d) for d in depts], faculty=faculty_of(primary),
               url="https://www.imperial.ac.uk" + c["url"],
               modes=sorted(set(m.capitalize() for m in c.get("modes", []))))
    if slug in mp.MOVE_TO_DOCTORAL:
        rec.update(level="PGR", title="Intercalated PhD for medical students", awards=["MBBS/PhD"])
        progs.append(rec)
        continue
    rec["level"] = LEVEL[c["type"]]
    if rec["level"] == "UG":
        g = ug_groups.setdefault(title, [])
        g.append(rec)
    else:
        progs.append(rec)

for title, recs in ug_groups.items():
    first = recs[0]
    mixes = {json.dumps(resolve_mix(r["id"]), sort_keys=True) for r in recs}
    if len(mixes) > 1:
        raise ValueError(f"UG variants of {title} have different mixes")
    awards = []
    for r in recs:
        for a in r["awards"]:
            if a not in awards:
                awards.append(a)
    first = dict(first, awards=awards, ids=[r["id"] for r in recs],
                 urls=[r["url"] for r in recs])
    progs.append(first)

for pid, title, award, dept, url in mp.DOCTORAL:
    progs.append(dict(id=pid, title=title, awards=[award], dept=dept, depts=[dept], faculty=faculty_of(dept),
                      url=url, modes=[], level="PGR"))

# Same title at the same level (e.g. an MSc and an MRes): add the award to tell them apart.
seen = {}
for p in progs:
    seen.setdefault((p["level"], p["title"]), []).append(p)
for (lv, t), ps in seen.items():
    if len(ps) > 1:
        for p in ps:
            p["title"] = f"{t} ({'/'.join(p['awards'])})"
for p in progs:
    if p["id"] == "business-mres":
        p["title"] = "Business Research (MRes)"

for p in progs:
    m = resolve_mix(p["id"])
    p["x"], p["y"] = place(m)
    p["mix"] = [[k, round(w, 4)] for k, w in m.items()]

LEVEL_ORDER = {"UG": 0, "PGT": 1, "PGR": 2}
progs.sort(key=lambda p: (LEVEL_ORDER[p["level"]], p["title"]))

meta = dict(
    built="2026-11-29",
    ukMedianPay=round(UK_MEDIAN_PAY),
    medianAI=round(MEDIAN_AI, 4),
    aiAll=sorted(round(sc, 4) for _, sc in ai.values()),
    counts={lv: sum(p["level"] == lv for p in progs) for lv in LEVEL_ORDER},
    sources=dict(
        ai="Tomlinson, Jaffe, Wang, Counts & Suri (2025). Working with AI: Measuring the Applicability of "
           "Generative AI to Occupations. arXiv:2507.07935. Data v1.1, github.com/microsoft/working-with-ai (CC BY 4.0).",
        pay="Office for National Statistics, Annual Survey of Hours and Earnings 2026 (provisional), Table 14.7a: "
            "gross annual pay of full-time employees by SOC 2020 unit group. Open Government Licence v3.0.",
        courses="Imperial College London course finder (imperial.ac.uk/study/courses), 2027 entry, "
                "and doctoral 'Choose a course' pages, retrieved 29 November 2026.",
    ),
)

out = dict(meta=meta, occupations=occ, references=refs, programmes=progs)
(ROOT / "data" / "programmes.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
(ROOT / "data.js").write_text("window.COOKED = " + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + ";\n",
                              encoding="utf-8")

# ------------------------------------------------------------------ report
print(f"{len(progs)} programmes: {meta['counts']}  | median AI {MEDIAN_AI:.3f} | UK median pay £{UK_MEDIAN_PAY:,.0f}")
fallbacks = [(k, o["uk"]) for k, o in occ.items() if o["uk"]["used"] != o["uk"]["code"]]
for k, u in fallbacks:
    print(f"  pay fallback: {k} {u['code']} -> {u['used']} ({u['desc']})")
for r in refs:
    print(f"  ref {r['label']:<20} x={r['x']:.3f} £{r['y']:,} [{r['ukCode']} {r['uk']}]")
