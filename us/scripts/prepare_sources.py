"""
Cut the raw US downloads (data/sources/raw/, from fetch_sources.py) down to the columns the build uses, for
four-year degree-granting institutions only. Writes small CSVs in data/sources/, which are committed.

    python3 -I scripts/prepare_sources.py

- ipeds_hd2023.csv: directory (name, place, control, 2021 Carnegie classification, coordinates, website);
- ipeds_c2023_fields.csv: first-major completions 2022-23 by four-digit CIP and award level (bachelor's,
  master's, research doctorate, professional doctorate), with women and US-nonresident counts;
- scorecard_institution.csv: College Scorecard institution measures (admissions, SAT, Pell, completion,
  earnings, student-to-faculty ratio);
- scorecard_fos_bachelors.csv: College Scorecard median earnings of bachelor's graduates by institution and
  four-digit CIP, 1 and 4 years after completion;
- cip_soc_crosswalk.csv: the NCES CIP 2020 to SOC 2018 crosswalk.
"""
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
RAW = SRC / "raw"
AWARDS = {5: "bachelor", 7: "master", 17: "phd", 18: "professional"}


def read_zip(name, member, **kw):
    with zipfile.ZipFile(RAW / name) as z:
        df = pd.read_csv(z.open(member), encoding="latin-1", low_memory=False, **kw)
    df.columns = [c.replace("ï»¿", "").replace("﻿", "").strip() for c in df.columns]
    return df


def main():
    hd = read_zip("HD2023.zip", "HD2023.csv")
    hd = hd[(hd.ICLEVEL == 1) & (hd.DEGGRANT == 1) & (hd.CYACTIVE == 1)]
    cols = ["UNITID", "INSTNM", "IALIAS", "CITY", "STABBR", "CONTROL", "C21BASIC", "HBCU", "LANDGRNT", "MEDICAL",
            "LATITUDE", "LONGITUD", "WEBADDR", "F1SYSNAM"]
    hd[cols].to_csv(SRC / "ipeds_hd2023.csv", index=False)
    keep = set(hd.UNITID)
    print("institutions:", len(hd))

    c = read_zip("C2023_A.zip", "C2023_a.csv", dtype={"CIPCODE": str},
                 usecols=lambda x: x.replace("ï»¿", "").replace("﻿", "") in
                 ("UNITID", "CIPCODE", "MAJORNUM", "AWLEVEL", "CTOTALT", "CTOTALW", "CNRALT"))
    c = c[(c.MAJORNUM == 1) & c.AWLEVEL.isin(AWARDS) & (c.CIPCODE != "99") & c.UNITID.isin(keep)]
    c = c.assign(cip4=c.CIPCODE.str[:5], award=c.AWLEVEL.map(AWARDS))
    g = c.groupby(["UNITID", "cip4", "award"], as_index=False)[["CTOTALT", "CTOTALW", "CNRALT"]].sum()
    g = g[g.CTOTALT > 0].rename(columns={"CTOTALT": "total", "CTOTALW": "women", "CNRALT": "nonresident"})
    g.to_csv(SRC / "ipeds_c2023_fields.csv", index=False)
    print("completions rows:", len(g))

    sc = read_zip("Most-Recent-Cohorts-Institution.zip", "Most-Recent-Cohorts-Institution.csv",
                  usecols=["UNITID", "INSTNM", "ADM_RATE", "OPENADMP", "SAT_AVG", "UGDS", "PCTPELL", "C150_4", "MD_EARN_WNE_P6",
                           "MD_EARN_WNE_P10", "COUNT_WNE_P10", "STUFACR", "UGDS_NRA", "UGDS_WOMEN", "COSTT4_A"],
                  na_values=["PS", "PrivacySuppressed", "NULL"])
    sc[sc.UNITID.isin(keep)].to_csv(SRC / "scorecard_institution.csv", index=False)

    fos = read_zip("Most-Recent-Cohorts-Field-of-Study.zip", "Most-Recent-Cohorts-Field-of-Study.csv",
                   usecols=["UNITID", "CIPCODE", "CREDLEV", "IPEDSCOUNT1", "IPEDSCOUNT2", "EARN_MDN_1YR", "EARN_MDN_4YR"],
                   dtype={"CIPCODE": str}, na_values=["PS", "PrivacySuppressed", "NULL"])
    fos = fos[(fos.CREDLEV == 3) & fos.UNITID.isin(keep)]
    fos = fos.assign(cip4=fos.CIPCODE.str[:2] + "." + fos.CIPCODE.str[2:4]).drop(columns=["CIPCODE", "CREDLEV"])
    fos.to_csv(SRC / "scorecard_fos_bachelors.csv", index=False)
    print("field-of-study rows:", len(fos), "with 4-year earnings:", int(fos.EARN_MDN_4YR.notna().sum()))

    xw = pd.read_excel(RAW / "CIP2020_SOC2018_Crosswalk.xlsx", sheet_name="CIP-SOC", dtype=str)
    xw.to_csv(SRC / "cip_soc_crosswalk.csv", index=False)
    print("crosswalk rows:", len(xw))


if __name__ == "__main__":
    main()
