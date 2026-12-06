"""
University of Oxford course list, from the two public listings:

  undergraduate  www.ox.ac.uk/admissions/undergraduate/courses/undergraduate-course-listing-a-z   (one page)
  graduate       www.ox.ac.uk/admissions/graduate/courses/find-your-course                         (412 courses)

ox.ac.uk sits behind a bot check that turns away scripted clients, so the lists were read in an ordinary browser on
6 December 2026. The graduate finder fills its results from the site's own listing endpoint
(/api/listing/3405, 12 courses a request); it was read once per department (55 departments, so every course comes
with its department or departments) at one request every 8 seconds. The result is saved, unchanged, as
oxford/data/sources/oxford_listing_export.tsv with one line per course:

  UG <tab> slug <tab> title
  PG <tab> slug or full URL <tab> title <tab> status tags <tab> departments ("; ") <tab> course types

Foundation years are left out, as Cambridge's pre-degree courses are. This script turns the export into
oxford/data/sources/oxford_courses.csv for scripts/programmes.py.

    python3 scripts/oxford_courses.py
"""
import csv
import re
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "oxford" / "data" / "sources"
UG = "https://www.ox.ac.uk/admissions/undergraduate/courses/course-listing/"
PG = "https://www.ox.ac.uk/admissions/graduate/courses/"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def main():
    rows, seen = [], {}
    for line in (SRC / "oxford_listing_export.tsv").read_text(encoding="utf-8").splitlines():
        f = line.split("\t")
        stage, ref, title = f[0], f[1], f[2].strip()
        if stage == "UG":
            url, tags, dept, ctype = UG + ref, "", "", ""
        else:
            tags, dept, ctype = (f + ["", "", ""])[3:6]
            if ref.startswith("http"):
                u = urlsplit(ref)
                url = urlunsplit((u.scheme, u.netloc, u.path, "", ""))  # drop tracking parameters
            else:
                url = PG + ref
        modes = sorted({m.split(":")[0].strip() for m in tags.split(",") if ":" in m})
        pid = slug(title)
        n = seen.get(pid, 0)
        seen[pid] = n + 1
        if n:
            pid += f"-{n + 1}"
        rows.append(dict(id=pid, stage=stage, title=title, award="", course_type=ctype, mode="; ".join(modes), dept=dept, url=url))
    with open(SRC / "oxford_courses.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "courses;", sum(r["stage"] == "UG" for r in rows), "undergraduate")


if __name__ == "__main__":
    main()
