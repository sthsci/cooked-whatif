#!/usr/bin/env python3
"""Draw a sample of PhD holders per field from ORCID's public records, for the field comparison of the career paths page.

A field is what a person's own PhD entry says ("PhD in Mathematics", or a PhD at a "Department of Physics"), not what
they work on today, so people who have since left the subject are not lost by the search itself. The same phrases and
rules are used for every field.

Stages, each resumable. Results go to careers/data/raw/fields/, which git ignores.
  frame     every record that ORCID's public search finds for the phrases of a field (PHRASES x SUBJECTS)
  evidence  physics only: which records of the frame mention words typical of theory or of experiment, in the keywords
            or the titles of papers (one search per word; the papers themselves are not read)
  read      records in random order (fixed seed): the education section; if it holds a PhD in the field that ended in
            YEARS, also the employment section. Stops at --target people per field.

Only the education and employment sections are requested; a name that comes with an entry (its source) is not kept. Entries
are stored under a one-way hash. Anonymous, about one request a second for each run and at most two runs at a time; a 403 or 429 stops the run.
Run with python3 -I.

  python3 -I careers/scripts/orcid_fields.py frame evidence
  python3 -I careers/scripts/orcid_fields.py read --field maths computing physics life --target 1000 1000 2200 1200
"""
import argparse
import hashlib
import json
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw" / "fields"
API = "https://pub.orcid.org/v3.0"
UA = "cooked-whatif-site/1.0"
PAUSE = 0.9   # seconds from one request to the next; at most two runs at a time, so about two requests a second
YEARS = (2001, 2021)   # the PhD ended in these years, so everyone has had at least five years since

EN = ["PhD in {}", "PhD {}", "Ph.D. in {}", "Ph.D. {}", "Doctor of Philosophy in {}", "Doctor of Philosophy {}",
      "DPhil in {}", "Doctorate in {}"]
OTHER = {   # Spanish, Portuguese, French, Italian, German
    "es": ["Doctorado en {}", "Doctor en {}"], "pt": ["Doutorado em {}", "Doutoramento em {}"],
    "fr": ["Doctorat en {}", "Doctorat {}"], "it": ["Dottorato di ricerca in {}", "Dottorato in {}"],
    "de": ["Dr. rer. nat. {}", "Promotion {}"],
}
SUBJECTS = {
    "maths": {"en": ["Mathematics", "Pure Mathematics", "Applied Mathematics", "Mathematical Sciences"],
              "es": ["Matemáticas", "Ciencias Matemáticas"], "pt": ["Matemática", "Matemática Aplicada"],
              "fr": ["Mathématiques", "Mathématiques appliquées"], "it": ["Matematica"], "de": ["Mathematik"]},
    "computing": {"en": ["Computer Science", "Computing", "Informatics", "Computer Science and Engineering"],
                  "es": ["Informática", "Ciencias de la Computación"], "pt": ["Informática", "Ciência da Computação"],
                  "fr": ["Informatique"], "it": ["Informatica"], "de": ["Informatik"]},
    "physics": {"en": ["Physics", "Theoretical Physics", "Experimental Physics", "Particle Physics", "Applied Physics",
                       "Condensed Matter Physics", "High Energy Physics", "Nuclear Physics", "Mathematical Physics"],
                "es": ["Física", "Ciencias Físicas"], "pt": ["Física"], "fr": ["Physique", "Physique théorique"],
                "it": ["Fisica"], "de": ["Physik"]},
    "life": {"en": ["Immunology", "Neuroscience", "Cell Biology", "Molecular Biology", "Biochemistry", "Genetics",
                    "Microbiology", "Biology", "Biological Sciences", "Life Sciences"],
             "es": ["Biología", "Ciencias Biológicas"], "pt": ["Biologia", "Ciências Biológicas"], "fr": ["Biologie"],
             "it": ["Biologia"], "de": ["Biologie"]},
}
# words that tell theory from experiment, in keywords or paper titles
WORDS = {
    "theory": ['keyword:"theoretical physics"', 'keyword:"string theory"', 'keyword:"quantum field theory"',
               'keyword:"condensed matter theory"', 'keyword:"mathematical physics"', 'keyword:"theoretical particle physics"',
               'keyword:"general relativity"', 'keyword:"density functional theory"', 'keyword:"statistical physics"',
               'work-titles:"field theory"', 'work-titles:"gauge theory"', 'work-titles:supersymmetric',
               'work-titles:holographic', 'work-titles:"first principles"', 'work-titles:"ab initio"',
               'work-titles:"density functional"', 'work-titles:renormalization', 'work-titles:"lattice QCD"',
               'work-titles:"theory of"', 'work-titles:hamiltonian', 'work-titles:"mean field"', 'work-titles:cosmological'],
    "experiment": ['keyword:"experimental physics"', 'keyword:detectors', 'keyword:spectroscopy', 'keyword:"thin films"',
                   'keyword:"experimental particle physics"', 'keyword:nanofabrication', 'keyword:cryogenics',
                   'work-titles:"measurement of"', 'work-titles:"measurements of"', 'work-titles:"search for"',
                   'work-titles:detector', 'work-titles:spectroscopy', 'work-titles:fabrication', 'work-titles:"thin films"',
                   'work-titles:epitaxy', 'work-titles:"neutron scattering"', 'work-titles:"x ray diffraction"',
                   'work-titles:microscopy', 'work-titles:experimental', 'work-titles:synthesis', 'work-titles:fabricated',
                   'work-titles:"observation of"'],
}

PHD = re.compile(r"\bph\.?\s?d\b|\bd\.?\s?phil\b|doctor|doutor|dottor|\bdr\.?\s?(rer|sc|nat)|\bth[eè]se\b|promotion|promoci[oó]n", re.I)
NOT_PHD = re.compile(r"post[\s-]?doc|p[oó]s-?dou?tor|\bmaster|\bm\.?sc\b|bachelor|\bb\.?sc\b|doctor of medicine|\bm\.?d\.?\b(?!.*ph)|"
                     r"medical doctor|juris|not completed|unfinished|withdr[ae]w|ph\.?d\.? student.*visit|visiting|exchange|"
                     r"doctor of (education|business|engineering practice)|honou?r", re.I)
NAMES = {   # how a PhD entry names a field
    "maths": re.compile(r"\bmath|\bmatem|\bmathém|geometry|\balgebra|number theory|topology", re.I),
    "computing": re.compile(r"comput(er|ing|ational) sci|\bcomputing\b|\binformati(cs|k|que|ca)\b|inform[aá]tica|computer eng|"
                            r"ci[eê]ncias? da computa|ciencias de la computaci|artificial intelligence|machine learning|software eng", re.I),
    "physics": re.compile(r"\bphysic(s|al sciences)\b|\bphysik|\bphysique|\bf[ií]sicas?\b|cavendish|\bdamtp\b", re.I),
    "life": re.compile(r"immunol|neurosci|neurobiol|biolog|biochem|genetic|genomic|microbio|virolog|life sci|biosci|"
                       r"biomedical sci|physiolog|pharmacol|\bbiomed", re.I),
}
# words that make a PhD something else, field by field ("Mathematics Education", "Physics Engineering", "Medical Physics")
EDU = r"educa|p[ae]dagog|didact|history of|philosophy of (?!physic|math|comput|bio|immun|neuro|gen|micro|life)|teaching"
VETO = {
    "maths": re.compile(EDU + r"|engineer|ingenier|engenhar|economic|econom[ií]a|financ|biolog|biomath|bioinformat", re.I),
    "computing": re.compile(EDU + r"|chemi|econom|biolog|bioinformat|electric|electron(?!ic comp)|computational (phys|chem|math|mech)", re.I),
    "physics": re.compile(EDU + r"|engineer|ingenier|engenhar|chemi|qu[ií]mic|chimi|medical phys|geophys|geof[ií]s|biophys|biolog|"
                          r"physical (activity|therapy)|f[ií]sica (m[eé]dica|y deporte)|economic|earth sci|ocean", re.I),
    "life": re.compile(EDU + r"|engineer|ingenier|engenhar|(?<!bio)chemistry|\bqu[ií]mica|bioinformat|biostat|computational|ecolog|"
                       r"agricult|veterin|psycholog", re.I),
}


def fetch(url):
    """One request; None if ORCID has no such record."""
    for attempt in range(5):
        t = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                d = json.load(r)
            time.sleep(max(0.05, PAUSE - (time.time() - t)))
            return d
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                sys.exit(f"HTTP {e.code} from ORCID; stopping.")
            if e.code in (404, 409, 410):
                time.sleep(0.5)
                return None
        except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError):
            pass
        time.sleep(8 * (attempt + 1))
    sys.exit("ORCID did not answer five times; stopping.")


def search(q, cap=10000):
    """The record numbers a query finds, at most ORCID's limit of 10,000."""
    out, start, total = [], 0, None
    while total is None or start < min(total, cap):
        d = fetch(f"{API}/search/?" + urllib.parse.urlencode({"q": q, "start": start, "rows": 1000}))
        total = d["num-found"]
        out += [r["orcid-identifier"]["path"] for r in d.get("result") or []]
        start += 1000
    return out, total


def phrases(field):
    s = SUBJECTS[field]
    return [p.format(x) for x in s["en"] for p in EN] + [p.format(x) for l in OTHER for x in s[l] for p in OTHER[l]]


def frame(fields):
    for f in fields:
        p = RAW / f"frame_{f}.json"
        if p.exists():
            continue
        part = RAW / f"frame_{f}.part.json"   # what each phrase found, so that a stopped run can go on
        got, ps = json.loads(part.read_text()) if part.exists() else {}, phrases(f)
        for x in ps:   # one phrase to a question: ORCID fails on later pages of a question with several
            if x not in got:
                got[x], total = search(f'"{x}"')
                part.write_text(json.dumps(got))
                print(f"frame {f} {x}: {total}", flush=True)
        ids = set().union(*got.values())
        p.write_text(json.dumps(sorted(ids)))
        part.unlink()
        print(f"frame {f}: {len(ids)} records from {len(ps)} phrases", flush=True)


def evidence():
    p = RAW / "evidence_physics.json"
    E = json.loads(p.read_text()) if p.exists() else {}
    base = set(json.loads((RAW / "frame_physics.json").read_text()))
    # only records that name a physics PhD in one of the commoner ways, so that no word finds more than ORCID will list
    names = ["Physics", "Theoretical Physics", "Experimental Physics", "Applied Physics", "Particle Physics",
             "Condensed Matter Physics", "High Energy Physics", "Nuclear Physics"]
    guard = "(" + " OR ".join(f'"{t.format(n)}"' for n in names for t in EN[:4]) + ' OR "Doctor of Philosophy in Physics" OR ' \
            '"Doctor of Philosophy Physics" OR "Doctorado en Física" OR "Doctor en Física" OR "Doutorado em Física" OR ' \
            '"Doctorat Physique" OR "Doctorat en Physique" OR "Dottorato di ricerca in Fisica" OR "Dottorato in Fisica")'
    for side, qs in WORDS.items():
        for q in qs:
            if q in E:
                continue
            got, total = search(f"{q} AND {guard}")
            E[q] = {"side": side, "total": total, "ids": [i for i in got if i in base]}
            p.write_text(json.dumps(E))
            print(f"evidence {side} {q}: {total} found, {len(E[q]['ids'])} in the frame", flush=True)


def year(d):
    y = ((d or {}).get("year") or {}).get("value")
    return int(y) if y and str(y).isdigit() else None


def entries(d, kind):
    out = []
    for g in (d or {}).get("affiliation-group") or []:
        for s in g.get("summaries") or []:
            e = s.get(f"{kind}-summary") or {}
            org = e.get("organization") or {}
            dis = org.get("disambiguated-organization") or {}
            out.append({"kind": kind, "role": e.get("role-title"), "dept": e.get("department-name"), "org": org.get("name"),
                        "cc": (org.get("address") or {}).get("country"),
                        "dis": dis.get("disambiguated-organization-identifier"), "src": dis.get("disambiguation-source"),
                        "start": year(e.get("start-date")), "end": year(e.get("end-date"))})
    return out


def phd_field(e):
    """The fields a PhD entry names: its title first, and only if that names none of the four, its department."""
    for text in (e.get("role") or "", e.get("dept") or ""):
        hit = [f for f, r in NAMES.items() if r.search(text)]
        if hit:
            return hit if len(hit) > 1 or not VETO[hit[0]].search(text) else [hit[0], "other"]
    return []


def phd_of(ents, field):
    """The person's PhD entry in the field, if it is clear and ended in YEARS."""
    ph = [e for e in ents if PHD.search(e.get("role") or "") and not NOT_PHD.search(e.get("role") or "")]
    ph = [e for e in ph if e["end"] and phd_field(e) == [field]]
    ph.sort(key=lambda e: e["end"])
    return ph[0] if ph and YEARS[0] <= ph[0]["end"] <= YEARS[1] else None


def read(fields, targets, budget):
    # files per field, so that two runs can share the work (different fields, each about one request a second)
    done, kept, spent = {f: set() for f in fields}, {f: 0 for f in fields}, 0
    for f in fields:
        if (RAW / f"read_done_{f}.jsonl").exists():
            for l in open(RAW / f"read_done_{f}.jsonl"):
                d = json.loads(l)
                done[f].add(d["k"])
                kept[f] += d["kept"]
    todo = {}
    for f in fields:
        ids = json.loads((RAW / f"frame_{f}.json").read_text())
        random.Random(20261225).shuffle(ids)
        todo[f] = iter([i for i in ids if key(i) not in done[f]])
    # the fields take turns, a tenth of the target at a time, so that a run that stops early leaves a balanced sample
    for step in range(1, 11):
        for f in fields:
            while kept[f] < targets[f] * step / 10 and spent < budget:
                i = next(todo[f], None)
                if i is None:
                    break
                k, edu = key(i), entries(fetch(f"{API}/{i}/educations"), "education")
                spent += 1
                ph = phd_of(edu, f)
                if ph:
                    emp = entries(fetch(f"{API}/{i}/employments"), "employment")
                    spent += 1
                    with open(RAW / f"people_{f}.jsonl", "a") as o:
                        o.write(json.dumps({"k": k, "f": f, "phd": ph, "edu": edu, "emp": emp}, ensure_ascii=False) + "\n")
                with open(RAW / f"read_done_{f}.jsonl", "a") as o:
                    o.write(json.dumps({"k": k, "f": f, "kept": bool(ph), "n_edu": len(edu)}) + "\n")
                done[f].add(k)
                kept[f] += bool(ph)
            print(f"read {f}: {len(done[f])} read, {kept[f]} kept; {spent} requests this run", flush=True)


def key(i):
    return hashlib.sha256(("orcid:" + i).encode()).hexdigest()[:16]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stages", nargs="+", choices=["frame", "evidence", "read"])
    ap.add_argument("--field", nargs="*", default=list(SUBJECTS), choices=list(SUBJECTS))
    ap.add_argument("--target", type=int, nargs="*", default=[1000], help="people to keep, for all fields or for each in turn")
    ap.add_argument("--budget", type=int, default=20000, help="most reads in this run")
    a = ap.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    for s in a.stages:
        if s == "frame":
            frame(a.field)
        elif s == "evidence":
            evidence()
        else:
            read(a.field, dict(zip(a.field, a.target if len(a.target) > 1 else a.target * len(a.field))), a.budget)
    print("orcid_fields: done", flush=True)
