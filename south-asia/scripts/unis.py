"""
The universities of the South and Southeast Asia edition: every university in these countries in the CWTS Leiden
Ranking Open Edition 2026 (its list of universities, with ROR IDs, is CC0).

    python3 -I scripts/unis.py            # prints the list; writes data/sources/rors.txt
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
REGISTRY = ROOT.parent / "eu" / "data" / "sources" / "leiden_open_2026_universities.xlsx"
# Leiden's country name -> (ISO code, sub-region)
COUNTRIES = {
    "India": ("IN", "South Asia"), "Pakistan": ("PK", "South Asia"), "Bangladesh": ("BD", "South Asia"),
    "Sri Lanka": ("LK", "South Asia"), "Nepal": ("NP", "South Asia"),
    "Singapore": ("SG", "Southeast Asia"), "Malaysia": ("MY", "Southeast Asia"), "Indonesia": ("ID", "Southeast Asia"),
    "Thailand": ("TH", "Southeast Asia"), "Vietnam": ("VN", "Southeast Asia"), "Philippines": ("PH", "Southeast Asia"),
    "Brunei": ("BN", "Southeast Asia"), "Cambodia": ("KH", "Southeast Asia"),
}
# map colours: at most six groups
REGION = {"IN": "IN", "PK": "PK", "BD": "SAO", "LK": "SAO", "NP": "SAO", "SG": "SGMY", "MY": "SGMY", "BN": "SGMY",
          "ID": "ID", "TH": "SEO", "VN": "SEO", "PH": "SEO", "KH": "SEO"}
REGION_NAME = {"IN": "India", "PK": "Pakistan", "SAO": "Bangladesh, Sri Lanka and Nepal", "SGMY": "Singapore, Malaysia and Brunei",
               "ID": "Indonesia", "SEO": "Thailand, Vietnam, the Philippines and Cambodia"}


# the Leiden registry's country is wrong for a few universities (checked against Wikidata and the university's site)
COUNTRY_FIX = {"00j65mz88": "Indonesia"}  # Universitas Amikom Yogyakarta, listed under India


def load():
    r = pd.read_excel(REGISTRY)
    r["Country"] = [COUNTRY_FIX.get(k, c) for k, c in zip(r["ROR ID"], r.Country)]
    r = r[r.Country.isin(COUNTRIES)].rename(columns={"University": "leiden_name", "ROR ID": "ror", "Country": "country"})
    r["cc"] = r.country.map(lambda c: COUNTRIES[c][0])
    r["subregion"] = r.country.map(lambda c: COUNTRIES[c][1])
    r["region"] = r.cc.map(REGION)
    r["id"] = "sa-" + r.ror
    return r.drop_duplicates("ror").sort_values(["cc", "leiden_name"]).reset_index(drop=True)


if __name__ == "__main__":
    u = load()
    (SRC / "rors.txt").write_text("\n".join(u.ror) + "\n")
    print(len(u), u.country.value_counts().to_dict())
