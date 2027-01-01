"""Every source -> hosts.csv: funder, place, host, hostid, year, grants, amount. Host names only; people are never kept.
Needs openpyxl. Run from the folder that holds the downloads, after parse_big.py and parse_year.py.
"""
import csv,json,re,glob,html,collections,sys
csv.field_size_limit(10**9); A=collections.defaultdict(lambda:[0,0.0]); num=lambda v: float(re.sub(r"[^\d.\-]","",str(v or 0)) or 0)
def add(f,pl,h,hid,y,n,a):
    h=re.sub(r"\s+"," ",html.unescape(h or "")).strip(); v=A[f,pl,h,hid or "",int(y or 0)]; v[0]+=n; v[1]+=a
T=lambda p: csv.DictReader(open(p,encoding="utf8"))
# ERC: starting, consolidator, advanced, synergy; proof of concept and low-value grants left out
seen=set()
for r in T("erc_rows.csv"):
    s,c=r["scheme"].upper(),r["call"].upper()
    if "POC" in s or "POC" in c or "LVG" in s: continue
    syg="SYG" in s or "SYG" in c
    if r["role"]!="coordinator" and not (syg and r["role"]=="participant"): continue
    if (r["id"],r["org_id"]) in seen: continue
    seen.add((r["id"],r["org_id"])); y=re.search(r"ERC-(20\d\d)",c); y=y[1] if y else r["start"][:4]
    k="ERC"; add(k,r["country"],r["org"],r["org_id"],y,1,num(r["ec_org"]))
# UKRI: research grants, fellowships and innovation awards; studentships, training grants and block grants left out
CN={"EPSRC","MRC","BBSRC","ESRC","NERC","STFC","AHRC","Innovate UK"}
for r in T("gtr_rows.csv"):
    if r["cat"] in ("Studentship","Training Grant","Intramural") or r["funder"].startswith("Open Access"): continue
    add(r["funder"] if r["funder"] in CN else "UKRI other","GB",r["org"],r["org_id"],r["start"][:4],1,num(r["value"]))
# NSF: dollars obligated by fiscal year, new awards
for f in sorted(glob.glob("parts/nsf_*.csv")):
    for y,o,u,p,pu,st,co,n,a in csv.reader(open(f,encoding="utf8")): add("NSF",co or "USA",o+"|"+st,u,y,int(n),float(a))
# NIH: new and renewed awards counted, all dollars; sub-projects sit inside their parent
for f in sorted(glob.glob("parts/nihp_*.csv")):
    for y,o,u,st,co,t,a in csv.reader(open(f,encoding="utf8")): add("NIH","US" if co=="UNITED STATES" else co,o+"|"+st,u,y,int(t in("1","2")),num(a))
# Wellcome, Wolfson, Gatsby, Lloyd's Register (360Giving)
import openpyxl
for f,nm in (("wellcome","Wellcome"),("wolfson","Wolfson"),("gatsby","Gatsby"),("lrf","LRF")):
    ws=openpyxl.load_workbook(f"dl/360/{f}.xlsx",read_only=True).worksheets[0]; it=ws.iter_rows(values_only=True); H=[re.sub(r"\s*:\s*",":",str(h or "")).lower() for h in next(it)]
    i=lambda *k: next(j for x in k for j,h in enumerate(H) if h==x)
    a,o,d,cu=i("amount awarded"),i("recipient org:name"),i("award date"),i("currency"); co=H.index("recipient org:country") if "recipient org:country" in H else None; cur=collections.Counter()
    for r in it:
        if not r[o]: continue
        cur[r[cu]]+=1; add(nm,(r[co] if co is not None else "") or "",str(r[o]),"",re.search(r"(19|20)\d\d",str(r[d]))[0],1,num(r[a]))
    print(nm,dict(cur))
d=json.load(open("dl/360/nuffield1.json")); G=d if isinstance(d,list) else d.get("grants",d)
for g in G: add("Nuffield","GB",g["recipientOrganization"][0]["name"],"",g["awardDate"][:4],1,num(g.get("amountAwarded")))
# Gates
R=list(csv.reader(open("dl/gates/g.bin",encoding="utf-8-sig"))); H=R[1]
for r in R[2:]:
    if len(r)==len(H): r=dict(zip(H,r)); add("Gates",r["GRANTEE COUNTRY"],r["GRANTEE"]+"|"+r["GRANTEE STATE"],"",r["DATE COMMITTED"][:4],1,num(r["AMOUNT COMMITTED"]))
# medical charities (Europe PMC Grist)
GN=dict(cancer_research_uk="CRUK",british_heart_foundation="BHF",diabetes_uk="Diabetes UK",alzheimers_society="Alzheimer's Society",parkinsons_uk="Parkinson's UK",breast_cancer_now="Breast Cancer Now",worldwide_cancer_research="Worldwide Cancer Research",blood_cancer_uk="Blood Cancer UK")
for f in glob.glob("dl/grist/*.json"):
    k=GN[re.search(r"([a-z_]+)\.json",f)[1]]; d=json.load(open(f)); d=d if isinstance(d,list) else list(d.values())[0]
    for x in d:
        g=x["Grant"]; am=g.get("Amount"); am=sum(num(q.get("value") if isinstance(q,dict) else q) for q in (am if isinstance(am,list) else [am])) if am else 0
        add(k,"GB",(x.get("Institution") or {}).get("Name") or "","",(g.get("StartDate") or "0")[:4],1,am)
# Leverhulme Trust listings: a person line, then the host, then (often) an amount
P=re.compile(r"^(Dr|Professor|Prof|Mr|Ms|Mrs|Miss|Mx|Sir|Dame|Lord|Baroness|Reverend|The Rev)\b"); SCH={5:"Early Career",7:"International",9:"Int. Professorships",10:"Centres",11:"Major Research",12:"Prizes",13:"Research Fellowships",14:"Leadership",15:"Project Grants",17:"Visiting"}; lc=collections.Counter()
for s in SCH:
    for b in open(f"lev_{s}.html",encoding="utf8").read().split("views-row")[1:]:
        y=re.search(r'datetime="(\d{4})',b); y=y and y[1]; b=html.unescape(re.sub(r"<[^>]+>","\n",b)); L=[x.strip() for x in b.splitlines() if x.strip()]; k=0
        while k<len(L):
            if P.match(L[k]) and not L[k].startswith("Visitor"):
                m=re.match(r"[^,]+, (.*(?:Univers|College|School|Instit).*)",L[k]); h=m[1] if m else (L[k+1] if k+1<len(L) else ""); a=0
                for q in range(k+1,min(k+6,len(L))):
                    if P.match(L[q]): break
                    z=re.match(r"£\s*([\d,]+)",L[q])
                    if z: a=num(z[1]); break
                add("Leverhulme","GB",h,"",y,1,a); lc[SCH[s],bool(a)]+=1; k+=1
            k+=1
print("Leverhulme",dict(lc))
# Royal Society announcement pages
host=re.compile(r"Universit|College|Institut|School|Observatory|Centre|Museum|Laborator|Gardens|Hospital|ECMWF|UCL|ETH",re.I)
SKIP=("newton_advanced","new_research_fellowships","accelerated","advanced_international"); rc=collections.Counter()
for f in sorted(glob.glob("dl/rsn/*.html")):
    if any(s in f for s in SKIP): continue
    y=re.search(r"rsn/(\d{4})",f)[1]; t=open(f,encoding="utf8",errors="replace").read(); t=re.sub(r"<(script|style|nav|header|footer).*?</\1>","",t,flags=re.S)
    t=html.unescape(re.sub(r"<[^>]+>","",re.sub(r"<(?:br|/p|/li|/h\d|/td|/tr|/div|/strong)[^>]*>","\n",t)))
    for x in t.splitlines():
        x=re.sub(r"^[\s\-–—,]+","",x).strip()
        if host.search(x) and len(x)<110 and "Royal Society" not in x and "Royal Institution" not in x: add("RS","GB",x,f[7:-5],y,1,0)
# Japan: KAKENHI by institution, yen
for f,y in (("3-5_r7",2025),("3-5_r6",2024),("3-5_r5",2023)):
    ws=openpyxl.load_workbook(f"dl/jsps/{f}.xlsx",read_only=True,data_only=True).worksheets[0]; n=0
    for r in ws.iter_rows(min_row=7,values_only=True):
        c=[v for v in r]; j=next((i for i,v in enumerate(c[:4]) if isinstance(v,str) and re.search(r"[一-龥ぁ-んァ-ヶA-Za-z]",v)),None)
        if j is None or not isinstance(c[j+1],(int,float)): continue
        add("KAKENHI","JP",re.sub(r"[＊*]","",c[j]),"",y,int(c[j+1]),float(c[j+6] or 0)); n+=1
    print("KAKENHI",y,n)
# Korea: researchers x per-head central-government research funding
K=list(csv.DictReader(open("dl/kr/krd.csv",encoding="cp949"))); print(list(K[0]))
kc={k:next(c for c in K[0] if re.search(p,c)) for k,p in dict(o="기관명",f="전임교원 ?수",p="1인당.*과제",a="1인당.*연구비").items()}
for r in K: fa=num(r[kc["f"]]); add("KRD","KR",r[kc["o"]],"",2024,round(fa*num(r[kc["p"]])),fa*num(r[kc["a"]])*1000)
# Taiwan: approved projects and NT$ millions by organisation
def tab(p):
    t=open(p,encoding="utf8").read(); rows=[[re.sub(r"\s+","",html.unescape(re.sub(r"<[^>]+>","",c))) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>",r,re.S)] for r in re.findall(r"<tr[^>]*>(.*?)</tr>",t,re.S)]; return [r for r in rows if len(r)>100]
q,a=tab("dl/nstc/q.html"),tab("dl/nstc/q_amt.html"); H=q[0]; print("NSTC",len(H),len(q[1]),len(a[0]),len(a[1]),a[0][:3],a[0][-2:],a[1][:3],a[1][-3:])
for z in q[1:]:
    w=next(r for r in a[1:] if r[0]==z[0])
    if z[0]=="2016": continue
    for i,h in enumerate(H): 
        if h!="合計": add("NSTC","TW",h,"",z[0],int(num(z[1+i])),num(w[1+i])*1e6)
# Singapore: NRF Fellows and Investigators
for f,k in (("nrff_latest","NRFF"),("nrfi","NRFI")):
    y=None; L=[x.strip() for x in open(f"dl/sg/{f}.txt",encoding="utf8")]
    for i,x in enumerate(L):
        m=re.match(r"CLASS OF (20\d\d)",x,re.I)
        if m: y=m[1]
        if y and re.match(r"(Asst\.?|Assoc\.?|Prof|Dr|Professor|Mr|Ms)\b",x) and i+1<len(L): add(k,"SG",next((z for z in L[i+1:i+4] if z),""),"",y,1,0)
# Hong Kong RGC and NSFC, by OpenAlex institution
for f,k,p in (("rgc","RGC","HK"),("nsfc","NSFC","CN")):
    for y,c in json.load(open(f"dl/oa/{f}.json"))["years"].items():
        for i,n in c.items(): add(k,p,"",i,y,n,0)
w=csv.writer(open("hosts.csv","w",newline="",encoding="utf8")); w.writerow("funder place host hostid year n amount".split())
for k,v in sorted(A.items(),key=lambda z:tuple(map(str,z[0]))): w.writerow([*k,v[0],round(v[1],2)])
t=collections.defaultdict(lambda:[0,0.0,9999,0,set()])
for (f,p,h,i,y),v in A.items():
    q=t[f]; q[0]+=v[0]; q[1]+=v[1]; q[4].add((h,i)); 
    if y: q[2]=min(q[2],y); q[3]=max(q[3],y)
for f,q in sorted(t.items()): print(f"{f:26}{q[0]:8} {q[1]/1e6:14,.1f}m  {q[2]}-{q[3]} hosts {len(q[4])}")
