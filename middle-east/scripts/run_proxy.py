"""Run the World edition's research proxy (world/scripts/research_proxy.py) on this edition's universities.

Leiden lists Helwan University under its new name, Capital University – Egypt, without a ROR ID, so it is passed by
its Leiden ID (18556) and given its ROR back afterwards. Output: data/sources/proxy_me.csv.
"""
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT.parent / "world"
BY_ID = {"00h55v928": "18556"}

rors = (ROOT / "data/sources/rors.txt").read_text().split()
lst = ROOT / "data/sources/rors_proxy.txt"
lst.write_text("\n".join(BY_ID.get(r, r) for r in rors) + "\n")
out = ROOT / "data/sources/proxy_me.csv"
subprocess.run([sys.executable, "-I", str(WORLD / "scripts/research_proxy.py"), "--apply", str(lst), str(out)], cwd=WORLD, check=True)
px = pd.read_csv(out, dtype=str)
for ror, lid in BY_ID.items():
    px.loc[px.ror == lid, "ror"] = ror
px.to_csv(out, index=False)
print(len(px), "rows;", px.p.isna().sum(), "without Leiden papers")
