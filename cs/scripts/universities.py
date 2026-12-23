"""
The universities on the CS students page: identifiers, names, region and how each one qualified.
    python3 -I scripts/universities.py ROR.csv SAMPLE.csv     # -> data/universities.csv
"""
import sys, re
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent
REG = {"GB": "uk", "US": "us", "CA": "ca", "AU": "anz", "CN": "ea", "HK": "ea", "MO": "ea", "TW": "ea", "KR": "ea", "JP": "ea",
       "SG": "sa", "IN": "sa", "PK": "sa", "BD": "sa", "MY": "sa", "ID": "sa", "VN": "sa", "SA": "me", "IR": "me", "SY": "me", "EG": "me",
       "RU": "ru", "BY": "ru", "KZ": "ru", "BR": "la", "AR": "la", "CO": "la", "CU": "la"}   # the rest: continental Europe
CNAME = {"GB": "UK", "US": "US", "CN": "China", "HK": "Hong Kong", "MO": "Macau", "RU": "Russia", "SY": "Syria", "IR": "Iran", "KR": "South Korea",
         "TW": "Taiwan", "VN": "Vietnam", "NL": "Netherlands"}
d = pd.read_csv(sys.argv[1], keep_default_na=False).merge(pd.read_csv(sys.argv[2], keep_default_na=False).drop(columns=["ror", "country"]), on="name")
out = []
for line in (ROOT / "data" / "names.txt").read_text().splitlines():
    i, short, full = line.split("|")
    r = d.loc[int(i)]
    slug = re.sub(r"[^a-z0-9]+", "-", short.lower().replace("ł", "l").replace("ã", "a").replace("'", "")).strip("-")
    out.append(dict(id=slug, name=full or re.sub(r"^The ", "", r["disp"]), short=short, ror=r.ror, wikidata=r.wd, cc=r.cc, country=CNAME.get(r.cc, r.country),
                    region=REG.get(r.cc, "eu"), lat=r.lat, lng=r.lng, by_chart=r.chart, by_research=r.research, by_icpc=bool(r.icpc), leiden_mcs_rank=r.wr, icpc_names=r.icpc))
o = pd.DataFrame(out); assert o.id.is_unique and o.ror.is_unique and len(o) == len(d)
o.to_csv(ROOT / "data" / "universities.csv", index=False); print(len(o), o.region.value_counts().to_dict())
