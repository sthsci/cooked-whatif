#!/usr/bin/env python3
"""Infer PhD, postdoc and PI stages from publication histories and aggregate them into the career paths page.

Reads careers/data/raw/ (fetch.py, orcid.py), world/data/world.csv and research/data/orgs.csv. Writes careers/paths.js
(window.CAREERS) and careers/data/*.csv. Only aggregates are written; named institutions appear only where at least
MIN_NAMED people share them.

Stages, from each person's journal articles and reviews with at most 30 authors:
  institution  each paper's institutions are mapped to a site university (by ROR, the closest in the OpenAlex lineage),
               a research organisation from the research page, or else the top of the lineage; universities and
               organisations win over hospitals and companies on the same paper; a person's institution in a year
               is the one carrying most of that year's papers
  PhD          the institution of the first four years of papers, first-author papers counting double
  move         the first year within eight years of the first paper whose institution differs from the PhD one and
               is still there the next publishing year; the PhD is taken to end the year before; with no such move,
               four years after the first paper
  PI           the first year, at least five years after the first paper, opening a three-year window with at least
               two last-author papers and no more first-author than last-author papers; the PI institution is the
               one on the last-author papers of the next four years
  postdoc      the institution carrying most papers between the end of the PhD and becoming a PI
  left         no paper since 2021, without a PI stage

Run with python3 -I careers/scripts/build.py
"""
import collections
import csv
import datetime
import difflib
import functools
import json
import math
import random
import re
import statistics
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAR = HERE.parent
SITE = CAR.parent
RAW = CAR / "data" / "raw"
OUT = CAR / "data"
NOW = 2026
ACTIVE_FROM = 2022           # a paper in 2022 or later counts as still publishing
COHORT = (1999, 2008)        # first paper in these years
MIN_NAMED = 3                # smallest group of people shown with an institution or country pair name
PI_MIN_GAP = 5               # earliest PI stage, in years after the first paper
PI_MIN_L = 2                 # last-author papers needed in the three-year window
SENIOR_START = 2             # this many last-author papers in the first three years: senior already, dropped

# the site's regions, in an order whose neighbouring colours stay apart under colour blindness; the rest of the
# world, Switzerland, Norway, Latin America and Africa included, is "Elsewhere"
REG_LABEL = {
    "uk": "UK", "eu": "EU", "us": "US", "anz": "Aus & NZ", "ca": "Canada",
    "sa": "S & SE Asia", "ea": "East Asia", "me": "Middle East", "other": "Elsewhere",
}
REGION = {
    "GB": "uk", "US": "us", "CA": "ca", "AU": "anz", "NZ": "anz",
    "CN": "ea", "JP": "ea", "KR": "ea", "TW": "ea", "HK": "ea", "MO": "ea", "MN": "ea",
    "IN": "sa", "SG": "sa", "ID": "sa", "VN": "sa", "TH": "sa", "MY": "sa", "PK": "sa", "BD": "sa", "LK": "sa",
    "PH": "sa", "NP": "sa", "MM": "sa", "KH": "sa", "LA": "sa", "BN": "sa", "BT": "sa", "MV": "sa", "AF": "sa",
    "IR": "me", "TR": "me", "IL": "me", "SA": "me", "EG": "me", "AE": "me", "QA": "me", "JO": "me",
    "LB": "me", "KW": "me", "OM": "me", "BH": "me", "IQ": "me", "SY": "me", "PS": "me", "YE": "me",
}
EU27 = set("AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE".split())


def region(cc):
    cc = (cc or "").upper()
    if cc in EU27:
        return "eu"
    return REGION.get(cc, "other")


# ---- institutions -> nodes -----------------------------------------------------------------------------------
INST = json.loads((RAW / "institutions.json").read_text())
WORLD = {r["ror"]: r for r in csv.DictReader(open(SITE / "world" / "data" / "world.csv")) if r["ror"]}
WORLD_BY_ID = {r["id"]: r for r in WORLD.values()}
ORGS = list(csv.DictReader(open(SITE / "research" / "data" / "orgs.csv")))
ORG_BY_OA = {oid: o for o in ORGS for oid in re.split(r"[|;, ]+", o["openalex"] or "") if oid}
ORG_BY_ID = {o["id"]: o for o in ORGS}


def chain(iid):
    """The institution and its parents, closest first."""
    ids = [iid] + [x for x in (INST.get(iid) or {}).get("lineage", []) if x != iid]
    return sorted(ids, key=lambda x: -len((INST.get(x) or {}).get("lineage") or [x]))


# locations of institutions and their links to others (fetch.py geo): OpenAlex ID, or "ror:<ROR>" for the site's
# universities -> {lat, lon, city, cc, country, assoc}
GEO_P = RAW / "geo.json"
GEO = json.loads(GEO_P.read_text()) if GEO_P.exists() else {}


def host_university(iid):
    """A hospital that OpenAlex links (as parent or related institution) to exactly one of the site's universities
    counts as that university; linked to several, the one in its own name (Peking University First Hospital)."""
    g = GEO.get(iid)
    if not g or (INST.get(iid) or {}).get("type") != "healthcare":
        return None
    cands = {WORLD[a["ror"]]["id"] for a in g.get("assoc") or []
             if a.get("rel") in ("parent", "related") and a.get("ror") in WORLD}
    if len(cands) == 1:
        return cands.pop()
    own = norm(INST[iid].get("name"))
    named = [c for c in cands if norm(WORLD_BY_ID[c]["name"]) and norm(WORLD_BY_ID[c]["name"]) in own]
    return named[0] if len(named) == 1 else None


@functools.lru_cache(maxsize=None)
def node(iid):
    ids = chain(iid)
    for x in ids:
        rec = INST.get(x) or {}
        if rec.get("ror") in WORLD:
            return "u:" + WORLD[rec["ror"]]["id"]
        if x in ORG_BY_OA:
            return "o:" + ORG_BY_OA[x]["id"]
    for x in (ids[0], ids[-1]):
        h = host_university(x)
        if h:
            return "u:" + h
    return "i:" + ids[-1]


def node_ref(n):
    """The key of a node's location in GEO."""
    kind, key = n.split(":", 1)
    if kind == "u":
        return "ror:" + WORLD_BY_ID[key]["ror"]
    if kind == "o":
        return re.split(r"[|;, ]+", ORG_BY_ID[key]["openalex"])[0]
    return key


def node_geo(n):
    g = GEO.get(node_ref(n)) or {}
    return [round(g["lat"], 3), round(g["lon"], 3)] if g.get("lat") is not None and g.get("lon") is not None else None


NODE_CC = collections.defaultdict(collections.Counter)   # node -> country codes of the institutions mapped to it
NODE_NAMES = collections.defaultdict(set)                # node -> names of those institutions and their parents
NODE_RORS = collections.defaultdict(set)


def note(iid):
    n = node(iid)
    for x in chain(iid):
        rec = INST.get(x) or {}
        if rec.get("name"):
            NODE_NAMES[n].add(rec["name"])
        if rec.get("ror"):
            NODE_RORS[n].add(rec["ror"])
    if (INST.get(iid) or {}).get("cc"):
        NODE_CC[n][INST[iid]["cc"]] += 1
    return n


def node_name(n):
    kind, key = n.split(":", 1)
    if kind == "u":
        w = WORLD_BY_ID[key]
        return w["short"] or w["name"]
    if kind == "o":
        return ORG_BY_ID[key]["short"] or ORG_BY_ID[key]["name"]
    return (INST.get(key) or {}).get("name") or key


def node_region(n):
    kind, key = n.split(":", 1)
    if kind == "u":
        return WORLD_BY_ID[key]["ed"]
    if kind == "o":
        o = ORG_BY_ID[key]
        return o["region"] if o["region"] != "other" else region(o["cc"])
    cc = (INST.get(key) or {}).get("cc") or (NODE_CC[n].most_common(1)[0][0] if NODE_CC[n] else None)
    return region(cc)


def node_cc(n):
    if n.startswith("o:") and ORG_BY_ID[n[2:]]["cc"] not in ("", "INT"):
        return ORG_BY_ID[n[2:]]["cc"]
    return NODE_CC[n].most_common(1)[0][0] if NODE_CC[n] else None


# ---- people ----------------------------------------------------------------------------------------------------
def mode(weights):
    return max(weights.items(), key=lambda kv: (kv[1], kv[0]))[0] if weights else None


def infer(recs):
    seen, papers = set(), []
    for r in recs:
        if r["w"] in seen or not r["y"] or r["y"] > NOW:
            continue
        seen.add(r["w"])
        nodes = list(dict.fromkeys(note(i) for i in r["i"]))
        top = [x for x in nodes if x[0] in "uo"]
        papers.append({"y": r["y"], "p": r["p"], "n": r["n"], "nodes": top or nodes})
    if not papers:
        return {"drop": "no papers"}
    per_year = collections.Counter(p["y"] for p in papers)
    y0, last = min(per_year), max(per_year)
    if not COHORT[0] <= y0 <= COHORT[1]:
        return {"drop": "first paper outside the cohort years"}
    if max(c for y, c in per_year.items() if y <= y0 + 5) > 25:
        return {"drop": "implausible early output (merged identities?)"}

    def weights(sel, first_double=False):
        w = collections.Counter()
        for p in sel:
            for x in p["nodes"]:
                w[x] += (2 if first_double and p["p"] == "f" else 1) / len(p["nodes"])
        return w

    main = {y: mode(weights([p for p in papers if p["y"] == y])) for y in per_year}
    phd = mode(weights([p for p in papers if p["y"] <= y0 + 3], first_double=True))
    if not phd:
        return {"drop": "no institution on early papers"}
    years = sorted(y for y in per_year if main[y])
    move = None
    for k, y in enumerate(years):
        if y <= y0 or y > y0 + 8 or main[y] == phd:
            continue
        nxt = next((z for z in years[k + 1:] if z <= y + 3), None)
        if (nxt is None and y == last) or (nxt is not None and main[nxt] == main[y]):
            move = y
            break
    phd_end = move - 1 if move else y0 + 4
    pi_year = None
    if SENIOR_START and sum(1 for p in papers if p["y"] <= y0 + 2 and p["p"] == "l" and p["n"] >= 3) >= SENIOR_START:
        return {"drop": "last author from the start (already senior)"}
    for Y in range(y0 + PI_MIN_GAP, last + 1):
        win = [p for p in papers if Y <= p["y"] <= Y + 2]
        L = sum(1 for p in win if p["p"] == "l" and p["n"] >= 2)
        F = sum(1 for p in win if p["p"] == "f")
        if L >= PI_MIN_L and L >= F:
            pi_year = Y
            break
    pi = None
    if pi_year:
        pi = mode(weights([p for p in papers if pi_year <= p["y"] <= pi_year + 3 and p["p"] == "l"]))
        if not pi:   # last-author papers without addresses: the institution of the nearest year that has one
            near = sorted((y for y in years), key=lambda y: (abs(y - pi_year), y < pi_year))
            pi = main[near[0]] if near else phd
    start = move if move else phd_end + 1
    stop = (pi_year - 1) if pi_year else start + 6
    post = mode(weights([p for p in papers if start <= p["y"] <= stop and not (p["p"] == "l" and p["n"] >= 2)]))
    left_after_phd = not pi_year and last <= phd_end + 1
    active = last >= ACTIVE_FROM
    return {"y0": y0, "last": last, "phd": phd, "phd_end": phd_end, "move": move, "post": None if left_after_phd else post,
            "pi_year": pi_year, "pi": pi, "active": active, "left_after_phd": left_after_phd, "n_papers": len(papers)}


def wilson(k, n, z=1.96):
    if not n:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * (c - h), 1), round(100 * (c + h), 1)]


# ---- ORCID check -----------------------------------------------------------------------------------------------
POSTDOC_RE = re.compile(r"post[\s\-]?doc|research associate|research fellow|marie (sk[lł]odowska[\s\-])?curie|"
                        r"wissenschaftliche[rn]? mitarbeiter|chercheur post", re.I)
PHD_RE = re.compile(r"\bph\.?\s?d\b|\bd\.?\s?phil\b|doctor of philosophy|doctoral|doctorate|\bdr\.?\s?(rer|sc|med)|"
                    r"doktorand|th[eè]se|doctorant|dottorato|promovend", re.I)
PI_RE = re.compile(r"\bprof\b|\bprof\.|profess|pofessor|profesor|professeur|professore|教授|講師|讲师|\blecturer\b|"
                   r"\breader\b|group leader|team leader|project leader|lab(oratory)? (head|leader|director)|head of|"
                   r"principal investigator|\bpi\b|\binvestigator\b|investigador|\bfaculty\b|tenure|director|"
                   r"charg[ée]e? de recherche|associate member|junior group|independent|\brector\b|\bdean\b|\bchair\b",
                   re.I)
NOT_PI_RE = re.compile(r"visiting|adjunct|honorary|emerit|courtesy|guest|affiliate|student|assistant to|"
                       r"research assistant(?! professor)|clinical lecturer|teaching", re.I)


def classify(e):
    role = " ".join(x for x in (e.get("role"), e.get("dept") if e["kind"] != "employment" else None) if x)
    if e["kind"] in ("education", "qualification"):
        return "phd" if PHD_RE.search(role or "") else None
    if not role:
        return None
    if POSTDOC_RE.search(role):
        return "postdoc"
    if re.search(r"ph\.?\s?d (student|candidate|researcher)|doctoral (student|candidate|researcher)|doktorand|doctorant",
                 role, re.I):
        return "phd"
    if PI_RE.search(role) and not NOT_PI_RE.search(role):
        return "pi"
    return None


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    stop = {"the", "of", "and", "at", "in", "de", "la", "di", "du", "des", "der", "fur", "und", "for"}
    return " ".join(w for w in s.split() if w not in stop)


def same_org(e, n):
    if e.get("src") == "ROR" and e.get("dis") and e["dis"].rsplit("/", 1)[-1] in NODE_RORS[n]:
        return True
    a = norm(e.get("org"))
    if not a:
        return False
    for name in NODE_NAMES[n] | {node_name(n)}:
        b = norm(name)
        if not b:
            continue
        if a == b or (min(len(a), len(b)) >= 8 and (a in b or b in a)):
            return True
        if difflib.SequenceMatcher(None, a, b).ratio() >= 0.88:
            return True
    return False


def validate(people, orcid):
    """Agreement of the inferred stages with the job titles people list in ORCID."""
    v = collections.Counter()
    pi_diff, rows = [], []
    for pid, r in people.items():
        o = orcid.get(pid)
        if not o or not o["ok"]:
            continue
        ents = [dict(e, cls=classify(e)) for e in o["e"]]
        emps = [e for e in ents if e["kind"] == "employment" and e.get("role")]
        if not emps:
            continue
        v["with_titles"] += 1
        pis = sorted((e for e in ents if e["cls"] == "pi" and e["start"] and e["start"] <= 2025), key=lambda e: e["start"])
        o_pi = bool(pis)
        i_pi = bool(r["pi_year"])
        v[("pi", i_pi, o_pi)] += 1
        if o_pi and i_pi:
            pi_diff.append(r["pi_year"] - pis[0]["start"])
            v["pi_inst_n"] += 1
            v["pi_inst_ok"] += any(same_org(e, r["pi"]) for e in pis[:3])
            v["pi_cc_n"] += bool(pis[0].get("cc"))
            v["pi_cc_ok"] += bool(pis[0].get("cc")) and pis[0]["cc"] == node_cc(r["pi"])
        phds = [e for e in ents if e["cls"] == "phd"]
        if phds:
            v["phd_n"] += 1
            v["phd_ok"] += any(same_org(e, r["phd"]) for e in phds)
            ccs = {e["cc"] for e in phds if e.get("cc")}
            if ccs:
                v["phd_cc_n"] += 1
                v["phd_cc_ok"] += node_cc(r["phd"]) in ccs
        posts = sorted((e for e in ents if e["cls"] == "postdoc" and e["start"]), key=lambda e: e["start"])
        if posts and r["post"]:
            v["post_n"] += 1
            v["post_ok"] += any(same_org(e, r["post"]) for e in posts[:2])
    tp, fp, fn, tn = (v[("pi", True, True)], v[("pi", True, False)], v[("pi", False, True)], v[("pi", False, False)])
    pct = lambda a, b: round(100 * a / b, 1) if b else None
    return {
        "n_orcid": len([1 for p in people if p in orcid]), "with_titles": v["with_titles"],
        "pi": {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": pct(tp, tp + fp), "recall": pct(tp, tp + fn),
               "agree": pct(tp + tn, tp + fp + fn + tn)},
        "pi_year": {"n": len(pi_diff), "median_diff": statistics.median(pi_diff) if pi_diff else None,
                    "within2": pct(sum(abs(d) <= 2 for d in pi_diff), len(pi_diff))},
        "pi_inst": {"n": v["pi_inst_n"], "same": pct(v["pi_inst_ok"], v["pi_inst_n"]),
                    "same_country": pct(v["pi_cc_ok"], v["pi_cc_n"])},
        "phd": {"n": v["phd_n"], "same": pct(v["phd_ok"], v["phd_n"]),
                "same_country": pct(v["phd_cc_ok"], v["phd_cc_n"])},
        "postdoc": {"n": v["post_n"], "same": pct(v["post_ok"], v["post_n"])},
    }


# ---- aggregates --------------------------------------------------------------------------------------------------
def stage_keys(r):
    """Region keys of the three columns, with 'left' and 'nopi' as outcomes."""
    a = node_region(r["phd"])
    b = "left" if r["left_after_phd"] else (node_region(r["post"]) if r["post"] else "none")
    if r["pi_year"]:
        c = node_region(r["pi"])
    elif r["left_after_phd"]:
        c = None
    else:
        c = "nopi" if r["active"] else "left"
    return a, b, c


def cif(group, horizon=22):
    """Cumulative share who became PI by each year since the first paper (Aalen-Johansen, leaving as a competing
    event; still publishing without a PI stage is censored at the present)."""
    ev = []
    for r in group:
        if r["pi_year"]:
            ev.append((r["pi_year"] - r["y0"], "pi"))
        elif not r["active"]:
            ev.append((r["last"] + 1 - r["y0"], "left"))
        else:
            ev.append((NOW - r["y0"], "cens"))
    S, out, F = 1.0, [], 0.0
    for t in range(horizon + 1):
        at_risk = sum(1 for u, _ in ev if u >= t)
        d_pi = sum(1 for u, k in ev if u == t and k == "pi")
        d_left = sum(1 for u, k in ev if u == t and k == "left")
        if at_risk:
            F += S * d_pi / at_risk
            S *= 1 - (d_pi + d_left) / at_risk
        out.append(round(100 * F, 1))
    return out


def return_home(people, rng, reps=2000):
    """Among PIs whose postdoc was outside their PhD region: how many came back to the PhD region, against what the
    postdoc region alone predicts (leave-one-out), and a permutation test of PhD region given postdoc region."""
    pis = [(node_region(r["phd"]), node_region(r["post"]), node_region(r["pi"])) for r in people
           if r["pi_year"] and r["post"]]
    by_post = collections.defaultdict(list)
    for a, b, c in pis:
        by_post[b].append(c)
    away = [(a, b, c) for a, b, c in pis if a != b]
    obs = sum(1 for a, b, c in away if c == a)
    exp = 0.0
    for a, b, c in away:
        dest = by_post[b]
        exp += (sum(1 for x in dest if x == a) - (c == a)) / max(1, len(dest) - 1)

    def stat(triples):
        return sum(1 for a, b, c in triples if a != b and c == a)

    strata = collections.defaultdict(list)
    for t in pis:
        strata[t[1]].append(t)
    ge = 0
    for _ in range(reps):
        sim = []
        for b, ts in strata.items():
            cs = [t[2] for t in ts]
            rng.shuffle(cs)
            sim += [(t[0], b, c) for t, c in zip(ts, cs)]
        ge += stat(sim) >= obs
    return {"n_away": len(away), "returned": obs, "expected": round(exp, 1), "p": round((ge + 1) / (reps + 1), 4),
            "n_pis": len(pis)}


def moves(G):
    """Countries: of the people with a postdoc stage, how many did it outside the country of their PhD, and of those who
    became PIs after a postdoc abroad, how many did so back in that country. For everyone and by PhD region."""
    def one(g):
        w = [r for r in g if r["post"] and node_cc(r["phd"]) and node_cc(r["post"])]
        away = [r for r in w if node_cc(r["post"]) != node_cc(r["phd"])]
        pis = [r for r in away if r["pi_year"] and node_cc(r["pi"])]
        back = [r for r in pis if node_cc(r["pi"]) == node_cc(r["phd"])]
        stay = [r for r in w if r not in away]
        s = lambda k, n: [round(100 * k / n, 1), *wilson(k, n), k, n] if n else [None, None, None, 0, 0]
        return {"away": s(len(away), len(w)), "back": s(len(back), len(pis)),
                "pi_away": s(len([r for r in away if r["pi_year"]]), len(away)), "pi_stay": s(len([r for r in stay if r["pi_year"]]), len(stay))}
    return {"all": one(G), "regions": {k: one([r for r in G if node_region(r["phd"]) == k]) for k in REG_LABEL}}


def institutions(people):
    """University to university: every person in the pilot (global and focus samples), each stage pair counted once
    per person. Institution pairs are named where at least MIN_NAMED people share them; country pairs likewise.
    Also writes raw/nodes_needed.json, the institutions whose locations fetch.py geo should look up."""
    ALL = list(people.values())
    need = sorted({node_ref(r[k]) for r in ALL for k in ("phd", "post", "pi") if r.get(k)})
    (RAW / "nodes_needed.json").write_text(json.dumps(need))
    stages = [("phd_post", "phd", "post"), ("post_pi", "post", "pi"), ("phd_pi", "phd", "pi")]

    def pairs(a, b):
        return collections.Counter((r[a], r[b]) for r in ALL if r.get(a) and r.get(b) and (b != "pi" or r["pi_year"]))

    edges, cedges, used = [], [], set()
    for key, a, b in stages:
        c = pairs(a, b)
        for (x, y), n in c.items():
            if x != y and n >= MIN_NAMED and node_geo(x) and node_geo(y):
                edges.append([key, x, y, n])
                used |= {x, y}
        cc = collections.Counter()
        for (x, y), n in c.items():
            cx, cy = node_cc(x), node_cc(y)
            if cx and cy and cx != cy:
                cc[(cx, cy)] += n
        cedges += [[key, x, y, n] for (x, y), n in sorted(cc.items()) if n >= MIN_NAMED]
    count = {k: collections.Counter(r[k] for r in ALL if r.get(k) and (k != "pi" or r["pi_year"])) for k in ("phd", "post", "pi")}
    stay = {key: collections.Counter(x for (x, y), n in pairs(a, b).items() for _ in range(n) if x == y)
            for key, a, b in stages}
    # countries placed at the people-weighted mean of their institutions
    pos, cname = collections.defaultdict(lambda: [0.0, 0.0, 0]), {}
    for k in ("phd", "post", "pi"):
        for n, m in count[k].items():
            g, c = node_geo(n), node_cc(n)
            if g and c:
                p = pos[c]
                p[0] += g[0] * m
                p[1] += g[1] * m
                p[2] += m
    for g in GEO.values():
        if g.get("cc") and g.get("country"):
            cname.setdefault(g["cc"], g["country"])
    countries = {c: [round(p[0] / p[2], 2), round(p[1] / p[2], 2), cname.get(c, c)] for c, p in pos.items() if p[2]}

    def breakdown(counter, me):
        named = [[node_name(y), y, k] for y, k in counter.most_common() if y != me and k >= MIN_NAMED]
        shown = {y for _, y, _ in named}
        rest = collections.Counter()
        for y, k in counter.items():
            if y != me and y not in shown:
                rest[node_region(y)] += k
        return {"stay": counter.get(me, 0), "named": named, "rest": dict(rest)}

    explorer = {}
    for n in set(count["phd"]) | set(count["pi"]):
        if count["phd"][n] < 10:
            continue
        phds = [r for r in ALL if r["phd"] == n]
        pis = [r for r in ALL if r["pi_year"] and r["pi"] == n]
        explorer[n] = {
            "phd_n": len(phds), "pi_n": len(pis),
            "post": breakdown(collections.Counter(r["post"] for r in phds if r["post"]), n),
            "no_post": sum(1 for r in phds if not r["post"] and not r["left_after_phd"]),
            "left_after_phd": sum(1 for r in phds if r["left_after_phd"]),
            "pi": breakdown(collections.Counter(r["pi"] for r in phds if r["pi_year"]), n),
            "nopi": sum(1 for r in phds if not r["pi_year"] and r["active"]),
            "left": sum(1 for r in phds if not r["pi_year"] and not r["active"]),
        }
        used.add(n)
    for k in ("phd", "post", "pi"):
        used |= {n for n, m in count[k].items() if m >= MIN_NAMED}
    nodes = {}
    for n in used:
        g = node_geo(n)
        if not g:
            continue
        nodes[n] = {"name": node_name(n), "region": node_region(n), "cc": node_cc(n), "ll": g,
                    "n": [count["phd"][n], count["post"][n], count["pi"][n]],
                    "stay": [stay["phd_post"][n], stay["post_pi"][n], stay["phd_pi"][n]]}
    explorer = {k: v for k, v in explorer.items() if k in nodes}
    return {"n": len(ALL), "nodes": nodes, "edges": [e for e in edges if e[1] in nodes and e[2] in nodes],
            "countries": countries, "cedges": [e for e in cedges if e[1] in countries and e[2] in countries],
            "explorer": explorer, "no_geo": sum(1 for n in used if n not in nodes)}


def main():
    seeds = list(csv.DictReader(open(RAW / "seeds.csv")))
    group = {}
    for s in seeds:
        group.setdefault(s["author"], set()).add(s["group"])
    recs = collections.defaultdict(list)
    for line in open(RAW / "works.jsonl"):
        r = json.loads(line)
        recs[r["a"]].append(r)
    done = set((RAW / "works_done.txt").read_text().split())
    people, drops = {}, collections.Counter()
    for pid in done:
        r = infer(recs.get(pid, []))
        if "drop" in r:
            drops[r["drop"]] += 1
            continue
        r["groups"] = sorted(group.get(pid, ()))
        people[pid] = r
    orcid = {}
    if (RAW / "orcid.jsonl").exists():
        for line in open(RAW / "orcid.jsonl"):
            o = json.loads(line)
            orcid[o["id"]] = o
    focus = json.loads((RAW / "focus.json").read_text())
    rng = random.Random(1)

    G = [r for r in people.values() if "global" in r["groups"]]
    regs = list(REG_LABEL)
    # three-column flows over regions (global sample)
    links = collections.Counter()
    for r in G:
        a, b, c = stage_keys(r)
        links[(0, a, b)] += 1
        if c:
            links[(1, b, c)] += 1
    # PhD region -> PI region, observed against independence
    pis = [r for r in G if r["pi_year"]]
    O = collections.Counter((node_region(r["phd"]), node_region(r["pi"])) for r in pis)
    rows = collections.Counter(node_region(r["phd"]) for r in pis)
    cols = collections.Counter(node_region(r["pi"]) for r in pis)
    N = len(pis)
    oe = [[k1, k2, O[(k1, k2)], round(rows[k1] * cols[k2] / N, 2)] for k1 in regs for k2 in regs
          if rows[k1] and cols[k2]] if N else []
    # by PhD region
    by_reg = []
    for k in regs:
        g = [r for r in G if node_region(r["phd"]) == k]
        if not g:
            continue
        p = [r for r in g if r["pi_year"]]
        by_reg.append({
            "key": k, "n": len(g), "pi": len(p), "pi_ci": wilson(len(p), len(g)),
            "left": sum(1 for r in g if not r["pi_year"] and not r["active"]),
            "left_ci": wilson(sum(1 for r in g if not r["pi_year"] and not r["active"]), len(g)),
            "nopi": sum(1 for r in g if not r["pi_year"] and r["active"]),
            "pi_same_region": sum(1 for r in p if node_region(r["pi"]) == k),
            "pi_same_inst": sum(1 for r in p if r["pi"] == r["phd"]),
            "post_away": sum(1 for r in g if r["post"] and node_region(r["post"]) != k),
            "with_post": sum(1 for r in g if r["post"]),
            "years_to_pi": statistics.median([r["pi_year"] - r["y0"] for r in p]) if p else None,
            "cif": cif(g) if len(g) >= 40 else None,
        })
    # focus universities: everyone whose inferred PhD institution is that university, from any sample
    fx = []
    for key, f in focus.items():
        wid = WORLD[f["ror"]]["id"]
        n_id = "u:" + wid
        g = [r for r in people.values() if r["phd"] == n_id]
        if not g:
            continue
        p = [r for r in g if r["pi_year"]]
        post = collections.Counter(r["post"] for r in g if r["post"])
        pin = collections.Counter(r["pi"] for r in p)
        named = lambda c: [[node_name(n), node_region(n), k, n == n_id] for n, k in c.most_common() if k >= MIN_NAMED]
        regc = lambda c: {k: sum(v for n, v in c.items() if node_region(n) == k and n != n_id) for k in regs}
        fx.append({
            "key": key, "name": WORLD_BY_ID[wid]["short"] or WORLD_BY_ID[wid]["name"], "full": WORLD_BY_ID[wid]["name"],
            "region": WORLD_BY_ID[wid]["ed"], "n": len(g), "pi": len(p), "pi_ci": wilson(len(p), len(g)),
            "left_after_phd": sum(1 for r in g if r["left_after_phd"]),
            "left": sum(1 for r in g if not r["pi_year"] and not r["active"]),
            "nopi": sum(1 for r in g if not r["pi_year"] and r["active"]),
            "with_post": sum(post.values()), "post_stay": post[n_id], "post_regions": regc(post),
            "post_named": named(post),
            "pi_stay": pin[n_id], "pi_regions": regc(pin), "pi_named": named(pin),
            "years_to_pi": statistics.median([r["pi_year"] - r["y0"] for r in p]) if p else None,
        })
    inst = institutions(people)
    val = validate(people, orcid)
    has_orcid = {a["id"] for a in map(json.loads, open(RAW / "authors.jsonl")) if a.get("orcid")}
    val["n_orcid"] = sum(1 for p in people if p in has_orcid)
    rh = return_home(G, rng)
    years_to_pi = [r["pi_year"] - r["y0"] for r in G if r["pi_year"]]
    summary = {
        "n_people": len(people), "n_global": len(G), "drops": dict(drops),
        "n_seeds": len(seeds), "n_global_seeds": sum(1 for s in seeds if s["group"] == "global"),
        "n_global_sampled": 200 * sum(1 for l in (RAW / "seed_pages.txt").read_text().split("\n") if l.startswith("global ")),
        "n_seeded_people": len(group), "n_fetched": len(done),
        "pi": sum(1 for r in G if r["pi_year"]), "left": sum(1 for r in G if not r["pi_year"] and not r["active"]),
        "nopi": sum(1 for r in G if not r["pi_year"] and r["active"]),
        "left_after_phd": sum(1 for r in G if r["left_after_phd"]),
        "moved_for_postdoc": sum(1 for r in G if r["post"] and r["post"] != r["phd"]),
        "with_post": sum(1 for r in G if r["post"]),
        "pi_same_inst": sum(1 for r in G if r["pi_year"] and r["pi"] == r["phd"]),
        "pi_same_region": sum(1 for r in G if r["pi_year"] and node_region(r["pi"]) == node_region(r["phd"])),
        "years_to_pi": statistics.median(years_to_pi) if years_to_pi else None,
        "years_to_pi_iqr": [statistics.quantiles(years_to_pi, n=4)[0], statistics.quantiles(years_to_pi, n=4)[2]]
        if len(years_to_pi) >= 4 else None,
        "y0_range": [min(r["y0"] for r in G), max(r["y0"] for r in G)] if G else None,
    }
    data = {
        "built": datetime.date.today().isoformat(), "regions": [[k, REG_LABEL[k]] for k in regs],
        "cohort": list(COHORT), "active_from": ACTIVE_FROM, "min_named": MIN_NAMED,
        "summary": summary, "links": [[s, a, b, n] for (s, a, b), n in sorted(links.items())],
        "oe": oe, "by_region": by_reg, "cif_all": cif(G), "focus": fx, "validation": val, "return_home": rh,
        "inst": inst, "moves": moves(G),
    }
    (CAR / "paths.js").write_text("window.CAREERS = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
    with open(OUT / "region_flows.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["step", "from", "to", "people"])
        for (s, a, b), n in sorted(links.items()):
            w.writerow(["phd_to_postdoc" if s == 0 else "postdoc_to_pi", a, b, n])
    with open(OUT / "phd_to_pi_regions.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["phd_region", "pi_region", "observed", "expected_if_independent"])
        w.writerows(oe)
    with open(OUT / "focus_universities.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["university", "phds", "became_pi", "pi_at_same_university", "postdoc_at_same_university",
                    "left_publishing", "still_publishing_no_pi", "median_years_first_paper_to_pi"])
        for x in fx:
            w.writerow([x["full"], x["n"], x["pi"], x["pi_stay"], x["post_stay"], x["left"], x["nopi"], x["years_to_pi"]])
    print(json.dumps({"summary": summary, "validation": val, "return_home": rh}, indent=1))
    for x in fx:
        print(x["key"], x["n"], "PI", x["pi"], "stay PI", x["pi_stay"], "post stay", x["post_stay"], "named", x["pi_named"][:4])


if __name__ == "__main__":
    main()
