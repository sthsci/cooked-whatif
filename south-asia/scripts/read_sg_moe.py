"""
Singapore's autonomous universities in the Ministry of Education's open data (data.gov.sg, Singapore Open Data
Licence): graduates by institution and sex, the latest year (2025), and enrolment by institution.

    python3 -I scripts/read_sg_moe.py      # reads data/sources/raw/sg_moe/*.json, writes data/sources/sg_moe.csv

Downloaded with the data.gov.sg datastore API (datasets d_06067a3d18f8a5779acfbf19c62cb656 "Graduates by
institutions" and d_ec8a16e11a050f11880fb6d4a0e6f93f "Enrolment by Institutions"). The National Institute of Education
(NIE) is part of NTU and is counted with it, as in the Leiden Ranking. SUSS is not in the Leiden Ranking.
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "sources" / "raw" / "sg_moe"
ROR = {"nus": "01tgyzw49", "ntu": "02e7b5302", "smu": "050qmg959", "sit": "01v2c2791", "sutd": "05j6fvn87"}


def table(name):
    d = json.loads((RAW / name).read_text())["result"]["records"]
    df = pd.DataFrame(d)
    df["year"] = df.year.astype(int)
    return df[df.year == df.year.max()]


def main():
    g = table("d_06067a3d18f8a5779acfbf19c62cb656.json").set_index("sex")
    e = table("d_ec8a16e11a050f11880fb6d4a0e6f93f.json").set_index("sex")
    year = int(g.year.iloc[0])
    num = lambda df, sex, k: float(str(df.loc[sex, k]).replace(",", "")) if str(df.loc[sex, k]).replace(",", "").replace(".", "").isdigit() else 0.0
    rows = []
    for k, ror in ROR.items():
        parts = [k, "nie"] if k == "ntu" else [k]
        grads = sum(num(g, "MF", c) for c in parts)
        women = sum(num(g, "F", c) for c in parts)
        enrol = sum(num(e, "MF", c) for c in parts)
        rows.append(dict(ror=ror, key=k, year=year, grads=int(grads), grads_women=int(women), enrolment=int(enrol)))
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "data" / "sources" / "sg_moe.csv", index=False)
    print(df.to_string())


if __name__ == "__main__":
    main()
