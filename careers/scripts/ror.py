#!/usr/bin/env python3
"""Look up what kind of organisation an employer is (company, government, education, facility ...) in ROR.

Reads the employers of raw/fields/people_*.jsonl. An entry that carries a ROR id is looked up by that id; an entry
without one is looked up by name, but only where the words in the name do not settle it (jobs.py), and only an exact
match of the name or an alias counts. Only the names of organisations are sent. Results: raw/fields/ror.json.
One request at a time, about two a second; a 403 or 429 stops the run. Resumable. Run with python3 -I.

  python3 -I careers/scripts/ror.py
"""
import collections
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jobs  # noqa: E402

RAW = Path(__file__).resolve().parent.parent / "data" / "raw" / "fields"
UA = "cooked-whatif-site/1.0"


def fetch(url):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                d = json.load(r)
            time.sleep(0.45)
            return d
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                sys.exit(f"HTTP {e.code} from ROR; stopping.")
            if e.code in (400, 404):
                time.sleep(0.45)
                return None
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            pass
        time.sleep(6 * (attempt + 1))
    sys.exit("ROR did not answer four times; stopping.")


def lines(folder, name):
    """The lines of every field's file, people_*.jsonl or read_done_*.jsonl."""
    for p in sorted(folder.glob(f"{name}_*.jsonl")):
        with open(p) as f:
            yield from f


def key(e):
    """The key of an employer in ror.json: its ROR id, or its name in small letters."""
    if e.get("src") == "ROR" and e.get("dis"):
        return e["dis"].rstrip("/").rsplit("/", 1)[-1]
    return "name:" + jobs.norm(e.get("org"))


def main():
    p = RAW / "ror.json"
    T = json.loads(p.read_text()) if p.exists() else {}
    need, names = collections.Counter(), {}
    for l in lines(RAW, "people"):
        for e in json.loads(l)["emp"]:
            if not e.get("org"):
                continue
            k = key(e)
            by_name = jobs.employer(e["org"])
            if k in T or by_name == "university" or (k.startswith("name:") and by_name not in (None, "institute")):
                continue
            need[k] += 1
            names[k] = e["org"]
    print(f"ror: {len(T)} cached, {len(need)} to look up", flush=True)
    for n, (k, _) in enumerate(need.most_common()):
        if k.startswith("name:"):
            d = fetch("https://api.ror.org/v2/organizations?" + urllib.parse.urlencode({"query": names[k][:120]}))
            hit = next((o for o in (d or {}).get("items") or []
                        if any(jobs.norm(x["value"]) == k[5:] for x in o["names"])), None)
            T[k] = hit["types"] if hit else None
        else:
            d = fetch(f"https://api.ror.org/v2/organizations/{k}")
            T[k] = d.get("types") if d else None
        if n % 50 == 0:
            p.write_text(json.dumps(T))
            print(f"ror {n}/{len(need)}", flush=True)
    p.write_text(json.dumps(T))
    print("ror: done", flush=True)


if __name__ == "__main__":
    main()
