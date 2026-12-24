"""
Render the link-preview images (Open Graph cards, 1200x630) in assets/og/, one per page, from assets/og/cards.html with
headless Chrome. scripts/brand_head.py points each page to its own card with og:image tags, so LinkedIn, X, Slack and
others show a picture with a shared link.

    python3 -I scripts/og_cards.py            # every page in the register (PAGES in assets/nav.js)
    python3 -I scripts/og_cards.py atlas eu   # some of them

Set CHROME to Chrome's or Chromium's executable if it is not in the usual macOS place. With Pillow installed the images are
stored with 256 colours, about a third of the size.
"""
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OG = ROOT / "assets" / "og"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def keys():
    register = re.search(r"const PAGES = \[(.*?)\n  \];", (ROOT / "assets" / "nav.js").read_text(), re.S).group(1)
    return re.findall(r'^    \["([\w-]+)", "', register, re.M)


def render(card):
    out = OG / f"{card}.png"
    with tempfile.TemporaryDirectory() as profile:  # a throwaway profile, so a running Chrome is not touched
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        "--no-first-run", "--no-default-browser-check", f"--user-data-dir={profile}", "--allow-file-access-from-files",
                        "--window-size=1200,630", "--virtual-time-budget=3000", "--force-prefers-reduced-motion", f"--screenshot={out}",
                        (OG / "cards.html").as_uri() + f"?card={card}"], check=True, capture_output=True)
    try:
        from PIL import Image
        Image.open(out).convert("RGB").quantize(256, dither=Image.Dither.NONE).save(out, optimize=True)
    except ImportError:
        pass
    return f"{card} {out.stat().st_size // 1024} KB"


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as pool:
        print(*pool.map(render, sys.argv[1:] or keys()), sep=", ")
