"""Before/after for confdeck: the Markdown source vs the slides it builds.

  python analysis/before_after.py        (renders with LibreOffice or PowerPoint, see analysis/render_pptx.py)
"""
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont

W, PAD, PH = 1600, 40, 620  # canvas width, padding, panel image height
BG, PANEL, FG, DIM = (24, 24, 27), (39, 39, 42), (244, 244, 245), (161, 161, 170)


def _font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / name), size)


def grid(imgs, cols=2, w=380, h=300):
    """Tile images into a grid of cells (each fitted into w x h on white)."""
    rows = -(-len(imgs) // cols)
    g = Image.new("RGB", (cols * w, rows * h), "white")
    for i, im in enumerate(imgs):
        im = im.convert("RGB")
        im.thumbnail((w - 8, h - 8))
        g.paste(im, ((i % cols) * w + (w - im.width) // 2, (i // cols) * h + (h - im.height) // 2))
    return g


def compose(before, after, cap_before, cap_after, out):
    """Two labelled panels on a dark background, a short caption under each."""
    pw = (W - 3 * PAD) // 2
    ims = []
    for im in (before, after):
        im = im.convert("RGB")
        im.thumbnail((pw - 24, PH - 24))
        ims.append(im)
    ph = max(im.height for im in ims) + 24
    canvas = Image.new("RGB", (W, PAD + 70 + ph + 120), BG)
    d = ImageDraw.Draw(canvas)
    for k, (im, label, cap, col) in enumerate(zip(ims, ("Before", "After"), (cap_before, cap_after),
                                                  ((239, 120, 70), (52, 211, 153)))):
        x = PAD + k * (pw + PAD)
        d.text((x, PAD), label, font=_font(34, True), fill=col)
        d.rounded_rectangle((x, PAD + 70, x + pw, PAD + 70 + ph), 12, fill=PANEL)
        canvas.paste(im, (x + (pw - im.width) // 2, PAD + 70 + (ph - im.height) // 2))
        d.multiline_text((x, PAD + 70 + ph + 18), "\n".join(textwrap.wrap(cap, 62)), font=_font(19), fill=DIM, spacing=6)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "examples" / "talk.md"
tmp = Path(tempfile.mkdtemp())
subprocess.run([sys.executable, "-m", "confdeck", "build", str(SRC), "-o", str(tmp / "talk.pptx"), "--16x9"], check=True, cwd=ROOT)
subprocess.run([sys.executable, str(ROOT / "analysis" / "render_pptx.py"), str(tmp / "talk.pptx"), str(tmp), "800"], check=True)
slides = [Image.open(tmp / f"slide-{i:02d}.png") for i in (3, 5, 8, 9, 10, 11)]

# the source: the first lines of the Markdown, monospace
lines = SRC.read_text(encoding="utf-8").splitlines()[16:44]
src = Image.new("RGB", (760, 30 * len(lines) + 24), (30, 30, 33))
d = ImageDraw.Draw(src)
mono = ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSansMono.ttf"), 17)
for i, line in enumerate(lines):
    d.text((16, 12 + i * 30), line[:62], font=mono, fill=(220, 220, 224))
compose(src, grid(slides, cols=2, w=420, h=250),
        "Input: examples/talk.md, one plain Markdown file (lines 17-44 shown)",
        "Output of confdeck build: editable PowerPoint slides, rendered here as PNG (6 of 14)",
        ROOT / "assets" / "before-after.png")
