"""
Adds the second round of universities to data/universities.csv, the list every subject shares.
    python3 -I scripts/universities_add.py NEW.csv WHY.json SHORT.txt
WHY.json: ROR id -> the rules a university meets. first: in the first edition (147); cs: 250 most highly cited in maths and
computer science, Leiden Ranking Open Edition 2026, at most 8 per country; eee: 150 universities with the most highly cited EEE
papers in OpenAlex, 2021-2025, at most 8 per country; tech: 30 or more people at the fifteen companies counted first (ORCID);
country: among its country's first three in the Leiden list, if in the world's first 500.
"""
import json, re, sys, unicodedata
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent
REG = {"GB": "uk", "US": "us", "CA": "ca", "MX": "la", "AU": "anz", "NZ": "anz", **dict.fromkeys(["CN", "HK", "MO", "TW", "KR", "JP"], "ea"), **dict.fromkeys(["SG", "IN", "PK", "BD", "MY", "ID", "VN"], "sa"),
       **dict.fromkeys(["SA", "IR", "SY", "EG", "AE", "QA", "LB", "IL", "TR", "MA", "TN"], "me"), **dict.fromkeys(["RU", "BY", "KZ"], "ru"), **dict.fromkeys(["BR", "AR", "CO", "CU"], "la"), "ZA": "af"}
CNAME = {"GB": "UK", "US": "US", "CN": "China", "HK": "Hong Kong", "MO": "Macau", "RU": "Russia", "KR": "South Korea", "TW": "Taiwan", "VN": "Vietnam", "NL": "Netherlands", "TR": "Turkey", "CZ": "Czechia", "AE": "UAE"}
new = pd.read_csv(sys.argv[1], keep_default_na=False); why = json.load(open(sys.argv[2])); short = dict(l.split("=", 1) for l in open(sys.argv[3]).read().splitlines())
u = pd.read_csv(ROOT / "data" / "universities.csv", keep_default_na=False); u = u[[c for c in u.columns if not c.startswith("by_") or c in ("by_chart", "by_research", "by_icpc")]]
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", "".join(c for c in unicodedata.normalize("NFKD", s.lower().replace("ı", "i").replace("'", "")) if not unicodedata.combining(c))).strip("-")
rows = [dict(id=slug(short[r.disp]), name={"The University of Texas at Dallas": "University of Texas at Dallas", "The Ohio State University": "Ohio State University", "Anna University, Chennai": "Anna University", "Technion – Israel Institute of Technology": "Technion"}.get(r.disp, r.disp),
             short=short[r.disp], ror=r.ror, wikidata=r.wd, cc=r.cc, country=CNAME.get(r.cc, r.country), region=REG.get(r.cc, "eu"), lat=r.lat, lng=r.lng, by_chart="", by_research=False, by_icpc=False, leiden_mcs_rank=int(float(r.wr)) if r.wr else "", icpc_names="") for _, r in new.iterrows()]
o = pd.concat([u, pd.DataFrame(rows)], ignore_index=True)
for k in ("cs", "eee", "tech", "country"):
    o["by_" + k] = [k in why[r] for r in o.ror]
assert o.id.is_unique and o.ror.is_unique and o.short.is_unique and set(o.ror) == set(why)
o.to_csv(ROOT / "data" / "universities.csv", index=False); print(len(o), o.country.nunique(), o.region.value_counts().to_dict())
