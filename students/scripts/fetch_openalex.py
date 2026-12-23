"""
Papers of every university on the students pages, by subject, from OpenAlex (keyless; CC0).

    python3 -I scripts/fetch_openalex.py cs|eee CACHE_DIR      # -> <subject>/data/sources/openalex.csv; resumable

Articles, reviews, conference papers and book chapters, 2021-2025, by main topic, with at least one author at the university.
Universities are counted many at a time: each request filters on 57 of them and groups by institution, and any that fall outside
the 200 groups returned are asked again together. About 60 requests per subject, one at a time. Stops at the first refusal
and keeps what it has; never creates a key.

CS: the field Computer Science. compute = parallel, cloud and distributed computing, storage, on-chip networks, AI hardware.
EEE: 128 topics in five areas (AREAS), chosen from the subfields Electrical and Electronic Engineering, Control and Systems
Engineering, Electronic, Optical and Magnetic Materials, Computer Networks, Hardware and Signal Processing. Battery and
solar-cell chemistry is left out: most of it is done in chemistry and materials departments.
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
    unis = list(csv.DictReader(open(ROOT / "data" / "universities.csv")))
    oid = {u["id"]: get(f"https://api.openalex.org/institutions/ror:{u['ror']}?select=id,works_count", cache, True) for u in unis}
    ids = [d["id"].rsplit("/", 1)[1] for d in sorted(oid.values(), key=lambda d: -d["works_count"])]; assert len(set(ids)) == len(unis)
    tab = {k: [count(f, ids, cache) for f in fs] for k, fs in MEASURES[subj].items()}
    for u, old in MERGED.items():       # papers with any of the merged institutions, each counted once
        me = oid[u]["id"].rsplit("/", 1)[1]
        for k, fs in MEASURES[subj].items():
            for f, t in zip(fs, tab[k]):
                n = get(BASE + f + "authorships.institutions.id:" + "|".join([me, *old]) + "&select=id&per_page=1", cache)["meta"]["count"]; assert n >= t[me]; t[me] = n
    with open(ROOT / subj / "data" / "sources" / "openalex.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", *tab])
        w.writerows([u["id"], *[sum(t[oid[u["id"]]["id"].rsplit("/", 1)[1]] for t in ts) for ts in tab.values()]] for u in unis)
    print("\nwritten", subj, len(unis))


if __name__ == "__main__":
    main()
