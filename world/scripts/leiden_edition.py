"""
Build an edition whose universities are exactly the ones the CWTS Leiden Ranking Open Edition 2026 lists for one
country, with the field mix estimated from research output rather than from graduates.

    python3 -I scripts/leiden_edition.py CH switzerland Switzerland      # writes ../switzerland/data/universities.csv
    python3 -I scripts/leiden_edition.py JP japan Japan --cached         # the same from saved downloads

Switzerland and Japan publish no open table of graduates by university and field in a form this site can use, so
their universities are placed the way mainland China's are: every university Leiden covers (about 800 papers or more
in 2021-2024), with AI exposure, hands-on work and the field mix estimated by scripts/research_proxy.py and marked
field_source = "research proxy". Women's share, size and fees are not available and are left empty.

Sources: Leiden Ranking Open Edition 2026 (CC0) for papers, highly cited papers and the field split; ROR (CC0) for
the city, the canton or prefecture and the founding year; Wikidata (CC0) for the local name, coordinates, Wikipedia
editions (fame), founding year and what kind of university it is; THE World University Rankings 2027 and ARWU 2025
for the two ranking positions, read from the world-wide files the East Asia edition downloaded.
"""
import csv
import json
import math
import re
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent          # world/
TOP = ROOT.parent
YEAR = 2026
UA = "cooked-whatif-site/1.0"
SPARQL = "https://query.wikidata.org/sparql"
LEIDEN = ROOT / "data" / "sources" / "leiden_fields_2026.csv"
RANKS = TOP / "east-asia" / "data" / "sources" / "raw"   # the world-wide THE and ARWU files, downloaded once
THE_NAME = {"CH": "Switzerland", "JP": "Japan"}
ARWU_NAME = {"CH": "Switzerland", "JP": "Japan"}

Q = """
SELECT ?item ?sitelinks ?ror ?inception ?coord ?enwiki (SAMPLE(?en) AS ?enLabel)
       (GROUP_CONCAT(DISTINCT ?nm; separator="|") AS ?names)
       (GROUP_CONCAT(DISTINCT ?typeLabel; separator="|") AS ?types) WHERE {
  VALUES ?ror { %s }
  ?item wdt:P6782 ?ror .
  ?item wikibase:sitelinks ?sitelinks .
  OPTIONAL { ?item rdfs:label ?en . FILTER(LANG(?en) = "en") }
  OPTIONAL { { ?item rdfs:label ?nm } UNION { ?item skos:altLabel ?nm }
             FILTER(LANG(?nm) IN ("de", "fr", "it", "ja")) }
  OPTIONAL { ?item wdt:P31 ?type . ?type rdfs:label ?typeLabel . FILTER(LANG(?typeLabel) = "en") }
  OPTIONAL { ?item wdt:P571 ?inception . }
  OPTIONAL { ?item wdt:P625 ?coord . }
  OPTIONAL { ?enwiki schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> . }
}
GROUP BY ?item ?sitelinks ?ror ?inception ?coord ?enwiki"""


def sparql(query, tries=5):
    """The Wikidata Query Service, patiently: it rate-limits hard when it is busy."""
    for k in range(tries):
        try:
            req = urllib.request.Request(SPARQL, data=urllib.parse.urlencode({"query": query}).encode(),
                                         headers={"User-Agent": UA, "Accept": "application/sparql-results+json"})
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read())["results"]["bindings"]
        except urllib.error.HTTPError as e:
            wait = int(e.headers.get("Retry-After") or 0) or 70
            print(f"   {e.code}, waiting {wait}s", flush=True); time.sleep(wait)
        except Exception as e:  # noqa: BLE001 - retry transient gateway errors
            print("   retry", k + 1, type(e).__name__, flush=True); time.sleep(20 * (k + 1))
    raise RuntimeError("Wikidata did not answer")


def fetch_ror(rors, raw, out, cc):
    """City, subdivision and founding year from the ROR registry, one request each, resumable."""
    raw.mkdir(parents=True, exist_ok=True)
    path = raw / "records.jsonl"
    have = {}
    if path.exists():
        for line in path.read_text().splitlines():
            d = json.loads(line)
            have[d["id"].rsplit("/", 1)[-1]] = d
    with open(path, "a") as f:
        for n, r in enumerate([x for x in rors if x not in have], 1):
            for attempt in range(4):
                try:
                    req = urllib.request.Request(f"https://api.ror.org/v2/organizations/{r}", headers={"User-Agent": UA})
                    with urllib.request.urlopen(req, timeout=60) as resp:
                        d = json.loads(resp.read())
                    break
                except urllib.error.HTTPError as e:
                    if e.code == 404:
                        d = None
                        break
                    time.sleep(5 * (attempt + 1))
                except Exception:  # noqa: BLE001 - retry transient errors
                    time.sleep(5 * (attempt + 1))
            else:
                raise RuntimeError(r)
            if d:
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
                have[r] = d
            if n % 25 == 0:
                print(f"   ROR {n}", flush=True)
            time.sleep(0.25)
    rows = []
    for r in rors:
        d = have.get(r)
        if not d:
            continue
        loc = (d.get("locations") or [{}])[0].get("geonames_details", {})
        names = d.get("names", [])
        en = next((n["value"] for n in names if "ror_display" in n.get("types", [])), "")
        # Switzerland has four languages: the university's own is the one its canton speaks
        canton = loc.get("country_subdivision_name", "")
        lang = {"CH": {"Vaud": "fr", "Geneva": "fr", "Neuchâtel": "fr", "Fribourg": "fr", "Jura": "fr", "Valais": "fr",
                       "Ticino": "it"}.get(canton, "de"), "JP": "ja"}.get(cc, "")
        local = next((n["value"] for n in names if "label" in n.get("types", []) and (n.get("lang") or "") == lang), "")
        local = local or next((n["value"] for n in names if "label" in n.get("types", []) and (n.get("lang") or "en") != "en"), "")
        rows.append(dict(ror=r, name_en=en, name_local=local, city=loc.get("name", ""),
                         where=loc.get("country_subdivision_name", ""), country=loc.get("country_name", ""),
                         established=d.get("established") or "", types="|".join(d.get("types", [])),
                         website=((d.get("links") or [{}])[0].get("value", "") if d.get("links") else "")))
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"   ROR: {len(rows)} of {len(rors)}")
    return pd.DataFrame(rows).set_index("ror")


def fetch_wikidata(rors, raw, out, cached):
    raw.mkdir(parents=True, exist_ok=True)
    rows = {}
    for i in range(0, len(rors), 70):
        batch = rors[i:i + 70]
        f = raw / f"batch{i // 70}.json"
        if cached and f.exists():
            res = json.loads(f.read_text())
        else:
            res = sparql(Q % " ".join(f'"{r}"' for r in batch))
            f.write_text(json.dumps(res, ensure_ascii=False))
            print(f"   Wikidata batch {i // 70 + 1}: {len(res)} items", flush=True)
        for b in res:
            g = lambda k: b.get(k, {}).get("value", "")  # noqa: B023
            r = rows.setdefault(g("ror"), dict(ror=g("ror"), wikidata=g("item").rsplit("/", 1)[-1], name_en=g("enLabel"),
                                               names=g("names"), types=g("types"), sitelinks=g("sitelinks"),
                                               founded="", lat="", lon="", enwiki=""))
            m = re.match(r"^\+?(-?\d+)-", g("inception"))
            if m and (not r["founded"] or int(m.group(1)) < int(r["founded"])):
                r["founded"] = m.group(1)
            c = re.match(r"Point\((-?[\d.]+) (-?[\d.]+)\)", g("coord"))
            if c and not r["lat"]:
                r["lat"], r["lon"] = c.group(2), c.group(1)
            if g("enwiki") and not r["enwiki"]:
                r["enwiki"] = urllib.parse.unquote(g("enwiki").rsplit("/", 1)[-1]).replace("_", " ")
    pd.DataFrame(rows.values()).to_csv(out, index=False)
    print(f"   Wikidata: {len(rows)} of {len(rors)}")
    return pd.DataFrame(rows.values()).set_index("ror")


def rankings(cc, src):
    """THE 2027 and ARWU 2025 for this country, from the world-wide files already downloaded."""
    the = json.loads((RANKS / "rank_the" / "the_wur_2027.json").read_text())
    the = the["data"] if isinstance(the, dict) else the
    the = pd.DataFrame([dict(rank=r["rank"], name=r["name"], url=r.get("url", "")) for r in the
                        if r.get("location") == THE_NAME[cc] and r.get("rank") != "Reporter"])
    arwu = json.loads((RANKS / "rank_arwu" / "arwu_2025.json").read_text())["data"]["rankings"]
    arwu = pd.DataFrame([dict(rank=r["ranking"], name=r["univNameEn"], slug=r["univUp"]) for r in arwu
                         if r.get("region") == ARWU_NAME[cc]])
    the.to_csv(src / f"the_wur_2027_{cc.lower()}.csv", index=False)
    arwu.to_csv(src / f"arwu_2025_{cc.lower()}.csv", index=False)
    print(f"   rankings: THE {len(the)}, ARWU {len(arwu)}")
    return the, arwu


def proxy(rors, src, cached):
    out = src / "proxy.csv"
    if not (cached and out.exists()):
        lst = src / "ror_list.txt"
        lst.write_text("\n".join(rors) + "\n")
        subprocess.run([sys.executable, "-I", "scripts/research_proxy.py", "--apply", str(lst), str(out)],
                       cwd=ROOT, check=True)
    px = pd.read_csv(out, dtype={"ror": str}).set_index("ror")
    print(f"   proxy: {int(px.ai.notna().sum())} of {len(rors)} scored")
    return px


SHORT = {
    "ETH Zürich": "ETH", "Ecole Polytechnique Fédérale de Lausanne": "EPFL", "University of Zurich": "UZH",
    "University of Geneva": "UNIGE", "University of Lausanne": "UNIL", "University of Bern": "Bern",
    "University of Basel": "Basel", "University of Fribourg": "Fribourg", "University of Neuchâtel": "Neuchâtel",
    "University of St. Gallen": "HSG", "Università della Svizzera italiana": "USI", "University of Lucerne": "Lucerne",
    "Paul Scherrer Institute": "PSI", "Swiss Federal Institute of Technology Zurich": "ETH",
    "The University of Tokyo": "Todai", "University of Tokyo": "Todai", "Kyoto University": "Kyodai",
    "Osaka University": "Handai", "Tohoku University": "Tohoku", "Nagoya University": "Nagoya",
    "Kyushu University": "Kyudai", "Hokkaido University": "Hokudai", "Institute of Science Tokyo": "Science Tokyo",
    "Tokyo Institute of Technology": "Tokyo Tech", "Waseda University": "Waseda", "Keio University": "Keio",
    "University of Tsukuba": "Tsukuba", "Hiroshima University": "Hiroshima", "Kobe University": "Kobe",
    "Chiba University": "Chiba", "Okayama University": "Okayama", "Kanazawa University": "Kanazawa",
    "Nagasaki University": "Nagasaki", "Kumamoto University": "Kumamoto", "Niigata University": "Niigata",
    "Tokyo Medical and Dental University": "TMDU", "Tokyo University of Science": "TUS",
    "Nara Institute of Science and Technology": "NAIST", "Japan Advanced Institute of Science and Technology": "JAIST",
    "National Institute of Advanced Industrial Science and Technology": "AIST",
}


def _key(s):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode())


SHORT_KEYS = {_key(k): v for k, v in SHORT.items()}


def short_name(name):
    if _key(name) in SHORT_KEYS:
        return SHORT_KEYS[_key(name)]
    s = re.sub(r"^(The|National|Public)\s+", "", name)
    s = re.sub(r"\s*\(.*?\)\s*$", "", s)
    m = re.match(r"(?:University|Universität|Université|Università)\s+(?:of|de|di|der)?\s*(.+)", s)
    if m:
        s = m.group(1)
    s = re.sub(r"\s+University$", "", s)
    return s if len(s) <= 28 else s[:27].rstrip() + "."


def kind_of(name, types):
    n, t = name.lower(), (types or "").lower()
    if re.search(r"medical|pharmac|dental|health scien|nursing", n):
        return "Medical university"
    if re.search(r"institute of science|institute of (science and )?technology|university of technology|polytechn|technolog|"
                 r"^eth\b|eidgen|federal institute of technology", n):
        return "Science and engineering university"
    if re.search(r"education|teacher|normal", n):
        return "University of education"
    if re.search(r"agricultur|veterinar|forestry", n):
        return "Agriculture and forestry university"
    if "research institute" in t and "university" not in t:
        return "Research institute"
    return "University"


DEFAULT_CONTROL = {"CH": "Public"}   # every Swiss university is cantonal or federal


def control_of(name, types, cc=""):
    t = (types or "").lower()
    if "private" in t or re.search(r"private", name.lower()):
        return "Private"
    if re.search(r"national|public|state|cantonal|federal|prefectural|municipal", t):
        return "Public"
    return DEFAULT_CONTROL.get(cc, "")


def main():
    cc, folder, country = sys.argv[1], sys.argv[2], sys.argv[3]
    ed_key = {"CH": "ch", "JP": "jp"}[cc]
    cached = "--cached" in sys.argv
    ed = TOP / folder
    src = ed / "data" / "sources"
    src.mkdir(parents=True, exist_ok=True)
    lei = pd.read_csv(LEIDEN, dtype={"ror": str})
    lei = lei[lei.country == cc].copy()
    lei["ror"] = lei.ror.astype(str).str.zfill(9)
    lei = lei.drop_duplicates("ror")
    lei.to_csv(src / f"leiden_open_2026_{cc.lower()}.csv", index=False)
    rors = sorted(lei.ror)
    print(f"{country}: {len(rors)} universities in the Leiden Ranking")

    ror = fetch_ror(rors, src / "raw" / "ror", src / "ror.csv", cc)
    wd = fetch_wikidata(rors, src / "raw" / "wikidata", src / "wikidata.csv", cached)
    the, arwu = rankings(cc, src)
    px = proxy(rors, src, cached)

    ename = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\bthe\b|\(.*?\)", "", str(s).lower().replace("&", "and")))
    the_by = {ename(n): r for n, r in zip(the.name, the["rank"])}
    arwu_by = {ename(n): r for n, r in zip(arwu.name, arwu["rank"])}
    sys.path.insert(0, str(TOP / "east-asia" / "scripts"))
    import isced_ea as I  # noqa: E402,PLC0415
    eu = I.eu
    ai = {r["SOC Code"]: float(r["ai_applicability_score"]) for r in csv.DictReader(open(TOP / "universities" / "data" / "sources" / "microsoft_ai_applicability_scores_v1.1.csv"))}
    ph = {r["soc2018"]: float(r["physical_share"]) for r in csv.DictReader(open(TOP / "universities" / "data" / "sources" / "microsoft_physical_share.csv"))}
    occ_ai = {k: np.mean([ai[c] for c in codes]) for k, (_, codes) in eu.OCC.items()}
    occ_ph = {k: np.mean([ph[c] for c in codes]) * 100 for k, (_, codes) in eu.OCC.items()}
    score = {}
    for code in eu.FIELD:
        m = eu.mix(code)
        score[code] = (sum(w * occ_ai[k] for k, w in m.items()), sum(w * occ_ph[k] for k, w in m.items()))

    rows, fields_out = [], []
    lei = lei.set_index("ror")
    for r in rors:
        L = lei.loc[r]
        w = wd.loc[r] if r in wd.index else None
        o = ror.loc[r] if r in ror.index else None
        if r not in px.index or pd.isna(px.ai[r]):
            print("   no field mix for", L["name"], r)
            continue
        x = px.loc[r]
        name = (o.name_en if o is not None and isinstance(o.name_en, str) and o.name_en else
                (w.name_en if w is not None and isinstance(w.name_en, str) and w.name_en else L["name"]))
        types = (w.types if w is not None and isinstance(w.types, str) else "")
        broad = {k: float(x[f"f{k}"]) for k in eu.BROAD if f"f{k}" in x and pd.notna(x[f"f{k}"])}
        tot = sum(broad.values()) or 1
        broad = {k: v / tot for k, v in broad.items() if v > 0}
        for b, s in sorted(broad.items(), key=lambda kv: -kv[1]):
            c = I.GENERIC[b]
            fields_out.append(dict(id=f"{cc}-{r}", narrow=b + "x", field=eu.BROAD[b], share=round(s, 4),
                                   ai=round(score[c][0], 4), physical=round(score[c][1], 1)))
        ent = -sum(s * math.log(s) for s in broad.values() if s > 0)
        founded = None
        if w is not None and str(w.founded):
            founded = int(float(w.founded)) if str(w.founded).strip() else None
        if not founded and o is not None and str(o.established) not in ("", "nan"):
            founded = int(float(o.established))
        key = ename(name)
        local = ""
        if o is not None and isinstance(o.name_local, str) and o.name_local:
            local = o.name_local
        elif w is not None and isinstance(w.names, str) and w.names:
            local = w.names.split("|")[0]
        rows.append(dict(
            id=f"{cc}-{r}", name=name, local=local, place=cc, country=country,
            where=(o["where"] if o is not None and isinstance(o["where"], str) else ""),
            field_source="research proxy",
            lat=(w.lat if w is not None else ""), lon=(w.lon if w is not None else ""),
            kind=kind_of(name, types), control=control_of(name, types, cc), founded=founded, ror=r,
            wikidata=(w.wikidata if w is not None else ""), enwiki=(w.enwiki if w is not None else ""),
            grads=np.nan, masters=np.nan, doctors=np.nan,
            ai=round(float(x.ai), 4), physical=round(float(x.physical), 1),
            women=np.nan, foreign=np.nan, phd_rate=np.nan, student_faculty=np.nan,
            breadth=round(math.exp(ent), 2), n_fields=sum(1 for v in broad.values() if v >= 0.02),
            stem=round(100 * sum(v for k, v in broad.items() if k in eu.STEM), 1),
            health=round(100 * sum(v for k, v in broad.items() if k in eu.HEALTH), 1),
            arts_hums=round(100 * sum(v for k, v in broad.items() if k in eu.ARTS_HUMS), 1),
            business=round(100 * broad.get("04", 0), 1), education=round(100 * broad.get("01", 0), 1),
            openalex_works=np.nan, openalex_cite=np.nan,
            leiden_p=float(str(L.p).replace(",", "")), leiden_top10=float(str(L.p_top10).replace(",", "")),
            leiden_pp10=float(L.pp_top10),
            fame=float(w.sitelinks) if w is not None and str(w.sitelinks) not in ("", "nan") else np.nan,
            age=YEAR - founded if founded else np.nan,
            rank_the=the_by.get(key, ""), rank_arwu=arwu_by.get(key, ""), campuses=1,
            **{f"f{k}": round(100 * broad.get(k, 0), 2) for k in eu.BROAD},
            pubs_est=False, pubs=float(str(L.p).replace(",", "")), top10_est=False, top10=float(L.pp_top10),
            n_pubs=float(str(L.p).replace(",", "")), rank_leiden="", short=short_name(name),
            ai_narrow=round(float(x.ai), 4), ai_broad=round(float(x.ai), 4)))
    u = pd.DataFrame(rows)
    u.to_csv(ed / "data" / "universities.csv", index=False)
    pd.DataFrame(fields_out).to_csv(ed / "data" / "fields.csv", index=False)
    (ed / "data" / "ror_list.txt").write_text("\n".join(sorted(u.ror)) + "\n")
    # the small file the home page draws its preview from, as every edition has
    pv = [[round(float(r.ai), 4), int(r.fame), ed_key, r.short] for r in u.itertuples() if pd.notna(r.fame)]
    (ed / "preview.js").write_text(f"window.ED_{cc} = " + json.dumps(dict(n=len(u), fame="Wikipedia language editions", pts=pv),
                                                                    separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"{country}: {len(u)} universities written; AI exposure {u.ai.min():.3f} to {u.ai.max():.3f}, "
          f"fame for {int(u.fame.notna().sum())}, founding year for {int(u.founded.notna().sum())}, "
          f"THE {int((u.rank_the != '').sum())}, ARWU {int((u.rank_arwu != '').sum())}")


if __name__ == "__main__":
    main()
