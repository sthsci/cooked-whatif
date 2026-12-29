"""
The search list and the profile page of every university, gathered from what the site already publishes.

    python3 -I scripts/profiles.py [ROR_DIR]

Reads   world/data/world.csv, world/atlas.js, world/data/retraction_index.csv, world/data/tuition.csv,
        students/data/universities.csv and students/<subject>/data.js.
        ROR_DIR (optional): one ROR record per university (CC0), <ror>.json, for acronyms and names in other languages.
        Without it, the extra names already in assets/find.js are kept.
Writes  assets/find.js          [id, name, short name, place, other names, badge letters], most papers first, then the
                                universities that are on the subject pages only (ids "s:…"): the search box in the header
        university/data.js      everything on a profile page and in the table of all universities
        assets/home.js          the first ten on a few measures, for the home page
        methods/data.js         how many universities each measure covers, how many are estimates, and its weight on the map
"""
import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from regions import region_of  # noqa: E402
SUBJECTS = ["cs", "statistics", "applied-maths", "pure-maths", "eee", "mechanical", "aerospace", "civil", "chemical-eng", "biomedical-eng", "industrial", "energy", "materials", "physics", "astronomy", "chemistry", "earth", "environment", "biology", "biochemistry", "neuroscience", "pharmacology", "agriculture"]
FIELDS = ["cell-immunology", "t-cells", "b-cells", "nk-cells", "cell-cycle", "developmental-biology", "cancer-plasticity", "nanomedicine", "protein-design", "ageing", "theoretical-physics", "particle-physics", "polymers", "optoelectronics", "nanocatalysis", "batteries", "quantum-computing", "fusion", "mathematical-biology", "scientific-ml", "ai-research", "robotics", "climate-modelling"]
MEASURES = [  # key, name, unit in the table, decimals, what it is
    ("research", "Research volume", "papers", 0, "Papers from 2021–2024, as the Leiden Ranking counts them"),
    ("impact", "Highly cited papers", "%", 1, "Share of its papers among the 10% most cited in the world in their field and year"),
    ("profile", "Global profile", "languages", 0, "Wikipedia language editions with an article on it"),
    ("ai", "AI exposure", "", 3, "How much of the work in its graduates' typical jobs AI can already do, from 0 to 1"),
    ("hands_on", "Hands-on work", "%", 1, "Share of physical work in its graduates' typical jobs"),
    ("age", "Age", "years", 0, "Years since it, or its oldest predecessor, was founded"),
    ("women", "Women graduates", "%", 1, "Share of women among its graduates"),
    ("stem", "STEM share", "%", 1, "Share of graduates in science, technology, engineering and maths"),
    ("health", "Health share", "%", 1, "Share of graduates in health and welfare"),
    ("arts", "Arts and humanities", "%", 1, "Share of graduates in arts and humanities"),
    ("retract", "Retraction rate", "per 10,000", 1, "Papers from 2015–2024 later retracted, per 10,000, allowing for chance in small universities"),
    ("tuition", "Tuition", "$ a year", 0, "What a home student pays for a bachelor's year, at purchasing-power parity"),
]


def js(path):
    text = (ROOT / path).read_text()
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def fold(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).lower()
    return " ".join(re.sub(r"[^\w]+", " ", s).split())


def other_names(rows, folder):
    """Acronyms and names in other languages, from ROR."""
    old = ROOT / "assets" / "find.js"          # the ones found before stay, so a folder need only hold the new universities
    out = {r[0]: r[4] for r in json.loads(re.search(r"\[.*\]", old.read_text(), re.S).group(0)) if r[4]} if old.exists() else {}
    if not folder:
        return out
    for r in rows:
        f = Path(folder) / f"{r['ror'][-9:]}.json"
        if not r["ror"] or not f.exists():
            continue
        have, more = {fold(r["name"]), fold(r["short"])}, []
        for n in json.loads(f.read_text())["names"]:
            v = " ".join(n["value"].split())
            if fold(v) and fold(v) not in have and len(v) <= 60:
                have.add(fold(v)); more.append(((0 if "acronym" in n["types"] else 1), v))
        if more:
            out[r["id"]] = " | ".join(v for _, v in sorted(more, key=lambda t: t[0])[:5])
    return out


MINOR = re.compile(r"^(university|universit\w*|universid\w*|of|the|and|&|at|in|for|on|de|la|le|les|l|d|di|da|do|du|del|dell|della|des|der|die|und|et|e|y|i|college|institute|national|state)$", re.I)


def letters(name, short, more):
    """What a university's badge says: an acronym in use, or the initials of the words that matter."""
    ok = lambda t: re.fullmatch(r"[A-Z][A-Za-z&]{1,4}", t) and sum(c.isupper() for c in t) >= 2 and sum(c.isupper() for c in t) >= len(t) - 1
    for t in [short, *more.split(" | ")]:
        if ok(t):
            return t
    w = [x for x in re.split(r"[\s,–/-]+", re.sub(r"\(.*?\)|[\"“”„'’.]", "", unicodedata.normalize("NFC", name))) if x and not MINOR.match(x) and x[0].isalpha()]
    if re.search(r"\bCollege London$", name):
        w.insert(1, "C")
    return "".join(x[0].upper() for x in w[:3]) if w else name[0].upper()


def subject(key, by_ror):
    """Claude's ratings: for each university in both lists, its brilliance score and its three highest aspects."""
    d = js(f"students/{key}/data.js")
    slug = {r["id"]: by_ror.get(r["ror"]) for r in csv.DictReader(open(ROOT / "students" / "data" / "universities.csv"))}
    skip = {"cracked", "insufferable"}
    out = {}
    for u in d["unis"]:
        if not slug.get(u["id"]):
            continue
        top = sorted((j for j, a in enumerate(d["aspects"]) if a[0] not in skip), key=lambda j: -u["m"][j])[:3]
        out[slug[u["id"]]] = [u["id"], u["m"][0], [[j, u["m"][j]] for j in top]]
    return dict(key=key, name=d["name"], n=len(d["unis"]), aspects=[a[1] for a in d["aspects"]]), out


def field(key):
    """The same for a research field, whose places carry the id of their university in the regional editions."""
    d = js(f"students/{key}/data.js")
    out = {}
    for u in d["places"]:
        if u[7]:
            top = sorted(range(1, 13), key=lambda j: -u[10][j])[:3]
            out[u[7]] = [u[0], u[10][0], [[j, u[10][j]] for j in top]]
    return dict(key=key, name=d["name"], n=len(d["places"]), field=1, aspects=[a[1] for a in d["aspects"]]), out


def leaders(unis, tag, n=10):
    """The home page's list: the ten highest retraction rates, of universities with at least 1,000 papers."""
    row = lambda u, v: [u[0], u[1], u[2], region_of(u[0]), u[4] if u[3] == u[4] or u[3] in ("England", "Scotland", "Wales", "Northern Ireland") else f"{u[3]}, {u[4]}" if u[4] not in u[3] else u[3], v, u[15]]
    # the highest retraction rates first
    worst = sorted((u for u in unis if u[6][10] is not None and u[6][0] and u[6][0] >= 1000), key=lambda u: -u[6][10])
    out = {"retract": [row(u, u[6][10]) for u in worst[:n]]}
    # and the whole field behind them: the retraction rate against the share of highly cited papers,
    # both measured, for every university Leiden covers with at least 1,000 papers
    pts = [u for u in unis if u[6][1] is not None and u[6][10] is not None and "c" not in u[7] and u[6][0] and u[6][0] >= 1000]
    out["scatter"] = [[u[0], u[1], region_of(u[0]), round(u[6][1], 1), round(u[6][10], 1)] for u in pts]
    out["fields"] = []  # each research field and the place Claude thinks most brilliant
    for k in FIELDS:
        d = js(f"students/{k}/data.js"); u = max(d["places"], key=lambda u: u[10][0])
        out["fields"].append([k, d["name"], u[0], u[20]])  # the short name
    return out


def coverage(unis, A):
    """For the methods page: what is measured, what is estimated and what is missing, by measure and region."""
    est = dict(research="p", impact="c", ai="f", hands_on="f", stem="f", health="f", arts="f", tuition="t")
    weight = {f["key"]: f.get("weight") if f["space"] else None for f in A["features"]}
    eds = list(dict.fromkeys(region_of(u[0]) for u in unis))
    rows = []
    for j, (key, label, unit, _, what) in enumerate(MEASURES):
        cell = []
        for ed in eds:
            us = [u for u in unis if region_of(u[0]) == ed]
            have = [u for u in us if u[6][j] is not None]
            e = sum(est[key] in u[7] for u in have) if key in est else 0
            cell.append([len(have) - e, e])
        rows.append([key, label, what, weight.get(key), cell])
    return dict(eds=eds, sizes=[sum(region_of(u[0]) == e for u in unis) for e in eds], measures=rows, fidelity=A["fidelity"])


def num(v, nd):
    return None if v in ("", None) else (round(float(v)) if nd == 0 else round(float(v), nd))


def main():
    rows = list(csv.DictReader(open(ROOT / "world" / "data" / "world.csv")))
    late = dict(re.findall(r'"([a-z]+:[^"]+)": "(\w{9})"', (ROOT / "world" / "scripts" / "retractions.py").read_text()))  # RORs found after world.csv was made
    for r in rows:
        r["ror"] = r["ror"] or late.get(r["id"], "")
    A = js("world/atlas.js")
    assert [r["id"] for r in rows] == A["ids"], "world.csv and atlas.js are in different orders"
    R = {r["id"]: r for r in csv.DictReader(open(ROOT / "world" / "data" / "retraction_index.csv"))}
    by_ror = {r["ror"][-9:]: r["id"] for r in rows if r["ror"]}
    subs = [subject(k, by_ror) for k in SUBJECTS] + [field(k) for k in FIELDS]
    km = A["groupings"]["km"]
    # universities rated on the subject pages but in none of the regional editions: the search box finds them too
    extra = [dict(r, id=f"s:{r['id']}", where=r["country"]) for r in csv.DictReader(open(ROOT / "students" / "data" / "universities.csv")) if r["ror"][-9:] not in by_ror]
    more = other_names(rows + extra, sys.argv[1] if len(sys.argv) > 1 else None)
    unis = []
    for i, r in enumerate(rows):
        q = R[r["id"]]
        raw = [num(r["pubs"], 0), num(r["top10"], 1), num(r["fame"], 0), num(r["ai"], 3), num(r["physical"], 1), num(r["age"], 0), num(r["women"], 1),
               num(r["stem"], 1), num(r["health"], 1), num(r["arts_hums"], 1), num(q["rate_per_10000"], 1), num(A["tuition"]["usd"][i], 0)]
        flags = ("p" if r["pubs_est"] == "True" else "") + ("c" if r["top10_est"] == "True" else "") + ("f" if r["field_source"] in ("research proxy", "publications (estimate)") else "") + ("t" if A["tuition"]["basis"][i] == "c" else "")
        unis.append([r["id"], r["name"], r["short"] if r["short"] != r["name"] else "", r["where"], r["country"], num(r["founded"], 0), raw, flags,
                     km["memb"][i], [A["umap"]["xy"][2 * i], A["umap"]["xy"][2 * i + 1]], A["near"][i], A["abroad"][i], A["hype"]["z"][i],
                     [int(q["papers_2015_2024"] or 0), int(q["retracted"] or 0), num(q["range_low"], 1), num(q["range_high"], 1)] + [int(q[k] or 0) for k in ("in_retraction_watch", "copy", "mill", "data", "ethics", "error")],
                     [s[1].get(r["id"], 0) for s in subs], letters(r["name"], r["short"], more.get(r["id"], ""))])
    tag = {u[0]: u[15] for u in unis}
    ror_of = {r["id"]: r["ror"] for r in csv.DictReader(open(ROOT / "students" / "data" / "universities.csv"))}
    by_slug = {k: tag[by_ror[v]] for k, v in ror_of.items() if v in by_ror}
    out = dict(measures=MEASURES, groups=[[g["name"], g["desc"], g["n"]] for g in km["groups"]], subjects=[s[0] for s in subs], ed=[region_of(u[0]) for u in unis], unis=unis)
    (ROOT / "university").mkdir(exist_ok=True)
    (ROOT / "university" / "data.js").write_text("window.PROFILES = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n")
    order = sorted(range(len(rows)), key=lambda i: -(float(rows[i]["pubs"] or 0)))
    find = [[rows[i]["id"], rows[i]["name"], rows[i]["short"] if rows[i]["short"] != rows[i]["name"] else "", rows[i]["where"], more.get(rows[i]["id"], ""), tag[rows[i]["id"]]] for i in order]
    find += [[r["id"], r["name"], r["short"] if r["short"] != r["name"] else "", r["where"], more.get(r["id"], ""), letters(r["name"], r["short"], more.get(r["id"], ""))] for r in extra]
    (ROOT / "assets" / "find.js").write_text("window.FIND = " + json.dumps(find, ensure_ascii=False, separators=(",", ":")) + ";\n")
    (ROOT / "assets" / "home.js").write_text("window.HOME = " + json.dumps(leaders(unis, by_slug), ensure_ascii=False, separators=(",", ":")) + ";\n")
    (ROOT / "methods").mkdir(exist_ok=True)
    (ROOT / "methods" / "data.js").write_text("window.METHODS = " + json.dumps(coverage(unis, A), ensure_ascii=False, separators=(",", ":")) + ";\n")
    size = lambda p: f"{(ROOT / p).stat().st_size / 1000:.0f} KB"
    print(len(unis), "universities; other names for", len(more), "| find.js", size("assets/find.js"), "| profiles", size("university/data.js"),
          "| rated:", ", ".join(f"{s[0]['key']} {len(s[1])}" for s in subs))


if __name__ == "__main__":
    main()
