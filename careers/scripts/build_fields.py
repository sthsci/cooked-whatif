#!/usr/bin/env python3
"""The five fields of the career paths page: counts over groups from ORCID job titles and INSPIRE positions.

Reads careers/data/raw/fields/ (orcid_fields.py, ror.py) and careers/data/raw/inspire/ (inspire.py). Writes
careers/fields.js (window.FIELDS) and careers/data/fields_*.csv. Only aggregates are written; an employer is named
only where at least MIN_NAMED people share it, and a group of fewer than MIN_GROUP people gets no share.

Rules, the same for every field:
  who          a PhD entry whose title or department names the field, ended 2001-2021 (orcid_fields.py)
  physics      theory or experiment: by the PhD's own words, else by the words in keywords and paper titles, whichever
               side has more; people with neither are counted but left out of both fields
  a job        an employment entry with a start year after the PhD; jobs.py sorts employer and title into kinds.
               Student posts are dropped; a research assistant after the PhD counts as fixed-term research; visiting, adjunct and honorary posts count only if nothing else is listed
  a year       the job that covers it; with several, the one that started last, but a faculty post at a university is
               not overruled by a later side post in the same sector
  years to     the first faculty or group-leader post after the PhD; people who held one before the PhD ended are
               left out of the curve; people are followed until their listed jobs stop (Kaplan-Meier, bootstrap band)

Run with python3 -I careers/scripts/build_fields.py
"""
import collections
import csv
import datetime
import json
import math
import random
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jobs  # noqa: E402
from ror import key as ror_key, lines  # noqa: E402

CAR = Path(__file__).resolve().parent.parent
RAW, OUT = CAR / "data" / "raw", CAR / "data"
NOW = 2026
MIN_NAMED, MIN_GROUP = 3, 30
BOOT = 400
LAST = 15   # years after the PhD shown
FIELDS = ["maths", "computing", "theory", "experiment", "life"]
NAME = {"maths": "Mathematics", "computing": "Computing", "theory": "Theoretical physics", "experiment": "Experimental physics",
        "life": "Life sciences"}
KINDS = ["lead", "postdoc", "acad", "company", "public"]

REG = ["uk", "eu", "us", "anz", "ca", "sa", "ea", "me", "other"]
REGION = {"GB": "uk", "US": "us", "CA": "ca", "AU": "anz", "NZ": "anz"}
REGION |= dict.fromkeys("CN JP KR TW HK MO MN".split(), "ea")
REGION |= dict.fromkeys("IN SG ID VN TH MY PK BD LK PH NP MM KH LA BN BT MV AF".split(), "sa")
REGION |= dict.fromkeys("IR TR IL SA EG AE QA JO LB KW OM BH IQ SY PS YE".split(), "me")
REGION |= dict.fromkeys("AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE".split(), "eu")
region = lambda cc: REGION.get((cc or "").upper(), "other")

SUB = [   # the life sciences by the words of the PhD; the first that matches
    ("immunology", "Immunology", r"immun"), ("neuro", "Neuroscience", r"neuro|brain"),
    ("micro", "Microbiology and virology", r"microbio|virolog|parasit|bacterio"),
    ("genetics", "Genetics and genomics", r"genet|genom"),
    ("biochem", "Biochemistry", r"biochem|bioqu[ií]m|biochim|structural bio"),
    ("cellmol", "Cell and molecular biology", r"cell|molecular|celular"),
    ("physio", "Physiology and pharmacology", r"physiol|pharmac|fisiol"),
    ("biology", "Biology, not specified", r"biolog|life sci|bioscien|ci[eê]n?cias biol|biomed"),
]
THEORY = re.compile(r"theor(?!.*experiment)|te[oó]ric|théor|mathematical phys|f[ií]sica matem|string|quantum field|cosmolog|computational", re.I)
EXPERIMENT = re.compile(r"experiment|applied phys|f[ií]sica aplicada|instrument|spectroscop|accelerator|detector|laser|optic|photonic|semiconduct|nano|surface|plasma", re.I)


def wilson(k, n, z=1.96):
    p = k / n
    d, c = 1 + z * z / n, p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [max(0.0, round(100 * (c - h) / d, 1)), min(100.0, round(100 * (c + h) / d, 1))]


def share(k, n):
    """[per cent, low, high, k, n], or only the counts for a group too small to have a share."""
    return [round(100 * k / n, 1), *wilson(k, n), k, n] if n >= MIN_GROUP else [None, None, None, k, n]


def middle_half(v):
    """The first and third quartile, as values that occur in the data."""
    v = sorted(v)
    return [v[round(q * (len(v) - 1))] for q in (.25, .75)]


# ---- one person ------------------------------------------------------------------------------------------------------
def kind(e, types):
    emp, p = jobs.employer(e["org"], types.get(ror_key(e))), jobs.post(e["role"])
    if p in ("student", "second", "assistant"):
        return p, emp
    if emp == "company":
        return "company", emp
    if emp in ("school", "government", "other"):
        return ("postdoc" if p == "postdoc" else "public"), emp
    if emp == "health":
        return (p if p in ("lead", "postdoc") else "public"), emp
    if p in ("lead", "postdoc"):
        return p, emp
    if emp in ("university", "institute"):
        return "acad", emp
    return ("company", "company") if jobs.commercial(e["role"]) else ("public", emp)


def person(r, types):
    end, J, before = r["phd"]["end"], [], False
    # some people list their postdoc under education
    extra = [e for e in r["edu"] if jobs.POSTDOC.search(e["role"] or "")]
    for e in r["emp"] + extra:
        if not e["start"] or not e["org"] or e["start"] > NOW:
            continue
        k, emp = kind(e, types)
        stop = min(e["end"] or NOW, NOW)
        if k == "lead" and e["start"] < end:
            before = True
        if k == "assistant":   # a student post before the PhD ended, a fixed-term one after it
            k = "student" if e["start"] < end else "postdoc" if re.search("research", e["role"], re.I) else "acad"
        if k == "student" or stop < end or (stop == end and e["start"] < end):
            continue
        J.append({"k": k, "emp": emp, "start": max(e["start"], end), "s0": e["start"], "end": max(stop, e["start"]), "open": not e["end"],
                  "cc": e["cc"], "org": e["org"], "role": e["role"]})
    J.sort(key=lambda j: (j["start"], j["end"]))
    main = [j for j in J if j["k"] != "second"] or [dict(j, k="acad") for j in J if j["emp"] != "company"]

    def at(y):
        on = [j for j in main if j["start"] <= y <= j["end"]]
        if not on:
            return None
        top = max(on, key=lambda j: (j["start"], KINDS[::-1].index(j["k"])))
        if top["k"] in ("acad", "postdoc"):
            top = next((j for j in reversed(on) if j["k"] == "lead"), top)
        return top

    leads = [j["start"] for j in main if j["k"] == "lead"]
    first = min(leads) - end if leads else None
    last = max((j["end"] for j in main), default=end)
    # years as a postdoc before the first faculty post and within ten years of the PhD: calendar years covered, a post begun
    # and ended in one year is half a year
    until = end + min(10, first if first is not None else 10)
    spells = [(j["start"], min(j["end"], until)) for j in main if j["k"] == "postdoc" and j["start"] <= until]
    years = set()
    for a, b in spells:
        years |= set(range(a, b))
    pd = len(years) + (0.5 if spells and not years else 0)
    return {"f": r["f"], "end": end, "cc": r["phd"]["cc"], "reg": region(r["phd"]["cc"]), "main": main, "at": at, "first": first, "before": before,
            "last": last, "n_post": len(spells), "pd_years": pd, "any": bool(main), "listed": bool(r["emp"])}


# ---- groups ------------------------------------------------------------------------------------------------------------
def curve(P):
    """Share with a first faculty or group-leader post by each year since the PhD (Kaplan-Meier)."""
    ev = []
    for p in P:
        if p["first"] is not None:
            ev.append((p["first"], 1))
        elif p["any"]:
            ev.append((p["last"] - p["end"] + 1, 0))
    S, out = 1.0, []
    for t in range(LAST + 1):
        risk, d = sum(u >= t for u, _ in ev), sum(u == t and k for u, k in ev)
        S *= 1 - d / risk if risk else 1
        out.append(100 * (1 - S))
    return out


def curve_ci(P, rng):
    runs = [curve([rng.choice(P) for _ in P]) for _ in range(BOOT)]
    q = lambda t, a: sorted(r[t] for r in runs)[int(a * BOOT)]
    return [[round(q(t, .025), 1), round(q(t, .975), 1)] for t in range(LAST + 1)]


def summary(P, rng):
    """The figures every field gets."""
    o = {"n": len(P), "listed": sum(p["any"] for p in P)}
    by = []
    for t in range(0, LAST + 1):
        g = [p for p in P if p["end"] + t <= NOW - 1]
        c = collections.Counter(a["k"] if (a := p["at"](p["end"] + t)) else "none" for p in g)
        by.append([len(g)] + [c[k] for k in KINDS] + [c["none"]])
    o["by_year"] = by
    ten = [p for p in P if p["end"] + 10 <= NOW - 1]
    at10 = [(p, a) for p in ten if (a := p["at"](p["end"] + 10))]
    c = collections.Counter(a["k"] for _, a in at10)
    o["ten"] = {k: share(c[k], len(at10)) for k in KINDS}
    o["ten_n"], o["ten_none"] = len(ten), share(len(ten) - len(at10), len(ten))
    # everyone who has listed any job: did they ever hold a faculty post, ever work for a company
    A = [p for p in P if p["any"]]
    o["ever_company"] = share(sum(any(j["k"] == "company" for j in p["main"]) for p in A), len(A))
    C = [p for p in A if not p["before"]]
    o["before"] = share(len(A) - len(C), len(A))
    o["curve"], o["curve_ci"], o["curve_n"] = [round(v, 1) for v in curve(C)], curve_ci(C, rng), len(C)
    first = sorted(p["first"] for p in C if p["first"] is not None and p["end"] <= NOW - 11 and p["first"] <= 10)
    o["first"] = {"n": len(first), "median": statistics.median(first), "q": middle_half(first)} if len(first) >= MIN_GROUP else None
    # the postdoc years: among people with a job listed ten years on
    T = [p for p, _ in at10]
    n_post = collections.Counter(min(p["n_post"], 4) for p in T)
    o["posts"] = [n_post[i] for i in range(5)]
    o["postdoc"] = share(sum(p["n_post"] > 0 for p in T), len(T))
    y = sorted(p["pd_years"] for p in T if p["n_post"])
    o["pd_years"] = {"n": len(y), "median": statistics.median(y), "q": middle_half(y)} if len(y) >= MIN_GROUP else None
    gl = [p for p in T if p["first"] is not None and p["first"] <= 10 and not p["before"]]
    o["lead_postdoc"] = share(sum(p["n_post"] > 0 for p in gl), len(gl))
    # countries: people whose PhD and jobs have a country, seen ten years on
    M = [(p, a) for p, a in at10 if p["cc"] and a["cc"]]
    away = [(p, a) for p, a in M if any(j["cc"] and j["cc"] != p["cc"] and j["start"] <= p["end"] + 10 for j in p["main"])]
    back = sum(a["cc"] == p["cc"] for p, a in away)
    o["abroad"] = {"ever": share(len(away), len(M)), "at10": share(sum(a["cc"] != p["cc"] for p, a in M), len(M)), "back": share(back, len(away))}
    o["regions"] = []
    for r in REG:
        g = [(p, a) for p, a in at10 if p["reg"] == r]
        if len(g) < MIN_GROUP:
            continue
        w = [(p, a) for p, a in M if p["reg"] == r]
        aw = [(p, a) for p, a in away if p["reg"] == r]
        o["regions"].append({"key": r, "n": len(g), **{k: share(sum(a["k"] == k for _, a in g), len(g)) for k in ("lead", "company", "postdoc")},
                             "ever": share(len(aw), len(w)), "back": share(sum(a["cc"] == p["cc"] for p, a in aw), len(aw))})
    # what the jobs outside universities and institutes are: the latest job of everyone who has one there
    lastjob = [(p, p["main"][-1] if p["at"](NOW) is None else p["at"](NOW)) for p in A]
    outside = [j for _, j in lastjob if j["k"] in ("company", "public")]
    o["outside"] = {"n": len(outside), "of": len(lastjob), "share": share(len(outside), len(lastjob)),
                    "emp": dict(collections.Counter("company" if j["k"] == "company" else j["emp"] or "other" for j in outside)),
                    "work": dict(collections.Counter(jobs.work(j["role"]) for j in outside)),
                    "work_company": dict(collections.Counter(jobs.work(j["role"]) for j in outside if j["k"] == "company"))}
    names = collections.defaultdict(set)
    for i, p in enumerate(P):
        for j in p["main"]:
            if j["k"] == "company":
                names[clean(j["org"])].add(i)
    o["companies"] = sorted(([k, len(v)] for k, v in names.items() if len(v) >= MIN_NAMED and k), key=lambda x: (-x[1], x[0]))[:14]
    return o


BRANDS = ["Google", "Microsoft", "IBM", "Amazon", "Intel", "Siemens", "Novartis", "Roche", "Samsung", "Huawei", "Pfizer", "AstraZeneca", "GlaxoSmithKline", "Genentech",
          "Philips", "Bosch", "Nokia", "Apple", "Facebook", "Meta", "Nvidia", "Oracle", "Yahoo", "Sanofi", "Bayer", "Novo Nordisk", "Illumina", "Thermo Fisher", "ASML", "NTT", "Hitachi",
          "Toshiba", "Sony", "SAP", "Ericsson", "Qualcomm", "Adobe", "Thales", "Airbus", "Boeing", "Schlumberger", "Shell", "Bloomberg", "Goldman Sachs", "Elsevier", "Springer Nature"]


def clean(org):
    o = re.sub(r"\s*\([^)]*\)", "", org or "").strip()
    for b in BRANDS:
        if re.search(rf"\b{re.escape(b)}\b", o, re.I):
            return b
    if re.search(r"self[ -]?employ|freelanc|independent", o, re.I):
        return ""
    return re.sub(r",? (inc|ltd|llc|gmbh|corp|corporation|plc|ag|limited)\.?$", "", o, flags=re.I)


# ---- physics: theory or experiment -------------------------------------------------------------------------------------
def split_physics(R):
    E = json.loads((RAW / "fields" / "evidence_physics.json").read_text())
    import hashlib
    score = collections.defaultdict(lambda: [0, 0])
    for q in E.values():
        for i in q["ids"]:
            score[hashlib.sha256(("orcid:" + i).encode()).hexdigest()[:16]][q["side"] == "experiment"] += 1
    side, check, how = {}, collections.Counter(), collections.Counter()
    for r in R:
        if r["f"] != "physics":
            continue
        text = " ".join(x for x in (r["phd"]["role"], r["phd"]["dept"]) if x)
        t, x = bool(THEORY.search(text)), bool(EXPERIMENT.search(text))
        named = "theory" if t and not x else "experiment" if x and not t else None
        a, b = score[r["k"]]
        words = "theory" if a > b else "experiment" if b > a else None
        side[r["k"]] = named or words
        how["named" if named else "words" if words else "neither"] += 1
        if named and words:
            check[(named, words)] += 1
    n = sum(check.values())
    return side, {"how": dict(how), "checked": n, "agree": share(check[("theory", "theory")] + check[("experiment", "experiment")], n) if n else None,
                  "table": [[a, b, v] for (a, b), v in sorted(check.items())]}


# ---- INSPIRE -------------------------------------------------------------------------------------------------------------
TH = {"hep-th", "hep-ph", "gr-qc", "hep-lat", "math-ph", "nucl-th"}
EX = {"hep-ex", "nucl-ex", "physics.ins-det", "physics.acc-ph"}


def inspire(rng):
    I = json.loads((RAW / "inspire" / "institutions.json").read_text())
    yr = lambda x: int(x) if x and x.isdigit() and 1950 < int(x) <= NOW else None
    G, skipped = {"theory": [], "experiment": []}, collections.Counter()
    for l in open(RAW / "inspire" / "people.jsonl"):
        r = json.loads(l)
        ph = [p for p in r["pos"] if p["rank"] == "PHD" and yr(p["end"])]
        if not ph:
            skipped["no year for the end of the PhD"] += 1
            continue
        end = max(yr(p["end"]) for p in ph)
        if not 2001 <= end <= 2016:
            continue
        c = set(r["cats"])
        if c & TH and c & EX:
            skipped["both theory and experiment"] += 1
            continue
        if not c & (TH | EX):
            skipped["no category of theory or experiment"] += 1
            continue
        later = [p for p in r["pos"] if p["rank"] not in ("PHD", "MASTER", "UNDERGRADUATE")]
        lead = [yr(p["start"]) for p in later if p["rank"] in ("JUNIOR", "SENIOR")]
        posts = [p for p in later if p["rank"] == "POSTDOC"]
        dated = [y for y in lead if y]
        ends = [yr(p["end"]) or (NOW if p["current"] else yr(p["start"])) for p in later]
        G["theory" if c & TH else "experiment"].append({
            "end": end, "first": max(0, min(dated) - end) if dated else None, "undated": bool(lead) and not dated, "any": bool(later),
            "last": max([e for e in ends if e] + [end]), "n_post": len(posts), "cc": next((I.get(p["rec"] or "", {}).get("cc") for p in ph), None),
            "posts_cc": {I.get(p["rec"] or "", {}).get("cc") for p in later} - {None}})
    out = {}
    for k, P in G.items():
        n = len(P)
        got = sum(p["first"] is not None and p["first"] <= 10 for p in P)
        y = [p["first"] for p in P if p["first"] is not None and p["first"] <= 10]
        # as a floor: everyone counts, including people with nothing listed after the PhD
        cum = [round(100 * sum(p["first"] is not None and p["first"] <= t for p in P) / n, 1) for t in range(LAST + 1)]
        out[k] = {"n": n, "by10": share(got, n), "median": statistics.median(y), "q": middle_half(y),
                  "none_after": share(sum(not p["any"] for p in P), n), "undated": share(sum(p["undated"] for p in P), n), "cum": cum,
                  "postdoc": share(sum(p["n_post"] > 0 for p in P), n), "posts": [sum(min(p["n_post"], 4) == i for p in P) for i in range(5)],
                  "lead_postdoc": share(sum(p["n_post"] > 0 for p in P if p["first"] is not None and p["first"] <= 10), got),
                  "posts_lead": statistics.mean(p["n_post"] for p in P if p["first"] is not None and p["first"] <= 10)}
        out[k]["posts_lead"] = round(out[k]["posts_lead"], 2)
    out["skipped"] = dict(skipped)
    return out


# ---- United States, official figures (read on the pages named here on 25 December 2026) -----------------------------------
OFFICIAL = {
    "year": 2024,
    "rows": {   # postdoc: % of those with a definite plan in the US; industry, academia: % of those with a definite job that is not a postdoc
        "maths": {"name": "Mathematics and statistics", "postdoc": 42.8, "industry": 49.5, "academia": 38.5, "pay": [150000, 68000, 70000]},
        "computing": {"name": "Computer and information sciences", "postdoc": 25.1, "industry": 65.4, "academia": 27.6, "pay": [180000, 100000, 70000]},
        "physics": {"name": "Physical sciences (physics, chemistry, astronomy)", "postdoc": 54.8, "industry": 70.7, "academia": 17.9, "pay": [120000, 65140, 65000]},
        "life": {"name": "Biological and biomedical sciences", "postdoc": 64.6, "industry": 51.9, "academia": 30.6, "pay": [120000, 71000, 60000]},
    },
    "links": {"academia": "https://ncses.nsf.gov/pubs/nsf26315/figure/13", "industry": "https://ncses.nsf.gov/pubs/nsf26315/figure/14",
              "postdoc": "https://ncses.nsf.gov/pubs/nsf26315/figure/15", "pay": "https://www.ncses.nsf.gov/pubs/nsf26312"},
}


def title_check():
    """The second reading of random jobs (data/title_check.csv: read as, sorted as, jobs), or None if there is none yet."""
    p = OUT / "title_check.csv"
    if not p.exists():
        return None
    T = {(r["read_as"], r["sorted_as"]): int(r["jobs"]) for r in csv.DictReader(open(p))}
    n = sum(T.values())
    return {"n": n, "agree": share(sum(v for (a, b), v in T.items() if a == b), n), "lead_n": sum(v for (_, b), v in T.items() if b == "lead"), "lead_ok": T.get(("lead", "lead"), 0),
            "lead_missed": sum(v for (a, b), v in T.items() if a == "lead" != b), "company_read": sum(v for (a, _), v in T.items() if a == "company"), "company_found": T.get(("company", "company"), 0)}


def main():
    types = {k: v for k, v in json.loads((RAW / "fields" / "ror.json").read_text()).items()} if (RAW / "fields" / "ror.json").exists() else {}
    R, seen = [], set()
    for l in lines(RAW / "fields", "people"):
        r = json.loads(l)
        if (r["k"], r["f"]) not in seen:
            seen.add((r["k"], r["f"]))
            R.append(r)
    side, split = split_physics(R)
    G = collections.defaultdict(list)
    sub = collections.defaultdict(list)
    for r in R:
        f = side[r["k"]] if r["f"] == "physics" else r["f"]
        p = person(r, types)
        G[f or "unclear"].append(p)
        if f == "life":
            text = " ".join(x for x in (r["phd"]["role"], r["phd"]["dept"]) if x)
            sub[next((k for k, _, rx in SUB if re.search(rx, text, re.I)), "biology")].append(p)
    rng = random.Random(5)
    reads = collections.Counter()
    for l in lines(RAW / "fields", "read_done"):
        d = json.loads(l)
        reads[d["f"]] += 1
    frames = {f: len(json.loads((RAW / "fields" / f"frame_{f}.json").read_text())) for f in ("maths", "computing", "physics", "life")}
    F = {f: summary(G[f], rng) for f in FIELDS}
    subs = []
    for k, name, _ in SUB:
        g = [p for p in sub[k] if p["any"] and p["end"] + 10 <= NOW - 1 and p["at"](p["end"] + 10)]
        if len(g) < MIN_GROUP:
            continue
        c = collections.Counter(p["at"](p["end"] + 10)["k"] for p in g)
        subs.append({"key": k, "name": name, "n": len(g), "all": len(sub[k]), **{x: share(c[x], len(g)) for x in ("lead", "company", "postdoc")},
                     "took": share(sum(p["n_post"] > 0 for p in g), len(g))})
    data = {"built": datetime.date.today().isoformat(), "fields": [[f, NAME[f]] for f in FIELDS], "kinds": KINDS, "years": [2001, 2021], "now": NOW, "min_named": MIN_NAMED,
            "min_group": MIN_GROUP, "frames": frames, "reads": dict(reads), "kept": {"physics": sum(r["f"] == "physics" for r in R), "unclear": len(G["unclear"])},
            "split": split, "data": F, "sub": subs, "inspire": inspire(rng), "official": OFFICIAL, "check": title_check()}
    (CAR / "fields.js").write_text("window.FIELDS = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
    write_csv(data)
    for f in FIELDS:
        d = F[f]
        print(f"{f:11} n {d['n']:5} job listed {d['listed']:5} | 10 years on n {d['ten']['lead'][4]:4} lead {d['ten']['lead'][:3]} postdoc {d['ten']['postdoc'][:3]} acad {d['ten']['acad'][:3]} "
              f"company {d['ten']['company'][:3]} public {d['ten']['public'][:3]} | none {d['ten_none'][:3]} | before {d['before'][:3]} | first {d['first']} | by5 {d['curve'][5]} by10 {d['curve'][10]} "
              f"| postdoc {d['postdoc'][:3]} yrs {d['pd_years']} | abroad {d['abroad']}")
    print("split", split, "unclear", len(G["unclear"]))
    print("inspire", json.dumps(data["inspire"])[:1500])


def write_csv(d):
    with open(OUT / "fields_compare.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["field", "measure", "per_cent", "low_95", "high_95", "people", "of"])
        for k, v in d["data"].items():
            for x in KINDS:
                w.writerow([k, f"ten_years_on_{x}", *v["ten"][x]])
            w.writerow([k, "ten_years_on_no_job_listed", *v["ten_none"]])
            w.writerow([k, "took_a_postdoc", *v["postdoc"]])
            for x in ("ever", "at10", "back"):
                w.writerow([k, f"abroad_{x}", *v["abroad"][x]])
        for k in ("theory", "experiment"):
            w.writerow([k, "inspire_faculty_within_ten_years", *d["inspire"][k]["by10"]])
        for s in d["sub"]:
            for x in ("lead", "company", "postdoc"):
                w.writerow(["life: " + s["name"], f"ten_years_on_{x}", *s[x]])
    with open(OUT / "fields_by_year.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["field", "years_after_phd", "people", *KINDS, "no_job_listed"])
        for k, v in d["data"].items():
            for t, row in enumerate(v["by_year"]):
                w.writerow([k, t, *row])


if __name__ == "__main__":
    main()
