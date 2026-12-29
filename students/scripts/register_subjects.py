"""
Tell the rest of the site about the student-subject pages that exist: the menu, the tags under each title, the search and
profiles, the link-preview cards, the page views, how many there are wherever a page says so, and the README tables.
Run after build.py (every subject, then "hub"), from anywhere:

    python3 students/scripts/register_subjects.py

A subject counts as existing when <subject>/index.html is there. Running it twice changes nothing.
"""
import csv, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
from subjects import GROUPS, SUBJECTS, ready

HERE = Path(__file__).resolve().parents[1]; SITE = HERE.parent; js = lambda x: json.dumps(x, ensure_ascii=False)
LIVE = "https://sthsci.github.io/cooked-whatif/students/"
LABEL = {"eee": "Electrical & electronic engineering", "pure-maths": "Pure mathematics", "applied-maths": "Applied mathematics"}   # where the page's own name reads oddly in a list
have = ready(); N = len(have); groups = [[g[0], *[k for k in g[1:] if k in have]] for g in GROUPS]; ALL = "|".join(SUBJECTS)
D = {k: json.loads(re.search(r"window\.DATA = (.*);", (HERE / k / "data.js").read_text(), re.S).group(1)) for k in have}
label = lambda k: LABEL.get(k, SUBJECTS[k]["name"]); quote = lambda k: k if re.fullmatch(r"\w+", k) else js(k)
FIRST = ("cs", "eee")                                           # their INFO lines name other sources


def edit(name, *steps):
    p = SITE / name; s = p.read_text()
    for pattern, new in steps:
        s, n = re.subn(pattern, lambda m: new, s, flags=re.S)
        assert n >= 1, (name, pattern[:70])
    p.write_text(s)


p = SITE / "assets" / "nav.js"; s = p.read_text()
rx = re.compile(rf'^    \["(?:{ALL})", "students/[^\n]*\n', re.M); at = rx.search(s).start(); s = rx.sub("", s)
s = s[:at] + "".join(f'    [{js(k)}, "students/{k}/", {js(label(k))}],\n' for k in have) + s[at:]
old = {k: m for k in FIRST for m in re.findall(rf'^    {k}: \["rated measured", "[^"]*", "[^"]*", "([^"]*)"\],\n', s, re.M)}
rx = re.compile(rf'^    "?(?:{ALL})"?: \["rated measured"[^\n]*\n', re.M); at = rx.search(s).start(); s = rx.sub("", s)
s = s[:at] + "".join(f'    {quote(k)}: ["rated measured", "{D[k]["stats"]["n"]} universities, {D[k]["stats"]["companies"]} companies", "students/{k}", "{old.get(k, "claude openalex ror wikidata orcid umap leiden")}"],\n' for k in have) + s[at:]
s, n = re.subn(r"  const STUDENT_GROUPS = \[.*?\];\n", lambda m: f"  const STUDENT_GROUPS = {js(groups)};\n", s, count=1, flags=re.S); assert n == 1
s, n = re.subn(r'"\d+ student subjects, ', f'"{N} student subjects, ', s); assert n == 1
s, n = re.subn(r'(const TALK = \{ home: "The site", students: "Students by subject", )(?:"?(?:' + ALL + r')"?: "[^"]*", )*', lambda m: m[1] + "".join(f'{quote(k)}: "{label(k) if k != "eee" else "EEE"} students", ' for k in have), s, count=1); assert n == 1
p.write_text(s)

edit("scripts/profiles.py", (r"\nSUBJECTS = \[.*?\]", f"\nSUBJECTS = {js(have)}"))
edit("scripts/brand_head.py", (r'by two of Claude\'s ratings" for k in \("biology".*?\)\}', "by two of Claude's ratings\" for k in (" + ", ".join(js(k) for k in sorted(set(have) - set(FIRST), key=lambda k: (k != "biology", k))) + ")}"))
low = lambda k: label(k)[0].lower() + label(k)[1:]
edit("assets/og/cards.html", (r"const NEW = \{.*?\}", "const NEW = " + js({k: low(k) for k in have if k not in FIRST})), (r"students in (?:nine|\d+) subjects and of", f"students in {N} subjects and of"))
edit("visitors/index.html", (r"const SUBJECTS = \[.*?\]", f"const SUBJECTS = {js(['students', *have])}"))
edit("university/page.js", (r"\d+ student subjects and", f"{N} student subjects and"))
MORE = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen".split()[N - 9]           # nine until 29 December 2026
edit("methods/index.html", (r"\w+ more student subjects(?:, so that science and engineering are covered)?", f"{MORE.capitalize()} more student subjects" + (", so that science and engineering are covered" if N == len(SUBJECTS) else "")), (r"students in \d+ subjects and", f"students in {N} subjects and"))
edit("students/index.html", (r"students in \d+ subjects of", f"students in {N} subjects of"), (r"\d+ subjects are about students", f"{N} subjects are about students"))
edit("index.html", (r"\d+ subjects · 345", f"{N} subjects · 345"))
used = sum(r["group"] in set().union(*(SUBJECTS[k]["companies"] for k in have)) for r in csv.DictReader(open(HERE / "data" / "sources" / "company_totals.csv")))
links = "; ".join(f"**{g[0].replace('Computing', 'computing') if g[0][0] == 'C' else g[0][0].lower() + g[0][1:]}**: " + ", ".join(f"[{low(k)}]({LIVE}{k}/)" for k in g[1:]) for g in groups if g[1:])
edit("README.md", (r"in \d+ subjects: [^\n]*?(?=, set against measured facts)", f"in {N} subjects: {links}"), (r"studied at \d+|people at \d+ companies", f"people at {used} companies"))
name = lambda k: SUBJECTS[k]["name"]; pc = lambda v: f"{round(100 * v)}%"


def row(k):
    S = D[k]["stats"]; icc = {a: v for a, v in S["icc"].items() if a != "know"}; a = min(icc, key=icc.get)
    return f"| [{name(k)}]({LIVE}{k}/) (`{k}/`) | {S['n']} | {len(D[k]['aspects'])} | {len(D[k]['record'])} | {S['companies']} | {S['low']} | {icc[a]:.2f} ({a}) to {max(icc.values()):.2f} | {pc(S['within5'])} |"


edit("students/README.md", (r"in \d+ subjects, one at a time", f"in {N} subjects, one at a time"), (r"(?<=\|---\|---\|---\|---\|---\|---\|---\|---\|\n).*?(?=<!-- /subjects -->)", "".join(row(k) + "\n" for k in have)))
print(N, "subjects:", " ".join(have)); print("waiting for data:", " ".join(k for k in SUBJECTS if k not in have) or "none")
