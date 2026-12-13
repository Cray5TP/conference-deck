"""Deck model -> editable .pptx (text boxes, native tables, pictures only for figures/equations)."""
import io
import uuid
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Emu, Inches, Pt

from .equations import render_equation
from .metrics import frame_height_in, weight
from .parse import parse_file, plain, split_inline
from .themes import FONT, FONT_EA, THEMES

H = 7.5
MARGIN = 0.6
BODY_TOP = 1.7
FOOT_Y = 7.08
KEY_H = 0.9
KEY_Y = 6.0
PAD = 0.1          # text frame side margin (in)
BUL_INDENT = 0.3


def _rgb(hexstr):
    return RGBColor.from_string(hexstr)


class Builder:
    def __init__(self, deck, wide=False):
        self.deck = deck
        self.t = THEMES.get(str(deck.meta.get("theme", "navy")))
        if self.t is None:
            raise ValueError(f"unknown theme {deck.meta.get('theme')!r}; choose from {sorted(THEMES)}")
        self.W = 13.333 if wide or str(deck.meta.get("aspect", "")).replace(":", "x") == "16x9" else 10.0
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(self.W), Inches(H)
        self.fig_n = 0
        self.warnings = []
        self.n = 0                     # slides emitted so far
        meta = deck.meta
        self.short = str(meta.get("short_title") or plain(str(meta.get("title", "")))[:48])

    # ---- low-level helpers -------------------------------------------------
    def new_slide(self, title, dark=False):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[5])  # "Title Only": keeps a real title for outline view
        self.n += 1
        if dark:
            s.background.fill.solid()
            s.background.fill.fore_color.rgb = _rgb(self.t["primary"])
        return s

    def runs(self, p, text, size, color, bold=False):
        for chunk, st in split_inline(text):
            r = p.add_run()
            r.text = chunk
            f = r.font
            f.size, f.bold = Pt(size), bold or st == "b"
            f.color.rgb = _rgb(color)
            f.name = FONT
            rpr = r._r.get_or_add_rPr()
            rpr.append(rpr.makeelement(qn("a:ea"), {"typeface": FONT_EA}))
            if st == "sup":
                rpr.set("baseline", "30000")
            elif st == "sub":
                rpr.set("baseline", "-25000")

    def textbox(self, s, name, x, y, w, h, anchor=MSO_ANCHOR.TOP):
        tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tb.name = name
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        tf.margin_left = tf.margin_right = Inches(PAD)
        tf.margin_top = tf.margin_bottom = Inches(0.05)
        return tb, tf

    def rect(self, s, name, x, y, w, h, fill):
        r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        r.name = name
        r.shadow.inherit = False
        r.line.fill.background()
        if fill:
            r.fill.solid()
            r.fill.fore_color.rgb = _rgb(fill)
        else:
            r.fill.background()
        return r

    def send_back(self, s, shape):
        tree = s.shapes._spTree
        tree.remove(shape._element)
        tree.insert(2, shape._element)

    def set_title(self, s, text, x, y, w, h, color, sizes=(32, 30, 28, 26, 24)):
        size = next((z for z in sizes if frame_height_in([(plain(text), z, 0, 0)], w - 2 * PAD) <= h), sizes[-1])
        t = s.shapes.title
        t.left, t.top, t.width, t.height = Inches(x), Inches(y), Inches(w), Inches(h)
        tf = t.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Inches(PAD)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        self.runs(p, text, size, color, bold=True)
        return size

    def bullet_fmt(self, p, level, num_start=None):
        pPr = p._p.get_or_add_pPr()
        left = BUL_INDENT + 0.4 * max(level, 0)
        pPr.set("marL", str(int(Inches(left))))
        pPr.set("indent", str(-int(Inches(BUL_INDENT))))
        ns = nsdecls("a")
        pPr.append(parse_xml(f'<a:buClr {ns}><a:srgbClr val="{self.t["accent"]}"/></a:buClr>'))
        pPr.append(parse_xml(f'<a:buFont {ns} typeface="Arial"/>'))
        if num_start is not None:
            pPr.append(parse_xml(f'<a:buAutoNum {ns} type="arabicPeriod" startAt="{num_start}"/>'))
        else:
            pPr.append(parse_xml(f'<a:buChar {ns} char="{"–" if level else "•"}"/>'))
        return left

    def slide_number(self, s, color):
        tb, tf = self.textbox(s, "Chrome SlideNumber", self.W - 1.6, FOOT_Y, 1.0, 0.3, MSO_ANCHOR.MIDDLE)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT
        p._p.append(parse_xml(
            f'<a:fld {nsdecls("a")} id="{{{str(uuid.uuid4()).upper()}}}" type="slidenum">'
            f'<a:rPr lang="en-US" sz="1200"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
            f'<a:latin typeface="{FONT}"/></a:rPr><a:t>{self.n}</a:t></a:fld>'))

    def chrome(self, s, section, dark=False):
        t = self.t
        self.rect(s, "Chrome Bar", 0, 0, self.W, 0.42, t["primary"])
        names = self.deck.sections
        widths = [weight(plain(n)) * 0.105 + 0.55 for n in names]
        avail = self.W - 0.8
        k = min(1.0, avail / sum(widths)) if widths else 1
        x = 0.4
        for i, (name, w) in enumerate(zip(names, widths)):
            w *= k
            on = name == section
            tab = self.rect(s, f"Chrome Tab {i + 1}", x, 0.06, w, 0.36, "FFFFFF" if on else None)
            tf = tab.text_frame
            tf.margin_left = tf.margin_right = Inches(0.05)
            tf.margin_top = tf.margin_bottom = 0
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf.word_wrap = False
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            self.runs(p, plain(name), 13, t["primary"] if on else t["tab_idle"], bold=on)
            x += w
        col = t["tab_idle"] if dark else t["muted"]
        tb, tf = self.textbox(s, "Chrome Footer", MARGIN, FOOT_Y, self.W - 2.4, 0.3, MSO_ANCHOR.MIDDLE)
        self.runs(tf.paragraphs[0], self.short, 12, col)
        self.slide_number(s, col)

    def notes(self, s, sl):
        if sl.notes:
            s.notes_slide.notes_text_frame.text = "\n".join(sl.notes)

    # ---- content pieces ----------------------------------------------------
    def bullets(self, s, region, items, name="Body"):
        x, y, w, h = region
        items = [(lv, tx) for lv, tx in items]
        for z in (26, 24, 22, 20, 18):
            def spec(lv, tx):
                sz = max(18, z - 4) if lv > 0 else z
                return (plain(tx), sz, (BUL_INDENT + 0.4 * max(lv, 0)) if lv >= 0 else 0, 8 if lv <= 0 else 4)
            if frame_height_in([spec(*i) for i in items], w - 2 * PAD) <= h:
                break
        else:
            self.warnings.append(f"slide {self.n}: text may overflow even at 18 pt")
        tb, tf = self.textbox(s, name, x, y, w, h)
        for i, (lv, tx) in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            sz = max(18, z - 4) if lv > 0 else z
            p.space_after = Pt(8 if lv <= 0 else 4)
            self.runs(p, tx, sz, self.t["text"])
            if lv >= 0:
                self.bullet_fmt(p, lv)
        return tb

    def figures(self, s, region, images):
        x, y, w, h = region
        n, gap = len(images), 0.25
        cw = (w - gap * (n - 1)) / n
        cap_h = 0.0
        for _, cap in images:
            if cap:
                cap_h = max(cap_h, frame_height_in([(f"Fig. 00. {plain(cap)}", 18, 0, 0)], cw - 2 * PAD) + 0.12)
        for i, (path, cap) in enumerate(images):
            iw, ih = Image.open(path).size
            sc = min(cw / iw, (h - cap_h - 0.05) / ih)
            pw, ph = iw * sc, ih * sc
            top = y + max(0, (h - ph - cap_h - 0.05) / 2)
            left = x + i * (cw + gap) + (cw - pw) / 2
            pic = s.shapes.add_picture(path, Inches(left), Inches(top), Inches(pw), Inches(ph))
            if cap:
                self.fig_n += 1
                pic.name = f"Figure {self.fig_n}"
                pic._element.nvPicPr.cNvPr.set("descr", plain(cap))
                tb, tf = self.textbox(s, f"Caption {self.fig_n}", x + i * (cw + gap), top + ph + 0.05, cw, cap_h)
                p = tf.paragraphs[0]
                p.alignment = PP_ALIGN.CENTER
                self.runs(p, f"Fig. {self.fig_n}. ", 18, self.t["primary"], bold=True)
                self.runs(p, cap, 18, self.t["muted"])
            else:
                pic.name = "Figure (no caption)"

    def equations(self, s, region, eqs, has_text):
        x, y, w, h = region
        pics = [render_equation(e, self.t["primary"]) for e in eqs]
        sizes = []
        for _, ew, eh in pics:
            sc = min(1.0, (w - 0.6) / ew)
            sizes.append((ew * sc, eh * sc))
        total = sum(eh for _, eh in sizes) + 0.3 * (len(sizes) - 1)
        panel_h = total + 0.5
        top = y if has_text else y + max(0, (h - panel_h) / 2)
        self.rect(s, "Equation Panel", x, top, w, panel_h, self.t["light"])
        cy = top + 0.25
        for i, ((data, _, _), (pw, ph)) in enumerate(zip(pics, sizes)):
            pic = s.shapes.add_picture(io.BytesIO(data), Inches(x + (w - pw) / 2), Inches(cy), Inches(pw), Inches(ph))
            pic.name = f"Equation {i + 1}"
            pic._element.nvPicPr.cNvPr.set("descr", eqs[i])  # LaTeX source kept as alt text
            cy += ph + 0.3
        return top + panel_h + 0.25

    def table(self, s, region, rows, aligns):
        x, y, w, h = region
        ncol = len(rows[0])
        wts = [max(weight(plain(r[c])) if c < len(r) else 1 for r in rows) + 4 for c in range(ncol)]
        cws = [w * v / sum(wts) for v in wts]
        for z in (22, 20, 18):
            rh = [max(frame_height_in([(plain(r[c]) if c < len(r) else "", z, 0, 0)], cws[c] - 0.2) for c in range(ncol)) + 0.2
                  for r in rows]
            if sum(rh) <= h:
                break
        else:
            self.warnings.append(f"slide {self.n}: table may overflow")
        gf = s.shapes.add_table(len(rows), ncol, Inches(x), Inches(y), Inches(w), Inches(sum(rh)))
        gf.name = "Table"
        tbl = gf.table
        tbl.horz_banding = False
        for c in range(ncol):
            tbl.columns[c].width = Inches(cws[c])
        for r, row in enumerate(rows):
            tbl.rows[r].height = Inches(rh[r])
            for c in range(ncol):
                cell = tbl.cell(r, c)
                cell.fill.solid()
                cell.fill.fore_color.rgb = _rgb(self.t["primary"] if r == 0 else (self.t["light"] if r % 2 == 0 else "FFFFFF"))
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.margin_left = cell.margin_right = Inches(0.1)
                p = cell.text_frame.paragraphs[0]
                a = aligns[c] if c < len(aligns) else "l"
                p.alignment = {"c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}.get(a, PP_ALIGN.LEFT)
                self.runs(p, row[c] if c < len(row) else "", z, "FFFFFF" if r == 0 else self.t["text"], bold=r == 0)
        return y + sum(rh) + 0.25

    def key_band(self, s, text):
        r = self.rect(s, "Key Message", MARGIN, KEY_Y, self.W - 2 * MARGIN, KEY_H, self.t["accent"])
        tf = r.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Inches(0.25)
        tf.margin_top = tf.margin_bottom = Inches(0.04)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        self.runs(p, text, 22, "FFFFFF", bold=True)
        if frame_height_in([(plain(text), 22, 0, 0)], self.W - 2 * MARGIN - 0.5 - 2 * PAD) > KEY_H - 0.08:
            self.warnings.append(f"slide {self.n}: key message too long for its band")

    # ---- slide types -------------------------------------------------------
    def title_slide(self, sl):
        m, t = self.deck.meta, self.t
        s = self.new_slide(sl.title)
        band = self.rect(s, "Title Band", 0, 0, self.W, 3.7, t["primary"])
        self.send_back(s, band)
        self.set_title(s, sl.title, MARGIN, 0.9, self.W - 2 * MARGIN, 2.4, "FFFFFF", (44, 40, 36, 32, 28))
        self.rect(s, "Title Rule", MARGIN + PAD, 3.4, 1.4, 0.07, t["accent"])
        affs = [str(a) for a in (m.get("affiliations") or [])]
        parts = []
        for a in m.get("authors") or []:
            a = {"name": a} if isinstance(a, str) else a
            lab = a.get("aff", "")
            lab = ",".join(str(v) for v in lab) if isinstance(lab, list) else str(lab).replace(" ", "")
            parts.append(a["name"] + (f"^{lab}^" if lab else ""))
        if parts:
            tb, tf = self.textbox(s, "Authors", MARGIN, 3.9, self.W - 2 * MARGIN, 1.0)
            self.runs(tf.paragraphs[0], ",  ".join(parts), 24, t["primary"], bold=True)
        if affs:
            tb, tf = self.textbox(s, "Affiliations", MARGIN, 4.95, self.W - 2 * MARGIN, 1.6)
            for i, a in enumerate(affs):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                self.runs(p, f"^{i + 1}^ {a}", 18, t["muted"])
        band2 = self.rect(s, "Venue Band", 0, 6.75, self.W, 0.75, t["accent"])
        line = "   |   ".join(str(v) for v in (m.get("venue"), m.get("date")) if v)
        if line:
            tf = band2.text_frame
            tf.margin_left = Inches(MARGIN + PAD)
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            vw = self.W - 2 * MARGIN - 2 * PAD
            vs = next((z for z in (22, 20, 18) if frame_height_in([(line, z, 0, 0)], vw) <= z * 1.25 / 72), 18)
            self.runs(p, line, vs, "FFFFFF", bold=True)
        self.notes(s, sl)

    def section_slide(self, sl):
        s = self.new_slide(sl.title, dark=True)
        self.chrome(s, sl.section, dark=True)
        self.set_title(s, sl.title, MARGIN, 2.6, self.W - 2 * MARGIN, 1.2, "FFFFFF", (44, 40, 36, 32))
        self.rect(s, "Section Rule", MARGIN + PAD, 3.85, 1.4, 0.07, self.t["accent"])
        sub = [tx for _, tx in sl.bullets]
        if sub:
            tb, tf = self.textbox(s, "Subtitle", MARGIN, 4.1, self.W - 2 * MARGIN, 0.9)
            self.runs(tf.paragraphs[0], sub[0], 22, self.t["tab_idle"])
        self.notes(s, sl)

    def content_slide(self, sl, title=None, refs=None, ref_start=1):
        title = title or sl.title
        s = self.new_slide(title)
        self.chrome(s, sl.section)
        tw = self.W - 2 * MARGIN
        self.set_title(s, title, MARGIN, 0.6, tw, 0.85, self.t["primary"])
        self.rect(s, "Title Rule", MARGIN + PAD, 1.45, 1.2, 0.05, self.t["accent"])
        bottom = (KEY_Y - 0.15) if sl.key else 6.95
        region = (MARGIN, BODY_TOP, tw, bottom - BODY_TOP)
        lay = sl.layout
        if refs is not None:
            tb, tf = self.textbox(s, "References", *region)
            for i, r in enumerate(refs):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                p.space_after = Pt(8)
                self.runs(p, r, 20, self.t["text"])
                self.bullet_fmt(p, 0, num_start=ref_start)
        elif lay == "bullets":
            self.bullets(s, region, sl.bullets)
        elif lay == "figure":
            self.figures(s, region, sl.images)
        elif lay == "two-column":
            lw = tw * 0.56
            self.figures(s, (MARGIN, BODY_TOP, lw, region[3]), sl.images)
            self.bullets(s, (MARGIN + lw + 0.2, BODY_TOP, tw - lw - 0.2, region[3]), sl.bullets)
        elif lay == "equation":
            ny = self.equations(s, region, sl.equations, bool(sl.bullets))
            if sl.bullets:
                self.bullets(s, (MARGIN, ny, tw, bottom - ny), sl.bullets)
        elif lay == "table":
            ny = self.table(s, region, sl.table, sl.aligns)
            if sl.bullets:
                self.bullets(s, (MARGIN, ny, tw, bottom - ny), sl.bullets)
        if sl.key:
            self.key_band(s, sl.key)
        self.notes(s, sl)

    def references(self, sl):
        """Pack references onto as many slides as needed (max 6 per slide, 20 pt)."""
        tw = self.W - 2 * MARGIN - 2 * PAD - 0.3
        room = (KEY_Y - 0.15 if sl.key else 6.95) - BODY_TOP
        chunks, cur = [], []
        for r in sl.refs:
            trial = cur + [r]
            if cur and (len(trial) > 6 or frame_height_in([(x, 20, 0, 8) for x in trial], tw) > room):
                chunks.append(cur)
                cur = [r]
            else:
                cur = trial
        if cur:
            chunks.append(cur)
        start = 1
        for i, ch in enumerate(chunks or [[]]):
            t = sl.title if len(chunks) < 2 else f"{sl.title} ({i + 1}/{len(chunks)})"
            self.content_slide(sl, t, refs=ch, ref_start=start)
            start += len(ch)

    def build(self):
        for sl in self.deck.slides:
            {"title": self.title_slide, "section": self.section_slide,
             "content": self.content_slide, "references": self.references}[sl.kind](sl)
        return self.prs


def build_deck(md_path, out_path, wide=False, theme=None):
    """Build md_path into out_path. Returns (slide_count, warnings)."""
    deck = parse_file(md_path)
    if theme:
        deck.meta["theme"] = theme
    b = Builder(deck, wide)
    prs = b.build()
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    return len(prs.slides), b.warnings
