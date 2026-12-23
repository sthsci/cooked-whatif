"""
Why papers of each atlas university were retracted, from the Retraction Watch database (Crossref, open data). How many were retracted in all comes from
OpenAlex, which marks more of them (fetch_papers.py, retraction_index.py).

    python3 scripts/retractions.py RETRACTION_WATCH.csv ROR_DIR LINKS.json      # -> data/retractions.csv, data/retractions_summary.json

RETRACTION_WATCH.csv: gitlab.com/crossref/retraction-watch-data. It names authors, so it stays outside the repository; only its institution,
country, publisher, date and reason columns are read, and only counts per university are written.
ROR_DIR: one ROR record per university (CC0), <ror>.json with names, relationships, country code and city.
LINKS.json: each paper's institutions in OpenAlex (link_retractions.py).

Which papers: published 2015-2024 and since retracted, corrections and expressions of concern left out. Papers withdrawn only because the publisher made a
mistake, and papers retracted and replaced, are left out too: they say nothing about the authors. So are conference papers and book chapters, because
the number of papers published covers articles and reviews only. A paper with a false or forged affiliation counts for no university
(column "forged": how many such papers OpenAlex files under it).
Which university: the ones OpenAlex links the paper to, with their hospitals and institutes, because the number of papers published is counted the same way.
Papers OpenAlex does not have, or has without institutions, are matched by name instead: every atlas university whose full name (or another name ROR lists, or
a university it replaced) appears in the affiliations, within the paper's countries. A paper counts once for each of its universities.
"""
import csv, json, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

csv.field_size_limit(10**7)
ROOT = Path(__file__).resolve().parent.parent
Y0, Y1 = 2015, 2024
# reasons as Retraction Watch words them -> the groups shown. A paper can be in several.
PEER = {"Paper Mill", "Compromised Peer Review", "Rogue Editor", "Concerns/Issues about Peer Review", "Computer-Aided Content or Computer-Generated Content", "Hoax Paper"}
GROUPS = [
    ("copy", "Plagiarism and duplication", lambda q: re.search(r"plagiarism|^duplication of (/in )?(article|text)|^duplication of/in article|euphemisms for duplication|salami|taken from dissertation|taken via", q, re.I)),
    ("mill", "Paper mills and fake peer review", lambda q: q in PEER),
    ("data", "Fake, manipulated or unreliable data and images", lambda q: re.search(r"falsification|manipulation|duplication of/in image|duplication of (data|image)|unreliable (data|image)|concerns/issues about image|original data|not reproducible|misconduct", q, re.I)),
    ("ethics", "Ethics, consent and authorship", lambda q: re.search(r"irb|consent|authorship|forged affiliation|human subject|animal welfare|conflict of interest|lack of approval|ethical violations|breach of policy", q, re.I)),
    ("error", "Honest error", lambda q: re.search(r"^error in|contamination", q, re.I)),
]
PUBLISHER = {"Error by Journal/Publisher", "Duplication of Content through Error by Journal/Publisher"}
ALIAS = {"UK": "United Kingdom", "USA": "United States", "Türkiye": "Turkey", "Czech Republic": "Czechia", "Brunei (Brunei Darussalam)": "Brunei", "Hong Kong SAR": "Hong Kong", "Macau": "Macau", "Macao": "Macau"}
# parts of a university that go by their own name
EXTRA = {"Huazhong University of Science and Technology": ["tongji medical college", "tongji hospital tongji medical college", "union hospital tongji medical college"], "Shandong University": ["cheeloo college of medicine", "qilu hospital"],
         "Saveetha University": ["saveetha school of engineering", "saveetha dental college", "saveetha institute of medical and technical sciences", "saveetha medical college"], "Shanghai Jiao Tong University": ["shanghai jiaotong university"],
         "Xi'an Jiaotong University": ["xian jiao tong university"], "Central South University": ["xiangya hospital", "xiangya school of medicine"], "Vellore Institute of Technology": ["vit university"], "Sichuan University": ["west china hospital", "west china school of medicine"],
         "Chinese Academy of Medical Sciences & Peking Union Medical College": ["peking union medical college hospital"], "Second Military Medical University": ["naval medical university"],
         "Indiana University–Purdue University Indianapolis": ["indiana university school of medicine"], "University of Colorado Denver": ["university of colorado school of medicine", "university of colorado anschutz medical campus"], "Cornell University": ["weill cornell medicine", "weill cornell medical college"],
         "University of Pennsylvania": ["perelman school of medicine"], "Northwestern University": ["feinberg school of medicine"], "University of California, Los Angeles": ["david geffen school of medicine"], "University of Southern California": ["keck school of medicine"],
         "Case Western Reserve University": ["cleveland clinic lerner college of medicine"], "Universidade de Lisboa": ["instituto superior tecnico"], "Brown University": ["warren alpert medical school"], "New York University": ["nyu school of medicine", "nyu langone health", "nyu langone medical center"], "Harvard University": ["harvard th chan school of public health"],
         "Johns Hopkins University": ["johns hopkins hospital", "johns hopkins bloomberg school of public health"], "Yeshiva University": ["albert einstein college of medicine"], "Xuzhou Medical College": ["xuzhou medical university"], "University of Maryland, Baltimore": ["university of maryland school of medicine", "university of maryland medical center"],
         "COMSATS Institute of Information Technology": ["comsats university"], "Shanmugha Arts, Science, Technology & Research Academy": ["sastra deemed university", "sastra deemed to be university"], "Sanya University": ["university of sanya"],
         "Hebei University of Engineering": ["hebei engineering university"], "PLA Army Engineering University": ["army engineering university of pla"], "University of Education, Pakistan": ["university of education lahore"],
         "China University of Petroleum, Beijing": ["china university of petroleum beijing"], "China University of Petroleum, East China": ["china university of petroleum huadong", "china university of petroleum east china", "china university of petroleum qingdao"],
         "Koneru Lakshmaiah Education Foundation": ["kl university", "k l university", "koneru lakshmaiah university"]}
# names that say nothing about which university is meant count only next to its city; those in NEVER are other places entirely
GENERIC = set("university of the and for institute college school national international indian islamic technology technologies science sciences medical medicine health agriculture agricultural education management business administration engineering nursing state applied research".split())
PLAIN = set("hospital hospitals center centre general central university teaching clinic s childrens womens women children peoples people first second third fourth fifth no 1 2 3 4 5 affiliated regional royal military cancer red cross memorial city county province provincial municipal public saint st st".split())
NEEDS_CITY = {"jawaharlal nehru medical college", "government medical college and hospital", "presidency university", "amity university", "china university of petroleum"}
NEVER = {"college of business administration", "school of nursing and midwifery", "hindu college", "nanchang institute of technology",
         "brigham and womens hospital"}      # a Harvard teaching hospital that ROR lists under Tufts
BEFORE = set("of the to with at by in from and for hospital hospitals school college institute institution center centre faculty department affiliated clinic laboratory campus branch unit program programme".split())
AFTER_NO = set("of for at road rd street avenue lane press town new park hospitality".split())
PAIR = re.compile(r"^(university of|indian institute|national institute of|indian institutes|state university of|government college|islamic azad|california state|city university of|pennsylvania state|purdue university|texas a|louisiana state|southern illinois|china university|north carolina|universidad|universite|universita|government|king saud bin)")


# universities whose ROR id the atlas table lacks, looked up by name and country
ROR_EXTRA = {"uk:10008173": "02gbq8p27", "uk:10080811": "020jfw620", "eu:FR0651": "03gnr7b55", "eu:FR0614": "051escj72", "eu:FR0625": "015m7wh34", "eu:FR0367": "02rx3b187", "eu:FR0586": "027ankh97", "eu:FR0704": "02kzqn938",
             "eu:HR0041": "0487vq079", "ea:KR-239": "050mgpz97"}
OWN_ONLY = {"Tufts University"}      # ROR files a Harvard teaching hospital under it, so only papers that name the university itself count


def universities():
    out = list(csv.DictReader(open(ROOT / "data" / "world.csv", encoding="utf-8")))
    for u in out:
        u["ror"] = u["ror"][-9:] or ROR_EXTRA.get(u["id"], "")
    return out


def countries_of_atlas():
    return {u["country"] for u in universities()}


def norm(s):
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower()
    for a, b in (("ı", "i"), ("ß", "ss"), ("ø", "o"), ("ł", "l"), ("đ", "d"), ("&", " and ")):
        s = s.replace(a, b)
    s = re.sub(r"['’`´.]", "", s); s = re.sub(r"[^\w]+", " ", s); s = re.sub(r"\buniv\b", "university", s)
    return re.sub(r"^the ", "", re.sub(r"\s+", " ", s).strip())


class Matcher:
    def __init__(self, unis, ror):
        self.ids, self.main, self.city, self.pool, self.used, self.named = defaultdict(set), {}, {}, defaultdict(set), Counter(), set()
        listed = {w["ror"][-9:] for w in unis}; kids = {}; own = {norm(w["name"]) for w in unis}; self.country = {w["id"]: w["country"] for w in unis}
        for w in unis:
            r = w["ror"][-9:]; names = [w["name"], *EXTRA.get(w["name"], [])]; self.city[w["id"]] = norm(w["where"])
            if r:
                d = json.loads((ror / f"{r}.json").read_text()); names += [n["value"] for n in d["names"] if "acronym" not in n["types"]] + [x["label"] for x in d["rel"] if x["type"] == "predecessor" and x["id"][-9:] not in listed]; self.city[w["id"]] = norm(d["city"])
                kids[w["id"]] = [x["label"] for x in d["rel"] if x["type"] == "child" and x["id"][-9:] not in listed]
            m = re.fullmatch(r"(\w+(?: \w+)?) university", norm(w["name"])); names += [f"{m[1]} {t}" for t in ("medical school", "school of medicine", "medical center", "business school", "law school")] if m else []
            self.main[w["id"]] = norm(w["name"]); self.pool[w["country"]].add(w["id"])
            for n in names:
                k = norm(re.sub(r"\s*\([^)]*\)", "", n)); k2 = norm(n)
                for q in {k, k2, re.sub(r"\buniversity of (.+)", r"university of \1", k)}:
                    if len(q) > 6 and (" " in q or not q.isascii()) and q not in NEVER:
                        self.ids[q].add(w["id"])
        for u, ls in kids.items():          # its own hospitals and institutes, where the name is not also a university's
            for q in {norm(x) for x in ls}:
                mine = {t for t in (self.main[u] + " " + self.city[u]).split() if t not in GENERIC and len(t) > 3}
                if len(q) > 9 and q not in own and q not in NEVER and (set(q.split()) & mine or (re.search(r"hospital|hopita|infirmary|klinik", q) and len(set(q.split()) - GENERIC - PLAIN) > 0)):
                    self.ids[q].add(u)
        self.longest = max(len(k.split()) for k in self.ids)

    def choose(self, name, pool, seg):
        m = self.ids[name] & pool; near = lambda u: self.city[u] and re.search(rf"\b{re.escape(self.city[u])}\b", seg)
        if name in NEEDS_CITY or set(name.split()) <= GENERIC:
            m = {u for u in m if near(u)}
        if len(m) > 1:                      # one name, several universities: the main name wins, then the city, then the country named by the database
            m = {u for u in m if self.main[u] == name} or m
            if len(m) > 1:
                m = {u for u in m if near(u)} or {u for u in m if self.country[u] in self.named}
        return next(iter(m)) if len(m) == 1 else None

    def scan(self, text, pool, seg):
        t = text.split(); i = 0; out = set()
        while i < len(t):
            for n in range(min(self.longest, len(t) - i), 0, -1):
                k = " ".join(t[i:i + n])
                if k in self.ids and (i == 0 or t[i - 1] in BEFORE) and not (i + n < len(t) and t[i + n] in AFTER_NO):
                    u = self.choose(k, pool, seg)
                    if u:
                        out.add(u); self.used[u, k] += 1; i += n - 1; break
            i += 1
        return out

    def paper(self, inst, countries):
        self.named = {ALIAS.get(c, c) for c in countries}
        if countries & {"China", "Hong Kong", "Macau", "Macao", "Taiwan"}:      # the database files some of these under China
            countries = countries | {"China", "Hong Kong", "Macau", "Taiwan"}
        pool = set().union(*[self.pool.get(c, set()) | self.pool.get(ALIAS.get(c, c), set()) for c in countries]) if countries else set(); out = set()
        if pool:
            for seg in inst.split(";"):
                parts = [norm(p) for p in re.split(r"[,()/]| - ", seg)]; parts = [p for p in parts if p]; whole = norm(seg); used = False; j = 0
                while j < len(parts):
                    if j + 1 < len(parts) and PAIR.match(parts[j]):
                        both = self.scan(parts[j] + " " + parts[j + 1], pool, whole); one = self.scan(parts[j], pool, whole)
                        longer = [k for k in (parts[j] + " " + parts[j + 1], re.sub(r"^university of (.*)", r"university of \1", parts[j] + " at " + parts[j + 1])) if k in self.ids and self.choose(k, pool, whole)]
                        if longer:
                            u = self.choose(longer[0], pool, whole); out.add(u); self.used[u, longer[0]] += 1; j += 2; continue
                        out |= one or both; j += 1; continue
                    out |= self.scan(parts[j], pool, whole); j += 1
        return out, bool(pool)


def classify(reason):
    q = [x.strip().lstrip("+") for x in reason.split(";") if x.strip()]; g = {k for k, _, f in GROUPS if any(f(x) for x in q)}
    if "Concerns/Issues about Data" in q and "mill" not in g:      # in mass retractions this is part of a stock notice
        g.add("data")
    return g, q


def papers(path):
    seen = set()
    for r in csv.DictReader(open(path, encoding="utf-8", errors="replace", newline="")):
        y = r["OriginalPaperDate"].split(" ")[0].split("/")[-1]
        if r["RetractionNature"] != "Retraction" or not y.isdigit() or not Y0 <= int(y) <= Y1:
            continue
        doi = r["OriginalPaperDOI"].strip().lower(); key = (doi, r["Institution"]) if doi and doi != "unavailable" else r["Record ID"]
        if key in seen:
            continue
        seen.add(key); g, q = classify(r["Reason"])
        if "Retract and Replace" in q or "Temporary Removal" in q or (PUBLISHER & set(q) and not g):
            yield None; continue
        yield dict(year=int(y), inst=r["Institution"], cs={c.strip() for c in r["Country"].split(";") if c.strip()}, g=g, hindawi=r["Publisher"].startswith("Hindawi"), doi=doi, pub=r["Publisher"], forged="False/Forged Affiliation" in q,
                   other=any(t in r["ArticleType"] for t in ("Conference", "Book Chapter")) or r["ArticleType"].strip("; ") == "Preprint")


def main():
    unis = universities(); missing = set(EXTRA) - {u["name"] for u in unis}; nm = {u["id"]: u["name"] for u in unis}
    if missing:
        print("EXTRA names not in the pool:", missing)
    M = Matcher(unis, Path(sys.argv[2])); links = json.loads(Path(sys.argv[3]).read_text()); C = defaultdict(Counter); T = Counter(); both = Counter(); byror = {u["ror"]: u["id"] for u in unis if u["ror"]}
    own = {u["id"] for u in unis if u["name"] in OWN_ONLY}; oa = {x["openalex_id"]: byror[x["counts_for"]] for x in csv.DictReader(open(ROOT / "data" / "sources" / "openalex_papers.csv"))}
    for p in papers(sys.argv[1]):
        if p is None:
            T["left_out"] += 1; continue
        ln = links.get(p["doi"])
        if p["other"] and not (ln and ln[0] in ("article", "review")):      # conference papers and book chapters are not in the paper counts either
            T["not_articles"] += 1; continue
        T["papers"] += 1; T["hindawi"] += p["hindawi"]
        for k in p["g"]:
            T[k] += 1
        T["no_reason_group"] += not p["g"]
        if p["forged"]:                     # an author claimed a university they were not at, and the notice rarely says which
            T["forged_affiliation"] += 1
            for u in {oa[i] for i in (ln[1] if ln else []) if i in oa}:
                C[u]["forged"] += 1             # so that OpenAlex's own count can leave them out too
            continue
        named, inpool = M.paper(p["inst"], p["cs"]); T["in_atlas_countries"] += inpool
        if ln and ln[1]:
            us = {oa[i] for i in ln[1] if i in oa}; us -= own - named; T["linked_by_openalex"] += bool(us)
            both["either"] += len(us | named); both["both"] += len(us & named); both["openalex"] += len(us); both["name"] += len(named)
        else:
            us = named; T["matched_by_name"] += bool(us)
        T["matched"] += bool(us)
        for u in us:
            c = C[u]
            for k in {"retracted"} | p["g"]:
                c[k] += 1; c[k + "_h"] += p["hindawi"]
    keys = ["retracted", *[g[0] for g in GROUPS]]; cols = keys + [k + "_h" for k in keys] + ["forged"]      # _h: of those, in Hindawi journals
    with open(ROOT / "data" / "retractions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["id", *cols]); w.writerows([u["id"], *[C[u["id"]][k] for k in cols]] for u in unis)
    T["name_confirmed"] = round(both["both"] / max(1, both["name"]), 3); T["universities_with_any"] = sum(c["retracted"] > 0 for c in C.values()); T["counted_for_universities"] = sum(c["retracted"] for c in C.values())
    (ROOT / "data" / "retractions_summary.json").write_text(json.dumps(dict(years=[Y0, Y1], groups=[[k, l] for k, l, _ in GROUPS], **T), indent=1) + "\n"); print(dict(T)); print("the two ways of matching, pairs of paper and university:", dict(both))
    print([(nm[u], c["retracted"], c["copy"], c["retracted_h"]) for u, c in sorted(C.items(), key=lambda t: -t[1]["retracted"])[:30]])


if __name__ == "__main__":
    main()
