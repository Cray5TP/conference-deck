import argparse
import sys
import time
from pathlib import Path

from . import __version__
from .build import build_deck
from .lint import lint
from .parse import ParseError


def main(argv=None):
    ap = argparse.ArgumentParser(prog="confdeck", description="Markdown -> editable conference PowerPoint.")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build a .pptx from a Markdown talk")
    b.add_argument("md")
    b.add_argument("-o", "--output", help="output path (default: same name, .pptx)")
    b.add_argument("--theme", choices=["navy", "mono", "forest"], help="override the theme in the front matter")
    b.add_argument("--16x9", dest="wide", action="store_true", help="16:9 slides (default is 4:3)")
    l = sub.add_parser("lint", help="check a .pptx for common talk problems")
    l.add_argument("pptx")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "build":
            out = a.output or str(Path(a.md).with_suffix(".pptx"))
            t0 = time.perf_counter()
            n, warns = build_deck(a.md, out, wide=a.wide, theme=a.theme)
            print(f"wrote {out}: {n} slides in {time.perf_counter() - t0:.2f} s")
            for w in warns:
                print("warning:", w, file=sys.stderr)
            return 0
        found = lint(a.pptx)
        for f in found:
            print(f)
        print(f"{len(found)} problem(s) found" if found else "no problems found")
        return 1 if found else 0
    except (ParseError, FileNotFoundError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
