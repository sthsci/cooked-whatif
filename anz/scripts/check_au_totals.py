"""Check the pivot-table extract against the Department's published totals (Section 14, table 14.8, 2025).

Usage:  python3 -I scripts/check_au_totals.py <path to 2025_Section14_Award_Course_Completions.xlsx>

The pivot table's counts are perturbed for privacy, so small differences are expected.
"""
import re
import sys
from pathlib import Path

import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def key(s):
    return re.sub(r"[^a-z]", "", re.sub(r"\(.*?\)", "", str(s).lower()))


def main(path):
    ws = openpyxl.load_workbook(path, read_only=True, data_only=True)["14.8"]
    pub, col = {}, None
    for r in ws.iter_rows(values_only=True):
        if col is None:
            if "Institution" in r and 2025 in r:
                inst, col = r.index("Institution"), r.index(2025)
            continue
        if r[inst] and isinstance(r[col], (int, float)) and "Total" not in str(r[inst]):
            pub[key(r[inst])] = pub.get(key(r[inst]), 0) + r[col]
    pv = pd.read_csv(ROOT / "data" / "sources" / "au_completions_2025.csv")
    got = pv.groupby("Institution").completions.sum()
    rows = [(n, v, pub.get(key(n))) for n, v in got.items() if not n.startswith("Non-University")]
    df = pd.DataFrame(rows, columns=["institution", "pivot_table", "section14"]).dropna()
    df["diff_pct"] = (100 * (df["pivot_table"] / df["section14"] - 1)).round(2)
    print(df.sort_values("diff_pct").to_string(index=False))
    print(f"{len(df)} of {len(rows)} universities matched; largest difference {df.diff_pct.abs().max():.2f}%; "
          f"totals {df["pivot_table"].sum():,.0f} (pivot) vs {df["section14"].sum():,.0f} (Section 14)")


if __name__ == "__main__":
    main(sys.argv[1])
