"""
Universities in European and African countries the Leiden Ranking leaves out, with their papers by field from OpenAlex.

    python3 -I scripts/openalex_extra.py --fetch CACHE_DIR    # about 100 requests, keyless; resumable
    -> data/sources/openalex_fields_extra.csv (the columns of leiden_fields_2026.csv, plus works and cite)

Their number of papers and share among the most cited 10% are estimates: OpenAlex's works 2021-2024 times the median ratio of
Leiden's papers to OpenAlex's works, and a line through the log of OpenAlex's two-year mean citedness, both over the universities
of the same continent that Leiden does list (the method of the regional editions' build_table.py).

Who is in: in a country of Europe or Africa with no university in the Leiden Ranking Open Edition 2026 (and none in ETER,
for Europe), up to three universities with at least 500 works in OpenAlex for 2021-2024; where no university has that many,
the one with the most, if it has at least 50. Eritrea, Comoros, Guinea-Bissau and São Tomé and Príncipe have none.

The split over Leiden's five main fields: articles and reviews 2021-2024 by OpenAlex field (26 fields, MAP below), each main
field then multiplied by the factor that brings OpenAlex and Leiden to the same mean on 24 universities in both (FACTOR; Leiden
counts core journals only, which hold fewer social-science papers and assigns more papers to mathematics and computing).
On those 24: r 0.98 biomedical, 0.93 mathematics and computing, 0.86 physical sciences, 0.83 life and earth, 0.68 social
sciences and humanities, and shares off by 2 to 7 points on average. OpenAlex is CC0.
"""
import csv
import json
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "sources" / "openalex_fields_extra.csv"
UA = {"User-Agent": "cooked-whatif-site/1.0"}
EUROPE, AFRICA = "AL MD AD SM MC LI".split(), "AO BI CV CF TD CG DJ GQ SZ GA GM GN LS LR MG ML MR MU NE SC SL SS TG".split()
LF = ["p_ssh", "p_bmh", "p_pse", "p_les", "p_mcs"]
MAP = {**dict.fromkeys("12 14 18 20 32 33".split(), 0), **dict.fromkeys("13 24 27 28 29 30 35 36".split(), 1),
       **dict.fromkeys("15 16 21 22 25 31".split(), 2), **dict.fromkeys("10 11 19 23 34".split(), 3), **dict.fromkeys("17 26".split(), 4)}
FACTOR = [0.64, 1.00, 1.11, 0.88, 2.43]
MANY, FEW, MOST = 500, 50, 3
# not universities that teach degrees in the country, or listed under another country's name
SKIP = {"Euclid University", "International Open University"}


def get(url, cache, name):
    f = cache / f"{name}.json"
    if not f.exists():
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
            f.write_bytes(r.read())
        time.sleep(0.6)
    return json.loads(f.read_text())


def main():
    cache = Path(sys.argv[2]); cache.mkdir(parents=True, exist_ok=True); rows = []
    for cc in EUROPE + AFRICA:
        d = get(f"https://api.openalex.org/institutions?filter=country_code:{cc},type:education&sort=works_count:desc&per_page=6"
                "&select=id,ror,display_name,summary_stats,counts_by_year", cache, f"country_{cc}")["results"]
        for i in d:
            i["works"] = sum(c["works_count"] for c in i["counts_by_year"] if 2021 <= c["year"] <= 2024)
        d = sorted((i for i in d if i["display_name"] not in SKIP), key=lambda i: -i["works"])
        keep = [i for i in d if i["works"] >= MANY][:MOST] or [i for i in d[:1] if i["works"] >= FEW]
        for i in keep:
            ror = i["ror"].rsplit("/", 1)[-1]
            g = get(f"https://api.openalex.org/works?filter=type:article|review,publication_year:2021-2024,authorships.institutions.ror:https://ror.org/{ror}"
                    "&group_by=primary_topic.field.id", cache, f"fields_{ror}")["group_by"]
            v = [0.0] * 5
            for x in g:
                k = x["key"].rsplit("/", 1)[-1]
                if k in MAP:
                    v[MAP[k]] += x["count"] * FACTOR[MAP[k]]
            tot = sum(v)
            rows.append(dict(leiden_id="", name=i["display_name"], country=cc, p="", p_top10="", pp_top10="",
                             **{f: round(100 * x / tot, 1) for f, x in zip(LF, v)}, ror=ror, works=i["works"],
                             cite=round(i["summary_stats"].get("2yr_mean_citedness") or 0, 4), articles=sum(x["count"] for x in g)))
        print(cc, "; ".join(f'{i["display_name"]} {i["works"]}' for i in keep), flush=True)
    for part, near in ((EUROPE, "RU UA BY IS RS BA MK ME XK GE AM AZ".split()),
                       (AFRICA, "NG ZA DZ MA ET TN CM GH KE TZ UG ZW LY BJ SN ZM BW RW BF SD CI NA CD MW SO MZ".split())):
        L = {r["ror"].zfill(9): r for r in csv.DictReader(open(ROOT / "data" / "sources" / "leiden_fields_2026.csv")) if r["ror"] and r["country"] in near}
        ids, O = sorted(L), {}
        for i in range(0, len(ids), 50):
            for x in get("https://api.openalex.org/institutions?per-page=50&select=ror,summary_stats,counts_by_year&filter=ror:"
                         + "|".join(f"https://ror.org/{r}" for r in ids[i:i + 50]), cache, f"near_{part[0]}_{i}")["results"]:
                O[x["ror"].rsplit("/", 1)[-1]] = (sum(c["works_count"] for c in x["counts_by_year"] if 2021 <= c["year"] <= 2024), x["summary_stats"].get("2yr_mean_citedness") or 0)
        both = [r for r in ids if O.get(r, (0, 0))[0] > 0]
        ratio = float(np.median([float(L[r]["p"]) / O[r][0] for r in both]))
        fit = [r for r in both if O[r][1] > 0]
        x, y = np.log([O[r][1] for r in fit]), np.array([float(L[r]["pp_top10"]) for r in fit])
        b = np.polyfit(x, y, 1)
        print(f"{part[0]}...: Leiden papers / OpenAlex works {ratio:.3f} on {len(both)}; top 10% fit {b.round(2)}, r {np.corrcoef(x, y)[0, 1]:.2f}")
        for r in rows:
            if r["country"] in part:
                r["p"] = round(r["works"] * ratio)
                r["pp_top10"] = round(float(np.clip(b[1] + b[0] * np.log(max(r["cite"], .2)), 0, 30)), 1)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(len(rows), "universities in", len({r["country"] for r in rows}), "countries")


if __name__ == "__main__":
    main()
