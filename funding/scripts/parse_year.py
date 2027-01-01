"""One fiscal year of NIH ExPORTER, or of the NSF's assistance file from USAspending -> parts/. Investigators are never read.
    python3 -I parse_year.py nih|nsf 2016
"""
import csv,io,sys,zipfile,collections
csv.field_size_limit(10**9); what,y=sys.argv[1],sys.argv[2]; c={}
if what=="nih":
    z=zipfile.ZipFile(f"dl/nih/{y}.zip"); w=csv.writer(open(f"parts/nihp_{y}.csv","w",newline="",encoding="utf8"))
    for r in csv.DictReader(io.TextIOWrapper(z.open([m for m in z.namelist() if m.lower().endswith(".csv")][0]),encoding="latin-1")):
        if (r.get("SUBPROJECT_ID") or "").strip(): continue   # the money of a sub-project is inside its parent's
        w.writerow([y,r["ORG_NAME"],r.get("ORG_UEI") or "",r.get("ORG_STATE") or "",r.get("ORG_COUNTRY") or "",r["APPLICATION_TYPE"],r.get("TOTAL_COST") or 0])
else:
    z=zipfile.ZipFile(f"dl/usas/{y}.zip"); new=collections.defaultdict(set); t=collections.Counter(); n=0
    for m in z.namelist():
        if not m.lower().endswith(".csv"): continue
        for r in csv.DictReader(io.TextIOWrapper(z.open(m),encoding="utf8")):
            n+=1; t[r["assistance_type_code"],r["action_type_code"]]+=1
            if r["assistance_type_code"] not in ("02","03","04","05"): continue
            k=(r["recipient_name"],r["recipient_uei"],r["recipient_parent_name"],r["recipient_parent_uei"],r["recipient_state_code"],r["recipient_country_code"]); c[k]=c.get(k,0.0)+float(r["federal_action_obligation"] or 0)
            if r["action_type_code"] in ("A","A1"): new[k].add(r["award_id_fain"])
    rows=[[y,*k,len(new[k]),v] for k,v in c.items()]; print(y,n,t.most_common(6))
if what=="nsf": csv.writer(open(f"parts/{what}_{y}.csv","w",newline="",encoding="utf8")).writerows(rows)
