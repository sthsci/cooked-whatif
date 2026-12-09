"""
Malaysia's public universities (UA) in the Ministry of Higher Education's Statistik Pendidikan Tinggi 2024, chapter 2
(downloaded from mohe.gov.my as data/sources/raw/my_mohe/bab2_ua_2024.pdf, read with pdftotext -layout).

    python3 -I scripts/read_my_mohe.py data/sources/raw/my_mohe/bab2_ua_2024.pdf    # writes data/sources/my_mohe_2024.csv

For each of the 20 public universities, 2024: output (graduates) by gender at PhD (table 2.2 i), master's (2.2 ii) and
bachelor's level (2.2 iv), and enrolment by citizenship (2.3). The chapter gives graduates by field of study only for all
public universities together (table 2.6), so the field mix itself is not available per university.
"""
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
TABLES = {"phd": "2.2 (i)", "masters": "2.2 (ii)", "bachelors": "2.2 (iv)", "citizen": "2.3"}
TITLES = {"phd": "for Ph.D Level by Gender", "masters": "for Master Level by Gender", "bachelors": "for Bachelor Level by Gender",
          "citizen": "Enrolment by Citizenship and Gender"}
NEXT = {"phd": "for Master Level", "masters": "for Postgraduate Diploma Level", "bachelors": "for Diploma Level by Gender",
        "citizen": "State of Birth"}


def num(s):
    return int(s.replace(",", ""))


def rows(text, key):
    a = text.index(TITLES[key])
    b = text.index(NEXT[key], a)
    lines = text[a:b].splitlines()
    out = {}
    for i, l in enumerate(lines):
        m = re.match(r"^\s+2024\s+([\d,]+(?:\s+[\d,]+)+)\s*$", l)
        if not m:
            continue
        vals = [num(v) for v in m.group(1).split()]
        for l2 in lines[i + 1:i + 4]:
            n = re.match(r"^\s+(\d+)\s+([A-Za-z][A-Za-z]+)\s*$", l2)
            if n:
                out[n.group(2)] = vals
                break
    return out


def main():
    pdf = Path(sys.argv[1])
    text = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    t = {k: rows(text, k) for k in TITLES}
    out = []
    for ua in t["bachelors"]:
        b, m, p, c = t["bachelors"][ua], t["masters"].get(ua), t["phd"].get(ua), t["citizen"].get(ua)
        # level tables: intake L P J, enrolment L P J, output L P J; citizenship: Malaysian L P J, non-Malaysian L P J, total
        out.append(dict(ua=ua, bachelors=b[8], bachelors_women=b[7], masters=m[8] if m else 0, masters_women=m[7] if m else 0,
                        phd=p[8] if p else 0, enrolment=c[6] if c else None, enrolment_foreign=c[5] if c else None))
    df = pd.DataFrame(out)
    df.to_csv(ROOT / "data" / "sources" / "my_mohe_2024.csv", index=False)
    print(df.to_string())


if __name__ == "__main__":
    main()
