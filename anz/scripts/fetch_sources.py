"""
The files the Australia and New Zealand edition is built from, into data/sources/raw/ (not committed), each source in
its own folder.

    python3 scripts/fetch_sources.py

AUTO files are fetched here. MANUAL files sit behind bot protection that refuses scripted downloads
(education.gov.au, Education Counts on Cloudflare, the TEC on Imperva): download each in a browser and save it into
the folder shown, under any name. The build needs au_pivot, nz_com and nz_tec_areas; au_s14 is used only by the check
in scripts/check_au_totals.py, and the files under OPTIONAL are not used. Australian and New Zealand government data
are generally released under CC BY 4.0, but check each publisher's terms; the TEQSA register is CC BY 2.5 AU.
"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "sources" / "raw"
UA = "anz-university-ai-explorer/0.1 (open data visualisation project)"
AUTO = {
    "teqsa/providers.csv": "https://data.gov.au/data/dataset/0c4f6591-2aea-4797-a127-ae8f8a0be0e2/resource/"
                           "07370e3f-780b-4a70-8c87-b6796d5ab237/download/providers_03122026a.csv",
}
MANUAL = {
    # Australia: Department of Education, Higher Education Statistics 2025
    "au_pivot": "https://www.education.gov.au/download/20798/perturbed-award-course-completions-pivot-table-2025/46114/document/xlsx",
    "au_s14": "https://www.education.gov.au/download/20813/2025-section-14-award-course-completions/46132/document/xlsx",
    # New Zealand: Tertiary Education Commission post-study outcomes; Ministry of Education, Education Counts
    "nz_tec_areas": "https://www.tec.govt.nz/assets/Publications-and-others/Post-study-outcomes/Post-study-outcomes-Provider-level-data-by-areas-of-study.xlsx",
    "nz_com": "https://www.educationcounts.govt.nz/__data/assets/excel_doc/0010/16300/students-gaining-qualifications-from-tertiary-education-providers-2016-2025.xlsx",
}
# looked at for student numbers, staff and graduate demographics, but not used (not needed once the completions files
# gave gender and citizenship; student/staff ratios are left out of this edition)
OPTIONAL = {
    "au_s2": "https://www.education.gov.au/higher-education-statistics/resources/2025-section-2-all-students",
    "au_staff": "https://www.education.gov.au/higher-education-statistics/staff-data/selected-higher-education-statistics-2025-staff-data",
    "nz_tec_demo": "https://www.tec.govt.nz/sector-governance-and-performance/monitoring-and-auditing-performance/sector-performance-data/"
                   "post-study-outcomes/data-on-post-study-outcomes-for-tertiary-education-graduates",
    "nz_summary": "https://www.educationcounts.govt.nz/__data/assets/excel_doc/0017/62513/Provider-summary-tables-2025.xlsx",
}


def main():
    for rel, url in AUTO.items():
        out = RAW / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        if out.exists() and out.stat().st_size > 0:
            print("have", rel)
            continue
        subprocess.run(["curl", "-sSL", "--fail", "-m", "300", "-A", UA, url, "-o", str(out)], check=True)
        print(f"{rel}: {out.stat().st_size / 1e3:.0f} kB")
    for folder, url in MANUAL.items():
        d = RAW / folder
        d.mkdir(parents=True, exist_ok=True)
        have = [p.name for p in d.iterdir() if p.is_file() and not p.name.startswith(".")]
        print(f"{'have ' + ', '.join(have) if have else 'MISSING, download by hand':40}  {folder}/  <-  {url}")


if __name__ == "__main__":
    main()
