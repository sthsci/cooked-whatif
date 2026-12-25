"""
The logos in assets/logos/: small square marks (96 x 96) and, where a university has no square one, its wide logo (wide/, up to 420 x 110).

    python3 -I scripts/logos.py            # makes every picture again that assets/logos/credits.csv lists and that is missing
    python3 -I scripts/logos.py --all      # makes all of them again

How the list was made (December 2026): the logo, seal and coat of arms that Wikidata names for each university (properties P154, P158
and P94), kept only if Wikimedia Commons gives a free licence (public domain, CC0, CC BY, CC BY-SA). Every picture was then
looked at: photographs, faculty logos, outdated names and single letters cut out of a word were left out. Imperial's is its old logo, on purpose; it
is not from Commons but traced from a picture (scripts/trace_logo.py), so this script leaves it alone.
Needs Pillow and numpy. Commons asks for few requests, so this waits between two of them.
"""
import csv
import io
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "assets" / "logos"
UA = {"User-Agent": "university-charts/1.0 (static site build)"}
Image.MAX_IMAGE_PIXELS = 30_000_000


def fetch(name):
    url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(name) + "?width=330"
    return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read(5_000_000))).convert("RGBA")


def trim(im):
    """The picture on a plain ground without its border: colours, which pixels are ink, colour of the ground."""
    a = np.asarray(im).astype(float); alpha = a[..., 3] / 255; ink = alpha > .3; light = a[..., :3] @ [.299, .587, .114]
    white_on_nothing = (~ink).mean() > .05 and np.median(light[ink]) > 225 and (light[ink] > 200).mean() > .8
    ground = np.array([22, 33, 49.]) if white_on_nothing else np.array([255, 255, 255.])
    rgb = a[..., :3] * alpha[..., None] + ground * (1 - alpha[..., None])
    rim = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]); edge = np.median(rim, 0); plain = (np.abs(rim - edge).max(1) < 14).mean() > .8
    m = np.abs(rgb - edge).max(2) > 26 if plain else np.ones(ink.shape, bool)
    y, x = np.where(m.mean(1) > .002)[0], np.where(m.mean(0) > .002)[0]; box = slice(y[0], y[-1] + 1), slice(x[0], x[-1] + 1)
    return rgb[box], m[box], edge if plain else np.array([255, 255, 255.])


def symbol(rgb, m):
    """The sign beside the words of a wide logo: a tall block at one end, set apart by a gap, taller than the words."""
    H, W = m.shape; gap = max(3, round(H * .05)); cols = [*m.any(0), *[False] * (gap + 1)]; blocks, start, empty = [], None, 0
    for i, v in enumerate(cols):
        if v:
            start = i if start is None else start; empty = 0; last = i
        elif start is not None:
            empty += 1
            if empty >= gap: blocks.append((start, last + 1)); start = None
    tall = lambda b: (lambda y: (y[0], y[-1] + 1))(np.where(m[:, b[0]:b[1]].any(1))[0])
    for b, others in ((blocks[0], blocks[1:]), (blocks[-1], blocks[:-1])) if len(blocks) > 1 else ():
        y0, y1 = tall(b); h = y1 - y0
        if .5 <= (b[1] - b[0]) / h <= 1.6 and h >= .7 * H and b[1] - b[0] < .62 * W and np.median([tall(o)[1] - tall(o)[0] for o in others]) < .86 * h: return rgb[y0:y1, b[0]:b[1]]
    return rgb


def tile(rgb, ground, w, h, pad):
    im = Image.fromarray(np.clip(rgb, 0, 255).astype("uint8")); k = min((w - 2 * pad) / im.width, (h - 2 * pad) / im.height)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS); t = Image.new("RGB", (w, h), tuple(int(v) for v in ground))
    t.paste(im, ((w - im.width) // 2, (h - im.height) // 2)); return t


if __name__ == "__main__":
    for r in csv.DictReader(open(OUT / "credits.csv", encoding="utf-8")):
        if r["file"] == "imperial-old.svg": continue
        name = r["ids"].split()[0].replace(":", "-") + ".webp"; small, wide = OUT / name, OUT / "wide" / name; first = small if r["shows"] == "mark" else wide
        if first.exists() and "--all" not in sys.argv: continue
        rgb, m, ground = trim(fetch(r["file"])); k = rgb.shape[1] / rgb.shape[0]
        if r["shows"] == "mark": tile(symbol(rgb, m) if "cut" in r["note"] else rgb, ground, 96, 96, 6).save(small, quality=82, method=6)
        else:
            if k <= 1.5: tile(rgb, ground, 96, 96, 5).save(small, quality=84, method=6)
            w = min(420, round(98 * k)); tile(rgb, ground, w, max(20, round(w / k) + 12) if w == 420 else 110, 6).save(wide, quality=82, method=6)
        print(name, r["university"], flush=True); time.sleep(3)
