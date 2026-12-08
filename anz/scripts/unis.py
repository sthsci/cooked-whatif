"""
The universities of the Australia and New Zealand edition, with their identifiers.

Australia: every provider in TEQSA's National Register (data.gov.au, CC BY 2.5 AU) in the category "Australian
University", linked to Wikidata by official website. Adelaide University (registered 2026, from the merger of the
University of Adelaide and the University of South Australia) has no graduates yet, so its two predecessors, which
the 2025 graduate data still reports separately, stand in for it.
New Zealand: its eight universities, by Wikidata item.
"""
import re
import urllib.parse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
STATES = {"NSW": "New South Wales", "VIC": "Victoria", "QLD": "Queensland", "SA": "South Australia", "WA": "Western Australia",
          "TAS": "Tasmania", "NT": "Northern Territory", "ACT": "Australian Capital Territory"}
# TEQSA provider -> Wikidata item, where the website match fails or picks the wrong item
WD_FIX = {"PRV12140": "Q598841", "PRV12105": "Q15574", "PRV12107": "Q15576", "PRV12010": "Q4824013"}
SKIP = {"PRV14404"}  # Adelaide University: see above
NZ = {"Q492467": "Auckland", "Q758659": "Auckland", "Q606140": "Hamilton", "Q1134606": "Palmerston North",
      "Q1150437": "Wellington", "Q432475": "Christchurch", "Q1048626": "Lincoln", "Q1201513": "Dunedin"}
GO8 = {"PRV12002", "PRV12150", "PRV12057", "PRV12055", "PRV12080", "PRV12140", "PRV12169", "PRV12105"}


def domain(url):
    host = urllib.parse.urlparse(url if "//" in url else "https://" + url).netloc.lower()
    return re.sub(r"^www\d?\.", "", host.split(":")[0])


def load():
    """One row per university: id, name (TEQSA or Wikidata), country, state, city, wikidata, ror, website, go8."""
    teqsa = pd.read_csv(SRC / "raw" / "teqsa" / "providers.csv", encoding="utf-8-sig", dtype=str)
    teqsa = teqsa[(teqsa.Category == "Australian University") & ~teqsa.ProviderID.isin(SKIP)]
    wd = pd.read_csv(SRC / "wikidata.csv", dtype=str).fillna("")
    by_q = wd.set_index("wikidata")
    by_dom = {}
    for r in wd.itertuples():
        for d in r.domains.split():
            by_dom.setdefault(d, r.wikidata)
    rows = []
    for t in teqsa.itertuples():
        q = WD_FIX.get(t.ProviderID) or by_dom.get(domain(str(t.Website).strip()), "")
        m = re.search(r"\b(NSW|VIC|QLD|SA|WA|TAS|NT|ACT)\b\s*\d{4}\s*$", str(t.Address).strip())
        city = re.sub(r"\s+(NSW|VIC|QLD|SA|WA|TAS|NT|ACT)\s*\d{4}\s*$", "", str(t.Address).strip()).rsplit(",", 1)[-1].strip().title()
        rows.append(dict(id=t.ProviderID, teqsa_name=re.sub(r"\s*\(formerly.*$|\s+(Limited|Ltd)$", "", t.ProviderName).strip(),
                         country="Australia", state=m.group(1) if m else "", city=city, wikidata=q,
                         website=str(t.Website).strip(), go8=t.ProviderID in GO8))
    for q, city in NZ.items():
        rows.append(dict(id="NZ-" + q, teqsa_name="", country="New Zealand", state="NZ", city=city, wikidata=q, website="", go8=False))
    u = pd.DataFrame(rows)
    u["name"] = [by_q.enwiki.get(q) or by_q.label.get(q) or n for q, n in zip(u.wikidata, u.teqsa_name)]
    u["ror"] = u.wikidata.map(by_q.ror).fillna("")
    return u


if __name__ == "__main__":
    u = load()
    print(u[["id", "name", "state", "city", "wikidata", "ror"]].to_string())
    print(len(u), "universities;", (u.ror == "").sum(), "without ROR")
