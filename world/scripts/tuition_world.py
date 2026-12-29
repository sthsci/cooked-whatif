"""
Merge the regional tuition files and convert every fee to US dollars at purchasing power parity.

    python3 -I scripts/tuition_world.py        # data/sources/tuition/*.csv -> data/tuition.csv

Each regional file (data/sources/tuition/<region>.csv; format and sources in data/sources/tuition/README.md) gives the
annual tuition and compulsory fees a domestic, full-time, first-degree student pays, in local currency, with its year,
its basis (institution / regulated / country) and its source.

Conversion: to the country's national currency at the World Bank official exchange rate (only when a fee is quoted in
another currency), then to international dollars with the World Bank PPP conversion factor for household final
consumption (PA.NUS.PRVT.PP), for the first calendar year of the fee's academic year, clamped to 2020-2025 (the
latest; a country missing a year falls back to 2025, then 2024). Fees for 2026/27 therefore use 2025 factors, which
overstates them in countries with high inflation (Turkey, Iran). Taiwan is not in the World Bank's data: its factor is the ADB's ICP 2021 GDP-level PPP relative to
Hong Kong (NT$2.45 = HK$1; icp.adb.org, "2021 ICP Economy results: Taipei,China") times Hong Kong's 2021 household PPP.
A fee of zero is zero everywhere; a non-zero fee with no factor (Syria, Yemen, Eswatini, Liechtenstein, Monaco) is left out. Two universities charge
part of the fee in a second currency (EXTRA); it is added after conversion to the national currency.
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / "tuition"
REGIONS = ["us", "uk", "eu", "eu_new", "ca_anz", "mx", "ea", "sa", "me", "af"]
EURO = ["Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Estonia", "Finland", "France", "Germany", "Greece", "Ireland",
        "Italy", "Latvia", "Lithuania", "Luxembourg", "Malta", "Netherlands", "Portugal", "Slovakia", "Slovenia", "Spain"]
COUNTRY = {  # name in world.csv: (ISO3, the currency of the World Bank's PPP factor)
    **{c: (None, "EUR") for c in EURO},
    "Australia": ("AUS", "AUD"), "Bahrain": ("BHR", "BHD"), "Bangladesh": ("BGD", "BDT"), "Brunei": ("BRN", "BND"),
    "Cambodia": ("KHM", "KHR"), "Canada": ("CAN", "CAD"), "China": ("CHN", "CNY"), "Czechia": ("CZE", "CZK"),
    "Denmark": ("DNK", "DKK"), "Egypt": ("EGY", "EGP"), "Hong Kong": ("HKG", "HKD"), "Hungary": ("HUN", "HUF"),
    "India": ("IND", "INR"), "Indonesia": ("IDN", "IDR"), "Iran": ("IRN", "IRR"), "Iraq": ("IRQ", "IQD"),
    "Israel": ("ISR", "ILS"), "Jordan": ("JOR", "JOD"), "Kuwait": ("KWT", "KWD"), "Lebanon": ("LBN", "LBP"),
    "Macau": ("MAC", "MOP"), "Malaysia": ("MYS", "MYR"), "Nepal": ("NPL", "NPR"), "New Zealand": ("NZL", "NZD"),
    "Oman": ("OMN", "OMR"), "Pakistan": ("PAK", "PKR"), "Palestine": ("PSE", "USD"), "Philippines": ("PHL", "PHP"),
    "Poland": ("POL", "PLN"), "Qatar": ("QAT", "QAR"), "Romania": ("ROU", "RON"), "Saudi Arabia": ("SAU", "SAR"),
    "Singapore": ("SGP", "SGD"), "South Korea": ("KOR", "KRW"), "Sri Lanka": ("LKA", "LKR"), "Sweden": ("SWE", "SEK"),
    "Syria": ("SYR", "SYP"), "Taiwan": ("TWN", "TWD"), "Thailand": ("THA", "THB"), "Turkey": ("TUR", "TRY"),
    "United Arab Emirates": ("ARE", "AED"), "United Kingdom": ("GBR", "GBP"), "United States": ("USA", "USD"),
    "Vietnam": ("VNM", "VND"), "Yemen": ("YEM", "YER"),
    "Albania": ("ALB", "ALL"), "Andorra": ("AND", "EUR"), "Armenia": ("ARM", "AMD"), "Azerbaijan": ("AZE", "AZN"), "Belarus": ("BLR", "BYN"),
    "Bosnia and Herzegovina": ("BIH", "BAM"), "Georgia": ("GEO", "GEL"), "Iceland": ("ISL", "ISK"), "Kosovo": ("XKX", "EUR"), "Liechtenstein": ("LIE", "CHF"),
    "Moldova": ("MDA", "MDL"), "Monaco": ("MCO", "EUR"), "Montenegro": ("MNE", "EUR"), "North Macedonia": ("MKD", "MKD"), "Norway": ("NOR", "NOK"),
    "Russia": ("RUS", "RUB"), "San Marino": ("SMR", "EUR"), "Serbia": ("SRB", "RSD"), "Switzerland": ("CHE", "CHF"), "Ukraine": ("UKR", "UAH"),
    "Mexico": ("MEX", "MXN"), "Algeria": ("DZA", "DZD"), "Botswana": ("BWA", "BWP"), "Cameroon": ("CMR", "XAF"), "Eswatini": ("SWZ", "SZL"), "Ethiopia": ("ETH", "ETB"),
    "Ghana": ("GHA", "GHS"), "Kenya": ("KEN", "KES"), "Libya": ("LBY", "LYD"), "Malawi": ("MWI", "MWK"), "Mauritius": ("MUS", "MUR"), "Morocco": ("MAR", "MAD"),
    "Namibia": ("NAM", "NAD"), "Nigeria": ("NGA", "NGN"), "Rwanda": ("RWA", "RWF"), "Senegal": ("SEN", "XOF"), "South Africa": ("ZAF", "ZAR"), "Tanzania": ("TZA", "TZS"),
    "Togo": ("TGO", "XOF"), "Tunisia": ("TUN", "TND"), "Uganda": ("UGA", "UGX"),
}
ISO3 = {"Austria": "AUT", "Belgium": "BEL", "Bulgaria": "BGR", "Croatia": "HRV", "Cyprus": "CYP", "Estonia": "EST",
        "Finland": "FIN", "France": "FRA", "Germany": "DEU", "Greece": "GRC", "Ireland": "IRL", "Italy": "ITA", "Latvia": "LVA",
        "Lithuania": "LTU", "Luxembourg": "LUX", "Malta": "MLT", "Netherlands": "NLD", "Portugal": "PRT", "Slovakia": "SVK",
        "Slovenia": "SVN", "Spain": "ESP"}
FX_HOME = {c: iso for iso, c in {v[0]: v[1] for v in COUNTRY.values() if v[0]}.items()}  # currency -> a country using it
FX_HOME.update(USD="USA", EUR="DEU")
FIXED = {"BGN": ("EUR", 1.95583)}  # currencies pegged to another: BGN per EUR (Bulgaria's PPP factor is in euros)
TWN_VS_HKD = 2.45  # ADB ICP 2021: NT$2.45 = HK$1 at GDP level
EXTRA = {  # a second part of the fee, charged in another currency (from the row's note): amount a year, currency
    "me:LB-02jya5567": (2 * 128_963_000, "LBP"),  # Beirut Arab University: the Lebanese-pound part, median per semester x 2
    "me:EG-03s8c2x09": (1_800, "USD"),             # Future University in Egypt: USD 1,800 a year on top of the EGP fee
}


def first_year(y):
    m = re.match(r"\s*(\d{4})", str(y))
    return min(max(int(m.group(1)), 2020), 2025) if m else 2025


def main():
    w = pd.read_csv(ROOT / "data" / "world.csv")
    ppp = pd.read_csv(ROOT / "data" / "sources" / "ppp_worldbank_prvt.csv").set_index(["iso3", "year"]).lcu_per_intl_dollar
    fx = pd.read_csv(ROOT / "data" / "sources" / "fx_worldbank.csv").set_index(["iso3", "year"]).lcu_per_usd
    ppp_twn = TWN_VS_HKD * ppp[("HKG", 2021)]

    def factor(iso, yr):
        if iso == "TWN":
            return ppp_twn
        return ppp.get((iso, yr), ppp.get((iso, 2025), ppp.get((iso, 2024))))

    def per_usd(cur, yr):  # units of a currency per US dollar
        if cur == "USD":
            return 1.0
        if cur in FIXED:
            base, k = FIXED[cur]
            return k * per_usd(base, yr)
        iso = FX_HOME.get(cur)
        return fx.get((iso, yr), fx.get((iso, 2025), fx.get((iso, 2024)))) if iso else None

    parts = [pd.read_csv(SRC / f"{r}.csv") for r in REGIONS if (SRC / f"{r}.csv").exists()]
    t = pd.concat(parts, ignore_index=True)
    assert not t.id.duplicated().any(), t.id[t.id.duplicated()].tolist()
    t = w[["id", "country"]].merge(t, on="id", how="left")
    out = []
    for _, r in t.iterrows():
        val = None
        if pd.notna(r.tuition_local):
            fee, cur, yr = float(r.tuition_local), str(r.currency).upper(), first_year(r.year)
            iso, lcu = COUNTRY[r.country]
            iso = iso or ISO3[r.country]

            def national(amount, c):  # an amount in currency c, in the country's own currency
                if c == lcu or amount == 0:
                    return amount
                a, b = per_usd(c, yr), per_usd(lcu, yr)
                return amount / a * b if a and b else None

            parts = [national(fee, cur)] + ([national(*EXTRA[r.id])] if r.id in EXTRA else [])
            total = None if None in parts else sum(parts)
            if total == 0:
                val = 0.0
            elif total is not None:
                f = factor(iso, yr)
                val = total / f if f and pd.notna(f) else None
        out.append(None if val is None else round(val))
    t["tuition_ppp"] = out
    cols = ["id", "tuition_local", "currency", "year", "basis", "sector", "tuition_ppp", "source", "source_url", "note"]
    t[cols].to_csv(ROOT / "data" / "tuition.csv", index=False)
    have = t.tuition_ppp.notna()
    print(f"tuition for {have.sum()} of {len(t)} universities; by basis:", t[have].basis.value_counts().to_dict())
    print("median (US$ PPP) by country:", t[have].groupby("country").tuition_ppp.median().round(-2).astype(int).sort_values().to_dict())


if __name__ == "__main__":
    main()
