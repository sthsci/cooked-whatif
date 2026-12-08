"""
Cut the Statistics Canada tables down to what the Canada edition needs (data/sources/*.csv, committed).
The full downloads in data/sources/raw/ are not committed (the graduates table alone is 6.8 GB unzipped).

    python3 -I scripts/prepare_sources.py

- 37-10-0278 Postsecondary graduates, by detailed field of study, institution, and program and student characteristics:
  universities only, degree graduates of undergraduate, post-baccalaureate non-graduate (professional degrees such as
  medicine, dentistry, law and education at some universities), master's (second cycle) and doctoral (third cycle) programs,
  2022-2024, by field of study (CIP Canada 2021, two and four digits); international students and women for the
  all-field totals.
- 37-10-0277 Postsecondary enrolments (same structure): full-time and part-time enrolment per university, latest year.
- 37-10-0108 Number of full-time teaching staff at Canadian universities: latest year, per university.

All Statistics Canada data: Open Government Licence - Canada. Counts are randomly rounded to multiples of 3.
"""
import csv
import io
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
RAW = SRC / "raw"
YEARS = {"2022", "2023", "2024"}
PROGRAMS = {"Undergraduate program": "ug", "Post-baccalaureate non-graduate program": "postbac",
            "Graduate program (second cycle)": "master", "Graduate program (third cycle)": "doctor"}
DEGREE = "Degree (includes applied degree)"


def stream(zpath, member):
    z = zipfile.ZipFile(zpath)
    f = z.open(member)
    return csv.reader(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""))


def graduates():
    rd = stream(RAW / "statcan_37100278" / "37100278-eng.zip", "37100278.csv")
    head = next(rd)
    ix = {k: head.index(k) for k in ["REF_DATE", "GEO", "Field of study", "Program type", "Credential type", "Institution type",
                                     "Status of student in Canada", "Gender", "VALUE", "STATUS"]}
    out = []
    n = 0
    for r in rd:
        n += 1
        if n % 5_000_000 == 0:
            print(f"  {n / 1e6:.0f}M rows, kept {len(out)}", flush=True)
        if r[ix["REF_DATE"]] not in YEARS or r[ix["Institution type"]] != "University" or r[ix["Credential type"]] != DEGREE:
            continue
        prog = PROGRAMS.get(r[ix["Program type"]])
        if not prog:
            continue
        field, status, gender = r[ix["Field of study"]], r[ix["Status of student in Canada"]], r[ix["Gender"]]
        tot_f, tot_s, tot_g = field == "Total, field of study", status.startswith("Total"), gender == "Total, gender"
        if (tot_s and tot_g) or (tot_f and tot_g and status == "International students") or (tot_f and tot_s and gender == "Woman"):
            v = r[ix["VALUE"]]
            if v == "":
                continue
            out.append(dict(year=r[ix["REF_DATE"]], geo=r[ix["GEO"]], field=field, program=prog, status=status, gender=gender, value=v))
    print(n, "rows read;", len(out), "kept")
    with open(SRC / "statcan_graduates.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)


def enrolments():
    z = RAW / "statcan_37100277" / "37100277-eng.zip"
    if not z.exists():
        print("no enrolment table yet"); return
    rd = stream(z, "37100277.csv")
    head = next(rd)
    print(head)
    want = {"REF_DATE", "GEO", "Field of study", "Program type", "Credential type", "Institution type", "Registration status",
            "Status of student in Canada", "Gender", "VALUE"}
    ix = {k: head.index(k) for k in want if k in head}
    out, years = [], set()
    for r in rd:
        if r[ix["Institution type"]] != "University" or r[ix["Field of study"]] != "Total, field of study":
            continue
        if r[ix["Program type"]] != "Total, program type" or r[ix["Credential type"]] != "Total, credential type":
            continue
        if not r[ix["Status of student in Canada"]].startswith("Total") or r[ix["Gender"]] != "Total, gender":
            continue
        if r[ix["VALUE"]] == "":
            continue
        years.add(r[ix["REF_DATE"]])
        out.append(dict(year=r[ix["REF_DATE"]], geo=r[ix["GEO"]], registration=r[ix["Registration status"]], value=r[ix["VALUE"]]))
    print(len(out), "enrolment rows; years", sorted(years)[-3:])
    with open(SRC / "statcan_enrolments.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)


def staff():
    rd = stream(RAW / "statcan_37100108" / "37100108-eng.zip", "37100108.csv")
    head = next(rd)
    print(head)
    rows = [dict(zip(head, r)) for r in rd]
    keep = [r for r in rows if r.get("VALUE")]
    years = sorted({r["REF_DATE"] for r in keep})
    print(len(keep), "staff rows; years", years[-3:])
    last = [r for r in keep if r["REF_DATE"] in years[-2:]]
    cols = [c for c in head if c not in ("DGUID", "UOM", "UOM_ID", "SCALAR_FACTOR", "SCALAR_ID", "VECTOR", "COORDINATE", "STATUS",
                                         "SYMBOL", "TERMINATED", "DECIMALS")]
    with open(SRC / "statcan_staff.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(last)


if __name__ == "__main__":
    which = sys.argv[1:] or ["staff", "graduates", "enrolments"]
    for name in which:
        print("==", name, flush=True)
        globals()[name]()
