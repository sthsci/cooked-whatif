"""
Load the ETER downloads (data/sources/eter/<year>_<country>.json) into one record per institution.

2022 is the base year (the latest with every EU country); a value missing in 2022 is taken from 2023, then 2021.
ETER marks missing values with a code ("m" missing, "a" not applicable, "x" included elsewhere, ...) instead of "v".
"""
import glob
import json
import os
from pathlib import Path

TOP = Path(__file__).resolve().parent.parent.parent
MORE = os.environ.get("ETER_SET") == "europe"   # Norway, Serbia, Kosovo and Montenegro, for the Europe page (europe/scripts/build_eter.sh)
ROOT = TOP / "europe" / "eter" if MORE else TOP / "eu"
SRC = ROOT / "data" / "sources"
BASE, FALLBACK = 2022, (2023, 2021)

COUNTRY = {"AT": "Austria", "BE": "Belgium", "BG": "Bulgaria", "CY": "Cyprus", "CZ": "Czechia", "DE": "Germany",
           "DK": "Denmark", "EE": "Estonia", "ES": "Spain", "FI": "Finland", "FR": "France", "GR": "Greece",
           "HR": "Croatia", "HU": "Hungary", "IE": "Ireland", "IT": "Italy", "LT": "Lithuania", "LU": "Luxembourg",
           "LV": "Latvia", "MT": "Malta", "NL": "Netherlands", "PL": "Poland", "PT": "Portugal", "RO": "Romania",
           "SE": "Sweden", "SI": "Slovenia", "SK": "Slovakia",
           "CH": "Switzerland"}   # on this page, though outside the ETER download
# Wikipedia editions read for fame: English plus each country's official languages
LANGS = {"AT": ["de"], "BE": ["nl", "fr"], "BG": ["bg"], "CY": ["el"], "CZ": ["cs"], "DE": ["de"], "DK": ["da"],
         "EE": ["et"], "ES": ["es", "ca"], "FI": ["fi"], "FR": ["fr"], "GR": ["el"], "HR": ["hr"], "HU": ["hu"],
         "IE": [], "IT": ["it"], "LT": ["lt"], "LU": ["fr", "de"], "LV": ["lv"], "MT": ["mt"], "NL": ["nl"],
         "PL": ["pl"], "PT": ["pt"], "RO": ["ro"], "SE": ["sv"], "SI": ["sl"], "SK": ["sk"],
         "CH": ["de", "fr", "it"]}   # Switzerland is on this page too, though ETER was downloaded for the EU-27
if MORE:
    COUNTRY = {"NO": "Norway", "RS": "Serbia", "XK": "Kosovo", "ME": "Montenegro"}
    LANGS = {"NO": ["no"], "RS": ["sr"], "XK": ["sq"], "ME": ["sr", "sh"]}


def _year(y):
    out = {}
    for p in sorted(glob.glob(str(SRC / "eter" / f"{y}_*.json"))):
        for r in json.load(open(p, encoding="utf-8")):
            vals = {k: v["v"] for k, v in r.items() if isinstance(v, dict) and "v" in v and v["v"] is not None}
            if "BAS.ETERID" in vals:
                out[vals["BAS.ETERID"]] = vals
    return out


def load():
    """{ETER ID: {field: value}} for every EU-27 institution in the base year, gaps filled from other years."""
    base = _year(BASE)
    for y in FALLBACK:
        other = _year(y)
        for k, rec in base.items():
            for f, v in other.get(k, {}).items():
                rec.setdefault(f, v)
    return base


def num(rec, key):
    v = rec.get(key)
    return float(v) if isinstance(v, (int, float)) else None


def ror(rec):
    r = rec.get("BAS.RORID")
    return r.rstrip("/").rsplit("/", 1)[-1] if isinstance(r, str) and "ror.org" in r else None
