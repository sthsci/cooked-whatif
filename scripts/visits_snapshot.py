"""
Save the visitor counts as they stand now in visitors/counts.js, so that the visitors page opens with them at once and asks the
counter only for what has been added since. The counter (Abacus) gives one number per request, and the page shows about 180.
Totals only: there is nothing about a person in the counter or in this file. Takes about a minute.

    python3 -I scripts/visits_snapshot.py            # with every update of the site, before scripts/brand_head.py
    python3 -I scripts/visits_snapshot.py --test     # the counts of local test copies, for trying the page out
"""
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAV, PAGE = (ROOT / "assets" / "nav.js").read_text(), (ROOT / "visitors" / "index.html").read_text()
SPACE = "cooked-whatif" + ("-test" if "--test" in sys.argv else "")
PAUSE = .36      # the counter allows 30 requests at once and 3 a second after that


def count(key, tries=3):
    time.sleep(PAUSE)
    ask = urllib.request.Request(f"https://abacus.jasoncameron.dev/get/{SPACE}/{key}", headers={"User-Agent": "cooked-whatif-site/1.0"})
    try:
        return max(0, int(json.load(urllib.request.urlopen(ask, timeout=20))["value"]))
    except urllib.error.HTTPError as e:
        if e.code == 404:       # nobody has added to it yet
            return 0
        if e.code != 429 or not tries:
            raise
        time.sleep(10)
        return count(key, tries - 1)


def settled(total, parts):
    """The parts and their total, read again if somebody was counted in the meantime."""
    for _ in range(3):
        before, got = count(total), {name: count(key) for name, key in parts.items()}
        if count(total) == before:
            break
    return before, {name: n for name, n in got.items()}


def main():
    pages = re.findall(r'^    \["([\w-]+)", "', re.search(r"const PAGES = \[(.*?)\n  \];", NAV, re.S).group(1), re.M)
    since = date.fromisoformat(re.search(r'const SINCE = "([\d-]+)"', NAV).group(1))
    lands = re.findall(r'"([A-Z]{2})"', re.search(r"const ASK = \[(.*?)\]\];", PAGE, re.S).group(1)) + ["ZZ"]
    now = datetime.now(timezone.utc)
    days = [(since + timedelta(n)).isoformat() for n in range((now.date() - since).days)]      # finished days only: they no longer change
    out = {"space": SPACE, "at": now.isoformat(timespec="seconds").replace("+00:00", "Z"), "days": {d: count(f"visits-day-{d}") for d in days}, "visits": count("visits-all")}
    out["views"], out["pages"] = settled("views-all", {p: f"views-page-{p}" for p in pages})
    out["placed"], where = settled("where-all", {c: f"where-{c}" for c in lands})
    out["where"] = {c: n for c, n in where.items() if n}
    (ROOT / "visitors" / "counts.js").write_text("/* The visitor counts as they stood at the time below. Made by scripts/visits_snapshot.py. */\nwindow.COUNTS = " + json.dumps(out, separators=(",", ":")) + ";\n")
    print(f"{out['at']}: {out['visits']} visits, {out['views']} views ({sum(out['pages'].values())} by page), {out['placed']} placed ({sum(where.values())} by country)")


if __name__ == "__main__":
    main()
