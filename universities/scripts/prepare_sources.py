"""
Turn the big raw downloads into the compact source tables kept in data/sources/.

    python3 scripts/prepare_sources.py <leo_provider_csv> <nss_summary_xlsx> <ref_profiles_xlsx>

Raw inputs (not stored in the repo, too large):
  * LEO provider-level data, tax year 2022-23 (DfE, Explore Education Statistics), "Download all data (ZIP)",
    supporting-files/leo_provider_dashboard_underlying_data.zip -> provider_data_*.csv
  * NSS 2026 summary, taught, all modes (OfS): NSS26_Summary_Taught_All_modes.xlsx
  * REF 2021 quality profiles, "export all" (results2021.ref.ac.uk/profiles/export-all)
"""
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "sources"
leo_csv, nss_xlsx, ref_xlsx = sys.argv[1:4]

# ---------------------------------------------------------------- LEO
cols = ["tax_year", "YAG", "home_region_code", "current_region_code", "ukprn", "provider_name", "provider_type",
        "provider_country_name", "provider_region_name", "cah2_code", "cah2_subject_name", "grads", "grads_uk",
        "sust_emp_only", "sust_emp_with_or_without_fs", "sust_emp_fs_or_both", "fs_with_or_without_sust_emp",
        "no_sust_dest", "grads_earnings_include", "earnings_LQ", "earnings_median", "earnings_UQ",
        "characteristic_type", "characteristic_value"]
parts = []
for ch in pd.read_csv(leo_csv, usecols=cols, dtype=str, chunksize=400_000):
    ch = ch[(ch.home_region_code == "Total") & (ch.current_region_code == "Total") & (ch.tax_year == "2022/2023")]
    ch = ch[ch.characteristic_type.isin(["All graduates", "sex", "POLAR4", "prior_attainment_code"])]
    parts.append(ch)
leo = pd.concat(parts).drop(columns=["home_region_code", "current_region_code"])
# provider x subject x YAG for all graduates; characteristics only at the all-subject level
allg = leo[leo.characteristic_type == "All graduates"]
chars = leo[(leo.characteristic_type != "All graduates") & (leo.cah2_code == "Total")]
allg.to_csv(OUT / "dfe_leo_2022-23_provider_subject.csv", index=False)
chars.to_csv(OUT / "dfe_leo_2022-23_provider_characteristics.csv", index=False)
print("LEO", allg.shape, chars.shape)

# ---------------------------------------------------------------- NSS 2026 (all subjects, all undergraduates)
nss = pd.read_excel(nss_xlsx, sheet_name="All_subjects", header=3, dtype=str)
nss = nss[nss["Level of study"] == "All undergraduates"]
nss = nss[["UKPRN", "Provider name", "Question", "Responses", "Population", "Positivity measure (%)"]]
nss.to_csv(OUT / "ofs_nss_2026_provider_all_undergraduates.csv", index=False)
print("NSS", nss.shape)

# ---------------------------------------------------------------- REF 2021 overall profiles
ref = pd.read_excel(ref_xlsx, header=6, dtype=str)
ref = ref[ref["Profile"] == "Overall"]
ref = ref[["Institution code (UKPRN)", "Institution name", "Unit of assessment number", "Unit of assessment name",
           "Multiple submission letter", "FTE of submitted staff", "4*", "3*", "2*", "1*", "Unclassified"]]
ref.to_csv(OUT / "ref2021_overall_profiles.csv", index=False)
print("REF", ref.shape)
