"""
Find each organisation in orgs.py in the ROR registry, to choose its ROR id by hand (kept in orgs.ROR); OpenAlex ids
are then looked up from the ROR ids one at a time (build.py).

    python3 -I scripts/resolve.py OUT.csv     # ROR candidates: up to 5 per organisation, with country, types, names

Also used with --check to print the chosen RORs' OpenAlex names, countries and works counts.
"""
import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import orgs as O  # noqa: E402

UA = "cooked-whatif-site/1.0"
SEL = "id,display_name,ror,country_code,type,works_count,lineage,display_name_alternatives"


def get(url):
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return json.load(r)
        except Exception:  # noqa: BLE001 - retry transient errors
            time.sleep(2 + 3 * k)
    raise RuntimeError(url)


def search(q, cc):
    flt = "" if cc == "INT" else f"&filter=country.country_code:{cc}"
    return get(f"https://api.ror.org/v2/organizations?query={urllib.parse.quote(q)}{flt}")["items"][:5]


def display(it):
    return next((n["value"] for n in it["names"] if "ror_display" in n["types"]), it["names"][0]["value"])


def main():
    if "--check" in sys.argv:
        for key, *_ in O.ORGS:
            if key not in O.ROR:
                print("MISSING", key); continue
            d = get(f"https://api.openalex.org/institutions/ror:{O.ROR[key]}?select=id,display_name,country_code,type,works_count,lineage")
            print(key.ljust(10), d["id"].rsplit("/", 1)[-1].ljust(12), d["country_code"], d["type"].ljust(10), str(d["works_count"]).rjust(8), len(d["lineage"]), d["display_name"])
            time.sleep(0.1)
        return
    out = open(sys.argv[1], "w", newline="")
    w = csv.writer(out)
    w.writerow(["key", "rank", "ror", "name", "country", "types", "acronyms"])
    for key, name, short, cc, typ, desc, q in O.ORGS:
        res = search(q or name, cc)
        if not res and q:
            res = search(name, cc)
        for k, it in enumerate(res):
            acr = "|".join(n["value"] for n in it["names"] if "acronym" in n["types"])
            ccs = "|".join(l["geonames_details"]["country_code"] for l in it["locations"])
            w.writerow([key, k, it["id"].rsplit("/", 1)[-1], display(it), ccs, "|".join(it["types"]), acr])
        out.flush()
        time.sleep(0.25)
    out.close()


if __name__ == "__main__":
    main()
