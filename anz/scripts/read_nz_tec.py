"""
Read the Tertiary Education Commission's post-study outcomes, provider-level data by area of study (CC BY 4.0), for
New Zealand's eight universities, and write a tidy CSV.

    python3 -I scripts/read_nz_tec.py data/sources/raw/nz_tec_areas/<file>.xlsx data/sources/nz_tec_universities.csv

Each row is one provider x graduation level x age group x outcome year x field (broad, narrow or detailed NZSCED, or
all areas of study). Counts are domestic graduates (pooled graduating cohorts), randomly rounded to base 3; "S" marks a
suppressed cell (20 or fewer graduates). Earnings are medians and quartiles in NZ$.
"""
import sys

import openpyxl
import pandas as pd


def main(src, dest):
    wb = openpyxl.load_workbook(src, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    rows = ws.iter_rows(values_only=True)
    head = [str(h).strip() for h in next(rows)]
    keep = []
    for r in rows:
        if r[head.index("Provider type")] == "University":
            keep.append(r)
    df = pd.DataFrame(keep, columns=head)
    df.to_csv(dest, index=False)
    print(len(df), "university rows;", head)
    for c in ["Age group", "Outcome year", "Provider name", "Graduation level", "NZSCED level"]:
        print(" ", c, ":", df[c].value_counts().to_dict())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
