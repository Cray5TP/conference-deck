"""Measure confdeck on this machine and write results.json.

    python bench.py            (needs analysis/render/slide-*.png from render_pptx.py for the image-only comparison)

Planted-problem check: bad.md has 3 problems the Markdown can express (too many bullets, a figure
without a caption, text that cannot fit); two more are planted into the built .pptx (a 12 pt run,
a deleted slide number). The linter must report all five.
"""
import glob
import json
import platform
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

import pptx
from pptx import Presentation
from pptx.util import Inches, Pt

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from confdeck.build import build_deck          # noqa: E402
from confdeck.equations import render_equation  # noqa: E402
from confdeck.lint import lint                  # noqa: E402

TALK = ROOT / "examples" / "talk.md"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)   # bad.pptx stays here for the terminal demo


def timed_builds(out, runs=10):
    ts = []
    for _ in range(runs):
        render_equation.cache_clear()           # include equation rendering every time
        t = time.perf_counter()
        build_deck(TALK, out, wide=True)
        ts.append(time.perf_counter() - t)
    return ts


def cli_wall(out):
    t = time.perf_counter()
    subprocess.run([sys.executable, "-m", "confdeck", "build", str(TALK), "-o", str(out), "--16x9"],
                   check=True, cwd=ROOT, capture_output=True)
    return time.perf_counter() - t


def shape_counts(path):
    prs = Presentation(str(path))
    c = dict(slides=len(prs.slides), text_shapes=0, tables=0, pictures=0, other=0, editable_chars=0)
    for sl in prs.slides:
        for sh in sl.shapes:
            if sh.shape_type == 13:
                c["pictures"] += 1
            elif getattr(sh, "has_table", False) and sh.has_table:
                c["tables"] += 1
                c["editable_chars"] += sum(len(cell.text_frame.text) for r in sh.table.rows for cell in r.cells)
            elif sh.has_text_frame and sh.text_frame.text.strip():
                c["text_shapes"] += 1
                c["editable_chars"] += len(sh.text_frame.text)
            else:
                c["other"] += 1          # decorative rectangles and the like
    c["native_editable"] = c["text_shapes"] + c["tables"]
    return c


def planted(tmp):
    out = tmp / "bad.pptx"
    build_deck(HERE / "bad.md", out)
    prs = Presentation(str(out))
    for sh in prs.slides[2].shapes:                       # slide 3: 12 pt run
        if sh.name == "Body":
            sh.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
    for sh in list(prs.slides[5].shapes):                 # slide 6: remove slide number
        if sh.name == "Chrome SlideNumber":
            sh._element.getparent().remove(sh._element)
    prs.save(str(out))
    found = lint(out)
    want = [(3, "too-many-bullets"), (4, "no-caption"), (5, "overflow"), (3, "font-size"), (6, "no-slide-number")]
    have = {(f.slide, f.rule) for f in found}
    return dict(planted=len(want), caught=sum(w in have for w in want), missed=[w for w in want if w not in have],
                extra_findings=len(found) - sum(w in have for w in want), all=[str(f) for f in found])


def image_only_deck(out):
    pngs = sorted(glob.glob(str(HERE / "render" / "slide-*.png")))
    if not pngs:
        return None
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    for p in pngs:
        s = prs.slides.add_slide(prs.slide_layouts[6])
        s.shapes.add_picture(p, 0, 0, prs.slide_width, prs.slide_height)
    prs.save(str(out))
    return out


def main():
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        deck = tmp / "talk.pptx"
        ts = timed_builds(deck)
        wall = [cli_wall(deck) for _ in range(5)]
        lt = []
        for _ in range(10):
            t0 = time.perf_counter()
            clean = lint(deck)
            lt.append(time.perf_counter() - t0)
        counts = shape_counts(deck)
        io = image_only_deck(tmp / "imgonly.pptx")
        res = dict(
            date=str(date.today()), python=platform.python_version(), python_pptx=pptx.__version__,
            platform=platform.system() + " " + platform.release(),
            build_seconds_median=round(statistics.median(ts), 3), build_seconds_min=round(min(ts), 3),
            build_seconds_max=round(max(ts), 3), build_runs=len(ts), build_seconds_all=[round(x, 3) for x in ts],
            cli_wall_seconds_median=round(statistics.median(wall), 2), cli_runs=len(wall),
            lint_seconds_median=round(statistics.median(lt), 3),
            lint_findings_on_example=len(clean),
            pptx_bytes=deck.stat().st_size, shapes=counts,
            planted_problems=planted(OUT),
        )
        if io:
            ic = shape_counts(io)
            res["image_only_deck"] = dict(bytes=io.stat().st_size, shapes=ic, note="same 14 slides as full-slide PNGs (1280 px)")
    (HERE / "results.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
