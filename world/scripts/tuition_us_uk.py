"""
Tuition for the US and UK universities of the world pool (see world/data/sources/tuition/README.md for the format).

    python3 -I scripts/tuition_us_uk.py IC2023_AY.csv      # writes data/sources/tuition/us.csv and uk.csv

US: IPEDS 2023-24 student charges (IC2023_AY, nces.ed.gov/ipeds/datacenter/data/IC2023_AY.zip): CHG2AY3, the published
in-state tuition and required fees for full-time, first-time undergraduates (for private universities in-state and
out-of-state are the same); where it is missing, TUITION2 + FEE2 (average in-state tuition and fees for full-time
undergraduates). Basis "institution".

UK: the home fee for a student from the university's own nation in 2026/27, set by each government (basis "regulated"):
England and Wales cap full-time undergraduate fees at GBP 9,790; Northern Ireland charges its own students GBP 4,985;
Scottish-domiciled first-degree students pay nothing (the GBP 1,820 fee is paid by SAAS).
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "sources" / "tuition"
UK = {  # nation: (fee, source, url, note)
    "England": (9790, "GOV.UK student finance", "https://www.gov.uk/student-finance/new-fulltime-students", "fee cap 2026/27"),
    "Wales": (9790, "Welsh Government written statement", "https://www.gov.wales/written-statement-tuition-fee-limits-higher-education-students-202627-academic-year", "fee cap 2026/27"),
    "Northern Ireland": (4985, "nidirect", "https://www.nidirect.gov.uk/articles/tuition-fees", "maximum fee for NI students at NI universities 2026/27"),
    "Scotland": (0, "University of Glasgow fees page (SAAS)", "https://www.gla.ac.uk/undergraduate/fees/scottish/", "GBP 1,820 fee paid by SAAS for eligible Scottish-domiciled first-degree students; students from the rest of the UK pay up to GBP 9,535"),
}


def main(ic_csv):
    OUT.mkdir(parents=True, exist_ok=True)
    w = pd.read_csv(ROOT / "data" / "world.csv", dtype={"src_id": str})
    ic = pd.read_csv(ic_csv, dtype=str, encoding="latin-1").set_index("UNITID")
    num = lambda s: pd.to_numeric(s, errors="coerce")
    chg = num(ic["CHG2AY3"])
    avg = num(ic["TUITION2"]) + num(ic["FEE2"])
    rows = []
    for _, u in w[w.id.str.startswith("us:")].iterrows():
        k = str(int(float(u.src_id)))
        v, how = (chg.get(k), "published in-state tuition and fees, full-time first-time undergraduates (CHG2AY3)")
        if pd.isna(v):
            v, how = avg.get(k), "average in-state tuition and fees, full-time undergraduates (TUITION2 + FEE2)"
        rows.append(dict(id=u.id, tuition_local=None if pd.isna(v) else int(v), currency="USD", year="2023/24", basis="institution",
                         sector="", source="IPEDS IC2023_AY", source_url="https://nces.ed.gov/ipeds/datacenter/data/IC2023_AY.zip", note=how))
    pd.DataFrame(rows).to_csv(OUT / "us.csv", index=False)
    rows = []
    for _, u in w[w.id.str.startswith("uk:")].iterrows():
        fee, src, url, note = UK[u["where"]]
        rows.append(dict(id=u.id, tuition_local=fee, currency="GBP", year="2026/27", basis="regulated", sector="public",
                         source=src, source_url=url, note=note))
    pd.DataFrame(rows).to_csv(OUT / "uk.csv", index=False)
    us = pd.read_csv(OUT / "us.csv")
    print(f"US: {us.tuition_local.notna().sum()} of {len(us)}; median ${us.tuition_local.median():,.0f}")
    print("UK:", pd.read_csv(OUT / "uk.csv").groupby("tuition_local").size().to_dict())


if __name__ == "__main__":
    main(sys.argv[1])
