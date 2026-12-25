"""Research proximity: how much research, transport and conference life each university has within reach, and whether
strong universities really do sit next to each other.

    python3 -I world/scripts/proximity.py

Reads world/data/places.csv (where each one is), world/data/world.csv (papers), world/data/sources/reach/reach.csv (stations,
airport passengers, conferences; written by world/scripts/fetch_reach.py), and writes world/data/proximity.csv (a row for each
university), world/data/proximity_places.csv (a row for each place, where places are universities within 25 km of each other)
and world/data/proximity.json (the spatial statistics and the top of each list, for the page).

The statistics use MuSpAn (Bull, Moore and others, University of Oxford; free for academic use, doi:10.1101/2024.12.06.627195).
It is not needed to look at the site, only to make this file again. The numbers below are computed inside one region at a time,
on a Lambert azimuthal equal-area projection about that region's middle, so that distances are in kilometres.

What is asked, and against which null:
  * Moran's I of log10(papers + 1) over the graph of each university's eight nearest neighbours. The null is that the same
    papers are shuffled among the same places, so it asks about research, not about where universities happen to be.
  * Getis-Ord G* on the same graph: which neighbourhoods are hot. MuSpAn returns the z-score first and the p-value second,
    and names the point each belongs to in its third answer, so they are put back in order here.
  * The pair correlation function between the strongest tenth and the rest, from 5 to 300 km.
Where MuSpAn is missing, the two first are computed here from the same definitions and the file says so.
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "world" / "data"
NEAR = 25.0          # kilometres: universities this close count as one place
RINGS = [25, 100]    # kilometres: how far "within reach" reaches
K = 8                # neighbours in the graph the statistics use

REGIONS = {"uk": "United Kingdom", "eu": "European Union", "us": "United States", "ca": "Canada",
           "anz": "Australia & New Zealand", "ea": "East Asia", "sa": "South & Southeast Asia", "me": "Middle East",
           "ch": "Switzerland", "jp": "Japan"}


def km(a, b):
    p, q = math.radians(a[0]), math.radians(b[0])
    return 12742 * math.asin(math.sqrt(math.sin((p - q) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(math.radians(a[1] - b[1]) / 2) ** 2))


def plane(points):
    """Lambert azimuthal equal-area about the middle of these points, in kilometres."""
    lat = np.radians([p[0] for p in points]); lng = np.radians([p[1] for p in points])
    la0, lo0 = lat.mean(), math.atan2(np.sin(lng).mean(), np.cos(lng).mean())
    k = np.sqrt(2 / np.maximum(1e-12, 1 + np.sin(la0) * np.sin(lat) + np.cos(la0) * np.cos(lat) * np.cos(lng - lo0)))
    return np.stack([6371 * k * np.cos(lat) * np.sin(lng - lo0),
                     6371 * k * (np.cos(la0) * np.sin(lat) - np.sin(la0) * np.cos(lat) * np.cos(lng - lo0))], 1)


def knn(xy, k):
    d = np.linalg.norm(xy[:, None, :] - xy[None, :, :], axis=2); np.fill_diagonal(d, np.inf)
    idx = np.argsort(d, 1)[:, :min(k, len(xy) - 1)]
    W = np.zeros_like(d);
    for i, row in enumerate(idx): W[i, row] = 1
    return W


def morans(values, W):
    """Moran's I with a permutation test: the values are shuffled among the same places."""
    z = values - values.mean(); S = W.sum()
    I = (len(values) / S) * (z @ W @ z) / (z @ z)
    rng = np.random.default_rng(7); null = np.empty(999)
    for i in range(999):
        y = rng.permutation(z); null[i] = (len(values) / S) * (y @ W @ y) / (y @ y)
    return float(I), float((np.sum(null >= I) + 1) / 1000), float(null.mean()), float(null.std())


def getis(values, W):
    """Getis-Ord G*, as a z-score for each place, including itself."""
    Wi = W + np.eye(len(W)); n = len(values); m = values.mean(); s = values.std()
    num = Wi @ values - m * Wi.sum(1)
    den = s * np.sqrt((n * (Wi ** 2).sum(1) - Wi.sum(1) ** 2) / (n - 1))
    return num / np.maximum(den, 1e-9)


def pcf(xy, mark, edges):
    """Pair correlation between the marked points and the rest, against the mark being shuffled."""
    d = np.linalg.norm(xy[:, None, :] - xy[None, :, :], axis=2); np.fill_diagonal(d, np.inf)
    A, B = np.where(mark)[0], np.where(~mark)[0]
    def rings(a, b):
        sub = d[np.ix_(a, b)]; return np.array([np.sum((sub >= lo) & (sub < hi)) for lo, hi in zip(edges[:-1], edges[1:])], float)
    seen = rings(A, B)
    rng = np.random.default_rng(11); null = np.empty((199, len(edges) - 1))
    for i in range(199):
        m = rng.permutation(mark); null[i] = rings(np.where(m)[0], np.where(~m)[0])
    exp = null.mean(0)
    return (seen / np.maximum(exp, 1e-9)).tolist(), [float(np.mean(null[:, j] >= seen[j])) for j in range(len(exp))]


def main():
    P = {r["id"]: r for r in csv.DictReader(open(D / "places.csv", encoding="utf-8"))}
    W = {r["id"]: r for r in csv.DictReader(open(D / "world.csv", encoding="utf-8"))}
    reach_file = D / "sources" / "reach" / "reach.csv"
    R = {r["id"]: r for r in csv.DictReader(open(reach_file, encoding="utf-8"))} if reach_file.exists() else {}
    num = lambda s: float(s) if s not in ("", None) else 0.0

    ids = [i for i in W if P.get(i, {}).get("lat")]
    pos = {i: (float(P[i]["lat"]), float(P[i]["lng"])) for i in ids}
    papers = {i: num(W[i]["leiden_p"]) for i in ids}
    top10 = {i: num(W[i]["leiden_pp10"]) for i in ids}

    # ---- what each university has within reach, and the places (a university and its neighbours within 25 km)
    cell = {}
    for i in ids: cell.setdefault((round(pos[i][0] * 2), round(pos[i][1] * 2)), []).append(i)
    rows, near = [], {}
    for i in ids:
        a = pos[i]; close = [j for dy in (-1, 0, 1) for dx in (-1, 0, 1) for j in cell.get((round(a[0] * 2) + dy, round(a[1] * 2) + dx), [])]
        far = [j for j in ids if j not in close and abs(pos[j][0] - a[0]) < 1.1]
        d = {j: km(a, pos[j]) for j in set(close) | set(far) if j != i}
        near[i] = [j for j, x in d.items() if x <= NEAR]
        r = R.get(i, {})
        rows.append({
            "id": i, "name": W[i]["name"], "country": W[i]["country"], "ed": W[i]["ed"],
            "town": P[i]["where"], "papers": round(papers[i]),
            "unis_25km": len(near[i]),
            "papers_25km": round(sum(papers[j] for j in near[i])),
            "papers_100km": round(sum(papers[j] for j, x in d.items() if x <= 100)),
            "stations_2km": r.get("stations_2km", ""), "stations_10km": r.get("stations_10km", ""),
            "air_pax_100km": r.get("air_pax_100km", ""), "conferences_2016_2025": r.get("conferences_2016_2025", ""),
        })
    with open(D / "proximity.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)

    # ---- the places: one row for a town and everything within 25 km of its largest university
    done, places = set(), []
    for i in sorted(ids, key=lambda j: -papers[j]):
        if i in done: continue
        group = [i] + [j for j in near[i] if j not in done]; done.update(group)
        pap = sum(papers[j] for j in group)
        places.append({
            "place": P[i]["where"] or W[i]["name"], "country": W[i]["country"], "ed": W[i]["ed"],
            "lat": round(pos[i][0], 3), "lng": round(pos[i][1], 3), "unis": len(group), "papers": round(pap),
            "top10": round(sum(papers[j] * top10[j] for j in group) / max(pap, 1), 2),
            "stations_2km": sum(int(R.get(j, {}).get("stations_2km") or 0) for j in group),
            "air_pax_100km": max([int(R.get(j, {}).get("air_pax_100km") or 0) for j in group] or [0]),
            "conferences_2016_2025": max([int(R.get(j, {}).get("conferences_2016_2025") or 0) for j in group] or [0]),
            "lead": W[i]["name"],
        })
    places.sort(key=lambda p: -p["papers"])
    # a plain, stated score: the average of four standardised logarithms, so one huge number cannot carry a place alone
    def zlog(key):
        v = np.log10(np.array([max(p[key], 0) for p in places], float) + 1); return (v - v.mean()) / (v.std() or 1)
    Z = {k: zlog(k) for k in ("papers", "stations_2km", "air_pax_100km", "conferences_2016_2025")}
    for n, p in enumerate(places): p["reach"] = round(float(np.mean([Z[k][n] for k in Z])), 3)
    with open(D / "proximity_places.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(places[0])); w.writeheader(); w.writerows(places)

    # ---- the spatial statistics, inside each region
    use_muspan = False
    try:
        import muspan as ms; use_muspan = True
    except Exception:
        pass
    stats, hot = {}, []
    edges = np.array([5, 10, 25, 50, 100, 200, 300], float)
    for ed, label in REGIONS.items():
        part = [i for i in ids if W[i]["ed"] == ed and papers[i] > 0]
        if len(part) < 40: continue
        xy = plane([pos[i] for i in part]); v = np.log10(np.array([papers[i] for i in part]) + 1)
        Wk = knn(xy, K)
        I, p, mu, sd = morans(v, Wk)
        g = getis(v, Wk)
        if use_muspan:                                                        # the same two measures, from MuSpAn's own code
            dom = ms.domain(label); dom.add_points(xy, "uni"); dom.add_labels("papers", v, add_labels_to="uni")
            try:
                mi = ms.spatial_statistics.morans_i(dom, ("collection", "uni"), "papers",
                                                    network_kwargs={"network_type": "KNN", "number_of_nearest_neighbours": K})
                go = ms.spatial_statistics.getis_ord(dom, ("collection", "uni"), "papers",
                                                     network_kwargs={"network_type": "KNN", "number_of_nearest_neighbours": K})
                ms_i, ms_p = float(mi[0]), float(mi[1])                   # a z-score and its p-value
                z, idx = np.asarray(go[0], float), np.asarray(go[2]).ravel()  # G* z-scores, and which point each belongs to
                g = np.full(len(part), np.nan); g[idx] = z
            except Exception as e:
                ms_i, ms_p = None, None; print("muspan:", str(e)[:120])
        else:
            ms_i = ms_p = None
        mark = np.array([papers[i] for i in part]) >= np.quantile([papers[i] for i in part], .9)
        ratio, pv = pcf(xy, mark, edges)
        seen_town, best = set(), []                                        # one entry per town: a city with ten universities is one hot spot
        for i, z in sorted([t for t in zip(part, g) if np.isfinite(t[1])], key=lambda t: -t[1]):
            t = P[i]["where"] or W[i]["name"]
            if t in seen_town: continue
            seen_town.add(t); best.append((i, z))
            if len(best) == 5: break
        stats[ed] = {"label": label, "n": len(part), "morans_i": round(I, 3), "p": p, "null_mean": round(mu, 3), "null_sd": round(sd, 3),
                     "muspan_z": None if ms_i is None else round(ms_i, 2), "muspan_p": None if ms_p is None else round(ms_p, 4),
                     "pcf_edges": edges.tolist(), "pcf": [round(x, 2) for x in ratio], "pcf_p": [round(x, 3) for x in pv],
                     "hot": [{"name": W[i]["name"], "town": P[i]["where"], "z": round(float(z), 2)} for i, z in best]}
        hot += [(ed, W[i]["name"], P[i]["where"], float(z)) for i, z in best]

    out = {"built": "2026-12-25", "near_km": NEAR, "rings": RINGS, "k": K, "muspan": use_muspan,
           "places": places[:60], "stats": stats,
           "counts": {"universities": len(ids), "with_station": sum(1 for r in rows if str(r["stations_2km"]).isdigit() and int(r["stations_2km"]) > 0),
                      "with_airport": sum(1 for r in rows if str(r["air_pax_100km"]).isdigit() and int(r["air_pax_100km"]) > 0),
                      "with_conference": sum(1 for r in rows if str(r["conferences_2016_2025"]).isdigit() and int(r["conferences_2016_2025"]) > 0)}}
    (D / "proximity.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    (D / "prox.js").write_text("/* What each place has within reach, and whether research clusters. Written by world/scripts/proximity.py. */\n"
                               "window.PROX = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"{len(rows)} universities, {len(places)} places, statistics for {len(stats)} regions, MuSpAn {'used' if use_muspan else 'not installed'}")
    for ed, s in stats.items(): print(f"  {s['label']}: Moran's I {s['morans_i']} (p {s['p']}), hottest {s['hot'][0]['town']}")


if __name__ == "__main__":
    sys.exit(main())
