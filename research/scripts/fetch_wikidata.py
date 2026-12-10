"""
Wikidata (CC0) for the research organisations, looked up by ROR id (P6782) through the Wikidata API (search with
its ROR record's Wikidata id, then wbgetentities): the item, its OpenAlex id (P10283),
the number of Wikipedia language editions with an article (sitelinks, the site's "global profile" measure), the
founding year (P571, earliest) and the English Wikipedia title.

    python3 -I scripts/fetch_wikidata.py      # writes data/sources/wikidata.csv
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

ROOT = Path(__file__).resolve().parent.parent
UA = "cooked-whatif-site/1.0"
API = "https://www.wikidata.org/w/api.php"


def get(params):
    url = API + "?" + urllib.parse.urlencode({**params, "format": "json", "maxlag": 5})
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                d = json.load(r)
            if "error" in d and d["error"].get("code") == "maxlag":
                time.sleep(10 * (k + 1)); continue
            return d
        except Exception as e:  # noqa: BLE001 - retry transient errors
            print("retry", k + 1, e, file=sys.stderr)
            time.sleep(10 * (k + 1))
    raise RuntimeError(url)


def claim_values(ent, prop):
    out = []
    for c in ent.get("claims", {}).get(prop, []):
        v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
        if v is not None:
            out.append(v)
    return out


def main():
    # Wikidata items come from each ROR record's external ids (the query and search services are often busy); then the
    # items are read with wbgetentities, 50 at a time, and matched back to the ROR by their P6782 claim
    rors = sorted(set(O.ROR.values()))
    qids = set()
    for ror in rors:
        for k in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(f"https://api.ror.org/v2/organizations/{ror}", headers={"User-Agent": UA}), timeout=60) as r:
                    rec = json.load(r)
                break
            except Exception as e:  # noqa: BLE001 - retry transient errors
                print("retry ROR", ror, e, file=sys.stderr)
                time.sleep(5 * (k + 1))
        else:
            continue
        for ext in rec.get("external_ids", []):
            if ext.get("type") == "wikidata":
                qids |= set(ext.get("all", [])) | ({ext["preferred"]} if ext.get("preferred") else set())
        time.sleep(0.3)
    best = {}
    ql = sorted(qids)
    for i in range(0, len(ql), 50):
        d = get({"action": "wbgetentities", "ids": "|".join(ql[i:i + 50]), "props": "claims|sitelinks|labels", "languages": "en"})
        for qid, ent in d["entities"].items():
            n = len(ent.get("sitelinks", {}))
            years = [v["time"][1:5] for v in claim_values(ent, "P571") if isinstance(v, dict) and v.get("time")]
            years = [int(y) for y in years if y.isdigit()]
            row = dict(wikidata=qid, label=ent.get("labels", {}).get("en", {}).get("value", ""),
                       openalex="|".join(sorted(set(claim_values(ent, "P10283")))), sitelinks=n,
                       founded=str(min(years)) if years else "", enwiki=ent.get("sitelinks", {}).get("enwiki", {}).get("title", ""))
            for ror in claim_values(ent, "P6782"):
                if ror in rors and (ror not in best or n > best[ror]["sitelinks"]):
                    best[ror] = dict(ror=ror, **row)
        time.sleep(1)
    out = ROOT / "data" / "sources" / "wikidata.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["ror", "wikidata", "label", "openalex", "sitelinks", "founded", "enwiki"])
        w.writeheader()
        for r in best.values():
            w.writerow(r)
    print(f"{len(best)} of {len(rors)} RORs found in Wikidata; with an OpenAlex id: {sum(1 for r in best.values() if r['openalex'])}")
    print("not in Wikidata:", [k for k, v in O.ROR.items() if v not in best])


if __name__ == "__main__":
    main()
