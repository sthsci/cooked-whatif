"""
Render the link-preview images (Open Graph cards, 1200x630) in assets/og/ from assets/og/cards.html with headless
Chrome. The pages point to them with og:image tags, so LinkedIn, X, Slack and others show a picture with a shared link.

    python3 -I scripts/og_cards.py            # all four cards
    python3 -I scripts/og_cards.py atlas      # one card

Set CHROME to Chrome's or Chromium's executable if it is not in the usual macOS place.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OG = ROOT / "assets" / "og"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
CARDS = ["home", "number-one", "world", "atlas"]


def render(card, profile):
    out = OG / f"{card}.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--no-first-run", "--no-default-browser-check", f"--user-data-dir={profile}",
                    "--window-size=1200,630", "--virtual-time-budget=3000", f"--screenshot={out}",
                    (OG / "cards.html").as_uri() + f"?card={card}"], check=True, capture_output=True)
    print("wrote", out.relative_to(ROOT), out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as profile:  # a throwaway profile, so a running Chrome is not touched
        for card in sys.argv[1:] or CARDS:
            render(card, profile)
