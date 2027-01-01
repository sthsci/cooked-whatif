"""
funding/data/*.csv -> funding/data.js, the file the research funding page reads.

    python3 -I funding/scripts/build.py
"""
import collections
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from more import COMPANIES, FOUNDATIONS, JSPS, SUMS

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "funding" / "data"
TEN, FIVE = (2016, 2025), (2021, 2025)
GTR = ["UKRI Gateway to Research", "https://gtr.ukri.org", "OGL v3.0"]
G360 = lambda u: ["its open grants file, in the 360Giving standard", u, "CC BY 4.0"]
GRIST = ["Europe PMC grant finder", "https://europepmc.org/grantfinder", ""]
OA = lambda what: [f"{what}, as read by OpenAlex", "https://openalex.org", "CC0"]
LEAD = "Each award counts for the organisation that leads it, in full, in the year it starts."
CHARITY = "Each grant counts for the university it was made to, in the year it starts."
# key in funding.csv, id, chip, full name, where, currency, what one grant is called, what is counted, source, note; group p: public funders, c: charities, foundations, academies, b: companies
F = [
    ("p", "ERC", "erc", "ERC", "European Research Council", "Europe", "€", "grants",
     "Starting, Consolidator, Advanced and Synergy Grants by year of the call. Each counts for its host in CORDIS; a Synergy Grant counts once for every host.",
     ["CORDIS, the EU's research projects", "https://cordis.europa.eu", "CC BY 4.0"],
     "CORDIS lists almost no grants in the United Kingdom for the calls of 2021 to 2023, or in Switzerland for 2021 to 2024: winners there were paid by their own governments instead, so both stand lower here than their researchers did. Proof of Concept grants are left out, and 2026 is not complete."),
    ("p", "UKRI", "ukri", "All of UKRI", "UK Research and Innovation, all councils together", "United Kingdom", "£", "awards",
     "Research grants, fellowships and innovation awards of the seven research councils, Innovate UK and the schemes they share. " + LEAD, GTR,
     "PhD studentships, training grants and open-access block grants are left out, and so is Research England's yearly block funding, which is not awarded project by project."),
    ("p", "AHRC", "ahrc", "AHRC", "Arts and Humanities Research Council", "United Kingdom", "£", "awards", LEAD, GTR, ""),
    ("p", "BBSRC", "bbsrc", "BBSRC", "Biotechnology and Biological Sciences Research Council", "United Kingdom", "£", "awards", LEAD, GTR,
     "A quarter of its awards go to institutes that are not universities, such as the John Innes Centre, Pirbright and Rothamsted."),
    ("p", "EPSRC", "epsrc", "EPSRC", "Engineering and Physical Sciences Research Council", "United Kingdom", "£", "awards", LEAD, GTR, ""),
    ("p", "ESRC", "esrc", "ESRC", "Economic and Social Research Council", "United Kingdom", "£", "awards", LEAD, GTR,
     "Three quarters of Essex's total is two national services it runs: the Understanding Society household survey and the UK Data Service."),
    ("p", "MRC", "mrc", "MRC", "Medical Research Council", "United Kingdom", "£", "awards", LEAD, GTR, "Programmes that the MRC runs in its own units and institutes, listed as intramural, are left out."),
    ("p", "NERC", "nerc", "NERC", "Natural Environment Research Council", "United Kingdom", "£", "awards", LEAD, GTR,
     "A fifth of its awards go to centres that are not universities, such as the British Antarctic Survey and the British Geological Survey."),
    ("p", "STFC", "stfc", "STFC", "Science and Technology Facilities Council", "United Kingdom", "£", "awards", LEAD, GTR, ""),
    ("p", "Innovate UK", "innovate", "Innovate UK", "Innovate UK", "United Kingdom", "£", "awards", LEAD + " Most of its awards are led by companies.", GTR, ""),
    ("p", "UKRI other", "ukri-wide", "Across councils", "UKRI schemes shared by the councils", "United Kingdom", "£", "awards",
     "Future Leaders Fellowships, the Horizon Europe guarantee, the Global Challenges and Industrial Strategy funds and others. " + LEAD, GTR, ""),
    ("p", "NIH", "nih", "NIH", "National Institutes of Health", "United States", "$", "new awards",
     "New and renewed awards, and all dollars paid in the US fiscal year, running awards included.",
     ["NIH RePORTER, ExPORTER files", "https://reporter.nih.gov/exporter", "public domain"],
     "Medical schools count with their university. Hospitals and medical centres that hold awards in their own name do not, such as Vanderbilt University Medical Center and Massachusetts General Hospital, where Harvard teaches: both universities stand lower for it."),
    ("p", "NSF", "nsf", "NSF", "National Science Foundation", "United States", "$", "new awards",
     "New grants and cooperative agreements, and all dollars committed in the US fiscal year, less money taken back.",
     ["USAspending.gov, award archive of December 2026", "https://www.usaspending.gov", "public domain"],
     "Running a national facility adds a lot: the University of Texas at Austin builds and runs supercomputers for the foundation, and Texas A&M ran its ocean drilling ship."),
    ("p", "RGC", "rgc", "RGC", "Research Grants Council", "Hong Kong", "", "projects",
     "Projects in the council's public enquiry system, by the year they start.", OA("Project enquiry system of the RGC"), "Counts only: the amounts are not in the open copy."),
    ("p", "KAKENHI", "kakenhi", "JSPS KAKENHI", "Grants-in-Aid for Scientific Research (科研費), Japan Society for the Promotion of Science (日本学術振興会)", "Japan", "¥", "projects",
     "Projects running in the fiscal years 2023 to 2025, each counted once a year, and their yearly amounts with overheads.",
     ["JSPS, allocation by institution", "https://www.jsps.go.jp/j-grantsinaid/27_kdata/", ""], ""),
    JSPS,
    ("p", "NSFC", "nsfc", "NSFC", "National Natural Science Foundation of China", "Mainland China", "", "projects",
     "Finished projects in the foundation's public database, by the year they started.", OA("NSFC database of finished projects"),
     "Only part of the picture: the public database holds a fraction of the projects funded, and almost none that started after 2020. Read the order, not the size."),
    ("p", "NRF-SG", "nrf-sg", "NRF", "National Research Foundation: NRF Fellows and Investigators", "Singapore", "", "fellows and investigators",
     "Everyone in the published lists of NRF Fellows and NRF Investigators, by class and host.", ["National Research Foundation", "https://www.nrf.gov.sg", ""],
     "People, not money: the foundation publishes no amounts by university. Duke-NUS counts with the National University of Singapore."),
    ("p", "KRD", "nrf-kr", "Central government", "Research funding from central government, as surveyed by the National Research Foundation of Korea", "South Korea", "₩", "projects",
     "One survey year. Projects and money are the published figures per full-time academic, multiplied by the number of academics.",
     ["NRF Korea, open file on data.go.kr", "https://www.data.go.kr/data/15153458/fileData.do", "no restrictions"],
     "This is money from all ministries, not only the foundation's own grants, so it is a wider measure than those of other places."),
    ("p", "NSTC", "nstc", "NSTC", "National Science and Technology Council", "Taiwan", "NT$", "projects",
     "Research projects approved in the year, and the money approved for them.", ["NSTC statistics database", "https://wsts.nstc.gov.tw/STSWeb/academia/AcademiaInquire.aspx?language=E&sys=PR", ""],
     "Universities that have merged are added together."),
    ("c", "Wellcome", "wellcome", "Wellcome", "Wellcome Trust", "United Kingdom", "£", "grants", "Each grant counts for the organisation it was made to, in the year of the award.",
     G360("https://wellcome.org/grant-funding/funded-people-and-projects"), "One award can move a university a long way: nearly all of Boston University's total is CARB-X, a fund for new antibiotics that it runs for others."),
    ("c", "Leverhulme", "leverhulme", "Leverhulme", "Leverhulme Trust", "United Kingdom", "£", "awards",
     "Project grants, fellowships, prizes, professorships and research centres, by year of the award.", ["Leverhulme Trust, grants awarded", "https://www.leverhulme.ac.uk", ""],
     "About a third of the awards, among them Early Career Fellowships, prizes and research centres, are listed without an amount, so the count says more than the money."),
    ("c", "RS", "royal-society", "Royal Society", "Royal Society fellowships", "United Kingdom", "", "fellowships",
     "Research fellowships named in the society's own announcements, by host.", ["Royal Society, news announcements", "https://royalsociety.org/news/", ""],
     "The society is an academy, and most of this money comes from government. The lists for 2021 to 2023 are nearly all missing, so this is a sample. It covers University Research, Dorothy Hodgkin, Sir Henry Dale, Newton, Wolfson and Faraday fellowships, and those it runs with the Leverhulme Trust."),
    ("c", "CRUK", "cruk", "Cancer Research UK", "Cancer Research UK", "United Kingdom", "", "grants", CHARITY, GRIST, "No amounts are published there."),
    ("c", "BHF", "bhf", "British Heart Foundation", "British Heart Foundation", "United Kingdom", "£", "grants", CHARITY, GRIST, ""),
    ("c", "Wolfson", "wolfson", "Wolfson", "Wolfson Foundation", "United Kingdom", "£", "grants", "Each grant counts for the organisation it was made to, in the year of the award.",
     G360("https://www.wolfson.org.uk"), "Three quarters of its grants go to others, such as museums and hospitals."),
    ("c", "Nuffield", "nuffield", "Nuffield", "Nuffield Foundation", "United Kingdom", "£", "grants", "Each grant counts for the organisation it was made to, in the year of the award.",
     G360("https://www.nuffieldfoundation.org"), ""),
    ("c", "Gates", "gates", "Gates Foundation", "Gates Foundation", "United States", "$", "grants", "Each grant counts for the organisation it was made to, in the year the money was committed.",
     ["Gates Foundation, committed grants", "https://www.gatesfoundation.org/about/committed-grants", ""],
     "Grants for teaching, health programmes and policy are in here too, not only research. Two grants for one study of health around the world are a third of the University of Washington's total."),
    ("c", "Diabetes UK", "diabetes-uk", "Diabetes UK", "Diabetes UK", "United Kingdom", "£", "grants", CHARITY, GRIST, ""),
    ("c", "Blood Cancer UK", "blood-cancer-uk", "Blood Cancer UK", "Blood Cancer UK", "United Kingdom", "", "grants", CHARITY, GRIST, "No amounts are published there."),
    ("c", "Breast Cancer Now", "breast-cancer-now", "Breast Cancer Now", "Breast Cancer Now", "United Kingdom", "", "grants", CHARITY, GRIST, "Few of the amounts are published, so only the grants are ranked."),
    ("c", "Worldwide Cancer Research", "wcr", "Worldwide Cancer Research", "Worldwide Cancer Research", "United Kingdom", "£", "grants", CHARITY, GRIST, ""),
    ("c", "Alzheimer's Society", "alzheimers", "Alzheimer's Society", "Alzheimer's Society", "United Kingdom", "£", "grants", CHARITY, GRIST, "The open list thins out after 2018."),
    ("c", "Parkinson's UK", "parkinsons", "Parkinson's UK", "Parkinson's UK", "United Kingdom", "£", "grants", CHARITY, GRIST, "The open list ends in 2019."),
    *FOUNDATIONS,
    *COMPANIES,
]
COUNCILS = ["AHRC", "BBSRC", "EPSRC", "ESRC", "MRC", "NERC", "STFC", "Innovate UK", "UKRI other"]


def main():
    W = {r["id"]: r for r in csv.DictReader(open(ROOT / "world/data/world.csv", encoding="utf8"))}
    ed = {}
    for r in W.values():
        ed.setdefault(r["country"], r["ed"])
    ed |= {"Mainland China": "ea", "Puerto Rico": "na", "Georgia": "eu", "Liechtenstein": "eu"}
    cells, total, uni = collections.defaultdict(list), collections.defaultdict(list), {}
    for r in csv.DictReader(open(D / "funding.csv", encoding="utf8")):
        uni[r["university_id"]] = (r["university"], r["place"])
        for f in [r["funder"]] + (["UKRI"] if r["funder"] in COUNCILS else []):
            cells[f].append((r["university_id"], int(r["year"] or 0), int(r["grants"]), float(r["amount"])))
    for r in csv.DictReader(open(D / "funding_totals.csv", encoding="utf8")):
        for f in [r["funder"]] + (["UKRI"] if r["funder"] in COUNCILS else []):
            total[f].append((int(r["year"] or 0), int(r["grants"]), float(r["amount"])))
    used, unis, out = {}, [], []
    def index(u):
        if u not in used:
            used[u] = len(unis)
            n, p = uni[u]
            site = W.get(u)
            short = (site or {}).get("short") or ""
            unis.append([u if site else "", n, short if short and short != n and "(" not in short else "", p, (site or {}).get("ed") or ed.get(p, "")])
        return used[u]
    for g, key, fid, chip, full, place, cur, noun, what, src, note in F:
        rows = [c for c in cells[key] if c[2] or c[3]]
        ys = sorted({y for y, n, a in total[key] if y and y <= 2026 and (n or a)})
        lo, hi = min(ys), max(ys)
        wins = [] if key in ("KAKENHI", "KRD", "RS", "NSFC", "JSPS fellowships", "REF business", "REF charities") else [(max(lo, a), min(hi, b)) for a, b in (TEN, FIVE) if lo <= a + 2 and hi >= b - 1]
        wins = ([(lo, hi)] if (lo, hi) not in wins else []) + wins
        acc = collections.defaultdict(lambda: [[0, 0.0] for _ in wins])
        for u, y, n, a in rows:
            for k, (p, q) in enumerate(wins):
                if p <= y <= q or (k == 0 and not y) or (k == 0 and wins[0] == (lo, hi) and (y < lo or y > hi)):
                    acc[u][k][0] += n
                    acc[u][k][1] += a
        every = [[sum(n for y, n, a in total[key] if p <= y <= q or (k == 0 and wins[0] == (lo, hi))), round(sum(a for y, n, a in total[key] if p <= y <= q or (k == 0 and wins[0] == (lo, hi))) / 1e3)] for k, (p, q) in enumerate(wins)]
        if key == "RS":   # the announcements also hold headings that are not hosts: no total
            every = [None]
        R = [[index(u)] + [x for n, a in v for x in (n, max(0, round(a / 1e3)) if cur else 0)] for u, v in acc.items() if any(n > 0 or a > 500 for n, a in v)]
        R.sort(key=lambda r: (-r[2] if cur else -r[1], -r[1]))
        real = [(min(y for y in ys if y >= p), max(y for y in ys if y <= q)) for p, q in wins]      # some are surveyed every other year
        label = ["One survey year"] if key == "KRD" else ["2013–2020"] if key.startswith("REF") else [f"{p}–{q}" for p, q in real]
        usual = next((k for k, (p, q) in enumerate(wins) if p >= 2016 and q <= 2025 and q - p >= 6), 0)
        out.append(dict(id=fid, g=g, chip=chip, name=full, place=place, cur=cur, noun=noun, what=what, src=src, note=note, wins=label, d=usual, sum=int(key in SUMS), all=every, rows=R))
    places = [[r["place"], int(r["grants"]), round(float(r["amount"]) / 1e3), int(r["population_2024"] or 0), ed.get(r["place"], "")] for r in csv.DictReader(open(D / "erc_places.csv", encoding="utf8"))
              if int(r["grants"]) >= 5 and r["place"] not in ("United States", "Canada", "Australia")]
    data = dict(councils=[f[2] for f in F if f[1] in COUNCILS], unis=unis, funders=out, places=places)
    (ROOT / "funding" / "data.js").write_text("window.FUNDING = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf8")
    print(len(unis), "universities,", sum(1 for u in unis if u[0]), "on the site;", len(out), "funders;", (ROOT / "funding" / "data.js").stat().st_size // 1024, "KB")
    for f in out:
        k = 0
        print(f"{f['id']:18}{f['wins']} {len(f['rows'])} unis, top:", "; ".join(f"{unis[r[0]][1][:24]} {r[1]}/{r[2] / 1e3:,.0f}m" for r in f["rows"][:4]))


if __name__ == "__main__":
    main()
