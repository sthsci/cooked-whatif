"""What a year costs: writes world/money-data.js (window.MONEY) from world/data/tuition.csv and world/data/world.csv.

    python3 -I world/scripts/money.py

Each fee is one year of undergraduate tuition as the country publishes it, converted to 2026 dollars at purchasing-power parity.
Who the fee is for differs by country, and the file keeps that: "basis" says whether it is a regulated cap, a published rate or an
average, and "sector" whether the university is public or private. Nothing here is a price for an international student unless the
country publishes only that, and nothing here covers living costs.
"""
import csv
import json
from pathlib import Path

R = Path(__file__).resolve().parents[2]
D = R / "world" / "data"
read = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
num = lambda s: float(s) if s not in ("", None) else None
med = lambda a: (lambda b, n: b[n // 2] if n % 2 else (b[n // 2 - 1] + b[n // 2]) / 2)(sorted(a), len(a))

REG = {"uk": "United Kingdom", "eu": "European Union", "us": "United States", "ca": "Canada",
       "anz": "Australia & New Zealand", "ea": "East Asia", "sa": "South & Southeast Asia", "me": "Middle East",
           "ch": "Switzerland", "jp": "Japan"}


def main():
    W = {r["id"]: r for r in read(D / "world.csv")}
    T = {r["id"]: r for r in read(D / "tuition.csv")}
    unis, srcs = [], {}
    for i, w in W.items():
        t = T.get(i, {})
        fee = num(t.get("tuition_ppp", ""))
        if fee is None:
            continue
        s = t.get("source", "")
        srcs.setdefault(s, [t.get("source_url", ""), 0])[1] += 1
        unis.append([i, w["name"], w["short"] or w["name"], w["country"], w["ed"],
                     round(fee), num(t.get("tuition_local", "")) and round(float(t["tuition_local"])), t.get("currency", ""),
                     t.get("sector", ""), t.get("basis", ""), t.get("year", ""), s,
                     num(w["leiden_p"]) and round(float(w["leiden_p"])), num(w["leiden_pp10"]), num(w["fame"]) and round(float(w["fame"]))])

    # countries: the middle fee, the spread, and how many pay nothing
    by = {}
    for u in unis:
        by.setdefault(u[3], []).append(u)
    places = []
    for c, L in sorted(by.items()):
        fees = [u[5] for u in L]
        places.append({
            "country": c, "ed": L[0][4], "n": len(L), "med": round(med(fees)),
            "lo": min(fees), "hi": max(fees), "free": sum(1 for f in fees if f <= 0),
            "pub": round(med([u[5] for u in L if u[8] == "public"])) if any(u[8] == "public" for u in L) else None,
            "priv": round(med([u[5] for u in L if u[8] == "private"])) if any(u[8] == "private" for u in L) else None,
            "papers": round(sum(u[12] or 0 for u in L)),
        })
    places.sort(key=lambda p: -p["med"])

    # does paying more go with more research? Spearman's rank correlation, over everyone and inside one country at a time
    def rho(pairs):
        pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
        if len(pairs) < 20: return None
        def rank(v):
            o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
            while i < len(o):
                j = i
                while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
                for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
                i = j + 1
            return r
        x, y = rank([a for a, _ in pairs]), rank([b for _, b in pairs])
        n = len(x); mx, my = sum(x) / n, sum(y) / n
        sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
        sx = sum((a - mx) ** 2 for a in x) ** .5; sy = sum((b - my) ** 2 for b in y) ** .5
        return round(sxy / (sx * sy), 3) if sx and sy else None

    pairs = lambda L, j: [(u[5], u[j]) for u in L]
    within = [r for c, L in by.items() if (r := rho(pairs(L, 13))) is not None]
    fit = {"all_top10": rho(pairs(unis, 13)), "all_papers": rho(pairs(unis, 12)),
           "within_top10": round(med(within), 3) if within else None, "within_n": len(within)}

    out = {
        "built": "2026-12-25", "n": len(unis), "all": len(W), "none": len(W) - len(unis),
        "fields": ["id", "name", "short", "country", "ed", "fee", "local", "cur", "sector", "basis", "year", "src",
                   "papers", "top10", "profile"],
        "regions": REG, "unis": unis, "places": places,
        "sources": sorted(([s, v[0], v[1]] for s, v in srcs.items() if s), key=lambda r: -r[2]),
        "fit": fit,
        "sector": {k: [sum(1 for u in unis if u[8] == k), round(med([u[5] for u in unis if u[8] == k]) if any(u[8] == k for u in unis) else 0)]
                   for k in ("public", "private")},
    }
    s = ("/* What a year of tuition costs, and what the university publishes with it. Written by world/scripts/money.py. */\n"
         "window.MONEY = " + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + ";\n")
    (R / "world" / "money-data.js").write_text(s, encoding="utf-8")
    free = sum(1 for u in unis if u[5] <= 0)
    print("correlations:", fit)
    print(f"{len(unis)} universities with a fee, {len(W) - len(unis)} without; {len(places)} countries; "
          f"{free} charge nothing; middle fee ${round(med([u[5] for u in unis])):,}; {len(s)/1024:.0f} kB")


if __name__ == "__main__":
    main()
