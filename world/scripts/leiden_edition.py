"""
Build an edition whose universities are exactly the ones the CWTS Leiden Ranking Open Edition 2026 lists for one
country (or several), with the field mix estimated from research output rather than from graduates.

    python3 -I scripts/leiden_edition.py CH switzerland Switzerland      # writes ../switzerland/data/universities.csv
    python3 -I scripts/leiden_edition.py JP japan Japan --cached         # the same from saved downloads
    python3 -I scripts/leiden_edition.py NG,ZA,... africa/leiden Africa --extra data/sources/openalex_fields_extra.csv
        # several countries at once; --extra adds universities Leiden leaves out, with their papers by field counted
        # in OpenAlex (scripts/openalex_extra.py); --also FILE adds the listed ROR ids from countries another edition
        # covers, for ranked universities that edition's national tables leave out

Switzerland and Japan publish no open table of graduates by university and field in a form this site can use, so
their universities are placed the way mainland China's are: every university Leiden covers (about 800 papers or more
in 2021-2024), with AI exposure, hands-on work and the field mix estimated by scripts/research_proxy.py and marked
field_source = "research proxy". Women's share, size and fees are not available and are left empty.

The region each edition joins in the world pages is set in scripts/build_world.py: Switzerland goes with
continental Europe and Japan with East Asia, so neither carries a region of its own.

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
# country: its name here, the languages its universities are named in, and what THE and ARWU call it where that differs
COUNTRY = {
    "CH": ("Switzerland", "de fr it"), "JP": ("Japan", "ja"),
    # Europe beyond the EU-27 and Switzerland, and EU and UK universities the national tables leave out
    "RU": ("Russia", "ru", "Russian Federation", "Russia"), "UA": ("Ukraine", "uk"), "BY": ("Belarus", "be ru"), "MD": ("Moldova", "ro"),
    "IS": ("Iceland", "is"), "NO": ("Norway", "nb no nn"), "RS": ("Serbia", "sr"), "BA": ("Bosnia and Herzegovina", "bs sr hr"), "MK": ("North Macedonia", "mk"),
    "ME": ("Montenegro", "sr sh"), "XK": ("Kosovo", "sq"), "AL": ("Albania", "sq"), "GE": ("Georgia", "ka"), "AM": ("Armenia", "hy"), "AZ": ("Azerbaijan", "az"),
    "AD": ("Andorra", "ca"), "SM": ("San Marino", "it"), "MC": ("Monaco", "fr"), "LI": ("Liechtenstein", "de"),
    "GB": ("United Kingdom", ""), "AT": ("Austria", "de"), "DE": ("Germany", "de"), "FR": ("France", "fr"), "IT": ("Italy", "it"), "LT": ("Lithuania", "lt"), "NL": ("Netherlands", "nl"), "CY": ("Cyprus", "el tr", "Northern Cyprus"),
    # North America
    "MX": ("Mexico", "es"), "US": ("United States", ""),
    # Africa
    "NG": ("Nigeria", ""), "ZA": ("South Africa", "af"), "DZ": ("Algeria", "ar fr"), "MA": ("Morocco", "ar fr"), "ET": ("Ethiopia", "am"), "TN": ("Tunisia", "ar fr"),
    "CM": ("Cameroon", "fr"), "GH": ("Ghana", ""), "KE": ("Kenya", "sw"), "TZ": ("Tanzania", "sw"), "UG": ("Uganda", ""), "ZW": ("Zimbabwe", ""), "LY": ("Libya", "ar"),
    "BJ": ("Benin", "fr"), "SN": ("Senegal", "fr"), "ZM": ("Zambia", ""), "BW": ("Botswana", ""), "RW": ("Rwanda", "rw fr"), "BF": ("Burkina Faso", "fr"), "SD": ("Sudan", "ar"),
    "CI": ("Côte d'Ivoire", "fr"), "NA": ("Namibia", ""), "CD": ("DR Congo", "fr", "Democratic Republic of the Congo"), "MW": ("Malawi", ""), "SO": ("Somalia", "so"), "MZ": ("Mozambique", "pt"),
    "AO": ("Angola", "pt"), "BI": ("Burundi", "fr"), "CV": ("Cape Verde", "pt"), "CF": ("Central African Republic", "fr"), "TD": ("Chad", "fr ar"), "CG": ("Republic of the Congo", "fr"),
    "DJ": ("Djibouti", "fr ar"), "GQ": ("Equatorial Guinea", "es"), "SZ": ("Eswatini", ""), "GA": ("Gabon", "fr"), "GM": ("Gambia", ""), "GN": ("Guinea", "fr"), "LS": ("Lesotho", ""),
    "LR": ("Liberia", ""), "MG": ("Madagascar", "fr mg"), "ML": ("Mali", "fr"), "MR": ("Mauritania", "ar fr"), "MU": ("Mauritius", ""), "NE": ("Niger", "fr"), "SC": ("Seychelles", ""),
    "SL": ("Sierra Leone", ""), "SS": ("South Sudan", ""), "TG": ("Togo", "fr"),
    # South America
    "BR": ("Brazil", "pt"), "AR": ("Argentina", "es"), "CL": ("Chile", "es"), "CO": ("Colombia", "es"), "PE": ("Peru", "es"),
    "UY": ("Uruguay", "es"), "VE": ("Venezuela", "es", "Venezuela, Bolivarian Republic of"), "EC": ("Ecuador", "es"),
    "PY": ("Paraguay", "es gn"), "BO": ("Bolivia", "es", "Bolivia, Plurinational State of"), "GY": ("Guyana", ""), "SR": ("Suriname", "nl")}

Q = """
SELECT ?item ?sitelinks ?ror ?inception ?coord ?enwiki (SAMPLE(?en) AS ?enLabel)
       (GROUP_CONCAT(DISTINCT ?nm; separator="|") AS ?names)
       (GROUP_CONCAT(DISTINCT ?typeLabel; separator="|") AS ?types) WHERE {
  VALUES ?ror { %s }
  ?item wdt:P6782 ?ror .
  ?item wikibase:sitelinks ?sitelinks .
  OPTIONAL { ?item rdfs:label ?en . FILTER(LANG(?en) = "en") }
  OPTIONAL { { ?item rdfs:label ?nm } UNION { ?item skos:altLabel ?nm }
             FILTER(LANG(?nm) IN (%s)) }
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


def fetch_ror(rors, raw, out, of):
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
        canton, cc = loc.get("country_subdivision_name", ""), of[r]
        langs = [{"Vaud": "fr", "Geneva": "fr", "Neuchâtel": "fr", "Fribourg": "fr", "Jura": "fr", "Valais": "fr",
                  "Ticino": "it"}.get(canton, "de")] if cc == "CH" else COUNTRY[cc][1].split()
        local = next((n["value"] for l in langs for n in names if "label" in n.get("types", []) and (n.get("lang") or "") == l), "")
        local = local or next((n["value"] for n in names if "label" in n.get("types", []) and (n.get("lang") or "en") != "en"), "")
        city = CITY_FIX.get(loc.get("name", ""), loc.get("name", ""))
        rows.append(dict(ror=r, name_en=en, name_local=local, city=city,
                         where=loc.get("country_subdivision_name", ""), country=loc.get("country_name", ""),
                         established=d.get("established") or "", types="|".join(d.get("types", [])),
                         website=((d.get("links") or [{}])[0].get("value", "") if d.get("links") else ""),
                         acronym=next((n["value"].strip() for n in names if "acronym" in n.get("types", []) and re.fullmatch(r"[A-Za-z][A-Za-z0-9 -]{1,8}", n["value"].strip())), "")))
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"   ROR: {len(rows)} of {len(rors)}")
    return pd.DataFrame(rows).set_index("ror")


def fetch_wikidata(rors, raw, out, cached, langs=("de", "fr", "it", "ja")):
    raw.mkdir(parents=True, exist_ok=True)
    rows = {}
    for i in range(0, len(rors), 70):
        batch = rors[i:i + 70]
        f = raw / f"batch{i // 70}.json"
        if cached and f.exists():
            res = json.loads(f.read_text())
        else:
            res = sparql(Q % (" ".join(f'"{r}"' for r in batch), ", ".join(f'"{x}"' for x in langs)))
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


def rankings(ccs, src):
    """THE 2027 and ARWU 2025 for these countries, from the world-wide files already downloaded."""
    the = json.loads((RANKS / "rank_the" / "the_wur_2027.json").read_text())
    the = the["data"] if isinstance(the, dict) else the
    by_the = {n: c for c in ccs for n in {COUNTRY[c][0], *COUNTRY[c][2:3]}}
    by_arwu = {n: c for c in ccs for n in {COUNTRY[c][0], *COUNTRY[c][3:4]}}
    the = pd.DataFrame([dict(rank=r["rank"], name=r["name"], url=r.get("url", ""), country=by_the[r["location"]]) for r in the
                        if r.get("location") in by_the and r.get("rank") != "Reporter"], columns=["rank", "name", "url", "country"])
    arwu = json.loads((RANKS / "rank_arwu" / "arwu_2025.json").read_text())["data"]["rankings"]
    arwu = pd.DataFrame([dict(rank=r["ranking"], name=r["univNameEn"], slug=r["univUp"], country=by_arwu[r["region"]]) for r in arwu
                         if r.get("region") in by_arwu], columns=["rank", "name", "slug", "country"])
    tag = ccs[0].lower() if len(ccs) == 1 else "here"
    drop = [] if tag == "here" else ["country"]   # the one-country editions have no such column
    the.drop(columns=drop).to_csv(src / f"the_wur_2027_{tag}.csv", index=False)
    arwu.drop(columns=drop).to_csv(src / f"arwu_2025_{tag}.csv", index=False)
    print(f"   rankings: THE {len(the)}, ARWU {len(arwu)}")
    return the, arwu


def proxy(rors, src, cached, extra=None):
    out = src / "proxy.csv"
    if not (cached and out.exists()):
        lst = src / "ror_list.txt"
        lst.write_text("\n".join(rors) + "\n")
        subprocess.run([sys.executable, "-I", "scripts/research_proxy.py", "--apply", str(lst), str(out)]
                       + (["--extra", str(extra)] if extra else []), cwd=ROOT, check=True)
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
    m = re.match(r"(?:University|Universität|Université|Università)\s+(?:of the |of |de la |des |du |de |d'|di |der |for )?\s*(.+)", s)
    if m:
        s = m.group(1)
    s = re.sub(r"\s+University$", "", s)
    return s if len(s) <= 28 else s[:27].rstrip() + "."


# ROR id -> short name, for the editions built from several countries (Europe, Africa, Mexico)
SHORT_ROR = dict(l.split(None, 1) for l in """
010pmpe69 Moscow State
023znxa73 St Petersburg State
055f7t516 HSE Moscow
00v0z9322 MIPT
019vsm959 MISIS
04w8z7f34 MEPhI
04txgxn49 ITMO
00pb8h375 Bauman Moscow
02yqqv993 Sechenov
02dn9h927 RUDN
02x91aj62 St Petersburg Polytechnic
04zn7jb34 MGIMO
03f9nc143 Skoltech
018159086 Pirogov Medical
04pbtsc74 Plekhanov
00em04n91 Moscow Civil Engineering
0262qgk29 Mordovia State
02he2nc27 Tomsk State
023bq8521 LETI
05w13qg40 Mendeleev Moscow
035k4m812 Kirov Medical Academy
01bb1zm18 Lobachevsky Nizhny Novgorod
05c0ns027 Perm Polytechnic
04xnm9a92 RANEPA
033zpbv42 MAI Moscow
05sa6gg87 MPEI Moscow
02b4gv182 Moscow Agroengineering
01zzkcm34 Irkutsk Technical
04kayk232 Mechnikov St Petersburg
04g525b43 Pavlov St Petersburg
01t6bjk79 RMANPO Moscow
04bgrkn57 RosUniMed
05ggagb37 Samara
044cm3z84 Belgorod
05mm0yv21 Nizhny Novgorod Pedagogical
03a9mf398 Moscow Pedagogical
05gba0366 RUT Moscow
01ae6h598 Ufa Petroleum
02wnaj108 Ufa
0421w8947 Kant Baltic Federal
01hnrbb29 Financial University Moscow
02aaqv166 Shevchenko Kyiv
00syn5v21 Kyiv Polytechnic
00yp5c433 Kharkiv Polytechnic
01f74x078 Kyiv Aviation
03aph1990 Zaporizhzhia Polytechnic
03ftejk10 Karazin Kharkiv
0027cag10 Lviv Medical
03edafd86 Bogomolets Kyiv
044n25186 Chernivtsi
0576vga12 Carpathian National
019z71x08 KNEU Kyiv
01t5m8p03 Borys Grinchenko
02cyra061 Shupyk Kyiv
03r6hpz93 SUTE Kyiv
052pe2w94 USUST Dnipro
0441cbj57 NUBiP Kyiv
05h1pdj54 NAES of Ukraine
00qk1f078 Honchar Dnipro
0542q3127 Lviv Polytechnic
000y2g343 UNEC Baku
02wk2vx54 Skopje (UKIM)
03xww6m08 Chișinău Medical
02b82hk77 TU Moldova
03y2x8717 Tirana Medical
02c8cxz64 San Marino
02kb5sz66 IU Monaco
00hswnk62 Queen's Belfast
00a0jsq62 LSHTM
03svjbs84 LSTM
043jzw605 ICR London
0031wrj91 EUI
004fze387 SISSA
025602r80 Sant'Anna Pisa
03aydme10 SNS Pisa
01dkyve95 Institut Agro
025s1b152 UC Lille
01cbtr271 CPE Lyon
05r0ccb59 ENTPE
05a1dws80 Mines Saint-Étienne
03e8rf594 Mines Alès
015qjqf64 TiHo Hannover
01w6qp003 VetMed Vienna
03pt86f80 MU Innsbruck
018dfmf50 Open University NL
01tmp8f25 UNAM
059sp8j34 IPN
02kta5139 UAM Mexico City
03ayjn504 Tec de Monterrey
01fh86n78 UANL
03p2z7827 BUAP
043xj7k26 Guadalajara
03efxn362 Veracruzana
05vss7635 Ibero Mexico City
00c32gy34 Sonora
058cjye32 Guanajuato
04ctjby61 Chapingo
00qfnf017 Colpos
03yvabt26 INECOL
000917t60 UASLP
0079gpv38 UAEMéx
00dpnh189 UAdeC
00v8fdc16 UAQ
00z0kq074 Michoacana
01m296r74 UAZ
021vseb03 UATx
031f8kt38 UAEH
032p1n739 UADY
03rzb4f20 UAEM Morelos
04ee58018 UJAT
04hhneb29 UAT Tamaulipas
04mrrw205 UACH
04q0r6m34 UACM
054tbkd46 UAGro
05fj8cf83 UACJ
05g1mh260 UAS Sinaloa
05xwcq167 UABC
002g4yr42 Conakry
003hsr719 Sefako Makgatho
0057ag334 Agostinho Neto
00cb23x68 KNUST
00etaks59 UoHS Bosaso
00jdryp44 Sokoine
00jsjm362 Tlemcen
00y1ekh28 UEW Winneba
015h5sy57 JKUAT
017wv6808 Constantine 1
019apvn83 Ahmadu Bello
01bkn5154 Mbarara
01pvx8v81 FUT Akure
0568y3j03 FUT Minna
05xzf9508 FUT Owerri
01sn1yx84 Nigeria, Nsukka
023rbaw78 USTT Bamako
027pr6c67 MUHAS
02ccba128 Adama STU
02kb89c09 USTHB Algiers
02kesvt12 NUST Zimbabwe
02nbj1r55 USTO Oran
02q5h6807 FU Oye-Ekiti
02rzqza52 Sétif 1
0303y7a51 DUT Durban
0331kj160 UP Maputo
037mrss42 TUT Pretoria
0378szg41 Sidi Bel Abbès
03f0njg03 USTM Franceville
03haqmz43 Houphouët-Boigny
03rp50x72 Wits
03xc55g68 UM6P
048cwvf49 Unisa
04cnscd67 Moulay Ismail
04ntynb59 ESUT Enugu
04p6eac84 Moi
050850526 MOUAU Umudike
050s1zm26 FUNAAB Abeokuta
052nhnq73 UDS Tamale
054tfvs49 UHAS Ho
055rz8d64 M'Sila
056e9h402 CPUT Cape Town
05nv2rz39 Eswatini
059et2b68 Oran 1
05t0zwy08 ENP Algiers
03sf55932 Annaba
049pzty39 Bayero Kano
009xwd568 Free State
00h2vm590 Western Cape
038tkkk06 The Gambia
""".strip().splitlines())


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


# where the subdivision says more than the city: the UK's nations, Switzerland's cantons, Japan's prefectures, Mexico's and the US's states
BY_REGION = {"CH", "JP", "GB", "MX", "US"}
# ROR id -> the name used here, where the registry's is out of date or one of several languages
NAME_FIX = {
    "01yp9g959": "Ulster University", "01cbtr271": "CPE Lyon", "025602r80": "Sant'Anna School of Advanced Studies", "01dkyve95": "Institut Agro",
    "004fze387": "International School for Advanced Studies (SISSA)", "015qjqf64": "University of Veterinary Medicine Hannover",
    "019vsm959": "National University of Science and Technology MISIS", "05w13qg40": "Mendeleev University of Chemical Technology",
    "0262qgk29": "Ogarev Mordovia State University", "023znxa73": "Saint Petersburg State University", "01f74x078": "Kyiv Aviation Institute",
    "00syn5v21": "Igor Sikorsky Kyiv Polytechnic Institute", "00yp5c433": "Kharkiv Polytechnic Institute", "02wk2vx54": "Ss. Cyril and Methodius University in Skopje",
    "000917t60": "Universidad Autónoma de San Luis Potosí", "00v8fdc16": "Universidad Autónoma de Querétaro", "032p1n739": "Universidad Autónoma de Yucatán",
    "04ctjby61": "Universidad Autónoma Chapingo", "04hhneb29": "Universidad Autónoma de Tamaulipas", "01m296r74": "Universidad Autónoma de Zacatecas",
    "01pvx8v81": "Federal University of Technology Akure", "02kesvt12": "National University of Science and Technology, Zimbabwe",
    "00etaks59": "University of Health Sciences, Bosaso", "0331kj160": "Pedagogical University of Maputo", "05t0zwy08": "National Polytechnic School of Algiers",
    "0378szg41": "Djillali Liabès University of Sidi Bel Abbès", "00jsjm362": "Abou Bekr Belkaïd University of Tlemcen", "02rzqza52": "Ferhat Abbas University of Sétif 1",
    "017wv6808": "Frères Mentouri University Constantine 1", "059et2b68": "Oran 1 University Ahmed Ben Bella", "055rz8d64": "Mohamed Boudiaf University of M'Sila"}
CITY_FIX = {"Kazan’": "Kazan", "Komsomol'skiy": "Perm", "Nazrēt": "Adama", "Awasa": "Hawassa", "Gonder": "Gondar", "Debre Mark’os": "Debre Markos", "Mek'ele": "Mekelle",
            "Boumerdas": "Boumerdès", "Batna City": "Batna", "Rondebosch": "Cape Town", "Ago": "Ago-Iwoye", "Port Elizabeth": "Gqeberha", "Grahamstown": "Makhanda"}
# THE or ARWU name -> the name here, where the two differ too much to match
RANK_ALIAS = {
    "Moscow State University": "Lomonosov Moscow State University", "Saints Cyril and Methodius University in Skopje": "Ss. Cyril and Methodius University in Skopje",
    "St Petersburg Electrotechnical University (LETI)": "Saint Petersburg State Electrotechnical University",
    "Belgorod State National Research University": "Belgorod National Research University", "Herzen State Pedagogical University of Russia": "Herzen University",
    "University of Tunis El Manar": "Tunis El Manar University", "Bayero University": "Bayero University Kano", "Ibn Tofaïl University": "Université Ibn-Tofail",
    "Mohammed V University of Rabat": "Mohammed V University", "University of Nigeria Nsukka": "University of Nigeria", "University Cadi Ayyad of Marrakech": "Cadi Ayyad University",
    "University of Manouba": "Manouba University", "Badji Mokhtar University – Annaba": "Badji Mokhtar-Annaba University", "Ferhat Abbas Sétif University 1": "Ferhat Abbas University of Sétif 1",
    "Université Chouaïb Doukkali": "Chouaib Doukkali University", "Université Djillali Liabès de Sidi Bel-Abbès": "Djillali Liabès University of Sidi Bel Abbès",
    "University of Tunis": "Tunis University", "iYunivesithi Walter Sisulu": "Walter Sisulu University", "Université de Gabès": "University of Gabès", "Blida 1 University": "University of Blida",
    "Oran 1 University": "Oran 1 University Ahmed Ben Bella", "Université Cheikh Anta Diop de Dakar (UCAD)": "Cheikh Anta Diop University",
    "Université Frères Mentouri Constantine 1": "Frères Mentouri University Constantine 1", "University of Abou Bekr Belkaïd Tlemcen": "Abou Bekr Belkaïd University of Tlemcen"}
DEFAULT_CONTROL = {"CH": "Public"}   # every Swiss university is cantonal or federal


def control_of(name, types, cc=""):
    t = (types or "").lower()
    if "private" in t or re.search(r"private", name.lower()):
        return "Private"
    if re.search(r"national|public|state|cantonal|federal|prefectural|municipal", t):
        return "Public"
    return DEFAULT_CONTROL.get(cc, "")


def option(name):
    return Path(sys.argv[sys.argv.index(name) + 1]).resolve() if name in sys.argv else None


def main():
    ccs, folder, region = sys.argv[1].split(","), sys.argv[2], sys.argv[3]
    cached, extra, also = "--cached" in sys.argv, option("--extra"), option("--also")
    also = {l.split()[0] for l in also.read_text().splitlines() if l.strip() and not l.startswith("#")} if also else set()
    ed = TOP / folder
    src = ed / "data" / "sources"
    src.mkdir(parents=True, exist_ok=True)
    lei = pd.read_csv(LEIDEN, dtype={"ror": str}, keep_default_na=False, na_values=[""])   # "NA" is Namibia
    lei["ror"] = lei.ror.astype(str).str.zfill(9)
    lei = lei[lei.country.isin(ccs) | lei.ror.isin(also)].copy()
    assert also <= set(lei.ror), also - set(lei.ror)
    main_ccs, ccs = ccs, ccs + sorted(set(lei.country) - set(ccs))
    lei["counted_by"] = "leiden"
    if extra:
        x = pd.read_csv(extra, dtype={"ror": str}, keep_default_na=False, na_values=[""])
        lei = pd.concat([lei, x[x.country.isin(ccs)].assign(counted_by="openalex")])
    lei = lei.drop_duplicates("ror")
    of = dict(zip(lei.ror, lei.country))
    lei.drop(columns=[] if extra else "counted_by").to_csv(src / f"leiden_open_2026_{ccs[0].lower() if len(ccs) == 1 else 'here'}.csv", index=False)
    rors = sorted(lei.ror)
    print(f"{region}: {int((lei.counted_by == 'leiden').sum())} universities in the Leiden Ranking, {int((lei.counted_by != 'leiden').sum())} more")

    ror = fetch_ror(rors, src / "raw" / "ror", src / "ror.csv", of)
    langs = sorted({l for c in ccs for l in COUNTRY[c][1].split()}) if len(ccs) > 1 or ccs[0] not in ("CH", "JP") else ("de", "fr", "it", "ja")
    wd = fetch_wikidata(rors, src / "raw" / "wikidata", src / "wikidata.csv", cached, langs or ("en",))
    the, arwu = rankings(ccs, src)
    px = proxy(rors, src, cached, extra)

    ename = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\bthe\b|\(.*?\)", "", str(s).lower().replace("&", "and")))
    the_by = {ename(RANK_ALIAS.get(n, n)): r for n, r in zip(the.name, the["rank"])}
    arwu_by = {ename(RANK_ALIAS.get(n, n)): r for n, r in zip(arwu.name, arwu["rank"])}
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
        L, cc = lei.loc[r], of[r]
        country, listed = COUNTRY[cc][0], L.counted_by == "leiden"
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
        name = NAME_FIX.get(r, name)
        short = SHORT_ROR.get(r, "").strip() or short_name(name)
        if short.endswith(".") and o is not None and isinstance(o.get("acronym"), str) and len(ccs) > 1:
            short = o["acronym"]
        keys = [ename(x) for x in (name, L["name"], w.name_en if w is not None and isinstance(w.name_en, str) else "") if x]
        first = lambda by: next((by[k] for k in keys if k in by), "")
        local = ""
        if o is not None and isinstance(o.name_local, str) and o.name_local:
            local = o.name_local
        elif w is not None and isinstance(w.names, str) and w.names:
            local = w.names.split("|")[0]
        rows.append(dict(
            id=f"{cc}-{r}", name=name, local=local, place=cc, country=country,
            where=(o["where" if cc in BY_REGION else "city"] if o is not None and isinstance(o["where" if cc in BY_REGION else "city"], str) else ""),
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
            openalex_works=np.nan if listed else L.works, openalex_cite=np.nan if listed else L.cite,
            leiden_p=float(str(L.p).replace(",", "")) if listed else np.nan, leiden_top10=float(str(L.p_top10).replace(",", "")) if listed else np.nan,
            leiden_pp10=float(L.pp_top10) if listed else np.nan,
            fame=float(w.sitelinks) if w is not None and str(w.sitelinks) not in ("", "nan") else np.nan,
            age=YEAR - founded if founded else np.nan,
            rank_the=first(the_by), rank_arwu=first(arwu_by), campuses=1,
            **{f"f{k}": round(100 * broad.get(k, 0), 2) for k in eu.BROAD},
            pubs_est=not listed, pubs=float(str(L.p).replace(",", "")), top10_est=not listed, top10=float(L.pp_top10),
            n_pubs=float(str(L.p).replace(",", "")), rank_leiden="", short=short,
            ai_narrow=round(float(x.ai), 4), ai_broad=round(float(x.ai), 4)))
    u = pd.DataFrame(rows)
    u.to_csv(ed / "data" / "universities.csv", index=False)
    pd.DataFrame(fields_out).to_csv(ed / "data" / "fields.csv", index=False)
    (ed / "data" / "ror_list.txt").write_text("\n".join(sorted(u.ror)) + "\n")
    if len(ccs) > 1:
        mine = {ename(x) for x in [*u.name, *lei["name"], *wd.name_en.dropna()]}
        for tag, t in (("THE", the), ("ARWU", arwu)):
            print(f"   {tag} without a match:", "; ".join(f"{c} {n} {r}" for c, n, r in zip(t.country, t.name, t["rank"])
                                                        if c in main_ccs and ename(RANK_ALIAS.get(n, n)) not in mine))
        d = u.short.duplicated(keep=False)
        u.loc[d, "short"] = u.name[d]
        d = u.short.duplicated(keep=False)
        u.loc[d, "short"] = u.name[d] + " (" + u.country[d] + ")"
        u.to_csv(ed / "data" / "universities.csv", index=False)
    print(f"{region}: {len(u)} universities written; AI exposure {u.ai.min():.3f} to {u.ai.max():.3f}, "
          f"fame for {int(u.fame.notna().sum())}, founding year for {int(u.founded.notna().sum())}, "
          f"THE {int((u.rank_the != '').sum())}, ARWU {int((u.rank_arwu != '').sum())}")


if __name__ == "__main__":
    main()
