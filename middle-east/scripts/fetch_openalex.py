"""
Research output from OpenAlex (CC0) for every university in the edition, by ROR ID, keyless.

    python3 -I scripts/fetch_openalex.py      # writes data/sources/openalex.csv (works 2021-2024, two-year mean citedness)
                                              # and data/sources/openalex_fields.csv (works 2021-2024 by subfield)

The first uses the US edition's fetcher (us/scripts/fetch_openalex.py), the second the world pool's
(world/scripts/fetch_openalex_fields.py), which feeds the research-field estimate of the field mix
(world/scripts/research_proxy.py) for universities with no official graduate data by field.
"""
import csv
import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
_spec = importlib.util.spec_from_file_location("us_openalex", ROOT.parent / "us" / "scripts" / "fetch_openalex.py")
oa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(oa)
oa.UA = "cooked-whatif-site/1.0"


def main():
    rors = sorted({r["ror"] for r in csv.DictReader(open(SRC / "leiden_registry_me.csv", encoding="utf-8")) if r["ror"]})
    if "--fields-only" not in sys.argv:
        out = oa.fetch(rors)
        with open(SRC / "openalex.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
        print(len(out), "of", len(rors), "institutions written to openalex.csv")
    lst = SRC / "rors.txt"
    lst.write_text("\n".join(rors) + "\n")
    subprocess.run([sys.executable, "-I", str(ROOT.parent / "world" / "scripts" / "fetch_openalex_fields.py"),
                    str(lst), str(SRC / "openalex_fields.csv")], check=True)


if __name__ == "__main__":
    main()
