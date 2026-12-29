"""
Link every EU institution in ETER to Wikidata by its ROR ID, and read what the build needs from there:
its THE and ARWU identifiers (to match the world rankings exactly), its number of Wikipedia language editions,
and its article titles in English and in the country's own languages (for the fame measure).

    python3 scripts/fetch_wikidata.py           # writes data/sources/wikidata.csv
    python3 scripts/fetch_wikidata.py --manual  # only (re)adds the MANUAL links to the existing file

Uses the Wikidata Query Service, a few hundred ROR IDs per query. Wikidata is CC0.
"""
import csv
import json
import time
import urllib.parse
import urllib.request

import eter

UA = {"User-Agent": "eu-university-ai-explorer/0.1 (open data visualisation project)", "Accept": "application/sparql-results+json"}
URL = "https://query.wikidata.org/sparql"
LANGS = sorted({l for ls in eter.LANGS.values() for l in ls} | {"en"})

# institutions whose ROR ID in ETER is not the one on Wikidata (mostly French universities merged since 2018)
MANUAL = {"FR0651": "Q259388", "FR0018": "Q287072", "FR0022": "Q829449", "FR0614": "Q140589687", "FR0625": "Q1987282",
          "FR0367": "Q945876", "FR0586": "Q590201", "FR0704": "Q3551621"}

Q = """
SELECT ?ror ?item ?sitelinks ?the ?arwu ?qs WHERE {
  VALUES ?ror { %s }
  ?item wdt:P6782 ?ror .
  OPTIONAL { ?item wikibase:sitelinks ?sitelinks . }
  OPTIONAL { ?item wdt:P5586 ?the . }
  OPTIONAL { ?item wdt:P5242 ?arwu . }
  OPTIONAL { ?item wdt:P5584 ?qs . }
}"""


def get(url, data=None, headers=UA):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa: BLE001 - retry transient gateway errors
            print("   retry", attempt + 1, e, flush=True)
            time.sleep(10 * (attempt + 1))
    raise RuntimeError(url)


def query(rors):
    q = Q % " ".join(f'"{r}"' for r in rors)
    return get(URL, urllib.parse.urlencode({"query": q}).encode())["results"]["bindings"]


def titles(qids):
    """{qid: {lang: title}} from the Wikidata API, 50 items per call."""
    out = {}
    for i in range(0, len(qids), 50):
        u = ("https://www.wikidata.org/w/api.php?action=wbgetentities&props=sitelinks&format=json&ids="
             + "|".join(qids[i:i + 50]) + "&sitefilter=" + "|".join(f"{l}wiki" for l in LANGS))
        d = get(u, headers={"User-Agent": UA["User-Agent"]})
        for q, ent in d.get("entities", {}).items():
            out[q] = {k[:-4]: v["title"] for k, v in ent.get("sitelinks", {}).items()}
        time.sleep(3)  # the API rate-limits bursts
    return out


def manual_rows():
    """Rows for the MANUAL links, read from the Wikidata API (all sitelinks counted, as wikibase:sitelinks does)."""
    qids = sorted(set(MANUAL.values()))
    d = get("https://www.wikidata.org/w/api.php?action=wbgetentities&props=sitelinks|claims&format=json&ids=" + "|".join(qids),
            headers={"User-Agent": UA["User-Agent"]})
    claim = lambda ent, pid: next((c["mainsnak"]["datavalue"]["value"] for c in ent.get("claims", {}).get(pid, [])
                                   if "datavalue" in c["mainsnak"]), "")
    out = {}
    for k, q in MANUAL.items():
        ent = d["entities"][q]
        links = {kk[:-4]: v["title"] for kk, v in ent.get("sitelinks", {}).items() if kk.endswith("wiki")}
        out[k] = dict(eter_id=k, ror=claim(ent, "P6782"), wikidata=q, sitelinks=str(len(ent.get("sitelinks", {}))),
                      the_id=claim(ent, "P5586"), arwu_id=claim(ent, "P5242"), qs_id=claim(ent, "P5584"),
                      **{f"wiki_{l}": links.get(l, "") for l in LANGS})
    return out


def write(out):
    with open(eter.SRC / "wikidata.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(sorted(out, key=lambda d: d["eter_id"]))


def add_manual():
    rows = [r for r in csv.DictReader(open(eter.SRC / "wikidata.csv", encoding="utf-8")) if r["eter_id"] not in MANUAL]
    rows += list(manual_rows().values())
    write(rows)
    print(f"{len(rows)} institutions linked, {len(MANUAL)} by hand")


def main():
    recs = eter.load()
    by_ror = {}
    for k, rec in recs.items():
        r = eter.ror(rec)
        if r:
            by_ror.setdefault(r, []).append(k)
    rors = sorted(by_ror)
    print(f"{len(recs)} institutions, {len(rors)} with a ROR ID")
    rows = {}
    for i in range(0, len(rors), 300):
        for b in query(rors[i:i + 300]):
            g = lambda k: b.get(k, {}).get("value", "")
            row = rows.setdefault(g("ror"), dict(ror=g("ror"), wikidata=g("item").rsplit("/", 1)[-1], sitelinks=g("sitelinks"),
                                                 the_id="", arwu_id="", qs_id=""))
            for f, k in [("the_id", "the"), ("arwu_id", "arwu"), ("qs_id", "qs")]:  # keep the first value
                row[f] = row[f] or g(k)
        print(f"  {min(i + 300, len(rors))}/{len(rors)}", flush=True)
        time.sleep(3)
    t = titles(sorted({r["wikidata"] for r in rows.values()}))
    for r in rows.values():
        for l in LANGS:
            r[f"wiki_{l}"] = t.get(r["wikidata"], {}).get(l, "")
    out = []
    for r, ids in by_ror.items():
        for k in ids:
            if r in rows and k not in MANUAL:
                out.append(dict(eter_id=k, **rows[r]))
    out += [] if eter.MORE else list(manual_rows().values())
    write(out)
    print(f"{len(out)} institutions linked; THE id {sum(bool(o['the_id']) for o in out)}, ARWU id {sum(bool(o['arwu_id']) for o in out)}")


if __name__ == "__main__":
    import sys
    add_manual() if "--manual" in sys.argv else main()
