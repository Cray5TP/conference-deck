"""Rough text-height estimate shared by the builder and the linter.

Not a layout engine: assumes an average glyph width of 0.53 em (Arial) and
1.2 line spacing. Good enough to catch obvious overflow, not to prove fit.
"""
import math

CHAR_EM = 0.53
LINE = 1.2


def weight(text):
    """Display width in 'characters'; CJK glyphs count double."""
    return sum(2 if ord(c) > 0x2E80 else 1 for c in text)


def para_height_pt(text, size_pt, width_in, indent_in=0.0, space_after_pt=0.0):
    usable_pt = max(10.0, (width_in - indent_in) * 72)
    cpl = max(1, int(usable_pt / (size_pt * CHAR_EM) * 0.95))
    lines = max(1, math.ceil(weight(text) / cpl))
    return lines * size_pt * LINE + space_after_pt


def frame_height_in(paras, width_in):
    """paras: iterable of (text, size_pt, indent_in, space_after_pt). Returns inches."""
    return sum(para_height_pt(t, s, width_in, i, a) for t, s, i, a in paras) / 72
