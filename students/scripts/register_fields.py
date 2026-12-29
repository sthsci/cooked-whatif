"""
Tell the rest of the site about the research-field pages that exist: the menu, the tags under each title, the search and
profiles, the link-preview cards, the home page and the README. Run after build_field.py, from anywhere:

    python3 students/scripts/register_fields.py

A field counts as existing when <field>/index.html and its words (field_texts) are there. Running it twice changes nothing.
"""
import csv, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
from fields import FIELDS, GROUPS, NAMES
from field_texts import TEXT

HERE = Path(__file__).resolve().parents[1]; SITE = HERE.parent; LIVE = "https://sthsci.github.io/cooked-whatif/students/"
WORD = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty twenty-one twenty-two twenty-three twenty-four twenty-five twenty-six".split()
# what the link preview shows: a caption for the picture, and the picture in words
CARD = {
    "mathematical-biology": ("Two chemicals that react and spread: spots nobody drew", "Spots that grew from two chemicals reacting and spreading in a dish"),
    "theoretical-physics": ("A magnet of 236,196 arrows at its critical temperature", "A square of 236,196 tiny magnets, dark or light, with patches of every size"),
    "cell-immunology": ("Neutrophils hunting bacteria in a drop of blood", "A drop of blood in which large cells, neutrophils, hunt small round bacteria"),
    "t-cells": ("Receptors that tell friend from foe by waiting", "Twelve T cell receptors: six meet the body's own peptides, six hold on to a foreign one"),
    "b-cells": ("B cells improving their antibodies, round by round", "240 B cells as coloured dots, spread out by how tightly their antibody holds a virus"),
    "nk-cells": ("Kill or spare? What an NK cell weighs up", "A natural killer cell touching another cell, above a balance of leave-it and go signals"),
    "particle-physics": ("Is that bump a particle, or only chance?", "A falling count of photon pairs with a small bump at one mass"),
    "polymers": ("Molecules linking arms until the soup turns to jelly", "Many small star-shaped molecules in a box, joined into one large network"),
    "optoelectronics": ("Dots a few nanometres wide, and the colours they give", "Two glowing flasks, the colour wanted beside the colour made, and the dots of one up close"),
    "nanocatalysis": ("Carbon monoxide and oxygen share a metal surface", "A metal surface almost covered by carbon monoxide, with a few atoms of oxygen"),
    "batteries": ("Lithium needles growing where it was charged too fast", "Branches of metal growing from the bottom of a cell towards the top"),
    "scientific-ml": ("A network that learns a swing, with and without the law", "A swing's angle over time: a few points, the true curve and a network's forecast"),
    "cancer-plasticity": ("Tumour cells that sleep through the drug", "A magnifier over a small tumour: large cells that are awake among small dark ones that sleep, above the count of cells over 100 days"),
    "ai-research": ("Bigger was supposed to be worse", "A wild curve that hits every one of twenty points and misses almost everything between them"),
    "nanomedicine": ("Where an injected dose goes, and how little arrives", "Dots leaving the blood for the liver and spleen, with a few of them reaching a tumour"),
    "cell-cycle": ("One chromosome that is not ready holds up the whole cell", "A cell in mitosis: chromosomes at the middle, most attached to both poles, one still waiting"),
    "developmental-biology": ("One gradient, three stripes, and whether they stay put", "A falling curve of one chemical over a row of cells, which take three colours from it"),
    "protein-design": ("Design a chain that folds, and keeps its shape", "A chain of light and dark beads on a grid, folded into a compact shape"),
    "ageing": ("Cure one disease, or age a little more slowly?", "300 lives as dots, piled up by age at death and coloured by cause, around an average of 82.7 years"),
    "quantum-computing": ("Below a threshold, more qubits make fewer mistakes", "A grid of qubits with one flipped, and an alarm on either side of it"),
    "fusion": ("How hot, how dense, how long: light the plasma", "A hot plasma in a doughnut-shaped machine, cut through, above bars of the heat that goes in and out"),
    "robotics": ("Why a pencil is harder to balance than a broom", "A long pole standing on a small cart, with an arrow to either side"),
    "climate-modelling": ("Turn the sun down a little and the ice does not stop", "A globe with an ice cap, sunlight coming in, some of it sent back, and heat going out"),
}
have = [k for k in FIELDS if (HERE / k / "index.html").exists() and k in TEXT]
groups = [[g, *[k for k in ks if k in have]] for g, ks in GROUPS]; order = [k for g in groups for k in g[1:]]
places = {k: list(csv.DictReader(open(HERE / k / "data" / "places.csv"))) for k in have}
N, total = WORD[len(have)], len({r["openalex"] for v in places.values() for r in v}); js = lambda x: json.dumps(x, ensure_ascii=False)


def edit(name, *steps):
    p = SITE / name; s = p.read_text()
    for pattern, new in steps:
        s, n = re.subn(pattern, lambda m: new(m) if callable(new) else new, s, flags=re.S)
        assert n == 1, (name, pattern[:70], n)
    p.write_text(s)


def block(s, line, lines):
    "every line of a field (line: a pattern with KEY) goes; the new ones stand where the first was"
    rx = re.compile("^" + line.replace("KEY", "(?:" + "|".join(FIELDS) + ")") + r"[^\n]*\n", re.M); at = rx.search(s).start(); out = rx.sub("", s)
    return out[:at] + "".join(l + "\n" for l in lines) + out[at:]


def sources(k):
    t = TEXT[k].get("checked", "") + TEXT[k].get("lab_src", ""); q = json.loads((HERE / "data" / "fields_queries.json").read_text())[k]
    return "claude openalex " + ("inspire " if "inspire" in q or "inspirehep" in t else "") + "ror " + ("pubmed " if "PubMed" in t else "") + "umap"


p = SITE / "assets" / "nav.js"; s = p.read_text()
s = block(s, r'    \["KEY", "students/', [f'    [{js(k)}, "students/{k}/", {js(FIELDS[k]["name"])}],' for k in order])
s = block(s, r'    "KEY": \["rated measured"', [f'    {js(k)}: ["rated measured", "{len(places[k])} places", "students/{k}", "{sources(k)}"],' for k in order])
s = re.sub(r"  const FIELDS = \[.*?\];\n", lambda m: f"  const FIELDS = {js(groups)};\n", s, count=1, flags=re.S)
s = re.sub(r'("\d+ student subjects, )[\w-]+( research fields")', lambda m: m[1] + N + m[2], s)
s = re.sub(r'(const TALK = \{ home: "The site", students: "Students by subject", (?:"?[\w-]+"?: "[^"]* students", )*).*?(\s*(?:retractions|careers|"new-logo"|imperial|atlas|world|visitors|methods|university)\b)', lambda m: m[1] + ", ".join(f"{js(k)}: {js(NAMES[k])}" for k in order) + "," + (m[2] if m[2][0].isspace() else " " + m[2]), s, count=1)
p.write_text(s)
edit("scripts/profiles.py", (r"\nFIELDS = \[.*?\]", f"\nFIELDS = {js(order)}"))
edit("scripts/brand_head.py", (r'ALT \|= \{"[a-z-]+": "[^"]+",\s+"[a-z-]+": [^{}]*\}\n(?=ALT \|= \{k: "A chart of \d+)', lambda m: "ALT |= {" + ",\n        ".join(f"{js(k)}: {js(CARD[k][1])}" for k in order) + "}\n"))
edit("assets/og/cards.html", (r"FIELD = \[[^\]]*\]", f"FIELD = {js(order)}"), (r'"rated measured", model, \{.*?\}\[key\]\]', lambda m: '"rated measured", model, ' + js({k: CARD[k][0] for k in order}) + "[key]]"),
     (r"( subjects and of researchers in )[\w-]+( fields)", lambda m: m[1] + N + m[2]))
edit("university/page.js", (r"( student subjects and )[\w-]+( research fields)", lambda m: m[1] + N + m[2]))
edit("methods/index.html", (r"<p>The [\w-]+ research fields work", f"<p>The {N} research fields work"), (r"( subjects and researchers in )[\w-]+( fields)", lambda m: m[1] + N + m[2]))
edit("students/index.html", (r'(<meta name="description" content="[^"]*researchers in )[\w-]+( fields)', lambda m: m[1] + N + m[2]), (r'(subjects are about students.{0,200}?)[A-Z][\w-]+((?:</\w+>)? are about research fields)', lambda m: m[1] + N.capitalize() + m[2]))
edit("index.html", (r"[\w-]+ research fields · \d+ places", f"{N.capitalize()} research fields · {total} places"), (r'All [\w-]+ fields</a>', f"All {N} fields</a>"))
edit("README.md", (r"\| \[[\w-]+ research fields\]\([^\n]*", f"| [{N.capitalize()} research fields]({LIVE}#fields) | Claude Opus 5.6's impressions of the researchers at {total} universities, hospitals, institutes and a few companies: " + "; ".join(f"**{g[0].lower() if g[0] != 'Physics & materials' else 'physics & materials'}**: " + ", ".join(f"[{FIELDS[k]['name']}]({LIVE}{k}/)" for k in g[1:]) for g in groups) + ". Each has aspects of its own, a small interactive model and paper counts to check the opinions against | [`students/`](students/README.md#research-fields) |"))
edit("students/README.md", (r"\n[\w-]+ fields, each with its own list of places", f"\n{N.capitalize()} fields, each with its own list of places"))
print(len(have), "fields,", total, "places"); print(" ".join(order))
