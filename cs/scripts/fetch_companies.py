"""
Who works at the technology companies now, by the universities in their past: ORCID (public data, CC0; keyless).

    python3 -I scripts/fetch_companies.py RAW_DIR            # downloads what RAW_DIR lacks, then counts
    -> data/sources/company_people.csv, company_totals.csv

For each company, every public ORCID record that lists it as a current institution. The search is asked for two fields only,
the names of current and past institutions: no names, addresses or ORCID iDs are downloaded, and only counts are kept.
A person counts for a university when it is among their past institutions, whether they studied or worked there (ORCID's
search does not separate the two), once per university and company. Records that list three or more of the companies as
current are left out as unreliable. Counts of 1 or 2 are written "<3".
University names are matched on ROR's names for it, alone or followed by a school or department, plus the EXTRA list below.
"""
import csv, json, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
UA = {"User-Agent": "cooked-whatif-site/1.0"}
# key, search phrases, pattern an institution's name must match (lower case, punctuation as spaces)
CO = [("google", ["Google", "DeepMind"], r"^(google|deepmind)\b(?!.*(scholar|certificate|digital garage|coursera))|\bgoogle (deepmind|research|brain)\b"),
      ("microsoft", ["Microsoft"], r"\bmicrosoft\b(?!.*(certif|academy|learn))"),
      ("meta", ["Meta Platforms", "Meta", "Facebook"], r"^(meta|fair meta)$|^meta (platforms|united|israel|uk|canada|france|switzerland|ireland|research|ai|reality|fair|inc|facebook|superintelligence)\b|\bfacebook\b"),
      ("amazon", ["Amazon"], r"^amazon$|^amazon (united states|germany|united kingdom|canada|india|web|com|lab ?126|services|robotics|alexa|science|research|prime|inc|corporate|development|aws|uk|agi|music|ads|search|spain|luxembourg)\b|\baws\b"),
      ("apple", ["Apple"], r"^apple( inc| united| germany| israel| uk| computers?| canada| china| switzerland| france)?( .*)?$(?<!hotel)(?<!academy)"),
      ("nvidia", ["NVIDIA"], r"\bnvidia\b(?!.*(certif|institute))"), ("ibm", ["IBM"], r"\bibm\b"), ("openai", ["OpenAI", "Open AI"], r"^open ?ai\b"),
      ("anthropic", ["Anthropic"], r"^anthropic( pbc| united states| inc| ireland| uk)?$"),
      ("samsung", ["Samsung"], r"^samsung$|^samsung (electronics|research|sds|semiconductor|advanced institute|r d|austin|south korea|india|brazil|poland|china|united|israel|russia|display|ai)\b"),
      ("huawei", ["Huawei"], r"\bhuawei\b"), ("tencent", ["Tencent"], r"\btencent\b"), ("alibaba", ["Alibaba"], r"\balibaba\b"), ("bytedance", ["ByteDance", "TikTok"], r"\b(bytedance|tiktok)\b"), ("baidu", ["Baidu"], r"\bbaidu\b")]
UNIT = r"(institute for|information sciences|guanghua|shenzhen|health|school|college|department|dept|faculty|institute of|graduate|medical|medicine|center|centre|division|laborator|business|law|engineering|computer|computing|main|hospital|library|press|cs|eecs|department of)"
EXTRA = {"mit": r"^mit\b(?!.*(world peace|art design|pune|manipal|muzaffarpur))|^massachusetts institute of technology\b", "harvard": r"^harvard\b", "stanford": r"^(leland )?stanford\b", "cambridge": r"\buniversity of cambridge\b|^cambridge university$|\bcollege cambridge\b",
         "oxford": r"\buniversity of oxford\b|^oxford university$|\bcollege oxford\b", "carnegie-mellon": r"^carnegie mellon\b(?!.*(qatar|africa|rwanda))", "georgia-tech": r"^georgia (institute of technology|tech)\b", "uc-berkeley": r"^(university of california|uc)( at)? berkeley\b|^berkeley university",
         "ucla": r"^ucla\b|^university of california( at)? los angeles\b", "uc-san-diego": r"^ucsd\b|^(university of california|uc)( at)? san diego\b", "illinois": r"^university of illinois( at)? urbana|^uiuc\b", "columbia": r"^columbia university\b|^columbia business school|^columbia engineering",
         "cornell": r"^cornell\b", "yale": r"^yale\b", "princeton": r"^princeton university\b", "nyu": r"^nyu\b(?!.*(shanghai|abu dhabi))|^new york university\b(?!.*(shanghai|abu dhabi))", "penn": r"^university of pennsylvania\b|^the wharton school|^wharton\b", "michigan": r"^university of michigan\b(?!.*(dearborn|flint))",
         "ut-austin": r"^university of texas( at)? austin\b", "washington": r"^university of washington\b(?!.*(bothell|tacoma))", "wisconsin": r"^university of wisconsin( at)? madison\b", "umass-amherst": r"^university of massachusetts( at)? amherst\b", "purdue": r"^purdue university\b(?!.*(fort wayne|northwest|calumet|global))",
         "tu-munich": r"^(technical university (of )?munich|technische universitat munchen|technische universitaet muenchen|tu munich|tum)\b", "eth-zurich": r"^eth\b|^eidgenossische technische hochschule zurich|^swiss federal institute of technology( in| eth)? zurich", "epfl": r"^epfl\b|^ecole polytechnique federale de lausanne|^swiss federal institute of technology( in)? lausanne",
         "imperial": r"^imperial college\b", "ucl": r"^university college london\b|^ucl\b(?!.*louvain)", "kings-college-london": r"^king s college london\b", "paris-saclay": r"\bparis saclay\b|^universite paris sud\b|^universite paris xi\b", "ens-paris": r"^ecole normale superieure( paris| de paris| psl| ulm)?( departement .*)?$",
         "science-tokyo": r"^tokyo institute of technology\b|^institute of science tokyo\b|^tokyo medical and dental university\b", "latakia": r"^(tishreen|latakia) university\b", "homs": r"^(al ?baath|homs|albaath) university\b", "hse": r"\bhigher school of economics\b|^hse\b", "mipt": r"^moscow institute of physics and technology\b|^mipt\b",
         "bsuir": r"^belarus(ian)? state university of informatics\b", "belarusian-state": r"^belarus(ian)? state university( department.*| faculty.*)?$", "moscow-state": r"^(lomonosov )?moscow state university( department.*| faculty.*| named after .*)?$|^mv lomonosov moscow state university|^m v lomonosov moscow state university",
         "iit-bombay": r"^(indian institute of technology|iit)( at)? bombay\b", "iit-kanpur": r"^(indian institute of technology|iit)( at)? kanpur\b", "iit-roorkee": r"^(indian institute of technology|iit)( at)? roorkee\b", "vit": r"^vellore institute of technology\b|^vit (university|vellore)\b", "srm": r"^srm (institute|university)\b",
         "unsw": r"^(university of new south wales|unsw)\b", "vnu-hanoi": r"^vietnam national university hanoi\b|^vnu university of engineering", "nus": r"^national university of singapore\b", "ntu-singapore": r"^nanyang technological university\b", "ntnu": r"^norwegian university of science and technology|^ntnu\b"}


# not jobs: courses, certificates, user groups, student programmes; and unrelated places with the same name
NOTJOB = re.compile(r"\b(developers? (group|student|academy|institute|program|community|expert)|student (club|ambassador|partner)|academy|certif\w*|coursera|udacity|scholar|scholarship|digital garage|skillshop|hostel|hotel|international school|apple tree|apple violet|partners in learning|learn|office|innovative educator|medical cent\w+|hospital|health sciences)\b")


ALSO = {"unicamp": ["state university of campinas"], "tsinghua": ["tsinghua shenzhen international graduate school", "tsinghua berkeley shenzhen institute"]}   # added to ROR's names


def norm(s):
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower().replace("ł", "l").replace("ß", "ss").replace("ø", "o")
    return re.sub(r"^the ", "", " ".join(re.sub(r"[^\w]+", " ", s).split()))


def get(url, accept):
    for k in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA | {"Accept": accept}), timeout=90).read().decode()
        except (urllib.error.URLError, TimeoutError) as e:
            if getattr(e, "code", 0) in (400, 404):
                raise
        time.sleep(3 + 4 * k)
    raise RuntimeError(url)


def download(key, words, raw):
    out = raw / f"{key}.csv"
    if out.exists():
        return
    q = " OR ".join(f'current-institution-affiliation-name:"{w}"' for w in words); text = ""
    for start in range(0, 10000, 1000):
        t = get("https://pub.orcid.org/v3.0/csv-search/?" + urllib.parse.urlencode({"q": q, "fl": "current-institution-affiliation-name,past-institution-affiliation-name", "rows": 1000, "start": start}), "text/csv")
        body = t.split("\n", 1)[1] if "\n" in t else ""; text += body if body.endswith("\n") or not body else body + "\n"
        if len(list(csv.reader(body.splitlines()))) < 1000:
            break
    out.write_text(text)


def matchers(unis):
    def ror(u):
        return [n for n in json.loads(get("https://api.ror.org/v2/organizations/" + u["ror"], "application/json"))["names"]]
    with ThreadPoolExecutor(4) as p:
        names = list(p.map(ror, unis))
    M = []
    for u, ns in zip(unis, names):
        if u["id"] in EXTRA:
            M.append((u["id"], re.compile(EXTRA[u["id"]]))); continue
        full = {norm(n["value"]) for n in ns if "acronym" not in n["types"]} | {norm(u["name"])}
        full |= set(ALSO.get(u["id"], []))
        full = {f for f in full if " " in f}       # one-word names (cities) say too little
        M.append((u["id"], re.compile("^(" + "|".join(sorted(map(re.escape, full), key=len, reverse=True)) + rf")( {UNIT}.*)?$")))
    return M


def main():
    raw = Path(sys.argv[1]); raw.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as p:
        list(p.map(lambda c: download(c[0], c[1], raw), CO))
    unis = list(csv.DictReader(open(ROOT / "data" / "universities.csv"))); M = matchers(unis)
    split = lambda s: [norm(x.replace("\\,", ",")) for x in re.split(r"(?<!\\),", s) if x.strip()]
    pat = [(k, re.compile(p)) for k, _, p in CO]; table = {u["id"]: Counter() for u in unis}; tot = {}; memo = {}
    for key, _, p in CO:
        rx = re.compile(p); n = past = mixed = 0
        for row in csv.reader((raw / f"{key}.csv").read_text().splitlines()):
            cur, old = split(row[0] if row else ""), split(row[1] if len(row) > 1 else "")
            cur = [x for x in cur if not NOTJOB.search(x)]
            if not any(rx.search(x) for x in cur):
                continue
            if sum(any(q.search(x) for x in cur) for _, q in pat) >= 3:
                mixed += 1; continue
            n += 1; past += bool(old); hit = set()
            for x in set(old):
                if x not in memo:
                    memo[x] = [i for i, m in M if m.search(x)]
                hit.update(memo[x])
            for i in hit:
                table[i][key] += 1
        tot[key] = dict(company=key, people=n, with_a_past=past, left_out=mixed)
    for x, h in memo.items():
        assert len(h) < 2, (x, h)
    keys = [c[0] for c in CO]
    with open(SRC / "company_people.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", *keys, "total"])
        w.writerows([u["id"], *[(lambda c: c if c == 0 or c >= 3 else "<3")(table[u["id"]][k]) for k in keys], (lambda c: c if c == 0 or c >= 3 else "<3")(sum(table[u["id"]].values()))] for u in unis)
    with open(SRC / "company_totals.csv", "w", newline="") as f:
        w = csv.DictWriter(f, tot["google"]); w.writeheader(); w.writerows(tot.values())
    for t in tot.values():
        print(t, table and sorted(((c[t["company"]], i) for i, c in table.items()), reverse=True)[:7])
    un = Counter(x for x, h in memo.items() if not h and re.search(r"univ|instit|college|school", x)); print(len(memo), "names;", len(un), "unmatched")
    (raw / "unmatched.txt").write_text("\n".join(sorted(un)))


if __name__ == "__main__":
    main()
