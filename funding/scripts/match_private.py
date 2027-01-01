"""Which university is this host, for company money and the foundations added with it. Uses match.py, with one more rule: a hospital counts with a
university when it belongs to it or carries its name, because companies and medical charities often pay the hospital. Hospitals where a university
only teaches do not count. names_private.csv holds the names checked by hand (place * means any; an empty id means: none of ours).
"""
from match import *

MAN3 = {}
for r in csv.DictReader(open(HERE + "names_private.csv", encoding="utf8")):
    i = r["id"]
    if i.startswith("JP:"):
        i = one(N["JP"].get(norm(i[3:]), set()))
        assert i, r
    if i and i not in ID:
        k = norm(i)
        u = one({x for c in N for x in N[c].get(k, ())}) if r["place"] == "*" else one(N[r["place"]].get(k, set())) or one(RN[r["place"]].get(k, set()))
        u = u or one({x for c in RN for x in RN[c].get(k, ())})
        assert u, r
        i = u
    MAN3[r["place"], norm(r["host"])] = i
CODE = json.load(open("gates_cc.json"))   # names of places -> two-letter codes
# the same name in several places: the one that most people mean is in names_private.csv, the others stay out
EVERY, EVERY2, EBAG = (collections.defaultdict(set) for _ in range(3))
for c in N:
    for k, v in N[c].items():
        EVERY[k] |= v
    for k, v in B[c].items():
        EBAG[k] |= v
for c in RN:
    for k, v in RN[c].items():
        EVERY2[k] |= v
WRONG = {"I36788626"}   # OpenAlex reads "Regents of the University of ..." as Regent University
HOSP = re.compile(r"\b(hospitals?|hosp|medical (center|centre|ctr|cente|school)|med (ctr|cntr|center)|health (system|sciences?|care|network|center|centre|services)|healthcare|clinics?|clinical|school of medicine|college of medicine|faculty of medicine|(comprehensive )?cancer (center|centre|institute|hospital)|medicine|physicians( group)?|childrens?|research (institute|center|foundation)|institute|affiliated|main|campus|adult|inc|llc|corporation|nhs (foundation )?trust|klinikum|universitatsklinikum|cliniques?|hopital|policlinico|ospedale|ziekenhuis|medisch centrum)\b")
NOHOSP = re.compile(r"baylor scott|baylor research|hackensack|virtua|advocate|veterans|\bva\b|research triangle")
SHORT = (("univ", "university"), ("u", "university"), ("uni", "university"), ("hosp", "hospital"), ("med", "medical"), ("ctr", "center"), ("st", "state"))


PAT = collections.defaultdict(list)
for r in csv.DictReader(open(HERE + "patterns_private.csv", encoding="utf8")):
    i = r["university"]
    if i and i not in ID and not i.startswith("x:"):
        k = norm(i)
        i = one(N[r["place"].strip("+")].get(k, set())) if r["place"] != "*" else one(EVERY.get(k, set()))
        i = i or one(EVERY2.get(k, set()))
        if not i:
            print("no such university:", r)
    PAT[r["place"]].append((re.compile(r["pattern"]), i or None))
GENERIC = {"national university", "university college", "international university", "american university", "state university", "catholic university", "medical university", "city university", "university school", "central university",
           "university of london", "university of california", "university of texas", "university of north", "university of south", "university of the", "the university", "capital university", "women university", "university health", "health university", "university of medicine", "medicine university", "northern university", "eastern university", "western university", "southern university", "royal university", "free university", "technical university", "union university"}
UNI = re.compile(r"universi|univers|hochschule|大学|대학|yliopisto|uniwersytet|egyetem")


def tidy(h):
    h = re.sub(r"\b(the )?(board of )?(trustees|regents|president and fellows|president & fellows|board of directors)( of)?\b", " ", h, flags=re.I)
    h = re.sub(r"\b(a|an) [a-z ]*(corporation|institution)\b|\b(dba|d/b/a)\b.*", " ", h, flags=re.I)
    return re.sub(r"\s+", " ", h).strip(" ,.-")


# a system of universities is not a university: the city tells which one was paid
CITY = {"CA": ("university of california|^uc ", {"SAN FRANCISCO": "us:110699", "LOS ANGELES": "us:110662", "LA JOLLA": "us:110680", "SAN DIEGO": "us:110680", "IRVINE": "us:110653", "ORANGE": "us:110653", "SACRAMENTO": "us:110644", "DAVIS": "us:110644", "BERKELEY": "us:110635", "RIVERSIDE": "us:110671"}),
        "WI": ("university of wi", {"MADISON": "us:240444"}), "NY": ("state university of n|suny", {"STONY BROOK": "us:196097", "BUFFALO": "us:196088", "AMHERST": "us:196088", "SYRACUSE": "us:196307", "BROOKLYN": "us:196255"}),
        "IL": ("university of il", {"CHICAGO": "us:145600", "PEORIA": "us:145600", "URBANA": "us:145637", "CHAMPAIGN": "us:145637"}), "TN": ("university of t", {"MEMPHIS": "us:487010", "KNOXVILLE": "us:221759"}), "NE": ("university of ne", {"OMAHA": "us:181428"})}
SYSTEM = re.compile(r" System$|^State University of New York$|^University System of")


@functools.lru_cache(None)
def byname(pl, h, med=False):
    k = norm(h)
    if med:
        for r, i in PAT["US+"]:
            if r.search(k):
                return i, "manual"
    for p in (pl, "*"):
        if (p, k) in MAN3:
            return MAN3[p, k] or None, "manual"
    if pl not in ("US", "*") and pl in N:      # outside the US the plain name comes first, the hospitals after it
        u, w = match2("PRIV", pl, h, "")
        if u and w in ("name", "bag", "ror", "legal"):
            return u, w
        for x in re.split(r"\s*[,;/]\s*|\s+(?:and|och|und|ja)\s+", h):       # two universities in one field: the first one named
            u = one(N[pl].get(norm(x), set())) if len(norm(x)) > 5 and not any(r.search(k) and not i for r, i in PAT[pl]) else None
            if u:
                return u, "first"
    for p in (pl, "*"):
        for r, i in PAT[p]:
            if r.search(k) and not (p == "DE" and re.search("applied sc|angewandte|of education|fachhochschule|padagogische|music|musik|max planck|fraunhofer|leibniz inst|helmholtz", k)):
                return i, "manual"
    if re.search("大学", h):
        if re.search("高等学校|中学校|小学校|高校|中・高|中等教育", h):
            return None, ""
        q = re.sub(r"^(国立|公立)?大学法人|^学校法人.*?(?=\S+大学)|\s", "", h)
        for m in (re.match(r".*?大学院大学", q), re.match(r".*?大学", q)):
            if m:
                if ("JP", norm(m[0])) in MAN3:
                    return MAN3["JP", norm(m[0])], "manual"
                u, w = match2("PRIV", "JP", m[0], "")
                if u and w != "raw":
                    return u, w
        for m in re.finditer("大学院大学|大学", q):          # "東海国立大学機構 名古屋大学"
            for a in range(m.start()):
                x = norm(q[a:m.end()])
                if len(x) > 3 and (one(N["JP"].get(x, set())) or ("JP", x) in MAN3):
                    return MAN3.get(("JP", x)) or one(N["JP"][x]), "name"
    if pl in N and pl != "*":
        u, w = match2("PRIV", pl, h, "")
        if w == "manual" and not u:
            u = None
        if u and w not in ("raw",):
            return u, w
        q = tidy(h)
        if q != h:
            u, w = match2("PRIV", pl, q, "")
            if u and w != "raw":
                return u, w
    else:
        for E in (EVERY, EBAG, EVERY2):
            if len(E.get(k if E is not EBAG else bag(h), ())) == 1 and len(k.split()) > 1:
                return one(E[k if E is not EBAG else bag(h)]), "name"
    if HOSP.search(k) and not NOHOSP.search(k):
        # "Duke University Medical Center" -> "duke university"
        cut = k[:HOSP.search(k).start()].strip()
        for q in (cut, re.sub(r"\s+", " ", HOSP.sub(" ", k)).strip(), re.sub(r" (of|at|and|for)$", "", cut), re.sub(r"^(of|at|the) ", "", re.sub(r"\s+", " ", HOSP.sub(" ", k)).strip())):
            if len(q) < 7 or not re.search("univ|colle|hochschule|school|institute of tech|karolinska|politec|polytech", q) or q in ("university of", "state university", "university", "university of london"):
                continue
            if pl in N and pl != "*":
                u = one(N[pl].get(q, set())) or one(RN[pl].get(q, set()))
            else:
                u = one(EVERY.get(q, set())) or one(EVERY2.get(q, set()))
            if u:
                return u, "hospital"
    u = inside(pl, k)
    if u:
        return u, "inside"
    if pl == "*":
        for r, i in PAT["US"]:
            if i and r.search(k):
                return i, "manual"
    return None, ""


def inside(pl, k):
    """The longest run of words in a longer name that is a university's name: "the first affiliated hospital of soochow university"."""
    if NOHOSP.search(k):
        return None
    here = pl in N and pl != "*"
    for q in dict.fromkeys((k, re.sub(r"\s+", " ", HOSP.sub(" ", k)).strip())):
        t = q.split()
        for m in range(min(9, len(t)), 1, -1):
            hit = set()
            for j in range(len(t) - m + 1):
                g = " ".join(t[j:j + m])
                if not UNI.search(g) or g in GENERIC or len(bag(g).split()) < 2 or g.endswith("university") and t[j + m:j + m + 1] == ["of"]:
                    continue
                for E, x in (((N[pl], g), (B[pl], bag(g)), (RN[pl], g)) if here else ((EVERY, g), (EBAG, bag(g)), (EVERY2, g))):
                    if len(E.get(x, ())) == 1:
                        hit |= E[x]
                        break
            if hit:
                return one(hit)
    return None


MED = {"Open Payments", "ClinicalTrials.gov", "Pfizer", "Lilly", "Novartis", "Merck Sharp & Dohme", "AstraZeneca", "AbbVie", "Roche", "Moderna", "Johnson & Johnson", "Amgen", "Bristol Myers Squibb", "GSK", "Sanofi", "Regeneron", "Takeda", "Boehringer Ingelheim", "Gilead"}


@functools.lru_cache(None)
def match3(f, pl, h, hid):
    """funder, place (?XX: only a guess, *: unknown), host name|state or host name|OpenAlex's name, and ipeds:number, city:NAME or OpenAlex's id"""
    u, w = match4(f in MED, pl, h, hid, f)
    if u and not hid.startswith("ipeds:") and SYSTEM.search(label(u)):
        return None, "system"
    return u, w


HOME = {"American Heart Association": "US", "American Cancer Society": "US", "Alzheimer's Association": "US", "Brain & Behavior Research Foundation": "US", "BrightFocus": "US", "Michael J. Fox Foundation": "US", "Helmsley": "US", "McDonnell Foundation": "US", "Moore Foundation": "US",
        "Sloan Foundation": "US", "Templeton": "US", "Volkswagen Foundation": "DE", "Carl Zeiss Foundation": "DE", "Wilhelm Sander": "DE", "Brain Canada": "CA", "Canadian Cancer Society": "CA", "Cancer Research Society": "CA", "India Alliance": "IN", "Telethon": "IT", "Heart Foundation": "AU", "National Breast Cancer Foundation": "AU"}
DOCTORS = {"American Heart Association", "American Cancer Society", "Alzheimer's Association", "Brain & Behavior Research Foundation", "BrightFocus", "Michael J. Fox Foundation"}
SCHOOL = re.compile("附属.*(高等学校|中学校|小学校|高校|中・高|中等教育|校舎)|(高等学校|中学校|小学校)$")


@functools.lru_cache(None)
def match4(med, pl, h, hid, f=""):
    if hid.startswith("ipeds:"):
        u = "us:" + hid[6:]
        return (u, "ipeds") if u in ID else ("x:" + u, "ipeds") if "x:" + u in IP else byname("US", h)
    guess = pl.startswith("?")
    pl = PL.get(pl.strip("?"), pl.strip("?"))
    pl = CODE.get(pl, pl)
    parts = h.split("|")
    if hid.startswith("city:") or med:
        name, st = (parts + [""])[:2]
        u, w = byname(pl, name, True)
        if (not u or SYSTEM.search(label(u))) and st in CITY and w != "manual" and re.search(CITY[st][0], norm(name)):
            i = CITY[st][1].get(hid[5:])
            return (i, "city") if i else (None, "")
        return u, w
    found = []
    if SCHOOL.search(parts[0]):
        return None, "school"
    # a university of several campuses named without one: medical charities mean the campus with the medical school
    k = re.sub(r"^(the )?((board of )?regents of )?(the )?", "", norm(parts[0]))
    if f in DOCTORS and k in ("university of colorado", "university of maryland"):
        return ("us:126562" if "colorado" in k else "us:163259"), "campus"
    for n, x in enumerate(parts):
        if not x or n and hid in WRONG:
            continue
        if n and not found and parts[0] and f == "Volkswagen Foundation":     # many partners: only the host of the lead applicant counts
            return None, "partner"
        # the first part is the host of the lead applicant; OpenAlex's own pick, and the place that comes with it, can be a partner
        for p in dict.fromkeys((pl, "*") if guess or n else (pl, HOME.get(f, pl), "*") if f in HOME else (pl,)):
            u, w = byname(p, x)
            if w == "manual" and not u:
                if found and "/" not in parts[0]:      # the list names the university itself
                    return found[0]
                return u, w                            # "McLean Hospital / Harvard University" is the hospital
            if u:
                break
        if u:
            found.append((u, w))
    # "University of Colorado" or "Regents of the University of California": OpenAlex may know which campus
    if len(found) == 2 and (SYSTEM.search(label(found[0][0])) or norm(tidy(parts[0])) in ("university of colorado", "indiana university", "university of illinois", "university of wisconsin", "university of tennessee", "university of maryland")) and found[1][0].split(":")[0] == found[0][0].split(":")[0]:
        return found[1]
    if found:
        return found[0]
    if hid and hid not in WRONG and hid in OA:
        return OA[hid], "openalex"
    return None, ""
