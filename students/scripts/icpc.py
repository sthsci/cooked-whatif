"""
ICPC World Finals record of each university on the students pages, 2016-2025 (ten finals, by contest year).

    python3 -I scripts/icpc.py --fetch RAW_DIR     # one standings page per year from cphof.org (its robots.txt allows it)
    python3 -I scripts/icpc.py RAW_DIR             # -> cs/data/sources/icpc_finals.csv; team members are never read

finals: how many of the ten it reached; medals: gold, silver and bronze; best: best rank; score: its mean finish over the ten
finals, 100 for first place, 0 for last or not there.
"""
import csv, html, re, subprocess, sys, time, unicodedata, urllib.parse
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
YEARS = range(2016, 2026)
# names on cphof.org that the general match below cannot see
ALIAS = {"tu-munich": ["Technische Universität München"], "unsw": ["The University of New South Wales", "UNSW Sydney"], "michigan": ["University of Michigan at Ann Arbor"],
         "illinois": ["University of Illinois Urbana-Champaign", "University of Illinois at Urbana-Champaign"], "epfl": ["Ecole Polytechnique Fédérale de Lausanne"],
         "mipt": ["Moscow Institute of Physics and Technology", "Moscow Institute of Physics & Technology"], "kth": ["KTH - Royal Institute of Technology"],
         "science-tokyo": ["Tokyo Institute of Technology", "Institute of Science Tokyo"], "hse": ["National Research University Higher School of Economics", "St. Petersburg Campus of Higher School of Economics", "HSE University"],
         "uc-berkeley": ["University of California at Berkeley", "University of California, Berkeley"], "york": [], "belgrade": ["University of Belgrade", "Faculty of Computer Science, Belgrade"], "sun-yat-sen": ["Zhongshan (Sun Yat-sen) University", "Sun Yat-sen University"], "ip-paris": ["Ecole Polytechnique", "École Polytechnique"], "monterrey-tec": ["ITESM Campus Monterrey"],
         "cairo": ["Cairo University - Faculty of Computers and Artificial Intelligence", "Faculty of Computers and Artificial Intelligence - Cairo University", "Cairo University", "Faculty of Engineering, Cairo University", "Cairo University - Faculty of Engineering"], "mansoura": ["Faculty of Engineering- Mansoura University"], "pisa": ["Università di Pisa"], "southeast-cn": ["Southeast University, China"],
         "bits-pilani": ["Birla Institute of Technology and Science, Pilani Campus", "Birla Institute of Technology & Science, Pilani Campus"], "northeastern-us": ["Northeastern University"], "korea-university": ["Korea University"], "ustc": ["University of Science and Technology of China"], "maryland": ["University of Maryland", "University of Maryland, College Park"], "technion": ["Technion - Israel Institute of Technology", "Technion"],
         "minnesota": ["University of Minnesota", "University of Minnesota - Twin Cities"], "vnu-hcmc": ["University of Science, VNU-HCM", "University of Science - VNU-HCM", "Ho Chi Minh City University of Technology"], "nycu-taiwan": ["National Chiao Tung University", "National Yang Ming Chiao Tung University"]}


def key(s):
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower().replace("ł", "l")
    return " ".join(w for w in re.sub(r"[^\w]+", " ", s).split() if w not in ("the", "of", "and", "at", "in"))


def standings(raw):
    for y in YEARS:
        t = (raw / f"{y}.html").read_text(); rows = []
        for tr in re.findall(r"<tr>(.*?)</tr>", t[t.find("Penalty"):], re.S):
            u = re.search(r'href="/university/([^"]+)"', tr); r = re.search(r'<td class="text-center text-nowrap"[^>]*>(.*?)</td>', tr, re.S)
            if u and r:
                rk = re.search(r"\d+", re.sub(r"<[^>]+>", "", r.group(1)))      # a shared rank reads "139 - 140": take the first
                rows.append((urllib.parse.unquote(html.unescape(u.group(1))), int(rk.group()) if rk else None, bool(re.search(r'title="(Gold|Silver|Bronze)"', tr))))
        n = len(rows)
        for name, rk, medal in rows:
            yield y, name, rk or n, medal, n     # "qualified" but no rank: counted as last


def main():
    raw = Path([a for a in sys.argv[1:] if not a.startswith("--")][0])
    if "--fetch" in sys.argv:
        raw.mkdir(parents=True, exist_ok=True)
        for y in YEARS:
            subprocess.run(["curl", "-s", "-m", "40", "-A", "cooked-whatif-site/1.0", f"https://cphof.org/standings/icpc/{y}", "-o", str(raw / f"{y}.html")], check=True); time.sleep(1)
    by = defaultdict(dict); teams = defaultdict(list)
    for y, name, rk, medal, n in standings(raw):
        teams[name].append((y, rk, medal, n)); by[key(name)][name] = 1
    out = []; used = defaultdict(list)
    for u in csv.DictReader(open(ROOT / "data" / "universities.csv")):
        names = ALIAS[u["id"]] if u["id"] in ALIAS else (u["icpc_names"].split("|") if u["icpc_names"] else list(by.get(key(u["name"]), {})))
        res = {}
        for nm in names:
            used[nm].append(u["id"])
            for y, rk, medal, n in teams.get(nm, []):
                s = 100 * (1 - (rk - 1) / (n - 1))
                if y not in res or s > res[y][0]:
                    res[y] = (s, rk, medal)
        out.append(dict(id=u["id"], finals=len(res), medals=sum(m for _, _, m in res.values()), best=min((r for _, r, _ in res.values()), default=""),
                        score=round(sum(s for s, _, _ in res.values()) / len(YEARS), 2), names="|".join(n for n in names if n in teams)))
    assert all(0 <= r["score"] <= 100 for r in out)
    assert all(len(v) == 1 for v in used.values()), "a team counted for two universities"
    with open(ROOT / "cs" / "data" / "sources" / "icpc_finals.csv", "w", newline="") as f:
        w = csv.DictWriter(f, out[0]); w.writeheader(); w.writerows(out)
    for r in sorted(out, key=lambda r: -r["score"])[:12]:
        print(r)
    print(sum(r["finals"] > 0 for r in out), "reached a final; none:", ", ".join(r["id"] for r in out if not r["finals"]))


if __name__ == "__main__":
    main()
