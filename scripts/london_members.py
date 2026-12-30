"""
A page of its own for each member of the University of London.

The federation page (london/index.html) puts all twelve members on one chart. These pages are the same chart with
one member's subjects on it, and each says in its own words what the federation is: a member is a university in its
own right, not a campus or a department. The data comes from scripts/programmes.py (build_member).

    python3 -I scripts/programmes.py london     # writes london/<key>/data.js for each member
    python3 -I scripts/london_members.py        # writes london/<key>/index.html
    python3 scripts/brand_head.py               # the head, the sitemap and the version stamps
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEYS = ["ucl", "kcl", "lse", "qmul", "city-st-georges", "st-georges", "royal-holloway",
        "goldsmiths", "birkbeck", "soas", "rvc", "central"]
SITE = "https://sthsci.github.io/cooked-whatif"


def one(key, src):
    blob = json.loads((ROOT / "london" / key / "data" / "programmes.json").read_text(encoding="utf-8"))
    meta, progs = blob["meta"], blob["programmes"]
    name, short, n = meta["uni"], meta["short"], len(progs)
    s = src
    def rep(old, new, count=1):
        nonlocal s
        assert s.count(old) == count, (key, s.count(old), old[:60])
        s = s.replace(old, new)
    def cut(start, end, new):
        nonlocal s
        i = s.index(start); j = s.index(end, i) + len(end)
        s = s[:i] + new + s[j:]

    subj = "subject" if n == 1 else "subjects"
    lede = (f"Every subject {short} teaches to enough graduates for the government to publish a figure, placed by how much of its graduates\u2019 "
            f"typical work AI can already do (\u2192) and what those graduates earn five years on (\u2191). {short} is one of the twelve members "
            f"of the University of London, each a university in its own right.")

    rep("<title>AI Exposure of Degrees at University of London Members</title>", f"<title>AI Exposure of {short} Degrees</title>")
    cut('<meta name="description" content="', '">', f'<meta name="description" content="{lede}">')
    cut('<h1 id="title">', "</h1>", f'<h1 id="title">How exposed to AI is <br>your {short} degree?</h1>')
    cut('<p class="lede">', "</p>", f'<p class="lede">{lede}</p>')
    rep('placeholder="Search, e.g. law or UCL"', f'placeholder="Search {short}\u2019s subjects"')
    if n <= 5:   # a specialist school: say why the chart is short, before anyone reads it as a verdict
        cut('<p class="lede">', "</p>",
            f'<p class="lede">{lede}</p>\n      <p class="lede">Only {"one subject appears" if n == 1 else f"{n} subjects appear"} here. '
            f'The government publishes a figure only where enough graduates studied a subject, and {short} teaches a narrow range of them '
            f'to a small number of people. That is a limit of the published data, not a measure of the place.</p>')
    # the federation, said plainly, where the method is explained
    rep('<section id="method">', '<section id="method">')
    i = s.index('<section id="method">')
    j = s.index('<div class="cols">', i) + len('<div class="cols">')
    s = s[:j] + (f'\n      <div><p><b>A university in its own right.</b> {name} is a member of the University of London, a federation of '
                 f'self-governing institutions, not a campus or a department of one. It admits its own students, teaches its own courses and '
                 f'awards degrees in its own name. The <a href="../">federation page</a> puts all twelve members on one chart; the other '
                 f'members are linked at the foot of this one.</p></div>') + s[j:]
    i = s.index("<!-- members -->"); j = s.index("<!-- /members -->") + len("<!-- /members -->")
    s = s[:i] + s[j:]                      # the list of all twelve belongs to the federation's page only
    # the other members, at the end of the page's own content
    links = " \u00b7 ".join(f'<a href="../{k}/">{NAMES[k]}</a>' for k in KEYS if k != key)
    rep("\n  <footer>", f'\n  <section class="others"><h2>The other members</h2><p class="sub">Each is a university in its own right, with its own page. '
                   f'<a href="../">All twelve on one chart</a>.</p><p>{links}</p></section>\n\n  <footer>')
    # everything it loads is one level further up, and the page is its own
    s = s.replace('data-current="london"', f'data-current="london-{key}"')
    s = s.replace('"../assets/', '"../../assets/').replace('data-base="../"', 'data-base="../../"')
    s = s.replace('"../methods/', '"../../methods/').replace('"../university/', '"../../university/').replace('"../world/', '"../../world/')
    s = s.replace('"../universities/', '"../../universities/').replace('href="../"', 'href="../../"')
    s = re.sub(r'(canonical" href="|og:url" content=")' + re.escape(f"{SITE}/london/") + '"', rf'\1{SITE}/london/{key}/"', s)
    s = s.replace('name="london-ai-exposure-map"', f'name="{key}-ai-exposure-map"')
    s = s.replace('data-term="Comments: University of London subjects and AI"', f'data-term="Comments: {short} subjects and AI"')
    s = s.replace(f"{SITE}/london</", f"{SITE}/london/{key}</")
    out = ROOT / "london" / key / "index.html"
    out.write_text(s, encoding="utf-8")
    return f"{key}: {n} {subj}"


NAMES = {}
if __name__ == "__main__":
    for k in KEYS:
        NAMES[k] = json.loads((ROOT / "london" / k / "data" / "programmes.json").read_text(encoding="utf-8"))["meta"]["short"]
    src = (ROOT / "london" / "index.html").read_text(encoding="utf-8")
    for k in KEYS:
        print(one(k, src))
