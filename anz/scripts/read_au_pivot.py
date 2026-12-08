"""
Read the record-level data behind the Department of Education's "Award course completions pivot table 2025"
(Higher Education Statistics, CC BY 4.0) from the pivot cache inside the workbook, and write the 2025 rows as a
flat CSV, summed over the columns kept.

    python3 -I scripts/read_au_pivot.py "data/sources/raw/au_pivot/<file>.xlsx" data/sources/au_completions_2025.csv

The Department perturbs the counts slightly to protect confidentiality, so they do not match its published tables
exactly. Field of education is the broad (2-digit) ASCED field; a combined course has a primary and a secondary field.
"""
import sys
import zipfile

import pandas as pd
from defusedxml.ElementTree import fromstring, iterparse

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
KEEP = ["Year", "State", "Institution", "Citizenship", "Broad Course Level", "Detailed Course Level",
        "Broad Field of Education Primary", "Broad Field of Education Secondary", "Gender"]


def main(src, dest):
    z = zipfile.ZipFile(src)
    root = fromstring(z.read("xl/pivotCache/pivotCacheDefinition1.xml"))
    fields = []
    for cf in root.iter(NS + "cacheField"):
        si = cf.find(NS + "sharedItems")
        items = [c.get("v") for c in si] if si is not None else []
        fields.append((cf.get("name"), items))
    names = [f[0] for f in fields]
    print("fields:", names)
    value_col = [n for n in names if n not in KEEP and "omplet" in n]
    rows = []
    with z.open("xl/pivotCache/pivotCacheRecords1.xml") as fh:
        for _, el in iterparse(fh):
            if el.tag != NS + "r":
                continue
            vals = []
            for i, c in enumerate(el):
                tag = c.tag[len(NS):]
                if tag == "x":
                    vals.append(fields[i][1][int(c.get("v"))])
                else:
                    vals.append(c.get("v"))
            rows.append(vals)
            el.clear()
    df = pd.DataFrame(rows, columns=names)
    print(len(df), "records; years", sorted(df.Year.unique()))
    df = df[df.Year.astype(str).str.startswith("2025")]
    val = value_col[0] if value_col else names[-1]
    df[val] = pd.to_numeric(df[val], errors="coerce").fillna(0)
    keep = [k for k in KEEP if k in df.columns and k != "Year"]
    out = df.groupby(keep, dropna=False)[val].sum().reset_index().rename(columns={val: "completions"})
    out = out[out.completions != 0]
    out.to_csv(dest, index=False)
    print(len(out), "2025 rows written; total completions", int(out.completions.sum()))
    for k in keep:
        if k not in ("Institution",):
            print(" ", k, ":", out.groupby(k).completions.sum().round().to_dict())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
