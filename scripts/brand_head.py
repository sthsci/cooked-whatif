"""
Gives every page the same head: icons, colours, the shared style and movement, its link preview (Open Graph, with the
picture that scripts/og_cards.py drew) and machine-readable citation data.

    python3 scripts/brand_head.py          # needs node, to read the registers in assets/nav.js and assets/sources.js

Run it after changing nav.js, brand.css, paint.js, motion.js, sources.js or find.js, or after adding a page. It writes the block
between <!-- brand --> and <!-- /brand --> at the end of each page's <head>, and stamps the address of every script and
style sheet of our own with ?v=<checksum>, so a browser never mixes a new page with an old copy of them. Everything else in
a page is left alone. It also writes the machine-readable citation of the whole site: CITATION.cff and .zenodo.json.
"""
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://sthsci.github.io/cooked-whatif/"
SHARED = ["nav.js", "brand.css", "paint.js", "motion.js", "sources.js", "find.js", "savechart.js"]
SKIP = {"cs/index.html"}                         # an old address that only redirects
LIVE = "/cooked-whatif/"                         # where the site sits on its host; only 404.html needs it, since any address can lead there

READ = """
const noop=()=>{}, el=new Proxy(function(){}, {get:(t,k)=>k==='readyState'?'loading':k===Symbol.toPrimitive?()=>'':el, apply:()=>el, construct:()=>el});
global.window={addEventListener:noop}; global.document=el; global.location={hostname:'',origin:'',pathname:'',hash:''}; global.matchMedia=()=>({matches:false}); global.addEventListener=noop; global.MutationObserver=class{observe(){}disconnect(){}};
require(process.argv[1]+'/assets/nav.js'); require(process.argv[1]+'/assets/sources.js');
const S=window.SiteNav; console.log(JSON.stringify({name:S.NAME,pages:S.PAGES,info:S.INFO,updated:S.UPDATED,edition:S.EDITION,doi:S.DOI,archive:S.ARCHIVE,sources:window.SOURCES}));
"""


# what the preview picture shows, for people who cannot see it
ALT = {"home": "A dodo drawn with 3,304 coloured dots, one for each university", "visitors": "A dodo drawn with 3,304 coloured dots, one for each university",
       "atlas": "A map of 3,990 dots, one for each university, coloured by region", "map": "The world map with a dot at each university, thickest over Europe, the east of China and the United States", "world": "Sliders for the weights of ten measures",
       "number-one": "Four example press releases, from Harvard as the world's #1 to Arts University Bournemouth with anything goes",
       "research": "A chart of papers against highly cited share: research organisations as diamonds among universities as dots",
       "university": "Forty-two lettered badges in the colours of their regions", "funding": "Bars of ERC grants at ten universities, Oxford and Cambridge the longest", "retractions": "The map of universities, darker where more papers were retracted",
       "new-logo": "The old logo of Imperial College London, in dark blue and light blue letters",
       "careers": "833 dots, one for each life scientist, with the 343 who went on to lead a group in salmon", "methods": "The four kinds of evidence: measured, modelled, AI-rated and pilot",
       "students": "A chart of universities: ratings in computer science against ratings in electrical engineering"}
ALT |= {"cell-immunology": "A drop of blood in which large cells, neutrophils, hunt small round bacteria",
        "t-cells": "Twelve T cell receptors: six meet the body's own peptides, six hold on to a foreign one",
        "b-cells": "240 B cells as coloured dots, spread out by how tightly their antibody holds a virus",
        "nk-cells": "A natural killer cell touching another cell, above a balance of leave-it and go signals",
        "cell-cycle": "A cell in mitosis: chromosomes at the middle, most attached to both poles, one still waiting",
        "developmental-biology": "A falling curve of one chemical over a row of cells, which take three colours from it",
        "cancer-plasticity": "A magnifier over a small tumour: large cells that are awake among small dark ones that sleep, above the count of cells over 100 days",
        "nanomedicine": "Dots leaving the blood for the liver and spleen, with a few of them reaching a tumour",
        "protein-design": "A chain of light and dark beads on a grid, folded into a compact shape",
        "ageing": "300 lives as dots, piled up by age at death and coloured by cause, around an average of 82.7 years",
        "theoretical-physics": "A square of 236,196 tiny magnets, dark or light, with patches of every size",
        "particle-physics": "A falling count of photon pairs with a small bump at one mass",
        "polymers": "Many small star-shaped molecules in a box, joined into one large network",
        "optoelectronics": "Two glowing flasks, the colour wanted beside the colour made, and the dots of one up close",
        "nanocatalysis": "A metal surface almost covered by carbon monoxide, with a few atoms of oxygen",
        "batteries": "Branches of metal growing from the bottom of a cell towards the top",
        "quantum-computing": "A grid of qubits with one flipped, and an alarm on either side of it",
        "fusion": "A hot plasma in a doughnut-shaped machine, cut through, above bars of the heat that goes in and out",
        "mathematical-biology": "Spots that grew from two chemicals reacting and spreading in a dish",
        "scientific-ml": "A swing's angle over time: a few points, the true curve and a network's forecast",
        "ai-research": "A wild curve that hits every one of twenty points and misses almost everything between them",
        "robotics": "A long pole standing on a small cart, with an arrow to either side",
        "climate-modelling": "A globe with an ice cap, sunlight coming in, some of it sent back, and heat going out"}
ALT |= {k: "A chart of 345 universities by two of Claude's ratings" for k in ("cs", "eee")}
ALT |= {k: "A chart of 345 universities by two of Claude's ratings" for k in ("biology", "aerospace", "agriculture", "applied-maths", "astronomy", "biochemistry", "biomedical-eng", "chemical-eng", "chemistry", "civil", "earth", "energy", "environment", "industrial", "materials", "mechanical", "neuroscience", "pharmacology", "physics", "pure-maths", "statistics")}
ALT |= {k: "A chart of programmes: AI exposure against typical pay" for k in ("imperial", "imperial-explore", "oxford", "cambridge", "london")}


def short(text, most=200):
    """The first sentences of a description, as many as fit; a long first sentence is cut at a comma or a space."""
    got = ""
    for part in re.findall(r".+?[.?!](?=\s|$)|.+$", text):
        if len(got) + len(part) > most:
            break
        got += part
    if len(got) >= 70:
        return got.strip()
    cut = text[:most]
    return cut[:max(cut.rfind(", "), cut.rfind(" ") if ", " not in cut[90:] else 0)].rstrip(" ,;:") + "…"


def preview(key, title, desc, url):
    if not (ROOT / "assets" / "og" / f"{key}.png").is_file():
        return []
    e, pic = html.escape, f"{SITE}assets/og/{key}.png"
    og = {"type": "website", "site_name": "High-Dimensional Universities", "title": title, "description": short(desc), "url": url, "image": pic, "image:width": 1200, "image:height": 630,
          "image:alt": ALT.get(key, "The map of 3,990 universities, with those of this edition in colour")}
    return [f'<link rel="canonical" href="{url}">', *[f'<meta property="og:{k}" content="{e(str(v))}">' for k, v in og.items()], '<meta name="twitter:card" content="summary_large_image">']


def pages():
    out = []
    for f in sorted(ROOT.rglob("*.html")):
        rel = f.relative_to(ROOT).as_posix()
        if rel in SKIP or re.search(r"(^|/)(scripts|og|sources|node_modules)/", rel) or rel.startswith("."):
            continue
        out.append((f, rel))
    return out


def ld(key, title, desc, url, reg):
    kinds, cover, folder, sources = reg["info"].get(key, ["", "", "", ""])
    if not kinds:
        return None
    src = [reg["sources"][k] for k in sources.split() if k in reg["sources"]]
    d = {"@context": "https://schema.org", "@type": "Dataset", "name": title, "description": desc, "url": url, "version": reg["edition"],
         "dateModified": reg["updated"], "isAccessibleForFree": True, "creator": {"@type": "Person", "name": "Jiggle Marsian"},
         "includedInDataCatalog": {"@type": "DataCatalog", "name": "High-Dimensional Universities", "url": SITE},
         "license": "https://github.com/sthsci/cooked-whatif#licences",
         "isBasedOn": [f"https://doi.org/{s[2]}" if s[2] else s[3] for s in src if s[2] or s[3]]}
    if key == "home":
        d["identifier"] = f"https://doi.org/{reg['doi']}"
    else:
        d["isPartOf"] = {"@type": "Dataset", "name": reg["name"], "identifier": f"https://doi.org/{reg['doi']}", "url": SITE}
    if folder:
        d["distribution"] = {"@type": "DataDownload", "contentUrl": f"https://github.com/sthsci/cooked-whatif/tree/main/{folder}", "encodingFormat": "text/csv"}
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def sitemap(reg):
    """sitemap.xml and robots.txt, so search engines see every page and the pages that are only data are left alone."""
    urls = []
    for f, rel in pages():
        if rel == "404.html":
            continue
        loc = SITE + ("" if rel == "index.html" else rel[:-len("index.html")] if rel.endswith("/index.html") else rel)
        urls.append(f"  <url><loc>{loc}</loc><lastmod>{reg['updated']}</lastmod></url>")
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(sorted(urls)) + "\n</urlset>\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")
    print(len(urls), "pages in sitemap.xml")


def cite(reg):
    """CITATION.cff (GitHub's "Cite this repository") and .zenodo.json (what Zenodo writes on the record when a release is archived)."""
    about = ("Research, citations, global profile, AI exposure, subject mix, fees and retractions of 3,990 universities in eight regions, put on one scale and drawn "
             "with PCA, UMAP, t-SNE and a Bonsai tree, with national research organisations alongside, and a language model's ratings of students by subject. "
             "Each page says which of its figures are measured, modelled or AI-rated.")
    words = ["higher education", "universities", "bibliometrics", "dimensionality reduction", "UMAP", "AI exposure", "retractions", "open data"]
    src, old = [s for s in reg["sources"].values() if s[2]], reg["archive"]
    q = lambda t: json.dumps(t, ensure_ascii=False)
    lines = ["# Written by scripts/brand_head.py", "cff-version: 1.2.0", 'message: "If you use this site or its data, please cite it as below, and the sources behind the figures you use."',
             "type: dataset", f"title: {q(reg['name'])}", f"version: {q(old['edition'])}", f"date-released: {old['date']}",
             "authors:", "  - family-names: Marsian", "    given-names: Jiggle", f"url: {q(SITE)}", 'repository-code: "https://github.com/sthsci/cooked-whatif"', "license: MIT",
             f"doi: {old['doi']}", "identifiers:", "  - type: doi", f"    value: {old['doi']}", f"    description: The archived edition {old['edition']}",
             "  - type: doi", f"    value: {reg['doi']}", "    description: All editions; leads to the newest", f"abstract: {q(about)}", "keywords:", *[f"  - {w}" for w in words], "references:"]
    for s in src:
        lines += ["  - type: generic", f"    title: {q(s[0])}", "    authors:", f"      - name: {q(s[5])}", f"    doi: {s[2]}"]
    (ROOT / "CITATION.cff").write_text("\n".join(lines) + "\n")
    z = {"title": reg["name"], "description": f"<p>{about}</p><p>Site: <a href=\"{SITE}\">{SITE}</a>. Code: MIT licence. Data: each source's own licence, listed on the site's methods page and in each folder's README.</p>",
         "upload_type": "dataset", "version": reg["edition"], "creators": [{"name": "Marsian, Jiggle"}], "access_right": "open", "license": "MIT", "language": "eng", "keywords": words,
         "related_identifiers": [{"identifier": SITE, "relation": "isSupplementTo", "scheme": "url"}] + [{"identifier": s[2], "relation": "isDerivedFrom", "scheme": "doi"} for s in src]}
    (ROOT / ".zenodo.json").write_text(json.dumps(z, ensure_ascii=False, indent=2) + "\n")


def main():
    reg = json.loads(subprocess.run(["node", "-e", READ, str(ROOT)], check=True, capture_output=True, text=True).stdout)
    v = hashlib.sha1(b"".join((ROOT / "assets" / n).read_bytes() for n in SHARED)).hexdigest()[:8]
    n = 0

    def stamp(f):
        """?v=<checksum> on each local script and style sheet; the shared ones carry the same one, because nav.js loads some of them itself."""
        def one(m):
            path = (ROOT / m[2].removeprefix(LIVE)) if m[2].startswith("/") else (f.parent / m[2]).resolve()
            if not path.is_file():
                return m[0]
            shared = path.parent == ROOT / "assets" and path.name in SHARED
            return f'{m[1]}{m[2]}?v={v if shared else hashlib.sha1(path.read_bytes()).hexdigest()[:8]}"'
        return one

    for f, rel in pages():
        s = f.read_text()
        m = re.search(r'id="nav" data-base="([^"]*)" data-current="([^"]*)"', s)
        if not m:
            print("no header in", rel); continue
        base, key = m.groups()
        a = base + "assets/"
        title = html.unescape(re.search(r"<title>(.*?)</title>", s, re.S).group(1)).strip()
        d = re.search(r'<meta name="description" content="([^"]*)"', s)
        url = SITE + re.sub(r"(^|/)index\.html$", r"\1", rel)
        desc = html.unescape(d.group(1)) if d else title
        data = ld(key, title, desc, url, reg)
        block = "\n".join(x for x in [
            "<!-- brand -->",
            f'<link rel="icon" href="{a}brand/favicon.svg" type="image/svg+xml">',
            f'<link rel="alternate icon" href="{a}brand/icon-32.png" sizes="32x32" type="image/png">',
            f'<link rel="apple-touch-icon" href="{a}brand/icon-180.png">',
            f'<link rel="manifest" href="{a}brand/site.webmanifest">',
            '<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">',
            '<meta name="theme-color" content="#172726" media="(prefers-color-scheme: dark)">',
            *preview(key, title, desc, url),
            f'<meta name="citation_title" content="{html.escape(title)}">' if data else "",
            '<meta name="citation_author" content="Marsian, Jiggle">' if data else "",
            f'<meta name="citation_publication_date" content="{reg["updated"].replace("-", "/")}">' if data else "",
            f'<meta name="citation_doi" content="{reg["doi"]}">' if key == "home" else "",
            f'<link rel="cite-as" href="https://doi.org/{reg["doi"]}">',
            f'<script src="{a}paint.js?v={v}"></script>',
            f'<link rel="stylesheet" href="{a}brand.css?v={v}">',
            f'<script src="{a}motion.js?v={v}" defer></script>',
            f'<script src="{a}savechart.js?v={v}" defer></script>',
            f'<script type="application/ld+json">{data}</script>' if data else "",
            "<!-- /brand -->"] if x)
        s = re.sub(r"<!-- brand -->.*?<!-- /brand -->\n?", "", s, flags=re.S)
        s = re.sub(r'<meta (?:property="og:[^"]*"|name="twitter:card") content="[^"]*">\n?', "", s)  # older, hand-written ones
        assert s.count("</head>") == 1, rel
        s = s.replace("</head>", block + "\n</head>")
        s = re.sub(r'(<script\b[^>]*?\bsrc="|<link rel="stylesheet" href=")([^":?]+\.(?:js|css))(?:\?v=\w+)?"', stamp(f), s)
        if s != f.read_text():
            f.write_text(s); n += 1
    cite(reg)
    sitemap(reg)
    print(len(pages()), "pages,", n, "changed; shared files", v)


if __name__ == "__main__":
    main()
