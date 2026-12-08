"""
Download the US Department of Education files the US edition is built from, into data/sources/raw/ (not committed).

    python3 scripts/fetch_sources.py

- IPEDS institutional characteristics (directory) HD2023 and completions by field C2023_A, from NCES;
- the NCES CIP 2020 to SOC 2018 crosswalk (fields of study to occupations);
- College Scorecard "most recent cohorts" files: institution level and field of study level.

All are US government works in the public domain. build_table.py keeps only the columns it needs, in
data/sources/*.csv, which are committed.
"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "sources" / "raw"
UA = "us-university-ai-explorer/0.1 (open data visualisation project)"
FILES = {
    "HD2023.zip": "https://nces.ed.gov/ipeds/datacenter/data/HD2023.zip",
    "C2023_A.zip": "https://nces.ed.gov/ipeds/datacenter/data/C2023_A.zip",
    "CIP2020_SOC2018_Crosswalk.xlsx": "https://nces.ed.gov/ipeds/cipcode/Files/CIP2020_SOC2018_Crosswalk.xlsx",
    "Most-Recent-Cohorts-Institution.zip": "https://ed-public-download.scorecard.network/downloads/Most-Recent-Cohorts-Institution_11022026.zip",
    "Most-Recent-Cohorts-Field-of-Study.zip": "https://ed-public-download.scorecard.network/downloads/Most-Recent-Cohorts-Field-of-Study_10152026.zip",
}


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        out = RAW / name
        if out.exists() and out.stat().st_size > 0:
            print("have", name)
            continue
        subprocess.run(["curl", "-sSL", "--fail", "-m", "600", "-A", UA, url, "-o", str(out)], check=True)
        print(f"{name}: {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
