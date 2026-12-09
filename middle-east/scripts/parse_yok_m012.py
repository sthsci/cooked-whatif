"""Flatten YÖK yearbook table 12 (2023-2024 associate + bachelor graduates by university and academic unit).

Reads data/sources/raw/tr_yearbook_m012/2025_M012.xls (downloaded by hand by the user from istatistik.yok.gov.tr)
and writes data/sources/tr_yok_m012_units.csv: one row per academic unit with its university, type, province and
graduates by sex. University rows are the ones that carry a type (DEVLET/VAKIF); the unit rows follow them.
"""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parents[1]
SRC = HERE / "data/sources/raw/tr_yearbook_m012/2025_M012.xls"
OUT = HERE / "data/sources/tr_yok_m012_units.csv"


def split(name):
    tr, _, en = str(name).partition(" | ") if " | " in str(name) else str(name).partition("\n")
    return " ".join(tr.split()), " ".join(en.split())


def num(v):
    return 0 if pd.isna(v) else int(v)


def main():
    df = pd.read_excel(SRC, header=None)
    rows, uni = [], None
    for _, r in df.iloc[3:].iterrows():
        name = r[0]
        if pd.isna(name) or str(name).startswith(("Resmi", "*")):
            continue
        tr, en = split(name)
        if pd.notna(r[1]):
            uni = dict(university=tr, university_en=en, type=str(r[1]).strip(), province=str(r[2]).strip(),
                       uni_m=num(r[3]), uni_f=num(r[4]), uni_t=num(r[5]))
            continue
        closed = "**" in tr
        rows.append({**uni, "unit": tr.replace("*", "").strip(), "unit_en": en, "closed": closed,
                     "m": num(r[3]), "f": num(r[4]), "t": num(r[5])})
    out = pd.DataFrame(rows)
    chk = out.groupby("university").agg(t=("t", "sum"), uni_t=("uni_t", "first"))
    bad = chk[chk.t != chk.uni_t]
    print(f"{out.university.nunique()} universities, {len(out)} units, {out.t.sum()} graduates; "
          f"{len(bad)} universities whose units do not sum to the total")
    if len(bad):
        print(bad.head(10))
    out.to_csv(OUT, index=False)


if __name__ == "__main__":
    main()
