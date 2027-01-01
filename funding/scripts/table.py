"""hosts.csv -> funding/data/: funding.csv (funder, university, year, grants, amount), funding_hosts.csv (which host name became which
university, and how), funding_totals.csv (all hosts) and erc_places.csv (ERC grants by country of the host).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from match_private import *
G=json.load(open("gates_cc.json")); INV={}
for n,c in G.items(): INV.setdefault(c,n)
INV.update({"GB":"United Kingdom","US":"United States","TR":"Turkey","CZ":"Czechia","HK":"Hong Kong","MO":"Macau","TW":"Taiwan","KR":"South Korea","CN":"Mainland China","RU":"Russia","NL":"Netherlands","VN":"Vietnam","PR":"Puerto Rico"})
T=collections.defaultdict(lambda:[0,0.0]); H=collections.defaultdict(lambda:[0,""]); ALL=collections.defaultdict(lambda:[0,0.0]); PL_=collections.defaultdict(lambda:[0,0.0])
for r in csv.DictReader(open("hosts.csv",encoding="utf8")):
    f,y,n,a=r["funder"],int(r["year"]),int(r["n"]),float(r["amount"]); pl=G.get(r["place"],r["place"]) if f in("Gates","Wellcome") else r["place"]
    if f=="NSFC" and y>2020: continue
    f={"NRFF":"NRF-SG","NRFI":"NRF-SG"}.get(f,f); v=ALL[f,y]; v[0]+=n; v[1]+=a
    if f=="ERC": c={"UNIVERSITAT ZURICH":"CH","UNIVERSITY COLLEGE LONDON":"GB","WESTFAELISCHE WILHELMS-UNIVERSITAET MUENSTER":"DE","UNIVERSITE GRENOBLE ALPES":"FR"}.get(r["host"],"") if not pl else {"UK":"GB","EL":"GR"}.get(pl,pl); v=PL_[c]; v[0]+=n; v[1]+=a
    u,w=match2(r["funder"],pl,r["host"],r["hostid"])
    if not u or w=="raw": continue
    v=T[f,u,y]; v[0]+=n; v[1]+=a; q=H[f,r["place"],r["host"].split("|")[0],u]; q[0]+=n; q[1]=w
# company money and the foundations added with it: another file, another rule for hospitals (match_private.py). The host names as written are not
# published for these, because some hold the name of a person
for r in csv.DictReader(open("hosts_private.csv",encoding="utf8")):
    f,y,n,a=r["funder"],int(r["year"]),int(r["n"]),float(r["amount"]); v=ALL[f,y]; v[0]+=n; v[1]+=a
    u,w=match3(f,r["place"],r["host"],r["hostid"])
    if u and not u.startswith("host:"): v=T[f,u,y]; v[0]+=n; v[1]+=a
def place(u): return ID[u]["country"].replace("China","Mainland China") if u in ID else "United States" if u.startswith("x:") else INV.get(REST[u][1],REST[u][1])
W_=lambda p,h: (lambda o:(o.writerow(h),o)[1])(csv.writer(open(p,"w",newline="",encoding="utf8")))
o=W_(REPO+"funding/data/funding.csv","funder university_id university place year grants amount".split())
for (f,u,y),v in sorted(T.items()): o.writerow([f,u.replace("x:us:","ipeds:"),label(u),place(u),y or "",v[0],round(v[1])])
o=W_(REPO+"funding/data/funding_hosts.csv","funder place host university_id grants matched_by".split())
for k,v in sorted(H.items()): o.writerow([*k[:3],k[3].replace("x:us:","ipeds:"),*v])
o=W_(REPO+"funding/data/funding_totals.csv","funder year grants amount".split())
for (f,y),v in sorted(ALL.items()): o.writerow([f,y or "",v[0],round(v[1])])
pop={x["country"]["id"]:x["value"] for x in json.load(open("dl/pop.json"))[1]}
o=W_(REPO+"funding/data/erc_places.csv","code place grants amount population_2024".split())
for c,v in sorted(PL_.items(),key=lambda z:-z[1][0]): o.writerow([c,INV.get(c,c),v[0],round(v[1]),pop.get(c,"")])
