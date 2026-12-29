"""
Leiden Ranking Open Edition 2026: every university's papers 2021-2024 (fractional counting) in each of Leiden's five
main fields, worldwide.

    python3 -I scripts/leiden_fields.py --fetch     # data/sources/raw/leiden_fields/f0..f5.html (six POSTs)
    python3 -I scripts/leiden_fields.py             # data/sources/leiden_fields_2026.csv

Leiden's field ids: 0 all sciences, 1 social sciences and humanities, 2 biomedical and health sciences,
3 physical sciences and engineering, 4 life and earth sciences, 5 mathematics and computer science.
Output: leiden_id, name, country (ISO code), ror (from Leiden's university registry), p, p_top10, pp_top10 (all
sciences) and p_ssh, p_bmh, p_pse, p_les, p_mcs. CWTS Leiden Ranking Open Edition data are CC0.
"""
import html
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "sources" / "raw" / "leiden_fields"
URL = "https://open.leidenranking.com/Ranking2026/Ranking2026ListResult"
UA = "cooked-whatif-site/1.0"
FIELDS = {0: "all", 1: "ssh", 2: "bmh", 3: "pse", 4: "les", 5: "mcs"}
FORM = dict(continent_code="", country_code="", performance_dimension=0, ranking_indicator=3, fractional_counting="true",
            core_pubs_only="true", number_of_publications=0, period_id=16, period_text="2021–2024", order_by="p")


def fetch():
    RAW.mkdir(parents=True, exist_ok=True)
    for f in FIELDS:
        form = dict(FORM, field_id=f)
        cmd = ["curl", "-s", "-m", "180", "--compressed", "-A", UA, "-X", "POST"] + \
              [a for k, v in form.items() for a in ("--data-urlencode", f"{k}={v}")] + [URL, "-o", str(RAW / f"f{f}.html")]
        subprocess.run(cmd, check=True)


def parse(raw):
    out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", raw, re.S):
        m = re.search(r"/university/(\d+)", tr)
        if not m:
            continue
        tds = [html.unescape(re.sub(r"<[^>]+>", "", t)).strip() for t in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        # the tooltip holds the full name; Leiden does not escape quotes inside it ("YPTK", "Luigi Vanvitelli"), so
        # read up to the style attribute that follows
        full = html.unescape(re.search(r'<span data-tooltip="(.+?)" style=', tr).group(1))
        flag = re.search(r"/flags/([A-Z]{2})\.png", tr)
        num = lambda s: float(s.replace(",", "").rstrip("%")) if s and s not in ("-", "") else None
        out.append(dict(leiden_id=m.group(1), name=full, country=flag.group(1) if flag else "", p=num(tds[2]), p_top10=num(tds[3]),
                        pp_top10=num(tds[4])))
    return pd.DataFrame(out).drop_duplicates("leiden_id")


def main():
    if "--fetch" in sys.argv:
        fetch()
    base = parse((RAW / "f0.html").read_text())
    for f, key in FIELDS.items():
        if f == 0:
            continue
        d = parse((RAW / f"f{f}.html").read_text()).set_index("leiden_id").p
        base[f"p_{key}"] = base.leiden_id.map(d).fillna(0.0)
    reg = pd.read_excel(ROOT.parent / "eu" / "data" / "sources" / "leiden_open_2026_universities.xlsx")
    names = reg.drop_duplicates("University").set_index("University")["ROR ID"]
    base["ror"] = base.name.map(names)
    # Leiden's list names one university differently from its registry: Capital University - Egypt (formerly Helwan)
    base.loc[base.leiden_id == "18556", "ror"] = "00h55v928"
    # and gives no ROR id for two Ukrainian ones that have one
    for name, ror in {'National University "Kyiv Aviation Institute"': "01f74x078", "National University Zaporizhzhia Polytechnic": "03aph1990"}.items():
        base.loc[base.name == name, "ror"] = ror
    base["ror"] = base.ror.astype(str).str.replace("https://ror.org/", "", regex=False).replace("nan", "")
    base.to_csv(ROOT / "data" / "sources" / "leiden_fields_2026.csv", index=False)
    s = base[[f"p_{k}" for k in list(FIELDS.values())[1:]]].sum(axis=1)
    print(f"{len(base)} universities, {int((base.ror != '').sum())} with ROR; field papers / all papers: median {float((s / base.p).median()):.3f}")


if __name__ == "__main__":
    main()
