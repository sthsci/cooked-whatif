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
import math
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


# extra sources for the explorer
physical = {r["soc2018"]: float(r["physical_share"])
            for r in csv.DictReader(open(SRC / "microsoft_physical_share.csv", encoding="utf-8"))}
jobs = {}
for r in csv.DictReader(open(SRC / "ons_ashe_jobs_2021_2026.csv", encoding="utf-8")):
    f = lambda v: float(v) if v not in ("", None) else None
    jobs[r["soc2020"]] = (f(r["jobs_all_2021r_thousands"]), f(r["jobs_all_2026p_thousands"]), f(r["jobs_female_2026p_thousands"]))
durations = json.load(open(SRC / "imperial_course_durations_2027.json", encoding="utf-8"))
YEARS_OF = {}
for label, urls in durations.items():
    yrs = int(label.split()[0])
    for u in urls:
        YEARS_OF.setdefault(u.rstrip("/").split("/")[-1], []).append(yrs)


def uk_upper(code):
    """Full-time 75th-percentile pay, with the same fallback as uk_pay."""
    for c in (code, code[:3], code[:2]):
        v = ashe.get(c)
        if v and v.get("p75"):
            return v["p75"]
    raise KeyError(code)


def uk_jobs(code):
    """(jobs 2026 in thousands, growth 2021->2026, female share 2026), each falling back to the
    parent group when ONS suppresses a unit-group count."""
    size = growth = women = None
    for c in (code, code[:3], code[:2]):
        j21, j26, f26 = jobs.get(c, (None, None, None))
        if size is None and (j26 or j21):
            size = j26 or j21
        if growth is None and j21 and j26:
            growth = j26 / j21 - 1
        if women is None and j26 and f26 is not None:
            women = f26 / j26
    return size, growth, women


# ------------------------------------------------------------------ occupations
occ = OrderedDict()
for key, (label, us, uk) in mp.OCCUPATIONS.items():
    pay, used, desc = uk_pay(uk)
    size, growth, women = uk_jobs(uk)
    occ[key] = dict(key=key, label=label, x=round(ai_score(us), 4), y=round(pay),
                    family=mp.FAMILY[key],
                    p75=round(uk_upper(uk)),
                    physical=round(sum(physical[c] for c in us) / len(us), 4),
                    jobsK=size, growth=round(growth, 4), women=round(women, 4),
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
               modes=sorted(set(m.capitalize() for m in c.get("modes", []))),
               subjects=list(c.get("subjects", [])), years=min(YEARS_OF.get(slug, [0])) or None)
    if slug in mp.MOVE_TO_DOCTORAL:
        rec.update(level="PGR", title="Intercalated PhD for medical students", awards=["MBBS/PhD"],
                   subjects=mp.DOCTORAL_SUBJECTS[slug])
        progs.append(rec)
        continue
    rec["level"] = LEVEL[c["type"]]
    if rec["level"] == "PGT" and "MRes" in rec["awards"]:
        rec["level"] = "MRES"  # research master's: a different animal from a taught MSc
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
    subjects = sorted({s for r in recs for s in r["subjects"]})
    yrs = [r["years"] for r in recs if r["years"]]
    first = dict(first, awards=awards, ids=[r["id"] for r in recs],
                 urls=[r["url"] for r in recs], subjects=subjects,
                 years=min(yrs) if yrs else None, yearsMax=max(yrs) if yrs else None)
    progs.append(first)

for pid, title, award, dept, url in mp.DOCTORAL:
    progs.append(dict(id=pid, title=title, awards=[award], dept=dept, depts=[dept], faculty=faculty_of(dept),
                      url=url, modes=[], level="PGR", subjects=mp.DOCTORAL_SUBJECTS[pid],
                      years=mp.DOCTORAL_YEARS[award]))

# ------------------------------------------------------------------ explorer dimensions
ON_ALWAYS = {"Academia", "School teaching"}
SCI_ENG = {"Engineering", "Physical science", "Life science", "Environment", "Clinical & health"}


def home_families(p):
    fams = set()
    for s in p["subjects"] + mp.SUBJECT_EXTRA.get(p["id"], []):
        fams.update(mp.SUBJECT_FAMILIES[s])
    t = p["title"].lower()
    for rx, fs in mp.TITLE_FAMILIES:
        if re.search(rx, t):
            fams.update(fs)
    return fams


def rating(p):
    if p["id"] in mp.RATING_OVERRIDES:
        return mp.RATING_OVERRIDES[p["id"]]
    a, m = mp.DEPT_RATINGS[p["dept"]]
    t = p["title"].lower()
    for rx, da, dm in mp.RATING_KEYWORDS:
        if re.search(rx, t):
            a += da; m += dm
    da, dm = mp.LEVEL_RATING.get(p["level"], (0, 0)); a += da; m += dm
    for aw in p["awards"]:
        da, dm = mp.AWARD_RATING.get(aw, (0, 0)); a += da; m += dm
    clamp = lambda v: int(max(0, min(100, round(v))))
    return clamp(a), clamp(m)


def dimensions(p, m):
    home = home_families(p)
    fam_w = {}
    for k, w in m.items():
        fam_w[occ[k]["family"]] = fam_w.get(occ[k]["family"], 0) + w

    def on(f):
        return f in home or f in ON_ALWAYS or (f == "R&D management" and home & SCI_ENG)
    entropy = -sum(w * math.log(w) for w in fam_w.values() if w > 0)
    applied, maths = rating(p)
    wsum = lambda key: sum(w * occ[k][key] for k, w in m.items())
    return dict(
        ai=round(wsum("x"), 4),
        pay=round(wsum("y")),
        upside=round(wsum("p75")),
        market=round(math.exp(sum(w * math.log(occ[k]["jobsK"]) for k, w in m.items())), 1),
        women=round(100 * wsum("women"), 1),
        physical=round(100 * wsum("physical"), 1),
        breadth=round(math.exp(entropy), 2),
        pivot=round(100 * sum(w for f, w in fam_w.items() if not on(f)), 1),
        city=round(100 * (fam_w.get("Finance", 0) + m.get("consultant", 0)), 1),
        academia=round(100 * fam_w.get("Academia", 0), 1),
        applied=applied,
        maths=maths,
        years=p.get("years"),
        field=mp.FIELD_OF_FACULTY[p["faculty"]],
        home=sorted(home),
    )


# Same title at the same level (e.g. an MSc and an MRes): add the award to tell them apart.
seen = {}
for p in progs:
    seen.setdefault(("PG" if p["level"] in ("PGT", "MRES") else p["level"], p["title"]), []).append(p)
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
    p["dims"] = dimensions(p, m)

LEVEL_ORDER = {"UG": 0, "PGT": 1, "MRES": 2, "PGR": 3}

# ------------------------------------------------------------------ PCA
# Standardised PCA over the continuous dimensions. Pay, and market size are logged first.
# Pay upside is left out because it is almost collinear with typical pay (it would count pay twice).
import numpy as np  # noqa: E402
PCA_DIMS = ["ai", "pay", "market", "women", "physical", "breadth", "pivot", "city", "academia", "applied", "maths"]
PCA_LOG = {"pay", "market"}
X = np.array([[math.log(p["dims"][k]) if k in PCA_LOG else p["dims"][k] for k in PCA_DIMS] for p in progs], dtype=float)
mu, sd = X.mean(axis=0), X.std(axis=0)
Z = (X - mu) / sd
U, S, Vt = np.linalg.svd(Z, full_matrices=False)
explained = (S ** 2) / (S ** 2).sum()
V = Vt.T
for j in range(V.shape[1]):  # sign convention: the biggest loading of each component is positive
    if V[np.argmax(np.abs(V[:, j])), j] < 0:
        V[:, j] *= -1
scores = Z @ V
for i, p in enumerate(progs):
    for j in range(3):
        p["dims"][f"pc{j + 1}"] = round(float(scores[i, j]), 3)
corr = np.corrcoef(Z, rowvar=False)
PCA = dict(
    dims=PCA_DIMS, logDims=sorted(PCA_LOG), n=len(progs),
    explained=[round(float(e), 4) for e in explained],
    loadings=[{k: round(float(V[d, j]), 4) for d, k in enumerate(PCA_DIMS)} for j in range(4)],
    corr=[[round(float(c), 3) for c in row] for row in corr],
)
progs.sort(key=lambda p: (LEVEL_ORDER[p["level"]], p["title"]))

meta = dict(
    built="2026-11-29",
    ukMedianPay=round(UK_MEDIAN_PAY),
    medianAI=round(MEDIAN_AI, 4),
    aiAll=sorted(round(sc, 4) for _, sc in ai.values()),
    counts={lv: sum(p["level"] == lv for p in progs) for lv in LEVEL_ORDER},
    pca=PCA,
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
