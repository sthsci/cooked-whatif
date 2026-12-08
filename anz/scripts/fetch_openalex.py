"""
Research output from OpenAlex (CC0) for every university in the edition, by ROR ID, with the US edition's fetcher
(us/scripts/fetch_openalex.py): works published 2021-2024 and the two-year mean citedness, 50 RORs per request,
keyless, within OpenAlex's small shared daily allowance.

    python3 -I scripts/fetch_openalex.py      # writes data/sources/openalex.csv
"""
import csv
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import unis  # noqa: E402

_spec = importlib.util.spec_from_file_location("us_openalex", ROOT.parent / "us" / "scripts" / "fetch_openalex.py")
oa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(oa)
oa.UA = "anz-university-ai-explorer/0.1 (open data visualisation project)"


def main():
    rors = sorted({r for r in unis.load().ror if r})
    out = oa.fetch(rors)
    dest = ROOT / "data" / "sources" / "openalex.csv"
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(len(out), "of", len(rors), "institutions written to", dest)


if __name__ == "__main__":
    main()
