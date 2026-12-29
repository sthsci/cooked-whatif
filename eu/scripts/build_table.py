"""
Build data/universities.csv (one row per EU university) and data/fields.csv.

    python3 scripts/build_table.py
    ETER_SET=europe python3 scripts/build_table.py   # Norway, Serbia, Kosovo and Montenegro -> europe/eter/data/

Inputs (data/sources/): ETER institution data (eter/), Eurostat graduates by detailed field (educ_uoe_grad02),
Microsoft AI applicability scores (shared with the UK edition), Wikidata links (with language-edition counts), and
the THE 2027, ARWU 2025 and CWTS Leiden Ranking Open Edition 2026 tables (EU rows only).
Assumptions: scripts/fields.py (where graduates of each field work).

Who is in: every EU-27 institution that ETER classes as a university or that awards doctorates, with at least 500
bachelor's and master's graduates a year or 1,500 publications in ETER, plus any other institution ranked by THE or
ARWU or listed in the Leiden Ranking, except in overseas countries and territories (NUTS "ZZ"). Each needs its
graduates by field of study; failing that its students; failing that (five French-speaking Belgian universities
and IMT Atlantique) an estimate from its publications by field.
"""
import csv
import json
import math
import re
import sys
import unicodedata
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eter  # noqa: E402
import fields as fd  # noqa: E402

ROOT, SRC = eter.ROOT, eter.SRC
UKSRC = eter.TOP / "universities" / "data" / "sources"

FOE = [f"{i:02d}" for i in range(11)]
MIN_GRADS, MIN_PUBS = 500, 1500

# ---------------------------------------------------------------- AI exposure per detailed field
ai = {r["SOC Code"]: float(r["ai_applicability_score"]) for r in csv.DictReader(open(UKSRC / "microsoft_ai_applicability_scores_v1.1.csv"))}
phys = {r["soc2018"]: float(r["physical_share"]) for r in csv.DictReader(open(UKSRC / "microsoft_physical_share.csv"))}
occ_ai = {k: np.mean([ai[c] for c in codes]) for k, (_, codes) in fd.OCC.items()}
occ_ph = {k: np.mean([phys[c] for c in codes]) for k, (_, codes) in fd.OCC.items()}
field_ai = {c: sum(w * occ_ai[k] for k, w in fd.mix(c).items()) for c in fd.FIELD}
field_ph = {c: sum(w * occ_ph[k] for k, w in fd.mix(c).items()) for c in fd.FIELD}

# ---------------------------------------------------------------- Eurostat: each country's graduates by detailed field
es = json.load(open(eter.TOP / "eu" / "data" / "sources" / "eurostat_educ_uoe_grad02_2022.json"))
dims, size = es["id"], es["size"]
idx = {d: es["dimension"][d]["category"]["index"] for d in dims}
labels = es["dimension"]["iscedf13"]["category"]["label"]
codes = list(idx["iscedf13"])
leaves = [c for c in codes if re.fullmatch(r"F\d{3,4}", c) and not any(o != c and o.startswith(c) for o in codes)]
missing = [c for c in leaves if c not in fd.FIELD]
assert not missing, f"no job mix for {missing}"


def es_val(level, field, geo):
    pos = {"freq": 0, "unit": 0, "sex": 0, "time": 0, "isced11": idx["isced11"][level], "iscedf13": idx["iscedf13"][field],
           "geo": idx["geo"].get(geo)}
    if pos["geo"] is None:
        return 0.0
    flat = 0
    for d, n in zip(dims, size):
        flat = flat * n + pos[d]
    return float(es["value"].get(str(flat), 0) or 0)


def broad_scores(geo):
    """{broad field: (ai, physical, {leaf: share})} for one country (Eurostat geo code), bachelor's + master's."""
    out = {}
    for b in FOE:
        n = {c: es_val("ED6", c, geo) + es_val("ED7", c, geo) for c in leaves if fd.broad_of(c) == b}
        tot = sum(n.values())
        if tot <= 0:
            continue
        out[b] = (sum(v * field_ai[c] for c, v in n.items()) / tot, sum(v * field_ph[c] for c, v in n.items()) / tot,
                  {c: v / tot for c, v in n.items() if v > 0})
    return out


EU_SCORES = broad_scores("EU27_2020")
COUNTRY_SCORES = {c: {**EU_SCORES, **broad_scores("EL" if c == "GR" else c)} for c in eter.COUNTRY}

# ---------------------------------------------------------------- names
SHORT = {  # well-known short names; everything else is derived from the English name
    "KU Leuven": "KU Leuven", "Sorbonne Université": "Sorbonne", "Sorbonne University": "Sorbonne",
    "University Paris-Saclay": "Paris-Saclay", "PSL Research University": "PSL", "Paris Institute of political studies": "Sciences Po",
    "École polytechnique": "Polytechnique", "Technical University of Munich": "TU Munich", "Ludwig Maximilian University of Munich": "LMU Munich",
    "Delft University of Technology": "TU Delft", "Vienna University of Technology": "TU Wien", "Karolinska Institutet": "Karolinska",
    "Charité - Universitätsmedizin Berlin": "Charité", "Università Bocconi": "Bocconi", "Politecnico di Milano": "Polimi",
    "Sapienza University of Rome": "Sapienza", "Trinity College Dublin": "Trinity Dublin", "Copenhagen Business School": "CBS",
    "Erasmus University Rotterdam": "Erasmus Rotterdam", "Wageningen University and Research Centre": "Wageningen",
    "Vienna University of Economics and Business": "WU Vienna", "Autonomous University of Barcelona": "UAB",
    "Autonomous University of Madrid": "UAM", "Complutense University of Madrid": "Complutense", "Carlos III University of Madrid": "UC3M",
    "Universitat Politècnica de Catalunya · BarcelonaTech": "UPC", "Technical University of Madrid": "UPM",
    "Pantheon-Sorbonne University": "Paris 1", "VU University Amsterdam": "VU Amsterdam", "Royal Institute of Technology": "KTH",
    "KTH Royal Institute of Technology": "KTH", "Chalmers University of Technology": "Chalmers", "Aalto University": "Aalto",
    "Technical University of Denmark": "DTU", "Eindhoven University of Technology": "TU Eindhoven", "RWTH Aachen University": "RWTH Aachen",
    "Karlsruhe Institute of Technology": "KIT", "Free University of Berlin": "FU Berlin", "Humboldt University of Berlin": "HU Berlin",
    "Technical University of Berlin": "TU Berlin", "Technical University of Dresden": "TU Dresden", "University College Dublin": "UCD",
    "Université Paris Cité": "Paris Cité", "University of Paris": "Paris Cité", "Institut polytechnique de Paris": "IP Paris",
    "Scuola Normale Superiore": "SNS Pisa", "Sant'Anna School of Advanced Studies": "Sant'Anna Pisa",
    "Sant'Anna School for Advanced Studies": "Sant'Anna Pisa", "Vrije Universiteit Brussel": "VUB",
    "Grenoble institute of technology": "Grenoble INP", "University of Rennes 2 – Upper Brittany": "Rennes 2",
    "Paul Valéry University, Montpellier 3": "Montpellier 3", "Ecole centrale de Nantes": "Centrale Nantes",
    "Université Polytechnique Hauts-de-France": "UPHF", "Centrale Lille Institut": "Centrale Lille",
    "University of Toulouse II - Jean Jaurès": "Toulouse 2", "Paul Sabatier University": "Toulouse 3",
    "Université Toulouse Capitole": "Toulouse Capitole", "University of Paris 3 - Sorbonne Nouvelle": "Sorbonne Nouvelle",
    "Georg August Göttingen University": "Göttingen", "Philipps University of Marburg": "Marburg",
    "University of Natural Resources and Life Sciences, Vienna": "BOKU", "University of Montpellier": "Montpellier",
    "AGH University of Science and Technology in Cracow": "AGH Kraków", "Jagiellonian University in Cracow": "Jagiellonian",
    "University of Economics, Prague": "VŠE Prague", "Charles University": "Charles", "Czech Technical University in Prague": "CTU Prague",
    "Masaryk University": "Masaryk", "National and Kapodistrian University of Athens": "Athens (NKUA)",
    "Aristotle University of Thessaloniki": "Aristotle Thessaloniki", "National Technical University of Athens": "NTUA",
    "Babes-Bolyai University Cluj-Napoca": "Babeș-Bolyai", "Roma Tre University": "Roma Tre",
    "University of Naples Federico II": "Naples Federico II", "Politecnico di Torino": "Polito",
    "Université Libre de Bruxelles": "ULB", "Université catholique de Louvain": "UCLouvain",
    "Central European University Private University": "CEU", "Brunswick University of Technology": "TU Braunschweig",
    "VŠB – Technical University of Ostrava": "VŠB Ostrava", "Sofia University St. Kliment Ohridski": "Sofia",
    "Carl von Ossietzky the University of Oldenburg": "Oldenburg", "Bundeswehr University Munich": "UniBw Munich",
    "Constructor University Bremen gGmbH (Priv. U)": "Constructor Bremen", "Czech University of Life Sciences, Prague": "CZU Prague",
    "University of Chemistry and Technology, Prague": "UCT Prague", "Ruhr-University Bochum": "Bochum",
    "Brandenburg University of Technology (BTU) Cottbus – Senftenberg": "BTU Cottbus", "Bauhaus-Universität Weimar": "Bauhaus Weimar",
    "Károli Gáspár University of the Reformed Church in Hungary": "Károli Gáspár", "Radboud University Nijmegen": "Radboud",
    "University of Tromso - Norway's Arctic University": "Tromsø", "Molde University College, Specialized University in Logistics": "Molde",
    "Kristiania University College": "Kristiania", 'University of Prishtina "Hasan Prishtina"': "Prishtina", 'University of Prizren "Ukshin Hoti"': "Prizren",
    "Economics Academy Novi Sad": "EA Novi Sad", "Nikola Tesla - Union University Belgrade": "Union Nikola Tesla", "VID Specialized University": "VID",
    "Graz University of Technology": "TU Graz", "Delft University of Technology": "TU Delft", "Eindhoven University of Technology": "TU Eindhoven",
    "Vienna University of Economics and Business": "WU Vienna", "Stockholm School of Economics": "SSE",
}


TRANS = str.maketrans({"ł": "l", "Ł": "L", "ø": "o", "Ø": "O", "æ": "ae", "ß": "ss", "đ": "d", "ı": "i", "œ": "oe", "‘": "'", "’": "'"})


def ascii_key(s):
    s = unicodedata.normalize("NFKD", (s or "").translate(TRANS)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    s = re.sub(r"\b(the|of|de|di|du|la|le|des|del|della|degli|y|and|e|et|und|studi|universita|universidad|universite|universitat|"
               r"university|univ|universiteit|universitet|universidade|uniwersytet|universitatea|univerzita|egyetem|yliopisto|"
               r"in|at|a|im|fur|zu|am)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


GENERIC = re.compile(r"^(Economic|the |Reformed|Technology|Life Sciences|Agricultur|Medicine|Pharmacy|Veterinary|Physical Education|"
                     r"Applied|Music|Arts|Fine Arts|Business|Natural|Social|Political|Food|Health|Science|Sport|Theatre|Agronomic|"
                     r"Environmental|Forestry|Mining|Chemistry|Information)", re.I)


ADJ = re.compile(r"^(Medical|Agricultural|Technical|Catholic|Economic|European|Metropolitan|International|Free|Open|Pedagogical|"
                 r"Military|Naval|Veterinary|Hellenic|National|Polytechnic|Private|State|Czech|Slovak|Polish|Hungarian|Romanian|"
                 r"Bulgarian|Lithuanian|Latvian|Estonian|Danish|Swedish|Finnish|Greek|Cyprus|Christian|Protestant|Evangelical|"
                 r"Academic|Pontifical|Jagiellonian|Lusófona|Lusiada|Portuguese|Spanish|Italian|German|French|American|Open)$", re.I)


def fix_caps(s):
    """'Università degli Studi di BOLOGNA' -> 'Università degli Studi di Bologna' (long all-caps words in a mixed-case name)."""
    if not s or not re.search(r"[a-zà-ž]", s):
        return s
    return re.sub(r"\b([A-ZÀ-Ž]{5,})\b", lambda m: m.group(1).capitalize(), s)


def short_name(full, local, acronym):
    s = _short(full)
    if len(s) > 26 and acronym and 2 <= len(acronym) <= 12 and acronym[:2].isupper():
        return acronym
    return s


def _short(full):
    if full in SHORT:
        return SHORT[full]
    s = re.sub(r"\s*\(.*?\)|, n\. ?o\.$", "", full).strip().replace('"', "").replace("“", "").replace("”", "")
    s = re.sub(r"\bUniversity Of\b", "University of", s)
    m = re.match(r"^(?:University of Applied Sciences|Hochschule) (.+)$", s) or re.match(r"^(.+?) University of Applied Sciences$", s)
    if m:
        return m.group(1) + " UAS"
    m = re.match(r"^Universit[éeà](?: de la | de l'| de | d'| du | des | )(.+)$", s)
    if m:
        return m.group(1)
    m = re.match(r"^(.+?) [Uu]niversit[ée]$", s)
    if m:
        return m.group(1)
    m = re.match(r"^(?:The )?University of (?:the )?(.+)$", s)
    if m:
        rest = m.group(1)
        if GENERIC.match(rest):
            return s
        m2 = re.match(r"^(.+?),? in (.+)$", rest)
        if m2:
            return f"{m2.group(1)} {m2.group(2)}" if GENERIC.match(m2.group(1)) else m2.group(1)
        return rest
    m = re.match(r"^(?:Technical|Technological) University (?:of )?(.+)$", s) or re.match(r"^(\S+) University of Technology$", s)
    if m:
        return "TU " + m.group(1)
    m = re.match(r"^(\S+) University \S+$", s)
    if m and not ADJ.match(m.group(1)) and m.group(1) not in ("Online", "Open"):
        return m.group(1)
    m = re.match(r"^Medical University(?: of| in| –| -|) (.+)$", s)
    if m:
        return "MU " + m.group(1)
    m = re.match(r"^(.+?) University(?: of| in|,) (.+)$", s)
    if m and not ADJ.match(m.group(1).split()[-1]) and not GENERIC.match(m.group(2)) and not GENERIC.match(m.group(1)):
        return m.group(2) if len(m.group(1).split()) > 1 or "," not in s else m.group(1)
    m = re.match(r"^(.+?) University$", s)
    if m and len(m.group(1)) > 2:
        return m.group(1)
    return s


# ---------------------------------------------------------------- rankings
the = pd.read_csv(SRC / "the_wur_2027_eu.csv", dtype=str)
the["slug"] = the.url.fillna("").str.rsplit("/", n=1).str[-1]
arwu = pd.read_csv(SRC / "arwu_2025_eu.csv", dtype=str)
leiden = pd.read_csv(SRC / "leiden_open_2026_europe.csv", dtype=str)
wd = pd.read_csv(SRC / "wikidata.csv", dtype=str).fillna("").set_index("eter_id") if (SRC / "wikidata.csv").exists() else pd.DataFrame()
views = pd.read_csv(SRC / "wikipedia_pageviews.csv", dtype={"eter_id": str}).set_index("eter_id") if (SRC / "wikipedia_pageviews.csv").exists() else None

# ranking name -> ETER ID, where Wikidata's identifiers and the names disagree (renamed, merged or translated)
ALIAS = {
    "LMU Munich": "DE0021", "Wageningen University & Research": "NL0013", "Institut Polytechnique de Paris": "FR0459",
    "University of Göttingen": "DE0060", "Scuola Normale Superiore di Pisa": "IT0057", "Scuola Normale Superiore - Pisa": "IT0057",
    "Universitat Autònoma de Barcelona (UAB)": "ES0016", "Université Catholique de Louvain": "BE0007",
    "Catholic University of Louvain": "BE0007", "Medical University of Innsbruck": "AT0016",
    "Université Libre de Bruxelles": "BE0010", "Université libre de Bruxelles (ULB)": "BE0010",
    "Sant’Anna School of Advanced Studies – Pisa": "IT0058", "TU Wien": "AT0005", "LUT University": "FI0014",
    "University of Liège": "BE0008", "University of Liege": "BE0008", "Leibniz University Hannover": "DE0061",
    "Constructor University": "DE0041", "University of Marburg": "DE0052", "Johannes Kepler University of Linz": "AT0011",
    "Polytechnic University of Turin": "IT0082", "Université Grenoble Alpes": "FR0367", "Sciences Po": "FR0189",
    "Gabriele d‘Annunzio University": "IT0021", "University of Chieti-Pescara": "IT0021",
    "RPTU University Kaiserslautern-Landau": "DE0085", "Universitat Politècnica de Catalunya": "ES0020",
    "BOKU University": "AT0008", "University of Lille": "FR0704", "Nantes Université": "FR0651", "University of Nantes": "FR0651",
    "University of Rennes 1": "FR0625", "University of Rennes": "FR0625", "Paris Lodron Universität Salzburg": "AT0004",
    "Polytechnic University of Valencia": "ES0027", "University of Mons": "BE0009", "University of Namur": "BE0005",
    "IMT Atlantique": "FR0343", "École Nationale des Travaux Publics de l’État (ENTPE)": "FR0163",
    "Harokopio University of Athens": "GR0007", "Arts et Métiers": "FR0185", "IMT Nord Europe": "FR0943",
    "Marie and Louis Pasteur University": "FR0022", "Université Bourgogne Europe": "FR0018",
    "University of Burgundy Europe": "FR0018", "University of Rome III": "IT0063", "Clausthal University of Technology": "DE0059",
    "National Veterinary School of Alfort (EnvA)": "FR0330", "Estonian University of Life Sciences": "EE0004",
    "Paul Sabatier University (Toulouse 3)": "FR0040", "Heinrich Heine University Duesseldorf": "DE0074",
    "University of Duisburg-Essen": "DE0075", "University of Campania Luigi Vanvitelli": "IT0044",
    "University of Luebeck": "DE0106", "Brescia University": "IT0012", "University of Clermont Auvergne": "FR0945",
    "INSA Toulouse": "FR0033", "Montpellier University": "FR0614", "University of Montpellier": "FR0614",
    "AGH University of Krakow": "PL0003", "Wrocław University of Science and Technology (Wrocław Tech)": "PL0148",
    "Maria Curie-Skłodowska University (UMCS)": "PL0195", "University of Žilina": "SK0019",
    "VILNIUS TECH (Vilnius Gediminas Technical University)": "LT0002", "Prague University of Economics and Business (VŠE)": "CZ0020",
    "University of Rouen Normandie": "FR0218", "Université Sorbonne Nouvelle": "FR0176", "SWPS University": "PL0175",
    "Medical University of Silesia in Katowice": "PL0180", "University of Medicine and Pharmacy Carol Davila": "RO0048",
    "USAMV Cluj-Napoca": "RO0011", "Jan Evangelista Purkyně University": "CZ0013", "University of Leiria and Oeste": "PT0022",
    "University of Camerino (Unicam)": "IT0014", "University of Cassino and Southern Lazio (Unicas)": "IT0017",
    "University North": "HR0037", "Universidad Loyola": "ES0080", "Universidad Europea": "ES0059",
    "Wroclaw University of Economics and Business": "PL0187", "Technical University in Zvolen": "SK0027",
    "PK Krakow University of Technology": "PL0137", "National Institute of Applied Sciences, Strasbourg (INSA Strasbourg)": "FR0148",
    "University of Prishtina": "XK0001",
    # Leiden Ranking names
    "Université de Lille (EPE)": "FR0704", "Nantes Université (EPE)": "FR0651", "Université de Rennes (EPE)": "FR0625",
    "University of Montpellier (EPE)": "FR0614", "University of Rennes 2": "FR0063", "University of Paris III - Sorbonne Nouvelle": "FR0176",
}


def rank_value(r):
    """'=45' -> 45; '201-250' -> 225.5; '1501+' -> 1725 (rough); '' -> nan."""
    r = (r if isinstance(r, str) else "").replace("=", "").replace("–", "-").strip()
    if not r or r.lower().startswith("rep"):
        return np.nan
    if r.endswith("+"):
        return float(r[:-1]) * 1.15
    if "-" in r:
        a, b = r.split("-")[:2]
        return (float(a) + float(b)) / 2
    return float(r)


def match_rankings(recs):
    """{ETER ID: {'the': rank, 'arwu': rank}}: alias, then Wikidata identifier, then exact name, then a strict fuzzy match."""
    exact, cand = defaultdict(set), defaultdict(list)
    for k, r in recs.items():
        c = r.get("BAS.COUNTRY")
        for n in {r.get("BAS.INSTNAMEENGL"), r.get("BAS.INSTNAME"), SHORT.get(r.get("BAS.INSTNAMEENGL") or "")}:
            key = ascii_key(n) if isinstance(n, str) else ""
            if key:
                exact[(c, key)].add(k)
                cand[c].append((key, k))
    out = defaultdict(dict)
    by_ror = {}
    for k, r in recs.items():
        if eter.ror(r):
            by_ror.setdefault(eter.ror(r), k)
    for tab, col, idcol, slugcol in [(the, "the", "the_id", "slug"), (arwu, "arwu", "arwu_id", "slug"), (leiden, "leiden", None, "ror")]:
        by_wd = {}
        if idcol is None:
            by_wd = {r.lower(): k for r, k in by_ror.items()}
        for k, row in (wd.iterrows() if len(wd) and idcol else []):
            if row[idcol]:
                by_wd.setdefault(row[idcol].lower(), k)
        left, how = [], defaultdict(int)
        for r in tab.to_dict("records"):
            k, via = ALIAS.get(r["name"]), "alias"
            if not k:
                k, via = by_wd.get((r[slugcol] if isinstance(r[slugcol], str) else "").lower()), "id"
            if not k:
                hit = exact.get((r["country"], ascii_key(r["name"])), set())
                k, via = (next(iter(hit)), "name") if len(hit) == 1 else (None, "")
            if not k:
                key, sc = ascii_key(r["name"]), {}
                for ck, cid in cand[r["country"]]:
                    sc[cid] = max(sc.get(cid, 0), SequenceMatcher(None, key, ck).ratio())
                best = sorted(sc.items(), key=lambda x: -x[1])[:2]
                if best and best[0][1] >= 0.88 and (len(best) < 2 or best[0][1] - best[1][1] >= 0.04):
                    k, via = best[0][0], "fuzzy"
            if k and k in recs and col not in out[k]:
                out[k][col] = r if col == "leiden" else r["rank"]
                how[via] += 1
            else:
                if r["country"] in eter.COUNTRY:
                    left.append(f'{r["country"]} {r.get("rank", r.get("rank_europe"))} {r["name"]}')
        n = int(tab.country.isin(list(eter.COUNTRY)).sum())
        print(f"{col}: {n - len(left)} of {n} EU entries matched {dict(how)}; unmatched: {left if col != 'leiden' else len(left)}")
    return out


# ---------------------------------------------------------------- per institution
recs = eter.load()
ranked = match_rankings(recs)


def get_wd(k, col):
    return wd.loc[k, col] if len(wd) and k in wd.index and isinstance(wd.loc[k, col], str) else ""


def fields_of(rec, kind):
    """Counts by broad field: graduates ('GRAD') or students ('STUD'), bachelor's + master's."""
    out = {b: sum(eter.num(rec, f"{kind}.ISCED{l}FOE{b}") or 0 for l in (6, 7)) for b in FOE}
    return out, sum(out.values())


def pubs_of(rec):
    out = {b: eter.num(rec, f"PATPUBL.PUBLFRACFOE{b}") or 0 for b in FOE[1:10]}
    return out, sum(out.values())


# graduates per publication differ by field (medicine publishes far more per graduate than business): calibrate a
# publications-to-graduates conversion on institutions that report both, for the few that report only publications
_ratio = defaultdict(list)
for rec in recs.values():
    gf, gs = fields_of(rec, "GRAD")
    pf, ps = pubs_of(rec)
    if gs >= 1000 and ps >= 300:
        for b in FOE[1:10]:
            if pf[b] / ps >= 0.02 and gf[b] / gs >= 0.01:
                _ratio[b].append((gf[b] / gs) / (pf[b] / ps))
PUB_TO_GRAD = {b: float(np.median(v)) for b, v in _ratio.items()}


rows = []
for k, rec in recs.items():
    c = rec.get("BAS.COUNTRY")
    if c not in eter.COUNTRY:
        continue
    g6, g7 = eter.num(rec, "GRAD.ISCED6TOTAL") or 0, eter.num(rec, "GRAD.ISCED7TOTAL") or 0
    pubs = eter.num(rec, "PATPUBL.PUBLFRACTOT") or 0
    rk = ranked.get(k, {})
    l_row = rk.get("leiden")
    uni = rec.get("BAS.INSTCATSTAND") == 1 or rec.get("CLASS.PHDSTATUS") == 1
    if (rec.get("GEO.NUTS2") or "").endswith("ZZ"):  # overseas countries and territories, outside the EU
        continue
    if not ((uni and (g6 + g7 >= MIN_GRADS or pubs >= MIN_PUBS)) or rk.get("the") or rk.get("arwu") or l_row is not None):
        continue
    gf, gsum = fields_of(rec, "GRAD")
    sf, ssum = fields_of(rec, "STUD")
    pf, psum = pubs_of(rec)
    if gsum >= 100:
        mix, source = gf, "graduates"
    elif ssum >= 300:
        mix, source = sf, "students"
    elif psum >= 300 and g6 + g7 >= MIN_GRADS:
        mix, source = {b: pf.get(b, 0) * PUB_TO_GRAD.get(b, 1) for b in FOE}, "publications (estimate)"
    else:
        continue
    tot = sum(mix.values())
    share = {b: v / tot for b, v in mix.items() if v > 0}
    sc = COUNTRY_SCORES[c]
    a = sum(s * sc[b][0] for b, s in share.items() if b in sc) / sum(s for b, s in share.items() if b in sc)
    ph = sum(s * sc[b][1] for b, s in share.items() if b in sc) / sum(s for b, s in share.items() if b in sc)
    ent = -sum(s * math.log(s) for s in share.values())
    full = rec.get("BAS.INSTNAMEENGL") if len(rec.get("BAS.INSTNAMEENGL") or "") > 2 else rec.get("BAS.INSTNAME")
    full = re.sub(r"^EPE[ -]+|\s*\(EPE\)$", "", full.strip())
    full = full[0].upper() + full[1:]
    full = re.sub(r"\s+", " ", full).strip()
    full = re.sub(r"^(\S+) (university|université)$", lambda m: f"{m.group(1)} {m.group(2).capitalize()}", full)
    students = sum(eter.num(rec, f"STUD.ISCED{l}TOTAL") or 0 for l in (5, 6, 7))
    staff = eter.num(rec, "PERS.ACAFTETOTAL")
    spend = eter.num(rec, "EXP.CURRTOTAL.PPP")
    rev, third = eter.num(rec, "REV.CURRTOTAL.EURO"), eter.num(rec, "REV.THIRDPARTYTOTAL.EURO")
    full_pubs = eter.num(rec, "PATPUBL.PUBLFULLTOT")
    pct = lambda x, d: round(100 * x / d, 1) if x is not None and d else np.nan
    women = sum(eter.num(rec, f"GRAD.ISCED{l}WOMEN") or 0 for l in (6, 7))
    foreign = sum(eter.num(rec, f"GRAD.ISCED{l}FOR") or 0 for l in (6, 7))
    has_for = any(eter.num(rec, f"GRAD.ISCED{l}FOR") is not None for l in (6, 7))
    era_out, era_in = eter.num(rec, "ERA.OUTGOING_STUDENTS_TOT"), eter.num(rec, "ERA.INCOMING_STUDENTS_TOT")
    phd = eter.num(rec, "RES.GRADISCED8TOTAL")
    founded = rec.get("BAS.FOUNDYEAR")
    fv = views.loc[k, "views"] if views is not None and k in views.index else np.nan
    rows.append(dict(
        id=k, name=full, short=short_name(full, rec.get("BAS.INSTNAME"), rec.get("BAS.ACRONYM")),
        local_name=fix_caps(rec.get("BAS.INSTNAME")), acronym=rec.get("BAS.ACRONYM", ""),
        country=c, country_name=eter.COUNTRY[c], city=rec.get("GEO.CITY", ""), nuts2=rec.get("GEO.NUTS2", ""),
        lat=eter.num(rec, "GEO.COORDLAT"), lon=eter.num(rec, "GEO.COORDLON"),
        category={1: "University", 2: "University of applied sciences"}.get(rec.get("BAS.INSTCATSTAND"), "Other"),
        public=rec.get("BAS.LEGALSTAT") == 0, founded=founded if isinstance(founded, int) else np.nan,
        alliance=rec.get("BAS.ALLIANCEACRONYM", "") if isinstance(rec.get("BAS.ALLIANCEACRONYM"), str) else "",
        ror=eter.ror(rec) or "", wikidata=get_wd(k, "wikidata"),
        grads=int(g6 + g7), grads6=int(g6), grads7=int(g7), phd_grads=int(phd) if phd is not None else np.nan,
        students=int(students) if students else np.nan, field_source=source,
        ai=round(a, 4), physical=round(100 * ph, 1),
        women=pct(women, g6 + g7) if women else np.nan,
        foreign=pct(foreign, g6 + g7) if has_for else np.nan,
        erasmus_out=pct(era_out, students) if era_out is not None and students else np.nan,
        erasmus_in=pct(era_in, students) if era_in is not None and students else np.nan,
        phd_rate=pct(phd, g6 + g7) if phd is not None and g6 + g7 >= 100 else np.nan,
        pubs=round(pubs) if pubs else np.nan,
        top10=pct(eter.num(rec, "PATPUBL.PUBTOP10TOT"), full_pubs) if full_pubs and full_pubs >= 100 else np.nan,
        impact=round(eter.num(rec, "PATPUBL.PUBTCSTOT") / full_pubs, 2) if full_pubs and full_pubs >= 100 and eter.num(rec, "PATPUBL.PUBTCSTOT") is not None else np.nan,
        intl_copub=pct(eter.num(rec, "PATPUBL.PUBINTTOT"), full_pubs) if full_pubs and full_pubs >= 100 else np.nan,
        industry_copub=pct(eter.num(rec, "PATPUBL.PUBINDTOT"), full_pubs) if full_pubs and full_pubs >= 100 else np.nan,
        eu_projects=eter.num(rec, "EUFP.PROJECTS"), erc=eter.num(rec, "EUFP.PROJECTSERC"),
        staff=round(staff) if staff else np.nan,
        student_staff=round(students / staff, 1) if staff and students else np.nan,
        spend_per_student=round(spend / students) if spend and students and students >= 500 else np.nan,
        third_party=pct(third, rev) if third is not None and rev else np.nan,
        breadth=round(math.exp(ent), 2), n_fields=sum(1 for s in share.values() if s >= 0.02),
        stem=round(100 * sum(share.get(b, 0) for b in fd.STEM), 1),
        health=round(100 * sum(share.get(b, 0) for b in fd.HEALTH), 1),
        arts_hums=round(100 * sum(share.get(b, 0) for b in fd.ARTS_HUMS), 1),
        business=round(100 * share.get("04", 0), 1), ict=round(100 * share.get("06", 0), 1),
        education=round(100 * share.get("01", 0), 1), engineering=round(100 * share.get("07", 0), 1),
        social=round(100 * share.get("03", 0), 1), science=round(100 * share.get("05", 0), 1),
        fame=round(float(fv)) if fv == fv else np.nan,
        sitelinks=int(get_wd(k, "sitelinks")) if get_wd(k, "sitelinks") else np.nan,
        rank_the=rk.get("the", ""), rank_arwu=rk.get("arwu", ""),
        leiden_p=float(l_row["p"]) if l_row is not None else np.nan,
        leiden_top10=float(l_row["p_top10"]) if l_row is not None else np.nan,
        leiden_pp10=float(l_row["pp_top10"]) if l_row is not None else np.nan,
        **{f"f{b}": round(100 * share.get(b, 0), 1) for b in FOE},
    ))

df = pd.DataFrame(rows)
df["the_rank"] = df.rank_the.map(rank_value)
df["arwu_rank"] = df.rank_arwu.map(rank_value)
# Leiden: rank EU universities by number of top-10% publications (the Open Edition's main impact count)
df["leiden_rank"] = df.leiden_top10.rank(ascending=False, method="min")

# short names must be unique: add the city or country where two collide
dup = df.short.duplicated(keep=False)
df.loc[dup, "short"] = df[dup].apply(lambda r: f'{r["short"]} ({r["city"] or r["country"]})', axis=1)
dup = df.short.duplicated(keep=False)
df.loc[dup, "short"] = df[dup].apply(lambda r: r["name"], axis=1)

df = df.sort_values(["country", "name"]).reset_index(drop=True)
df.to_csv(ROOT / "data" / "universities.csv", index=False)
fl = []
for c in ["EU27_2020"] + list(eter.COUNTRY):
    sc = EU_SCORES if c == "EU27_2020" else COUNTRY_SCORES[c]
    for b, (a, ph, mixd) in sc.items():
        fl.append(dict(country=c, broad=b, field=fd.BROAD[b], ai=round(a, 4), physical=round(100 * ph, 1),
                       top_detailed="; ".join(f"{labels[d]} {100 * s:.0f}%" for d, s in sorted(mixd.items(), key=lambda x: -x[1])[:4])))
pd.DataFrame(fl).to_csv(ROOT / "data" / "fields.csv", index=False)
pd.DataFrame([dict(code=c, field=labels.get(c, c), broad=fd.broad_of(c), ai=round(field_ai[c], 4), physical=round(100 * field_ph[c], 1),
                   mix=fd.FIELD[c] if isinstance(fd.FIELD[c], str) else "custom") for c in leaves]).to_csv(ROOT / "data" / "detailed_fields.csv", index=False)
print(f"{len(df)} institutions; by country: {df.country.value_counts().to_dict()}")
print(df.describe().T[["count", "min", "50%", "max"]].to_string())
