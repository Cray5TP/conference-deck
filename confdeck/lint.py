"""Static checks on a finished .pptx. Reads the file; never needs PowerPoint."""
from dataclasses import dataclass

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.oxml.ns import qn
from pptx.util import Emu

from .metrics import frame_height_in

MIN_PT = 18
MAX_BULLETS = 6
DEFAULT_PT = 18.0


@dataclass
class Finding:
    slide: int
    rule: str
    message: str

    def __str__(self):
        return f"slide {self.slide}: [{self.rule}] {self.message}"


def _in(v):
    return Emu(v).inches


def _para_size(p):
    sizes = [r.font.size.pt for r in p.runs if r.font.size]
    return max(sizes) if sizes else DEFAULT_PT


def _para_indent(p):
    pPr = p._p.pPr
    return int(pPr.get("marL", 0)) / 914400 if pPr is not None else 0.0


def _is_bullet(p):
    pPr = p._p.pPr
    return pPr is not None and (pPr.find(qn("a:buChar")) is not None or pPr.find(qn("a:buAutoNum")) is not None)


def _frames(shape):
    if shape.has_text_frame:
        yield shape.text_frame
    elif getattr(shape, "has_table", False) and shape.has_table:
        for row in shape.table.rows:
            for cell in row.cells:
                yield cell.text_frame


def lint(path):
    prs = Presentation(str(path))
    out = []
    for i, slide in enumerate(prs.slides, 1):
        shapes = [s for s in slide.shapes if not s.name.startswith("Chrome")]
        for sh in shapes:
            small = {r.font.size.pt for tf in _frames(sh) for p in tf.paragraphs for r in p.runs
                     if r.font.size and r.font.size.pt < MIN_PT}
            if small:
                out.append(Finding(i, "font-size", f"{sorted(small)[0]:g} pt in '{sh.name}' (minimum {MIN_PT} pt)"))
            if sh.has_text_frame and sh.text_frame.text.strip():
                paras = sh.text_frame.paragraphs
                nb = sum(_is_bullet(p) for p in paras)
                if nb > MAX_BULLETS:
                    out.append(Finding(i, "too-many-bullets", f"{nb} bullets in '{sh.name}' (maximum {MAX_BULLETS})"))
                tf = sh.text_frame
                w = _in(sh.width) - _in(tf.margin_left) - _in(tf.margin_right)
                need = frame_height_in(
                    [("".join(r.text for r in p.runs), _para_size(p), _para_indent(p),
                      p.space_after.pt if p.space_after is not None else 0) for p in paras], w)
                have = _in(sh.height) - _in(tf.margin_top) - _in(tf.margin_bottom)
                if need > have * 1.02:
                    out.append(Finding(i, "overflow", f"'{sh.name}' needs about {need:.1f} in, box is {have:.1f} in"))
            elif not sh.has_text_frame and getattr(sh, "has_table", False) and sh.has_table:
                tbl, need = sh.table, 0.0
                for row in tbl.rows:
                    need += max(frame_height_in(
                        [("".join(r.text for r in p.runs), _para_size(p), 0, 0) for p in c.text_frame.paragraphs],
                        _in(tbl.columns[j].width) - 0.2) + 0.2 for j, c in enumerate(row.cells))
                if need > _in(sh.height) * 1.02 or _in(sh.top) + need > 7.0:
                    out.append(Finding(i, "overflow", f"table needs about {need:.1f} in, frame is {_in(sh.height):.1f} in"))
        captions = [s for s in shapes if s.name.startswith("Caption") and s.has_text_frame
                    and s.text_frame.text.startswith("Fig.")]
        for pic in (s for s in shapes if s.shape_type == MSO_SHAPE_TYPE.PICTURE and s.name.startswith("Figure")):
            ok = any(c.top >= pic.top and c.left < pic.left + pic.width and c.left + c.width > pic.left for c in captions)
            if not ok:
                out.append(Finding(i, "no-caption", f"'{pic.name}' has no 'Fig. N.' caption"))
        if i > 1 and 'type="slidenum"' not in slide._element.xml:
            out.append(Finding(i, "no-slide-number", "slide has no slide-number field"))
    return out
