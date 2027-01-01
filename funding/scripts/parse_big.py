"""CORDIS and UKRI Gateway to Research bulk files -> one row per grant and host (erc_rows.csv, gtr_rows.csv). No people are read.
Run from the folder that holds the downloads (see funding/README.md):  python3 -I parse_big.py cordis | gtr
"""
import csv,io,json,sys,zipfile,collections
csv.field_size_limit(10**9); what=sys.argv[1]; D="dl/"
if what=="cordis":
    out=csv.writer(open("erc_rows.csv","w",newline="",encoding="utf8")); out.writerow("prog id acronym scheme start call role order org_id org short country active city ec_org ec_project status".split())
    n=collections.Counter()
    for p in ("fp7","h2020","HORIZON"):
        z=zipfile.ZipFile(D+f"cordis/{p}.zip"); rd=lambda n: csv.DictReader(io.TextIOWrapper(z.open(n),encoding="utf8"),delimiter=";")
        P={}
        for r in rd([x for x in z.namelist() if x.endswith("project.csv")][0]):
            fs=(r.get("fundingScheme") or "").upper(); P[r["id"]]=r; n[p,fs]+=1
        erc={i:r for i,r in P.items() if "ERC" in (r.get("fundingScheme") or "").upper()}
        for r in rd([x for x in z.namelist() if x.endswith("organization.csv")][0]):
            g=erc.get(r["projectID"])
            if g: out.writerow([p,g["id"],g["acronym"],g["fundingScheme"],g["startDate"],g.get("masterCall") or g.get("subCall") or "",r["role"],r.get("order"),r["organisationID"],r["name"],r.get("shortName"),r["country"],r.get("activityType"),r.get("city"),r.get("ecContribution") or r.get("netEcContribution"),g.get("ecMaxContribution"),g.get("status")])
    for k,v in sorted(n.items()):
        if "ERC" in k[1]: print(k,v)
elif what=="gtr":
    z=zipfile.ZipFile(D+"gtr/gtr-bulk.zip"); out=csv.writer(open("gtr_rows.csv","w",newline="",encoding="utf8")); out.writerow("ref funder cat scheme value start status org_id org region role title".split()); n=collections.Counter()
    for l in z.open("gtr_awards.jsonl"):
        s=json.loads(l)["_source"]; a=s["awardListItem"]; x=s.get("awardAdditionalData") or {}
        out.writerow([a.get("grantRefNumber"),a.get("fundingOrgName"),a.get("grantCategory"),x.get("scheme"),a.get("totalGrantValue"),(a.get("startDate") or "")[:10],a.get("projectStatus"),a.get("leadOrgId"),a.get("leadOrgName"),a.get("leadOrgRegion"),a.get("leadOrgRole"),(a.get("projectTitle") or "")[:80]]); n[a.get("fundingOrgName"),a.get("grantCategory")]+=1
    for k,v in n.most_common(70): print(k,v)
