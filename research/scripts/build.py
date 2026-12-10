"""
Build the research organisations table and research/orgs.js for the "Research powerhouses" page.

    python3 -I scripts/fetch_wikidata.py                 # data/sources/wikidata.csv (fame, founding year)
    python3 -I scripts/fetch_openalex.py roots1          # data/sources/openalex_roots.json (free single-record requests)
    python3 -I scripts/fetch_openalex_counts.py ids      # data/sources/calibration_universities.csv (free)
    python3 -I scripts/fetch_openalex_counts.py counts   # data/sources/openalex_counts.csv (about 2 requests per 50)
    python3 -I ../world/scripts/fetch_openalex_fields.py --lineage data/sources/openalex_ids.txt data/sources/openalex_fields.csv
                                                         # fields, one request per organisation
    python3 -I scripts/build.py                          # data/orgs.csv, orgs.js

Measures, on the same scale as the universities on the World #1 page (world/data.js):
- works: OpenAlex works 2021-2024 over the organisation's whole lineage (the organisation and every institute below
  it), each work counted once.
- research volume (pubs): works x the median ratio of Leiden Ranking papers to lineage works over the calibration
  universities (about 300 Leiden-ranked universities, every 8th by PP(top 10%)).
- highly cited share (top10): the share of works among the 10% most cited of their subfield and year in OpenAlex,
  put on the scale of Leiden's PP(top 10%) with a straight-line fit over the calibration universities.
- fields: shares of the 26 OpenAlex fields and 4 domains, from the lineage subfield counts.
- fame: Wikipedia language editions with an article (Wikidata sitelinks); founded: Wikidata inception.

Without openalex_counts.csv it falls back to the older estimate: each institute's own works summed (an upper bound)
and the two-year mean citedness with the World #1 fit.
"""
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import orgs as O  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
YEARS = range(2021, 2025)

# OpenAlex fields (ASJC codes) and their domains
FIELDS = {
    "11": ("Agricultural and Biological Sciences", "Life Sciences"), "12": ("Arts and Humanities", "Social Sciences"),
    "13": ("Biochemistry, Genetics and Molecular Biology", "Life Sciences"), "14": ("Business, Management and Accounting", "Social Sciences"),
    "15": ("Chemical Engineering", "Physical Sciences"), "16": ("Chemistry", "Physical Sciences"),
    "17": ("Computer Science", "Physical Sciences"), "18": ("Decision Sciences", "Social Sciences"),
    "19": ("Earth and Planetary Sciences", "Physical Sciences"), "20": ("Economics, Econometrics and Finance", "Social Sciences"),
    "21": ("Energy", "Physical Sciences"), "22": ("Engineering", "Physical Sciences"),
    "23": ("Environmental Science", "Physical Sciences"), "24": ("Immunology and Microbiology", "Life Sciences"),
    "25": ("Materials Science", "Physical Sciences"), "26": ("Mathematics", "Physical Sciences"),
    "27": ("Medicine", "Health Sciences"), "28": ("Neuroscience", "Life Sciences"), "29": ("Nursing", "Health Sciences"),
    "30": ("Pharmacology, Toxicology and Pharmaceutics", "Life Sciences"), "31": ("Physics and Astronomy", "Physical Sciences"),
    "32": ("Psychology", "Social Sciences"), "33": ("Social Sciences", "Social Sciences"), "34": ("Veterinary", "Health Sciences"),
    "35": ("Dentistry", "Health Sciences"), "36": ("Health Professions", "Health Sciences"),
}
DOMAINS = ["Physical Sciences", "Life Sciences", "Health Sciences", "Social Sciences"]


def world_params():
    t = (ROOT.parent / "world" / "data.js").read_text()
    w = json.loads(t[t.index("{"): t.rindex("}") + 1])
    return w["research"]


def main():
    rp = world_params()
    wd = {r["ror"]: r for r in csv.DictReader(open(SRC / "wikidata.csv", encoding="utf-8"))} if (SRC / "wikidata.csv").exists() else {}
    roots = json.loads((SRC / "openalex_roots.json").read_text()) if (SRC / "openalex_roots.json").exists() else {}
    kids = json.loads((SRC / "openalex_children.json").read_text()) if (SRC / "openalex_children.json").exists() else {}
    lin = defaultdict(dict)
    if (SRC / "openalex_fields.csv").exists():
        for r in csv.DictReader(open(SRC / "openalex_fields.csv")):
            lin[r["key"]][r["subfield_id"]] = int(r["works"])

    def descendants(rid):
        seen, stack = [], list(roots_by_id[rid]["children"])
        while stack:
            k = stack.pop()
            if k in seen or k not in kids:
                continue
            seen.append(k)
            stack.extend(kids[k]["children"])
        return seen
    roots_by_id = {r["id"]: r for r in roots.values()}

    # exact lineage counts and their calibration against Leiden over the sample universities
    cnt = {r["key"]: r for r in csv.DictReader(open(SRC / "openalex_counts.csv"))} if (SRC / "openalex_counts.csv").exists() else {}
    cal = None
    if cnt and (SRC / "calibration_universities.csv").exists():
        pts = []
        for r in csv.DictReader(open(SRC / "calibration_universities.csv", encoding="utf-8")):
            c = cnt.get(r["openalex"])
            if c and c["works"] and int(c["works"]) >= 100 and c["top10_works"] != "":
                pts.append((100 * int(c["top10_works"]) / int(c["works"]), float(r["leiden_pp10"]), float(r["leiden_p"]) / int(c["works"])))
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sxx = sum((a - mx) ** 2 for a in xs); syy = sum((b - my) ** 2 for b in ys); sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
        b = sxy / sxx
        rat = sorted(p[2] for p in pts)
        cal = dict(n=len(pts), slope=round(b, 4), intercept=round(my - b * mx, 4), r=round(sxy / math.sqrt(sxx * syy), 3),
                   ratio=round(rat[len(rat) // 2], 4))
        print(f"calibration: {cal}")

    rows = []
    for key, name, short, cc, typ, desc, _ in O.ORGS:
        ror = O.ROR[key]
        w = wd.get(ror, {})
        founded = O.FOUNDED.get(key) or (int(w["founded"]) if w.get("founded") else None)
        row = dict(id=key, name=name, short=short, cc=cc, country=O.COUNTRY[cc], region=O.region(cc), type=typ,
                   type_label=O.TYPES[typ], desc=desc, ror=ror, wikidata=w.get("wikidata", ""), openalex="",
                   founded=founded, fame=int(w["sitelinks"]) if w.get("sitelinks") else None,
                   works=None, works_source="", institutes=None, cite=None, share10=None, pubs=None, top10=None, fields={}, domains={})
        r = roots.get(ror)
        if r:
            row["openalex"] = r["id"]
            recs = [r] + [kids[k] for k in descendants(r["id"])]
            row["institutes"] = len(recs) - 1
            sums = [sum(x["by_year"].get(str(y), x["by_year"].get(y, 0)) for y in YEARS) for x in recs]
            row["works"], row["works_source"] = sum(sums), "institutes summed"
            cw = [(s, x["cite2y"]) for s, x in zip(sums, recs) if x.get("cite2y") is not None and s > 0]
            if cw:
                row["cite"] = sum(s * c for s, c in cw) / sum(s for s, _ in cw)
            f = defaultdict(float)
            for x in recs:
                for t in x["topics"]:
                    f[t["field_id"]] += t["n"]
            row["fields"] = dict(f)
            if r["id"] in lin:
                sub = lin[r["id"]]
                row["works"], row["works_source"] = sub.get("total"), "lineage"
                row["institutes"] = len(r["children"])
                f = defaultdict(float)
                for sid, n in sub.items():
                    if sid != "total":
                        f[sid[:2]] += n
                row["fields"] = dict(f)
        c = cnt.get(row["openalex"]) if r else None
        if cal and c and c["works"]:
            row["works"], row["works_source"] = int(c["works"]), "lineage"
            row["share10"] = 100 * int(c["top10_works"]) / row["works"] if row["works"] else None
            row["institutes"] = len(r["children"])
            row["pubs"] = round(row["works"] * cal["ratio"])
            if row["share10"] is not None:
                row["top10"] = round(max(0.5, cal["intercept"] + cal["slope"] * row["share10"]), 1)
        else:
            if row["works"]:
                row["pubs"] = round(row["works"] * rp["ratio"])
            if row["cite"]:
                row["top10"] = round(max(1.0, rp["fit"][0] * math.log(row["cite"]) + rp["fit"][1]), 1)
        tot = sum(row["fields"].values())
        if tot:
            fs = {FIELDS[k][0]: v / tot for k, v in row["fields"].items() if k in FIELDS}
            row["fields"] = dict(sorted(fs.items(), key=lambda kv: -kv[1]))
            d = defaultdict(float)
            for k, v in fs.items():
                d[next(dom for nm, dom in FIELDS.values() if nm == k)] += v
            row["domains"] = {k: round(d.get(k, 0), 3) for k in DOMAINS}
        rows.append(row)

    rows.sort(key=lambda r: -(r["pubs"] or 0))
    out = ROOT / "data" / "orgs.csv"
    cols = ["id", "name", "short", "cc", "country", "region", "type", "type_label", "ror", "wikidata", "openalex", "founded", "fame",
            "works", "works_source", "institutes", "cite", "share10", "pubs", "top10"] + [f"dom_{d.split()[0].lower()}" for d in DOMAINS] + ["top_fields", "desc"]
    with open(out, "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(cols)
        for r in rows:
            wr.writerow([(round(r[c], 2) if c == "share10" and r[c] is not None else r[c]) if c in r else "" for c in cols[:20]] + [r["domains"].get(d, "") for d in DOMAINS] +
                        ["; ".join(f"{k} {v:.0%}" for k, v in list(r["fields"].items())[:5]), r["desc"]])
    js = []
    for r in rows:
        js.append(dict(id=r["id"], name=r["name"], short=r["short"], cc=r["cc"], country=r["country"], region=r["region"],
                       type=r["type"], desc=r["desc"], founded=r["founded"], fame=r["fame"], works=r["works"], pubs=r["pubs"],
                       top10=r["top10"], share10=round(r["share10"], 1) if r["share10"] is not None else None,
                       cite=round(r["cite"], 2) if r["cite"] else None, institutes=r["institutes"],
                       source=r["works_source"] or None, fields=[[k, round(v, 3)] for k, v in list(r["fields"].items())[:8]],
                       domains=r["domains"] or None))
    have = sum(1 for r in rows if r["pubs"])
    meta = dict(built="2026-12-10", n=len(rows), with_data=have, types=O.TYPES, ratio=cal["ratio"] if cal else rp["ratio"],
                fit=rp["fit"], calibration=cal, fields=bool(lin),
                source="lineage" if any(r["works_source"] == "lineage" for r in rows) else ("institutes summed" if have else None))
    (ROOT / "orgs.js").write_text("window.ORGS = " + json.dumps(js, ensure_ascii=False, separators=(",", ":")) + ";\n" +
                                  "window.ORGS_META = " + json.dumps(meta, ensure_ascii=False, separators=(",", ":")) + ";\n")
    # home page preview: universities (log papers, top 10%) and organisations (log papers, top 10%, region, short name)
    t = (ROOT.parent / "world" / "data.js").read_text()
    wd = json.loads(t[t.index("{"): t.rindex("}") + 1])
    prev = dict(n=len(rows), unis=[[round(math.log10(u["raw"][0]), 2), round(u["raw"][1], 1)] for u in wd["unis"]
                                   if (u["raw"][0] or 0) > 0 and u["raw"][1] is not None],
                orgs=[[round(math.log10(r["pubs"]), 3), r["top10"], r["region"], r["short"]] for r in rows if r["pubs"] and r["top10"] is not None])
    (ROOT / "preview.js").write_text("window.ED_RES = " + json.dumps(prev, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print(f"{len(rows)} organisations; with research figures: {have}; source: {meta['source']}")
    for r in rows[:12]:
        if r["pubs"]:
            print(f"  {r['short']:<14} {r['pubs']:>7} papers  top10 {r['top10']}%  institutes {r['institutes']}")


if __name__ == "__main__":
    main()
