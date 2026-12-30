"""
The eight regions of the site, and which tables of universities each one is made of.

A university's id keeps the prefix of the table it came from (uk:10007788, us:110635, ca:ca001, eu:CH0008, me:EG-…), so that
links and saved files stay valid; its region follows from the id here. assets/nav.js has the same rule as SiteNav.regionOf.
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# key: (name, name inside a sentence, folder of its page)
REGIONS = {
    "eu": ("Europe", "Europe", "europe"),
    "na": ("North America", "North America", "north-america"),
    "anz": ("Australia & New Zealand", "Australia and New Zealand", "anz"),
    "ea": ("East Asia", "East Asia", "east-asia"),
    "sa": ("South & Southeast Asia", "South and Southeast Asia", "south-asia"),
    "me": ("Middle East", "the Middle East", "middle-east"),
    "af": ("Africa", "Africa", "africa"),
    "sam": ("South America", "South America", "south-america"),
}
# (prefix of the ids, folder of the table), in the order of world.csv. europe/eter and the leiden folders are the
# countries added on 29 December 2026.
TABLES = [
    ("uk", "universities"), ("eu", "eu"), ("eu", "europe/eter"), ("eu", "europe/leiden"),
    ("us", "us"), ("ca", "canada"), ("na", "north-america/leiden"),
    ("anz", "anz"), ("ea", "east-asia"), ("sa", "south-asia"), ("me", "middle-east"), ("af", "africa/leiden"),
    ("sam", "south-america/leiden"),
]
OF_PREFIX = {"uk": "eu", "us": "na", "ca": "na"}


def region_of(uid):
    """'us:110635' -> 'na'. Egypt is in the Middle East's table of sources and in the region Africa."""
    prefix = uid.split(":")[0]
    return "af" if uid.startswith("me:EG-") else OF_PREFIX.get(prefix, prefix)


# which region a country is in, for people and organisations known only by a country code (careers/, research/)
COUNTRIES = {
    "eu": "AD AL AM AT AZ BA BE BG BY CH CY CZ DE DK EE ES FI FO FR GB GE GI GR HR HU IE IS IT LI LT LU LV MC MD ME MK MT NL NO PL PT RO RS RU SE SI SK SM UA VA XK",
    "na": "AG BB BS BZ CA CR CU DM DO GD GT HN HT JM KN LC MX NI PA SV TT US", "anz": "AU NZ", "ea": "CN HK JP KP KR MN MO TW",
    "sa": "AF BD BN BT ID IN KH LA LK MM MV MY NP PH PK SG TH TL VN", "me": "AE BH IL IQ IR JO KW LB OM PS QA SA SY TR YE",
    "af": "AO BF BI BJ BW CD CF CG CI CM CV DJ DZ EG ER ET GA GH GM GN GQ GW KE KM LR LS LY MA MG ML MR MU MW MZ NA NE NG RW SC SD SL SN SO SS ST SZ TD TG TN TZ UG ZA ZM ZW",
    "sam": "AR BO BR CL CO EC GF GY PE PY SR UY VE",
}
OF_COUNTRY = {c: k for k, v in COUNTRIES.items() for c in v.split()}


def region_of_country(cc):
    """'CH' -> 'eu'; 'other' for what no region covers: Central Asia and the Pacific."""
    return OF_COUNTRY.get((cc or "").upper(), "other")


def region_of_student(cc):
    """The student pages have one region more, Latin America south of Mexico ('la'). Kazakhstan, the one country of Central Asia
    there, is counted with Europe, whose higher education area it belongs to."""
    return "eu" if cc == "KZ" else "la" if cc in ("AR", "BR", "CL", "CO", "CR", "CU", "EC", "PE", "UY", "VE") else region_of_country(cc)


def load(path, name):
    """A script of another folder, as a module."""
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
