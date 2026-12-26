"""Builds assets/where.js: which country a browser's time zone belongs to, and where to draw that country.

Nothing here is about a person. The time zone a browser reports is turned into a country code in the
browser itself, so no address is ever sent anywhere, and the site stores one tally per country.

Sources, all public domain and already on this machine or in this repository:
  /usr/share/zoneinfo/zone.tab      the IANA time zone database: zone -> country code and the zone's main city
  /usr/share/zoneinfo/iso3166.tab   country code -> English name
  the Natural Earth 1:50m topology  country shapes with a centre point, as packed in plotly.js (argument 1)
  world/data/sources/fx_worldbank.csv   World Bank country names, to join the two code systems by name

Run from the repository root:  python3 scripts/build_where.py <world_50m.json>
"""
import json, re, sys, csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPO = Path(sys.argv[1] if len(sys.argv) > 1 else ".claude/work/place/geo/world_50m.json")

def dms(s):
    """zone.tab writes +DDMM+DDDMM or +DDMMSS+DDDMMSS"""
    m = re.match(r"([+-])(\d\d)(\d\d)(\d\d)?([+-])(\d\d\d)(\d\d)(\d\d)?$", s)
    la = int(m[2]) + int(m[3]) / 60 + int(m[4] or 0) / 3600
    lo = int(m[6]) + int(m[7]) / 60 + int(m[8] or 0) / 3600
    return (la if m[1] == "+" else -la), (lo if m[5] == "+" else -lo)

zone, pts = {}, {}
for line in Path("/usr/share/zoneinfo/zone.tab").read_text().splitlines():
    if line.startswith("#") or not line.strip(): continue
    cc, co, name = line.split("\t")[:3]
    zone[name] = cc
    pts.setdefault(cc, []).append(dms(co))

# browsers may also report an older name for a zone (Asia/Calcutta for Asia/Kolkata), so CLDR's own list
# of zones and the territory each belongs to is merged in, aliases included
try:
    from babel.core import get_global
    for z, cc in get_global("zone_territories").items():
        if len(cc) == 2 and cc.isalpha(): zone.setdefault(z, cc.upper())
except ImportError:
    print("babel is not installed: older zone names will not be recognised")

names = {}
for line in Path("/usr/share/zoneinfo/iso3166.tab").read_text().splitlines():
    if line.startswith("#") or not line.strip(): continue
    cc, nm = line.split("\t")[:2]
    names[cc] = nm

topo = json.loads(TOPO.read_text())
ct = {g["id"]: g.get("properties", {}).get("ct") for g in topo["objects"]["countries"]["geometries"] if g.get("properties", {}).get("ct")}

wb = {}
with open(ROOT / "world" / "data" / "sources" / "fx_worldbank.csv") as f:
    for r in csv.DictReader(f): wb[r["iso3"]] = r["country"]

def key(s):
    s = s.lower().replace("&", "and")
    s = re.sub(r"\b(the|of|republic|democratic|people's|peoples|federation|states?|islamic|kingdom|rep\.?|dem\.?)\b", " ", s)
    return re.sub(r"[^a-z]", "", s)

# the two-letter and three-letter code systems are joined by name; these are the ones a name match gets wrong
# or misses, and they are also the countries wide enough for the right centre to matter
FIX = {"US": "USA", "GB": "GBR", "RU": "RUS", "CA": "CAN", "AU": "AUS", "BR": "BRA", "CN": "CHN", "IN": "IND",
       "MX": "MEX", "ID": "IDN", "KZ": "KAZ", "AR": "ARG", "CL": "CHL", "CD": "COD", "CG": "COG", "MN": "MNG",
       "MY": "MYS", "NZ": "NZL", "PG": "PNG", "GL": "GRL", "UA": "UKR", "ES": "ESP", "PT": "PRT", "EC": "ECU",
       "KR": "KOR", "KP": "PRK", "IR": "IRN", "SY": "SYR", "VN": "VNM", "LA": "LAO", "TZ": "TZA", "VE": "VEN",
       "BO": "BOL", "MD": "MDA", "MK": "MKD", "CZ": "CZE", "SZ": "SWZ", "CI": "CIV", "CV": "CPV", "TL": "TLS",
       "BN": "BRN", "MM": "MMR", "NL": "NLD", "CH": "CHE", "DE": "DEU", "ZA": "ZAF", "AE": "ARE", "SA": "SAU",
       "EG": "EGY", "JP": "JPN", "FR": "FRA", "IT": "ITA", "PL": "POL", "SE": "SWE", "NO": "NOR", "DK": "DNK",
       "FI": "FIN", "IE": "IRL", "IS": "ISL", "AT": "AUT", "BE": "BEL", "GR": "GRC", "TR": "TUR", "IL": "ISR"}
by_name = {key(n): i3 for i3, n in wb.items()}

out, src = {}, {"shape": 0, "zone": 0}
for cc in sorted(pts):
    i3 = FIX.get(cc) or by_name.get(key(names.get(cc, "")))
    if i3 and i3 in ct:
        lon, lat = ct[i3]; src["shape"] += 1
    else:
        la = sum(p[0] for p in pts[cc]) / len(pts[cc]); lo = sum(p[1] for p in pts[cc]) / len(pts[cc])
        lat, lon = la, lo; src["zone"] += 1
    out[cc] = [round(lon * 10), round(lat * 10)]

js = ("/* Which country a browser's time zone belongs to, and where to draw that country on the visitors map.\n"
      "   Built by scripts/build_where.py from the IANA time zone database and Natural Earth, both public domain.\n"
      "   zone: time zone -> ISO 3166-1 country code. pt: country code -> [longitude, latitude] times 10.\n"
      "   The browser does the lookup: no address is sent anywhere, and the site keeps one tally per country. */\n"
      "window.WHERE = " + json.dumps({"zone": zone, "pt": out}, separators=(",", ":"), sort_keys=True) + ";\n")
(ROOT / "assets" / "where.js").write_text(js)
print(f"{len(zone)} time zones, {len(out)} countries ({src['shape']} placed by their shape, {src['zone']} by their zones), {len(js)/1024:.0f} kB")
