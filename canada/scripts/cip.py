"""
Editable assumptions: where graduates of each Canadian field of study (CIP Canada 2021) typically work.

CIP Canada 2021 follows the US CIP 2020 at the two- and four-digit level, so the US edition's mapping is reused as it
stands (us/scripts/cip.py: each four-digit code to an ISCED-F field of the EU edition, and so to a job mix shared with
the UK and EU editions). Canada adds one series of its own, 55 French language and literature/lettres françaises,
mapped like 23 English language and literature. The basic-education and personal-improvement series (32-37, 53)
barely occur among university degree graduates and fall back to the generic mix.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("us_cip", Path(__file__).resolve().parents[2] / "us" / "scripts" / "cip.py")
us = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(us)

OCC = us.OCC
eu = us.eu
SERIES = dict(us.SERIES, **{"55": "F0232"})
FOUR, OWN = us.FOUR, us.OWN
BROAD, STEM, HEALTH, ARTS_HUMS, BUSINESS = us.BROAD, us.STEM, us.HEALTH, us.ARTS_HUMS, us.BUSINESS


def resolve(cip):
    """'52.02' -> (ISCED-F field code, job mix normalised to 1)."""
    c4, c2 = cip[:5], cip[:2]
    if c4 in OWN:
        code, m = OWN[c4]
    else:
        code = FOUR.get(c4) or SERIES.get(c2) or "F009"
        m = eu.FIELD[code]
        m = eu.uk.M[m] if isinstance(m, str) else m
    s = sum(m.values())
    return code, {k: v / s for k, v in m.items()}


def broad_of(code):
    return code[1:3]
