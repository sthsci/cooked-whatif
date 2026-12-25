"""
Take the machine paths out of the files Bonsai writes about its own runs.

Bonsai records where it ran: the folder of the input, of the output and of the code. Those are paths on
whoever's computer or cluster did the run, and they have no place in a public repository. This replaces the
part before the edition's own folder with <repo> (the checkout) or <work> (the machine a run was done on),
and the account name with "user". Nothing else in the files changes, so the run is still described in full.

    python3 -I scripts/scrub_paths.py        # every tracked file; run it after bringing a tree back

The files are Bonsai's own: data/bonsai_output/bonsai_config.yaml, used_run_configs.yaml and the
metadata.json of each stage.
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUBS = [(re.compile(r"/Users/[^\"'\s:,]*?/cooked/"), "<repo>/"),
        (re.compile(r"/[^\"'\s:,]*?/claude_play/"), "<work>/"),
        (re.compile(r"/Users/[^\"'\s:,]*"), "<repo>"),
        (re.compile(r"/[a-z]+/home/[^\"'\s:,]*"), "<work>"),
        (re.compile(r"\b(elephes|marsian)\b"), "user")]


def main():
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    done = []
    for f in files:
        p = ROOT / f
        if p.suffix not in (".json", ".yaml", ".txt") or "bonsai_output" not in f:
            continue
        s = old = p.read_text()
        for rx, rep in SUBS:
            s = rx.sub(rep, s)
        if s != old:
            p.write_text(s)
            done.append(f)
    print(f"{len(done)} files scrubbed" + (f": {done[0]} ..." if done else ""))


if __name__ == "__main__":
    main()
