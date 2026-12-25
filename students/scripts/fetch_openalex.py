"""
Papers of every university on the students pages, by subject, from OpenAlex (keyless; CC0).

    python3 -I scripts/fetch_openalex.py SUBJECT CACHE_DIR [added]   # -> <subject>/data/sources/openalex.csv; resumable
                                                                     # added: only universities the file does not have yet

Articles, reviews, conference papers and book chapters, 2021-2025, by main topic, with at least one author at the university.
Universities are counted many at a time: each request filters on 57 of them and groups by institution, and any that fall outside
the 200 groups returned are asked again together. About 60 requests per subject, one at a time. Stops at the first refusal
and keeps what it has; never creates a key.

CS: the field Computer Science. compute = parallel, cloud and distributed computing, storage, on-chip networks, AI hardware.
EEE: 128 topics in five areas (AREAS), chosen from the subfields Electrical and Electronic Engineering, Control and Systems
Engineering, Electronic, Optical and Magnetic Materials, Computer Networks, Hardware and Signal Processing. Battery and
solar-cell chemistry is left out: most of it is done in chemistry and materials departments.
The sciences: each subject is a handful of parts (PARTS) that do not overlap, so that their sum is the subject. A part is a list
of OpenAlex subfields (S) or, where the subfields do not follow the subject, of topics (T). ai = papers of the subject that
OpenAlex tags with machine learning, deep learning or artificial intelligence. "all" as subject: every paper of a university, whatever the subject.
"""
import csv, hashlib, json, sys, time, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://api.openalex.org/works?filter=type:article|review|conference-paper|book-chapter,publication_year:2021-2025,"
TOP, INTL, FIRM = "citation_normalized_percentile.is_in_top_10_percent:true,", "countries_distinct_count:%3E1,", "authorships.institutions.type:company,"
T = lambda s: "|".join("T" + x for x in s.split())
AREAS = dict(
    chips=T("10323 10363 10187 11417 11522 11527 13292 12941 11032 12122 10904 11034 14117 12495 10829 11248 11005"),
    devices=T("10502 10361 10558 10472 12808 10623 11338 12529 10369 11992 11637 10299 11429 10846 10205 10752 11661 11160 11853 10460 10611 10624"),
    power=T("10175 10768 10223 10278 10603 10454 10424 11185 10573 10228 11052 10305 10511 10972 10504 11249 12451 10917 10740 11102 11343 13093 12277 14502 12737 13429 12804 12898 14276 13183 11920"),
    comms=T("10069 11458 10262 11383 10851 10326 10761 10232 10936 10767 10125 10148 12079 10964 11392 11946 11873 10847 11409 12791 12146 12024 10714 10080 10931 10500 10579 10986 11321 10860 11233 10739 13553 10796 10575 11444 11263"),
    control=T("10249 10040 10046 10876 10586 10571 10653 10791 11081 11236 11394 10879 11615 11347 12794 11749 12772 14083 12810 11602 13344"))
CS, AI = "primary_topic.field.id:17,", "primary_topic.subfield.id:1702|1707,"
PT = "primary_topic.id:"
H1, H2 = PT + "|".join([AREAS["chips"], AREAS["devices"], AREAS["power"]]) + ",", PT + "|".join([AREAS["comms"], AREAS["control"]]) + ","      # a filter takes at most 100 values
# IEEE Journal of Solid-State Circuits, Solid-State Circuits Letters, Trans. Circuits and Systems I, Electron Devices, Electron Device Letters, VLSI Systems
CHIPJ = "primary_location.source.id:S83637746|S4210192596|S116977442|S162355128|S19887683|S37538908,"
MEASURES = dict(
    cs=dict(papers=[CS], ai=[AI], theory=["primary_topic.subfield.id:1703,"], systems=["primary_topic.subfield.id:1705|1708|1712,"], compute=[PT + T("10054 10101 10715 10829 11181 10772 14067 14098 10502") + ","],
            company=[CS + FIRM], intl=[CS + INTL], top10=[CS + TOP], ai_top10=[AI + TOP], all_fields=[""]),
    eee=dict({k: [PT + v + ","] for k, v in AREAS.items()}, company=[H1 + FIRM, H2 + FIRM], intl=[H1 + INTL, H2 + INTL], top10=[H1 + TOP, H2 + TOP], chip_journals=[CHIPJ]))
S = lambda s: "primary_topic.subfield.id:" + "|".join(s.split()) + ","
P = lambda s: PT + T(s) + ","
PARTS = dict(
    biology=dict(cells=S("1307 1309 1311 1312"), ecology=S("1103 1104 1105 1109 1110 2303 2309"), neuro=S("2802 2804 2805 2806"), microbes=S("2403 2404 2405 2406")),
    biochemistry=dict(structure=P("10044 11162 10857 10407 11908 11124 10934 11335"), enzymes=P("10404 11617 11844 11618 12770 11626 11481 10301 10303 12763 12412 11924 12688 11308 10169"), genes=P("10222 10521 10604 10123 10432 10269 10878 10725 11841 11482 11736"),
                      drugs=P("10211 10178 11178 10493 10724 12534 10375 11041 10602 12434 12104"), synbio=P("10932 10621 11970 10207 10836 11289 12254")),
    chemistry=dict(physical=S("1606"), organic=S("1605"), inorganic=S("1604 1503"), analytical=S("1602 1607"), electro=S("1603")),
    physics=dict(particles=S("3106"), astro=S("3103"), matter=S("3104"), quantum=S("3107"), stat=S("3109"), instruments=S("3105")),
    materials=dict(metals=S("2506 2503"), polymers=S("2507"), electronic=S("2504"), chemistry=S("2505"), bio=S("2502"), surfaces=S("2508"), energy=P("10018 10281 10409 10247 10045 10590")),
    pure_maths=dict(algebra=P("11166 11680 11703 11673 11428 12069 10061 10287 10849"), geometry=P("13080 10304 12396 12351 10896 10229 11151"), analysis=P("11210 10884 11049 12062 11564 12812 12037 10588 11545 11022 10899 11822 11152 13234 11716"), discrete=P("10948 11476 11329 11130")),
    applied_maths=dict(modelling=P("10482 11829 13286 10410 12100"), equations=P("10194 11012 10940 11654 10541 12589 10360 10173 10339 11751"), numerics=P("11416 12727 12661 12404 10963 11205 13487 12303 10288"), stats=P("13141 10968 11235 10243 10136 11871 10845 14374 12056 13030"),
                       decisions=P("10050 10328 11031 11195 10974 12709 11413 12659 12101 12177 11720 10357 11502")))
GENOMES = P("10015 10887 11289 10885 10621 12254")            # genomics and bioinformatics, a part of cells
AIKEY = "keywords.id:machine-learning|deep-learning|artificial-intelligence,"


def whole(parts):                      # the parts together, in as few requests as the 100-value limit allows
    out = []
    for kind in ("primary_topic.subfield.id:", PT):
        v = [x for f in parts.values() if f.startswith(kind) for x in f[len(kind):-1].split("|")]; assert len(v) == len(set(v))
        out += [kind + "|".join(v[a:a + 100]) + "," for a in range(0, len(v), 100)]
    return out


for k, parts in PARTS.items():
    W = whole(parts); MEASURES[k.replace("_", "-")] = {**{a: [f] for a, f in parts.items()}, "top10": [f + TOP for f in W], "company": [f + FIRM for f in W], "intl": [f + INTL for f in W], "ai": [f + AIKEY for f in W]}
MEASURES["biology"]["genomes"] = [GENOMES]
del MEASURES["pure-maths"]["company"], MEASURES["materials"]["energy"]
W = S("2502 2503 2504 2505 2506 2507 2508"); MEASURES["materials"].update(top10=[W + TOP], company=[W + FIRM], intl=[W + INTL], ai=[W + AIKEY], energy=[PARTS["materials"]["energy"]])
MEASURES["all"] = dict(all_fields=[""])
# merged in or just before 2021-2025, with most of its papers still under the old records: Tokyo Institute of Technology and Tokyo Medical and Dental University
MERGED = {"science-tokyo": ["I114531698", "I125602781"]}
last = 0.0


def get(url, cache, meta=False):
    global last
    p = cache / (hashlib.md5(url.encode()).hexdigest() + ".json")
    if p.exists():
        return json.loads(p.read_text())
    for k in range(4):
        time.sleep(max(0, (0.12 if meta else 1.1) - (time.time() - last)))
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "cooked-whatif-site/1.0"}), timeout=100); last = time.time(); d = json.load(r)
            if not meta:
                print(r.headers.get("x-ratelimit-remaining"), end=" ", flush=True)
            p.write_text(json.dumps(d)); return d
        except urllib.error.HTTPError as e:
            if e.code < 500:
                sys.exit(f"{e.code}: {e.read()[:200]} - stopped; run again later")
        except (urllib.error.URLError, TimeoutError):
            pass
        time.sleep(3 + 4 * k)
    raise RuntimeError(url)


def count(flt, ids, cache):
    out = {}
    def ask(chunk):
        d = get(BASE + flt + "authorships.institutions.id:" + "|".join(chunk) + "&group_by=authorships.institutions.id&per_page=200", cache)
        g = {x["key"].rsplit("/", 1)[1]: x["count"] for x in d["group_by"]}; out.update({i: g[i] for i in chunk if i in g})
        return [i for i in chunk if i not in g], len(d["group_by"]) == 200
    miss = []
    for a in range(0, len(ids), 57):
        m, full = ask(ids[a:a + 57]); miss += m if full else []
    while miss:                      # hidden behind larger co-authors: ask for them together, in ever smaller lots
        n = max(1, min(40, len(miss) // 2)); left = []
        for a in range(0, len(miss), n):
            m, full = ask(miss[a:a + n]); left += m if full and n > 1 else []
        if len(left) == len(miss):
            break
        miss = left
    return {i: out.get(i, 0) for i in ids}


def main():
    subj, cache = sys.argv[1], Path(sys.argv[2]); cache.mkdir(parents=True, exist_ok=True)
    unis = list(csv.DictReader(open(ROOT / "data" / "universities.csv"))); dest = ROOT / subj / "data" / "sources" / "openalex.csv" if subj != "all" else ROOT / "data" / "sources" / "openalex_all.csv"; have = {}
    if "added" in sys.argv:
        have = {r["id"]: r for r in csv.DictReader(open(dest))}; every, unis = unis, [u for u in unis if u["id"] not in have]
    oid = {u["id"]: get(f"https://api.openalex.org/institutions/ror:{u['ror']}?select=id,works_count", cache, True) for u in unis}
    ids = [d["id"].rsplit("/", 1)[1] for d in sorted(oid.values(), key=lambda d: -d["works_count"])]; assert len(set(ids)) == len(unis)
    tab = {k: [count(f, ids, cache) for f in fs] for k, fs in MEASURES[subj].items()}
    for u, old in MERGED.items():       # papers with any of the merged institutions, each counted once
        if u in have:
            continue
        me = oid[u]["id"].rsplit("/", 1)[1]
        for k, fs in MEASURES[subj].items():
            for f, t in zip(fs, tab[k]):
                n = get(BASE + f + "authorships.institutions.id:" + "|".join([me, *old]) + "&select=id&per_page=1", cache)["meta"]["count"]; assert n >= t[me]; t[me] = n
    rows = {u["id"]: [u["id"], *[sum(t[oid[u["id"]]["id"].rsplit("/", 1)[1]] for t in ts) for ts in tab.values()]] for u in unis}
    if have:
        rows |= {k: [r["id"], *[r[c] for c in tab]] for k, r in have.items()}; unis = every
    dest.parent.mkdir(parents=True, exist_ok=True)
    with open(dest, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", *tab]); w.writerows(rows[u["id"]] for u in unis)
    print("\nwritten", subj, len(unis))


if __name__ == "__main__":
    main()
