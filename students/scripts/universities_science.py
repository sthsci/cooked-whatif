"""
The third round of universities: strong in the sciences as a whole, so that biology, chemistry, physics, materials and maths
are not judged on a list made for computing. Adds them to data/universities.csv, the list every subject shares.

    python3 -I scripts/universities_science.py LEIDEN_DIR      # f2.html ... f5.html, one main field each (world/scripts/leiden_fields.py downloads them)

Score: a university's share of the world's highly cited papers, added up over the four science fields of the Leiden Ranking
Open Edition 2026 (biomedical; physical sciences and engineering; life and earth; mathematics and computing).
science: the first 200, at most 12 per country and 50 in the US. science_country: its country's first two, if among the
world's first 500. Left out: two institutions that meet the rule but have almost no bachelor's students (OUT).
Names, places and Wikidata ids: ROR (CC0). Short names are ours (SHORT).
"""
import csv, json, re, sys, time, unicodedata, urllib.request
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT.parent / "world" / "scripts"))
import pandas as pd
import leiden_fields as L

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts")); from regions import region_of_student  # the same regions as the rest of the site
CNAME = {"US": "US", "NL": "Netherlands", "CZ": "Czechia"}

OUT = {"043mz5j54": "University of California, San Francisco", "04twxam07": "MD Anderson Cancer Center"}
SHORT = {k: v for k, v in (l.split("=", 1) for l in """011ashp19=Sichuan
00f1zfq44=Central South (CN)
05qbk4x57=UCAS Beijing
035b05819=Copenhagen
00rqy9422=Queensland
04pp8hn57=Utrecht
05rrcem69=UC Davis
04qw24q55=Wageningen
01an3r305=Pittsburgh
05f82e368=Paris Cité
01yc7t268=WashU St. Louis
051fd9666=Case Western
012p63287=Groningen
05hs6h993=Michigan State
0130frc33=UNC Chapel Hill
056d84691=Karolinska
00wjc7c48=Milan
05591te55=LMU Munich
040af2s02=Helsinki
012a77v79=Lund
00892tw58=Adelaide
02vm5rt34=Vanderbilt
038t36y30=Heidelberg
03yjb2x39=Calgary
027bh9e22=Leiden
02k7v4d05=Bern
03m2x1q45=Arizona
05vt9qd57=Rutgers
03czfpz43=Emory
016xsfp80=Radboud
04jr1s763=Florence
047272k79=Western Australia
057w15z03=Erasmus Rotterdam
019wvm592=ANU
00g30e956=Hamburg
03c4mmv16=Ottawa
02grkyz14=Western (CA)
021018s57=Barcelona
01y9bpm73=Göttingen
048tbm396=Turin
02e91jd64=UPM Malaysia
04gnjpq42=Athens
04cdn2797=BHU Varanasi
01swzsf04=Geneva
02s6k3f65=Basel
041nas322=Bonn
01tm6cn81=Gothenburg
046ak2485=FU Berlin
008xxew50=VU Amsterdam
035t8zc32=Osaka
0245cg223=Freiburg
019whta54=Lausanne
01tmp8f25=UNAM Mexico
027ynra39=Bari
024d6js02=Charles Prague
03qxff017=Hebrew University
028wp3y58=Chulalongkorn
05n3x4p02=MedUni Vienna
02tyrky19=Trinity Dublin
00mv6sv71=Zagreb""".splitlines())}
NAME = {"00rqy9422": "University of Queensland", "00892tw58": "University of Adelaide", "047272k79": "University of Western Australia", "05qbk4x57": "University of the Chinese Academy of Sciences", "05f82e368": "Université Paris Cité",
        "0130frc33": "University of North Carolina at Chapel Hill", "05591te55": "LMU Munich", "05vt9qd57": "Rutgers University", "035t8zc32": "Osaka University", "02grkyz14": "Western University", "016xsfp80": "Radboud University",
        "03qxff017": "Hebrew University of Jerusalem", "056d84691": "Karolinska Institute", "046ak2485": "Free University of Berlin", "04qw24q55": "Wageningen University",
        "00g30e956": "University of Hamburg", "01y9bpm73": "University of Göttingen", "02tyrky19": "Trinity College Dublin"}
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))).strip("-")


def ranked(raw):
    b = pd.read_csv(ROOT.parent / "world" / "data" / "sources" / "leiden_fields_2026.csv", dtype=str)[["leiden_id", "ror"]]; A = None
    for i in (2, 3, 4, 5):
        d = L.parse((Path(raw) / f"f{i}.html").read_text()).rename(columns={"p_top10": f"f{i}"})[["leiden_id", "name", "country", f"f{i}"]]; d[f"f{i}"] = d[f"f{i}"].astype(float)
        A = d if A is None else A.merge(d[["leiden_id", f"f{i}"]], on="leiden_id", how="outer")
    A = A.merge(b, on="leiden_id", how="left").fillna({f"f{i}": 0 for i in (2, 3, 4, 5)})
    A["score"] = sum(A[f"f{i}"] / A[f"f{i}"].sum() for i in (2, 3, 4, 5)); A = A.sort_values("score", ascending=False).reset_index(drop=True); A["world"] = A.index + 1; return A


def main():
    A = ranked(sys.argv[1]); why = {}; n = Counter()
    for r in A.itertuples():
        if len(why) < 200 and n[r.country] < (50 if r.country == "US" else 12):
            n[r.country] += 1; why[r.ror] = ["science"]
    n = Counter()
    for r in A[A.world <= 500].itertuples():
        n[r.country] += 1
        if n[r.country] <= 2: why.setdefault(r.ror, []).append("science_country")
    u = pd.read_csv(ROOT / "data" / "universities.csv", keep_default_na=False, dtype=str); have = set(u.ror); rows = []
    for r in A.itertuples():
        if r.ror not in why or r.ror in have or r.ror in OUT: continue
        d = json.load(urllib.request.urlopen(urllib.request.Request("https://api.ror.org/v2/organizations/" + r.ror, headers={"User-Agent": "cooked-whatif-site/1.0"}), timeout=60)); time.sleep(.2)
        g = d["locations"][0]["geonames_details"]; wd = next(e.get("preferred") or e["all"][0] for e in d["external_ids"] if e["type"] == "wikidata"); s = SHORT[r.ror]; cc = g["country_code"]
        rows.append(dict(id=slug(s), name=NAME.get(r.ror, r.name), short=s, ror=r.ror, wikidata=wd, cc=cc, country=CNAME.get(cc, g["country_name"]), region=region_of_student(cc), lat=round(g["lat"], 5), lng=round(g["lng"], 5), by_research=False, by_icpc=False, by_cs=False, by_eee=False, by_tech=False, by_country=False))
    o = pd.concat([u, pd.DataFrame(rows)], ignore_index=True).fillna(""); o["by_science"] = [x in why for x in o.ror]
    assert o.id.is_unique and o.ror.is_unique and o.short.is_unique and o.wikidata.is_unique
    o.to_csv(ROOT / "data" / "universities.csv", index=False); (ROOT / "data" / "third_round").mkdir(exist_ok=True)
    A[A.ror.isin(why)][["world", "name", "country", "ror", "f2", "f3", "f4", "f5"]].rename(columns=dict(f2="biomedical", f3="physical", f4="life_earth", f5="maths_computing")).assign(rule=lambda d: ["+".join(why[x]) for x in d.ror], added=lambda d: [x in {r["ror"] for r in rows} for x in d.ror]).to_csv(ROOT / "data" / "third_round" / "science.csv", index=False)
    print(len(rows), "added,", len(o), "in all,", o.country.nunique(), "countries", o.region.value_counts().to_dict())


if __name__ == "__main__":
    main()
