"""
The site's logo: a dodo, traced from the site's own map.

UMAP places every university near the ones most like it. A UMAP has no up or down, so it may be turned; turned by
120 degrees, the outline of the December 2026 map is a bird standing on one leg. This script draws it:

  from the map   the outline of the body: the 3,304 dots are blurred, the edge of the cloud is traced and smoothed
  by hand        what a map cannot have: the bare face, eye, bill, tail curls, wing and toes

The map changes whenever it is rebuilt, so the logo is frozen: this script was run once, on edition 2026.12, and its
output is committed. Rerunning it on a newer map gives another animal, or none.

    python3 scripts/logo.py          # needs numpy, scipy, contourpy, Pillow, and Chrome for the PNG icons
    python3 scripts/logo.py --mark      # only copies the finished drawing into assets/nav.js
    python3 scripts/logo.py --colours   # draws every file again from the stored outline, after a change of colours
    python3 scripts/logo.py --groups    # gives every dot of the home page's map its present profile group; run after world/scripts/embed_world.py

Writes assets/brand/: dodo.svg, dodo-dark.svg, dodo-mono.svg, favicon.svg, icon-*.png and dodo-map.js (the turned map
itself, for the home page), and puts the drawing into assets/nav.js.
"""
import csv
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from contourpy import contour_generator
from scipy.ndimage import gaussian_filter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "brand"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
TURN = 120        # degrees
BLUR, EDGE = 11, .11   # width of the blur (on a grid of 500 cells across 3 units) and the density that counts as the edge
HARMONICS = 14    # how much of the outline's wobble is kept
K = 100 / 2.24    # map units to the drawing's 100 x 100 box


# ------------------------------------------------------------------ from the map
def turned():
    rows = list(csv.DictReader(open(ROOT / "world" / "data" / "atlas.csv")))
    p = np.array([[float(r["umap1"]), float(r["umap2"])] for r in rows])
    p -= p.mean(0)
    p /= np.abs(p).max()
    t = math.radians(TURN)
    return rows, p @ np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]])


def outline(p, n=600, r=1.5):
    h, _, _ = np.histogram2d(p[:, 1], p[:, 0], bins=n, range=[[-r, r]] * 2)
    g = gaussian_filter(h, BLUR * n / 500)
    g /= np.percentile(g[g > 1e-9], 97)
    a = np.linspace(-r, r, n)
    line = max(contour_generator(a, a, g).lines(EDGE), key=len)
    # keep the slow part of the outline: the first harmonics of the closed curve
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
    t = np.linspace(0, d[-1], 720, endpoint=False)
    f = np.fft.fft(np.interp(t, d, line[:, 0]) + 1j * np.interp(t, d, line[:, 1]))
    f[np.abs(np.fft.fftfreq(720, 1 / 720)) > HARMONICS] = 0
    z = np.fft.ifft(f)
    return np.c_[z.real, z.imag]


def x(v): return (v + 1.0) * K
def y(v): return (.97 - v) * K
def pts(*a): return " ".join(f"{x(u):.1f} {y(v):.1f}" for u, v in a)


def regroup():
    """The dots stay where they were; which profile group each university is in changes whenever the groups are made again."""
    f = OUT / "dodo-map.js"; text = f.read_text(); head, d = text[:text.index("window.DODO")], json.loads(re.search(r"window\.DODO = (\{.*\});", text, re.S).group(1))
    now = {r["id"]: r["km_group_name"] for r in csv.DictReader(open(ROOT / "world" / "data" / "atlas.csv"))}
    names = list(dict.fromkeys(now.values())); ids = (OUT / "dodo-ids.txt").read_text().split()        # the universities of the dots, in their order
    assert len(ids) == len(d["g"]) and len(names) < 10
    d["groups"], d["g"] = names, "".join(str(names.index(now[i])) for i in ids)
    f.write_text(head + "window.DODO = " + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n"); print(len(ids), "dots,", names)


def closed_curve(s, n=30):
    """The outline as n smooth Bezier pieces."""
    c = np.r_[s, s[:1]]
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    t = np.linspace(0, d[-1], n, endpoint=False)
    p = np.c_[x(np.interp(t, d, c[:, 0])), y(np.interp(t, d, c[:, 1]))]
    o = f"M{p[0][0]:.1f} {p[0][1]:.1f}"
    for i in range(n):
        a, b, e, g = p[i - 1], p[i], p[(i + 1) % n], p[(i + 2) % n]
        q, r = b + (e - a) / 6, e - (g - b) / 6
        o += f"C{q[0]:.1f} {q[1]:.1f} {r[0]:.1f} {r[1]:.1f} {e[0]:.1f} {e[1]:.1f}"
    return o + "Z"


# ------------------------------------------------------------------ by hand, in map units
def path(start, *segs, close=True):
    return "M" + pts(start) + "".join("C" + pts(*s) for s in segs) + ("Z" if close else "")


def curl(cx, cy, s, deg):
    """One tail plume: a comma that starts at (cx, cy) and curls over."""
    c, q = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    f = lambda u, v: (cx + s * (u * c + v * q), cy + s * (u * q - v * c))
    return path(f(0, -.12), (f(.35, -.20), f(.85, -.05), f(1.0, .30)), (f(1.08, .55), f(.80, .72), f(.62, .52)),
                (f(.80, .52), f(.86, .36), f(.74, .24)), (f(.55, .08), f(.25, .10), f(0, .14)))


HAND = {
    "bill": path((.58, .52), ((.76, .54), (.88, .41), (1.0, .42)), ((1.14, .43), (1.21, .32), (1.19, .16)),
                 ((1.17, .03), (1.11, -.07), (1.04, -.13)), ((1.04, -.02), (1.0, .06), (.92, .08)),
                 ((.82, .11), (.72, .02), (.56, .02)), ((.69, .18), (.70, .38), (.58, .52))),
    "hook": path((.93, .415), ((.96, .42), (.98, .42), (1.0, .42)), ((1.14, .43), (1.21, .32), (1.19, .16)),
                 ((1.17, .03), (1.11, -.07), (1.04, -.13)), ((1.04, -.02), (1.0, .06), (.92, .08)),
                 ((.97, .18), (.98, .30), (.93, .415))),
    "mouth": path((.71, .26), ((.83, .23), (.95, .26), (1.06, .17)), close=False),
    "face": path((.60, .555), ((.50, .60), (.30, .58), (.25, .44)), ((.20, .28), (.32, .14), (.47, .09)),
                 ((.53, .07), (.58, .04), (.60, .02)), ((.70, .18), (.71, .38), (.60, .555))),
    "tail": curl(-.80, .24, .36, 140) + curl(-.86, .12, .36, 172) + curl(-.82, .0, .30, 204),
    "wing": path((-.40, .16), ((-.46, -.12), (-.24, -.34), (.10, -.24)), ((-.02, -.20), (-.06, -.16), (-.08, -.10)),
                 ((-.14, -.10), (-.2, -.08), (-.22, -.02)), ((-.28, .0), (-.36, .06), (-.40, .16))),
    "toes": f"M{pts((.08, -1.08))}L{pts((.36, -1.17))}M{pts((.08, -1.08))}L{pts((.10, -1.21))}M{pts((.08, -1.08))}L{pts((-.16, -1.17))}",
}
EYE = (round(x(.43), 1), round(y(.36), 1))
# Paul Tol's "medium-contrast" and "high-contrast" schemes, the same as --dodo-… in assets/brand.css
LIGHT = dict(body="#004488", face="#aaccee", bill="#eecc66", hook="#bb5566", toes="#ddaa33", tail="#6699cc", wing="#6699cc", white="#ffffff", line="#0b1f3a")
DARK = dict(LIGHT, body="#6699cc", face="#cceeff", bill="#eecc66", hook="#ee8866", toes="#eecc66", tail="#aaccee", wing="#cceeff", line="#0e151f")


def drawing(d, c, mouth=True):
    """The bird. c gives a colour for each part: hex values, or CSS variables for the copy inside the pages."""
    return (f'<path d="{d["tail"]}" fill="{c["tail"]}"/><path d="{d["body"]}" fill="{c["body"]}"/><path d="{d["face"]}" fill="{c["face"]}"/>'
            f'<path d="{d["toes"]}" stroke="{c["toes"]}" stroke-width="4.4" stroke-linecap="round" fill="none"/>'
            f'<path d="{d["bill"]}" fill="{c["bill"]}"/><path d="{d["hook"]}" fill="{c["hook"]}"/>'
            + (f'<path d="{d["mouth"]}" stroke="{c["line"]}" stroke-width="1.5" fill="none" stroke-linecap="round"/>' if mouth else "")
            + f'<circle cx="{EYE[0]}" cy="{EYE[1]}" r="4.4" fill="{c["white"]}"/><circle cx="{EYE[0] + .7:.1f}" cy="{EYE[1]}" r="2.4" fill="{c["line"]}"/>'
            f'<path d="{d["wing"]}" fill="{c["wing"]}"/>')


def mono(d, ink="currentColor"):
    """One colour: the body with the eye, mouth and wing cut out."""
    return (f'<defs><mask id="m"><rect x="-14" y="-4" width="120" height="110" fill="#fff"/><g fill="#000"><circle cx="{EYE[0]}" cy="{EYE[1]}" r="4.2"/>'
            f'<path d="{d["wing"]}"/></g><path d="{d["mouth"]}" stroke="#000" stroke-width="2" fill="none" stroke-linecap="round"/>'
            f'<path d="{d["bill"]}" stroke="#000" stroke-width="1.6" fill="none"/></mask></defs>'
            f'<g mask="url(#m)" fill="{ink}"><path d="{d["tail"]}"/><path d="{d["body"]}"/><path d="{d["bill"]}"/>'
            f'<path d="{d["toes"]}" stroke="{ink}" stroke-width="4.4" stroke-linecap="round" fill="none"/></g>')


BOX = "-13 -3 119 104"          # the whole bird
TITLE = "<title>High-Dimensional Universities: a dodo traced from the site's map of universities</title>"


def svg(inner, box=BOX, extra=""): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}" width="{box.split()[2]}" height="{box.split()[3]}"{extra} role="img">{TITLE}{inner}</svg>\n'  # a canvas needs the size


def tile(d, size=64, r=14):
    """The app icon: the head on a pale tile."""
    k = size / 60
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">{TITLE}<defs><clipPath id="t"><rect width="{size}" height="{size}" rx="{r}"/></clipPath></defs>'
            f'<g clip-path="url(#t)"><rect width="{size}" height="{size}" fill="#eef3f8"/><g transform="scale({k:.4f}) translate(-41.5 6)">{drawing(d, dict(LIGHT, tail="none", wing="none"), mouth=False)}</g></g></svg>\n')


def png(svg_text, out, w, h, bg="transparent"):
    with tempfile.TemporaryDirectory() as t:
        page = Path(t) / "p.html"
        page.write_text(f'<!doctype html><style>html,body{{margin:0;background:{bg}}}svg{{display:block;width:{w}px;height:{h}px}}</style>{svg_text}')
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--no-first-run",
                        "--no-default-browser-check", "--default-background-color=00000000", f"--user-data-dir={t}/profile",
                        f"--window-size={max(w, 500)},{max(h, 500)}", f"--screenshot={t}/s.png", page.as_uri()], check=True, capture_output=True)
        from PIL import Image
        Image.open(f"{t}/s.png").crop((0, 0, w, h)).save(out, optimize=True)


def mark(d):
    """The copy inside the pages' header, coloured by CSS variables so it follows light and dark."""
    nav = ROOT / "assets" / "nav.js"
    text = nav.read_text()
    new = f"/* dodo, from scripts/logo.py */ const MARK = '<svg viewBox=\"{BOX}\" aria-hidden=\"true\">{drawing(d, {k: f'var(--dodo-{k})' for k in LIGHT})}</svg>'; /* end dodo */"
    nav.write_text(re.sub(r"/\* dodo, from scripts/logo\.py \*/.*?/\* end dodo \*/", lambda _: new, text, flags=re.S))
    print("drawing put into", nav.relative_to(ROOT))


def files(d):
    """Every picture of the bird, from its outlines."""
    (OUT / "dodo.svg").write_text(svg(drawing(d, LIGHT)))
    (OUT / "dodo-dark.svg").write_text(svg(drawing(d, DARK)))
    (OUT / "dodo-mono.svg").write_text(svg(mono(d, "#004488")))
    (OUT / "favicon.svg").write_text(tile(d))
    for s in (32, 180, 192, 512):
        png(tile(d, 64, 0 if s == 180 else 14), OUT / f"icon-{s}.png", s, s)
    mark(d)


if __name__ == "__main__":
    if "--groups" in sys.argv:
        sys.exit(regroup())
    if {"--mark", "--colours"} & set(sys.argv):
        text = (OUT / "dodo-map.js").read_text()
        d = json.loads(text[text.index("window.DODO = ") + 14:text.rindex(";")])["parts"]
        sys.exit(files(d) if "--colours" in sys.argv else mark(d))
    OUT.mkdir(parents=True, exist_ok=True)
    rows, p = turned()
    d = dict(HAND, body=closed_curve(outline(p)))
    # the turned map: x and y of each university in the drawing's box, in the order of world/atlas.js, and its profile group
    groups = list(dict.fromkeys(r["km_group_name"] for r in sorted(rows, key=lambda r: int(r["km_group"]))))
    (OUT / "dodo-map.js").write_text("/* The logo's map: the UMAP of edition 2026.12 turned by 120 degrees, in the drawing's 100 x 100 box. Written by scripts/logo.py. */\n"
        "window.DODO = " + json.dumps(dict(turn=TURN, groups=groups, xy=[round(float(v), 1) for u in p for v in (x(u[0]), y(u[1]))],
                                         g="".join(str(groups.index(r["km_group_name"])) for r in rows), parts=d, eye=EYE), separators=(",", ":")) + ";\n")
    files(d)
    print("body path", len(d["body"]), "characters;", {f.name: f.stat().st_size for f in sorted(OUT.iterdir())})
