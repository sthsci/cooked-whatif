"""
Every University of Cambridge course from its two public course finders:
undergraduate (undergraduate.study.cam.ac.uk/courses) and postgraduate (postgraduate.study.cam.ac.uk/courses,
all pages, plus the department directory for department names).

    python3 scripts/fetch_cambridge.py      # writes cambridge/data/sources/cambridge_courses.csv
"""
import csv
import html
import re
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "cambridge" / "data" / "sources"
UA = "cooked-whatif/1.0 (static research site; github.com/sthsci/cooked-whatif)"
UG = "https://www.undergraduate.study.cam.ac.uk"
PG = "https://www.postgraduate.study.cam.ac.uk"
EXTRA_DEPTS = {"blsi": "Sainsbury Laboratory", "easp": "Scott Polar Research Institute"}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    time.sleep(1)
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")


def clean(x):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()


def pages(base):
    first = get(base)
    last = max([int(n) for n in re.findall(r"\?page=(\d+)", first)] or [0])
    return [first] + [get(f"{base}?page={i}") for i in range(1, last + 1)]


def main():
    rows = []
    # undergraduate: one link per course, title "Name, BA (Hons) and MEng"
    s = get(UG + "/courses")
    seen = set()
    for href, t in re.findall(r'<a[^>]+href="(/courses/[^"#?]+)"[^>]*>(.*?)</a>', s, re.S):
        t = clean(t)
        if "," not in t or href in seen:  # skips "Choosing a course" and other guide pages
            continue
        seen.add(href)
        title, award = t.rsplit(",", 1)
        rows.append(dict(id="ug-" + href.rsplit("/", 1)[1], title=title.strip(), award=award.strip(), qualification="Undergraduate",
                         mode="Taught", length="", dept="", dept_code="", url=UG + href))
    # postgraduate: a table, 20 courses a page
    depts = dict(EXTRA_DEPTS)
    for page in pages(PG + "/courses/departments"):
        for code, name in re.findall(r'href="/courses/departments/([a-z0-9]+)"[^>]*>(.*?)</a>', page):
            depts.setdefault(code, clean(name))
    for page in pages(PG + "/courses"):
        for tr in re.findall(r"<tr>(.*?)</tr>", page, re.S):
            m = re.search(r'href="/courses/directory/([a-z0-9]+)"[^>]*>(.*?)</a>(.*?)</td>\s*<td[^>]*qualification-type[^>]*>(.*?)</td>'
                          r'\s*<td[^>]*study-mode[^>]*>(.*?)</td>\s*<td[^>]*course-length[^>]*>(.*?)</td>', tr, re.S)
            if not m:
                continue
            code, title, rest, qtype, mode, length = m.groups()
            rest = re.sub(r'<span class="funded-programme">.*?</span>', "", rest, flags=re.S)
            award = re.sub(r"^-\s*(Not yet open|Closed this cycle)\s*", "", clean(rest))
            rows.append(dict(id="pg-" + code, title=clean(title), award=award, qualification=clean(qtype), mode=clean(mode),
                             length="; ".join(clean(x) for x in re.findall(r"<li>(.*?)</li>", length)),
                             dept=depts.get(code[:4], ""), dept_code=code[:4], url=f"{PG}/courses/directory/{code}"))
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "cambridge_courses.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "courses;", sum(r["id"].startswith("ug-") for r in rows), "undergraduate")


if __name__ == "__main__":
    main()
