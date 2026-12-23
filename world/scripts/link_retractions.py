"""
The universities and the type of each retracted paper as OpenAlex records them, so that the reasons are counted for the same universities as the papers.

    python3 -I scripts/link_retractions.py RETRACTION_WATCH.csv CACHE_DIR      # -> CACHE_DIR/links.json; about 380 requests

Looks up the papers that scripts/retractions.py counts, 100 DOIs per request, one request at a time, no key; resumable; stops at a 429.
Of each answer only the DOI, the type and the ids of the institutions (with the institutions above them) are kept; names are dropped on arrival.
"""
import importlib.util, json, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("retractions", HERE / "retractions.py"); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
ATLAS = {"China", "Taiwan", "Hong Kong", "Macau", "South Korea"} | set(R.countries_of_atlas())


def ask(dois):
    url = "https://api.openalex.org/works?per-page=200&select=doi,type,authorships&filter=doi:" + "|".join(urllib.parse.quote(d, safe="/.-_") for d in dois)
    for k in range(5):
        time.sleep(1.1)
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "cooked-whatif-site/1.0"}), timeout=60); left = r.headers.get("x-ratelimit-remaining"); d = json.load(r)
            return {w["doi"].split("doi.org/", 1)[1].lower(): [w["type"], sorted({x.rsplit("/", 1)[-1] for a in w["authorships"] for i in a["institutions"] for x in (i.get("lineage") or [i["id"]])})] for w in d["results"] if w.get("doi")}, left
        except urllib.error.HTTPError as e:
            if e.code == 429:
                sys.exit("429: daily allowance used up, run again later")
            if e.code in (400, 414):
                return None, None
            print("  retry", e.code, flush=True)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            print("  retry", e, flush=True)
        time.sleep(3 + 4 * k)
    sys.exit("gave up; run again to resume")


def main():
    cache = Path(sys.argv[2]); cache.mkdir(parents=True, exist_ok=True); f = cache / "links.json"; got = json.loads(f.read_text()) if f.exists() else {}
    want = sorted({p["doi"] for p in R.papers(sys.argv[1]) if p and p["doi"].startswith("10.") and not set(p["doi"]) & set("|,& \"") and {R.ALIAS.get(c, c) for c in p["cs"]} & ATLAS})
    todo = [d for d in want if d not in got]; print(len(want), "papers,", len(todo), "to look up", flush=True); n = 0; lots = [todo[i:i + 100] for i in range(0, len(todo), 100)]
    while lots:
        b = lots.pop(0); out, left = ask(b); n += 1
        if out is None:
            if len(b) > 1:
                lots = [b[:len(b) // 2], b[len(b) // 2:]] + lots
            else:
                got[b[0]] = None
            continue
        got.update({d: out.get(d) for d in b})
        if n % 20 == 0 or not lots:
            f.write_text(json.dumps(got)); print(n, "requests, left today", left, flush=True)
    f.write_text(json.dumps(got)); print("done:", sum(v is not None for v in got.values()), "found,", sum(bool(v and v[1]) for v in got.values()), "with an institution")


if __name__ == "__main__":
    main()
