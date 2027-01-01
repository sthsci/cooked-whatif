"""Which university is this host? By official number first (UEI for the US, through IPEDS; OpenAlex for mainland China and Hong Kong), then by
exact name or alias in ROR, the native name in Wikidata, the same words in another order, the part after a comma, and a list checked by hand
(names.csv, names_more.csv; an empty id means: none of ours). Universities that are not on the site are named from ROR or IPEDS.
"""
import csv,json,pathlib,re,unicodedata,zipfile,io,collections,sys,os
REPO=str(pathlib.Path(__file__).resolve().parents[2])+"/"; HERE=str(pathlib.Path(__file__).resolve().parent)+"/"
W=[r for r in csv.DictReader(open(REPO+"world/data/world.csv",encoding="utf8"))]; ID={r["id"]:r for r in W}
ROR=json.load(open("ror_ours.json")); OA={r["openalex"].split("/")[-1]:r["id"] for r in csv.DictReader(open(REPO+"world/data/sources/openalex_institutions.csv",encoding="utf8")) if r.get("openalex")}
def norm(s):
    s=s.lower().replace("ß","ss").replace("ø","o").replace("ł","l").replace("đ","d").replace("æ","ae").replace("&"," and ").replace("’","'")
    s="".join(c for c in unicodedata.normalize("NFKD",s) if not unicodedata.combining(c)); s=unicodedata.normalize("NFC",s)
    s=re.sub(r"'s\b","s",s); s=re.sub(r"[^\w ]"," ",s); s=re.sub(r"\buniv\b","university",s); s=re.sub(r"\bsaint\b","st",s); s=re.sub(r"\binst\b","institute",s); s=re.sub(r"\btech\b","technology",s)
    return re.sub(r"\s+"," ",re.sub(r"^the | the$","",s.strip())).strip()
uml=lambda s:s.replace("ä","ae").replace("ö","oe").replace("ü","ue").replace("Ä","Ae").replace("Ö","Oe").replace("Ü","Ue").replace("ø","oe").replace("å","aa").replace("Ø","Oe").replace("Å","Aa")
LEG=re.compile(r"^(the )?(chancellor,? masters,? and scholars of the |chancellor,? master and scholars of the |university court of the |provost,? fellows,? foundation scholars.*? of (the )?|stichting |board of (trustees|regents|supervisors) of (the )?|(trustees|regents|president and fellows|president and directors|president|curators|rector and visitors|visitors|corporation|governing council|governors|research foundation|administrators) (of|for) (the )?|research foundation for |fundacion |fundacao |universitaet der )|,? (the|inc\\.?|research foundation.*|research corporation|foundation,? inc\\.?|foundation|research institute|center for research inc|nhs|higher education corporation)$",re.I)
STOP={"of","the","and","at","in","for","de","la","le","les","du","des","di","degli","studi","inc","llc","ltd"}
bag=lambda s:" ".join(sorted(t for t in norm(s).split() if t not in STOP))
ISO={"Singapore":"SG","China":"CN","Hong Kong":"HK","Macau":"MO","Taiwan":"TW","Japan":"JP","South Korea":"KR"}
N=collections.defaultdict(lambda:collections.defaultdict(set)); B=collections.defaultdict(lambda:collections.defaultdict(set)); KID=collections.defaultdict(lambda:collections.defaultdict(set)); CC={}
for r in W:
    o=ROR.get(r["ror"]); cc=o["country"] if o else ISO.get(r["country"],"US" if r["ed"]=="na" and r["id"].startswith("us:") else r["country"]); CC[r["id"]]=cc
    names={r["name"],re.sub(r"\s*\(.*?\)","",r["name"])}
    if o:
        names|={n for n,t,l in o["names"] if "acronym" not in t}|{re.sub(r"\s*\(.*?\)","",n) for n,t,l in o["names"] if "acronym" not in t}
        for i,kn,ty in o["kids"]:
            if "education" in ty and r["name"]!="University of London":
                for n in kn: KID[cc][norm(n)].add(r["id"])
    for n in names:
        for n in {n,uml(n)}:
            if len(norm(n))>3: N[cc][norm(n)].add(r["id"]); B[cc][bag(n)].add(r["id"])
HD=list(csv.DictReader(io.TextIOWrapper(zipfile.ZipFile("dl/ipeds/HD2024.zip").open("HD2024.csv"),encoding="utf-8-sig",errors="replace"))); UE=collections.defaultdict(set); AL=collections.defaultdict(set)
for r in HD:
    u="us:"+r["UNITID"]
    for x in re.split(r"[|,; ]+",r["UEIS"] or ""):
        if len(x)==12: UE[x].add(u if u in ID else "x:"+u)
    if u in ID:
        for n in [r["INSTNM"]]+re.split(r"\||  +",r.get("IALIAS") or ""):
            if len(norm(n))>7: N["US"][norm(n)].add(u); B["US"][bag(n)].add(u)
NAT=json.load(open("wd_native.json"))
zh=lambda n: re.sub(r"^.*?學校財團法人(?=.{3})","",n.replace("台","臺"))
for r in W:
    for n in NAT.get(r["ror"],[]):
        if len(n)>2: N[CC[r["id"]]][norm(zh(n))].add(r["id"])
    if CC[r["id"]]=="TW" and r["ror"] in ROR:
        for n,t,l in ROR[r["ror"]]["names"]: N["TW"][norm(zh(n))].add(r["id"])
MAN={}
if True:
    for r in csv.DictReader(open(HERE+"names.csv",encoding="utf8")): 
            i=r["id"]
            if re.match("(JP|TW):",i): i=next(iter(N[i[:2]].get(norm(zh(i[3:])),{""})))
            assert not i or i in ID,r
            MAN[(r["place"],r["host"] if r["place"]=="UEI" else norm(r["host"]))]=i
PL={"UK":"GB","EL":"GR","USA":"US","United States":"US","United Kingdom":"GB","":"GB"}
import functools
def one(s): return next(iter(s)) if len(s)==1 else None
BAD=re.compile(r"hospital|nhs|spin|limited|\bltd\b|\bplc\b|students? union|press\b|ventures|alumni|trust\b|innovation|enterprises?\b",re.I)
LEARN={}
@functools.lru_cache(None)
def match(f,pl,h,hid):
    if f in("RGC","NSFC"): return OA.get(hid),"openalex"
    pl=PL.get(pl,pl); st=None
    if "|" in h: h,st=h.rsplit("|",1)
    m=re.search(r"hosted by (?:the )?(.+)$",h)
    if m and f=="RS": h=m[1]
    if pl=="TW" and (pl,norm(h)) not in MAN: h=zh(h)
    k=norm(h)
    if ("UEI",hid) in MAN: return MAN["UEI",hid],"manual"
    if (pl,k) in MAN: return MAN[pl,k] or None,"manual"
    if hid and len(hid)==12 and hid in UE and f in("NSF","NIH"):
        u=one(UE[hid]); 
        if u and u in ID: return u,"uei"
        o={x for x in UE[hid] if x in ID}
        if len(o)==1 and not [x for x in UE[hid] if x not in ID and False]: 
            if one(N[pl].get(k,set())|o): return one(o),"uei"
    if hid in LEARN and f=="NSF": return LEARN[hid],"uei2"
    for T,nm in ((N,"name"),):
        u=one(T[pl].get(k,set()))
        if u: return u,nm
    if pl!="GB" or f!="Gates":
        q=h
        for _ in range(3): q=LEG.sub("",q).strip(" ,.")
        if q!=h:
            u=one(N[pl].get(norm(q),set())) or (one(B[pl].get(bag(q),set())) if len(bag(q).split())>1 else None)
            if u: return u,"legal"
    if re.search(r"limited|\bltd\b|\bplc\b",h,re.I): return None,""
    u=one(B[pl].get(bag(h),set()))
    if u and len(bag(h).split())>1: return u,"bag"
    u=one(KID[pl].get(k,set())) if pl!="JP" else None
    if u: return u,"child"
    if not BAD.search(h):
        for p in [re.sub(r"\s*\(.*?\)","",h)]+re.split(r"\s*,\s*|\s+[-–]\s+|\s*/\s*|[()]",h)[::-1]:
            if len(norm(p))<6 or norm(p)=="university of london" or h.startswith("VA "): continue
            u=one(N[pl].get(norm(p),set())) or (one(B[pl].get(bag(p),set())) if len(bag(p).split())>1 else None)
            if u: return u,"part"
        t=k.split()
        for j in range(len(t)-1,1,-1):
            u=one(N[pl].get(" ".join(t[:j]),set()))
            if u: 
                if re.search(r"school|faculty|college of|campus" if pl in("US","ZA","UG","KE","NG") else r"school|faculty|department|college of|campus",k[len(" ".join(t[:j])):]) and not re.search("health system|medical center",k): return u,"prefix"
                break
    if pl=="GB" and f!="ERC":
        o=[c for c in N if k in N[c] and len(N[c][k])==1]
        if len(o)==1: return one(N[o[0]][k]),"abroad"
    return None,""

def learn():
    c=collections.defaultdict(collections.Counter)
    for r in csv.DictReader(open("hosts.csv",encoding="utf8")):
        if r["funder"]=="NIH" and len(r["hostid"])==12 and not one({x for x in UE.get(r["hostid"],()) if x in ID}):
            u,w=match("NIH",r["place"],r["host"],"")
            if u: c[r["hostid"]][u]+=int(r["n"]) or 1
    LEARN.update({k:v.most_common(1)[0][0] for k,v in c.items() if len(v)==1}); match.cache_clear()
learn()

# second pass: universities that are not on the site, named from ROR (or IPEDS), so ranks stay honest
REST={}; RN=collections.defaultdict(lambda:collections.defaultdict(set)); RB=collections.defaultdict(lambda:collections.defaultdict(set))
SCHOOLISH=re.compile(r"universit|univerz|uniwers|coll[eè]ge|polytech|hochschule|school of|business school|institute of (science|technology|education|art)|conservatoire|academy of music|royal academy|大学|大學|학교|ecole|école|escola|scuola|politec|technion|instituto superior|courtauld|technikon|yliopisto|högskola",re.I)
for i,cc,ns,disp,ty in json.load(open("ror_rest.json")):
    if "education" not in ty or not any(SCHOOLISH.search(n) for n in ns): continue
    REST["ror:"+i]=(disp,cc)
    for n in ns:
        for m in {n,uml(n),re.sub(r"\s*\(.*?\)","",n)}:
            m=zh(m) if cc=="TW" else m
            if len(norm(m))>3: RN[cc][norm(m)].add("ror:"+i); RB[cc][bag(m)].add("ror:"+i)
IP={"x:us:"+r["UNITID"]:r["INSTNM"] for r in HD}
NOT=re.compile(r"hospital|klinik|ziekenhuis|medisch centrum|nhs|limited|\bltd\b|foundation trust|alumni|students|high school|primary|grammar|academy trust|press\b|museum|共同利用機関|\buniversities\b|university corporation|university group|consortium|health board|institute of arthritis|royal academy of eng|association|federation|foundation university|society announces|university medical cent|royal college of (phys|surg|obst|nurs|psych|gen|path|anaes|paed|radio)",re.I)
UPC={k.upper():v for k,v in json.load(open("gates_cc.json")).items()}; UPC.update({"TANZANIA U REP":"TZ","KOREA REP OF":"KR","VIET NAM":"VN"})
MAN2={}
for r in csv.DictReader(open(HERE+"names_more.csv",encoding="utf8")):
    k=norm(r["name"]); u=one(N[r["place"]].get(k,set())) or one(RN[r["place"]].get(k,set())) or one(RN["PR"].get(k,set())); assert u,r
    MAN2[r["place"],norm(re.sub(r"（.*","",r["host"]))]=u
@functools.lru_cache(None)
def match2(f,pl,h,hid):
    if f=="NIH": pl=UPC.get(pl,pl)
    if f=="KAKENHI": h=re.sub(r"（.*","",h)
    k=(PL.get(pl,pl),norm(h.rsplit("|",1)[0]))
    if k in MAN2: return MAN2[k],"manual"
    u,w=match(f,pl,h,hid)
    if u or w=="manual": return u,w
    pl=PL.get(pl,pl)
    if "|" in h: h=h.rsplit("|",1)[0]
    if f in("RGC","NSFC") or NOT.search(h): return None,""
    if hid in UE and len(UE[hid])==1:
        x=one(UE[hid])
        if x in IP: return x,"ipeds"
    if pl=="TW": h=zh(h)
    q=h
    for _ in range(3): q=LEG.sub("",q).strip(" ,.")
    for c in ([pl]+(["IE"] if pl=="GB" else [])):
        for k in (h,q):
            u=one(RN[c].get(norm(k),set())) or (one(RB[c].get(bag(k),set())) if len(bag(k).split())>1 else None)
            if u: return u,"ror"
    if SCHOOLISH.search(h): return "host:"+pl+":"+re.sub(r"\s+"," ",h),"raw"
    return None,""
def label(u):
    if u in ID: return ID[u]["name"]
    if u.startswith("ror:"): return REST[u][0]
    if u.startswith("x:"): return IP[u]
    return u.split(":",2)[2]
