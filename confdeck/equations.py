"""LaTeX (matplotlib mathtext subset) -> transparent PNG bytes."""
import io
from functools import lru_cache

import matplotlib
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

DPI = 300
FONT_PT = 30


@lru_cache(maxsize=None)
def render_equation(latex, color="1F3864"):
    """Return (png_bytes, width_in, height_in); natural size is the true point size."""
    with matplotlib.rc_context({"mathtext.fontset": "stixsans"}):
        fig = Figure(figsize=(0.1, 0.1))
        FigureCanvasAgg(fig)
        fig.text(0, 0, f"${latex}$", fontsize=FONT_PT, color="#" + color)
        buf = io.BytesIO()
        try:
            fig.savefig(buf, dpi=DPI, transparent=True, bbox_inches="tight", pad_inches=0.04)
        except ValueError as e:
            raise ValueError(f"cannot render equation {latex!r}: {e}") from None
    from PIL import Image
    data = buf.getvalue()
    w, h = Image.open(io.BytesIO(data)).size
    return data, w / DPI, h / DPI
