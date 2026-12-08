"""Pull the eight universities' 2025 completions out of the Education Counts
workbook "Students gaining qualifications from tertiary education providers
2016-2025" (tables COM.21, COM.24 and COM.25).

Usage:  python3 -I scripts/read_nz_com.py <path to the .xlsx>

Writes data/sources/nz_com_universities_2025.csv in long form:
    table, provider, key, level, completions
where key is Domestic/International/Total (COM.21), a gender (COM.24) or a
broad NZSCED field (COM.25). Counts in the source are rounded to base 5.
"""
import csv
import os
import sys

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "sources", "nz_com_universities_2025.csv")
TABLES = ["COM.21", "COM.24", "COM.25"]


def main(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    out = []
    for t in TABLES:
        ws = wb[t]
        header, sub, prov, k0 = None, None, None, 0
        for r in ws.iter_rows(values_only=True):
            if header is None:
                if r and "Subsector" in r:
                    k0 = r.index("Subsector")
                    header = [" ".join(str(c).split()) if c else "" for c in r[k0:]]
                continue
            r = r[k0:]
            if r[0]:
                sub = r[0]
            if sub != "Universities":
                if sub and sub != "Universities" and prov is not None:
                    break
                continue
            if r[1]:
                prov = str(r[1]).strip()
            key = r[2]
            if key is None or prov in (None, "Total"):
                continue
            for j in range(3, len(header)):
                if header[j] and r[j] is not None:
                    out.append([t, prov, str(key).strip(), header[j], r[j]])
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["table", "provider", "key", "level", "completions"])
        w.writerows(out)
    provs = sorted({o[1] for o in out})
    print(len(out), "rows;", len(provs), "providers:", provs)


if __name__ == "__main__":
    main(sys.argv[1])
