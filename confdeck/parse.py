"""Markdown -> Deck model. Slide types are inferred from what a slide contains."""
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

BACKUP_MARK = "---backup---"
BULLET = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
IMAGE = re.compile(r"^!\[(.*?)\]\((.+?)\)\s*$")
INLINE = re.compile(r"(\*\*.+?\*\*|\^.+?\^|~.+?~)")


class ParseError(ValueError):
    pass


@dataclass
class Slide:
    kind: str                      # title | section | content | references
    title: str = ""
    section: str = ""
    backup: bool = False
    bullets: list = field(default_factory=list)    # (level, text); level -1 = no bullet
    images: list = field(default_factory=list)     # (path, caption)
    equations: list = field(default_factory=list)  # LaTeX sources
    table: list = None                             # list of rows (first = header)
    aligns: list = field(default_factory=list)
    key: str = ""
    notes: list = field(default_factory=list)
    refs: list = field(default_factory=list)

    @property
    def layout(self):
        """Inferred slide type."""
        if self.kind != "content":
            return self.kind
        if self.table:
            return "table"
        if self.equations:
            return "equation"
        if self.images:
            return "two-column" if self.bullets else "figure"
        return "bullets"


@dataclass
class Deck:
    meta: dict
    slides: list
    sections: list


GREEK = {"alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "lambda": "λ", "mu": "μ",
         "nu": "ν", "pi": "π", "rho": "ρ", "sigma": "σ", "tau": "τ", "phi": "φ", "omega": "ω", "theta": "θ",
         "hbar": "ħ", "times": "×", "pm": "±", "approx": "≈", "propto": "∝", "cdot": "·", "Delta": "Δ"}


def unmath(text):
    """Inline $...$ -> plain text with Greek letters and ^sup^/~sub~ marks (not a LaTeX engine)."""
    def conv(m):
        t = re.sub(r"\\([A-Za-z]+)", lambda g: GREEK.get(g.group(1), g.group(1)), m.group(1))
        t = re.sub(r"_\{?(\w+)\}?", r"~\1~", t)
        return re.sub(r"\^\{?(\w+)\}?", r"^\1^", t).replace("{", "").replace("}", "")
    return re.sub(r"\$([^$]+)\$", conv, text)


def plain(text):
    """Strip inline markers (**bold**, ^sup^, ~sub~)."""
    return INLINE.sub(lambda m: m.group(0).strip("*^~"), unmath(text))


def split_inline(text):
    """-> [(text, style)] with style in '', 'b', 'sup', 'sub'."""
    out = []
    for part in INLINE.split(unmath(text)):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            out.append((part[2:-2], "b"))
        elif part.startswith("^") and part.endswith("^") and len(part) > 2:
            out.append((part[1:-1], "sup"))
        elif part.startswith("~") and part.endswith("~") and len(part) > 2:
            out.append((part[1:-1], "sub"))
        else:
            out.append((part, ""))
    return out


def _front_matter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return yaml.safe_load("\n".join(lines[1:i])) or {}, "\n".join(lines[i + 1:])
    raise ParseError("front matter opened with --- but never closed")


def _table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    aligns = []
    if len(cells) >= 2 and all(re.fullmatch(r":?-+:?", c) for c in cells[1]):
        for c in cells[1]:
            aligns.append("c" if c.startswith(":") and c.endswith(":") else "r" if c.endswith(":") else "l")
        cells.pop(1)
    return cells, aligns


def parse(text, base_dir="."):
    meta, body = _front_matter(text)
    base = Path(base_dir)
    slides = [Slide("title", title=str(meta.get("title", "Untitled")))]
    sections, section, backup = [], "", False
    cur, eq_buf, tab_buf = None, None, []

    def flush_table():
        nonlocal tab_buf
        if tab_buf and cur is not None:
            cur.table, cur.aligns = _table(tab_buf)
        tab_buf = []

    def new_section(name, is_backup=False):
        nonlocal section, cur
        section = name
        if name not in sections:
            sections.append(name)
        cur = Slide("section", title=name, section=name, backup=is_backup)
        slides.append(cur)

    for raw in body.splitlines():
        line = raw.rstrip()
        s = line.strip()
        if eq_buf is not None:                       # inside a multi-line $$ block
            if s.endswith("$$"):
                eq_buf.append(s[:-2])
                cur.equations.append(" ".join(eq_buf).strip())
                eq_buf = None
            else:
                eq_buf.append(s)
            continue
        if s.startswith("|"):
            tab_buf.append(s)
            continue
        flush_table()
        if not s:
            continue
        if s == BACKUP_MARK:
            backup = True
            new_section("Backup", True)
            continue
        if s.startswith("## "):
            title = s[3:].strip()
            kind = "references" if re.fullmatch(r"references?|bibliography", title, re.I) else "content"
            cur = Slide(kind, title=title, section=section, backup=backup)
            slides.append(cur)
            continue
        if s.startswith("# "):
            new_section(s[2:].strip())
            continue
        if cur is None:
            raise ParseError(f"content before the first '#' or '##' heading: {s[:40]!r}")
        if s.startswith("Note:"):
            cur.notes.append(s[5:].strip())
        elif s.lower().startswith("> key:"):
            cur.key = s[6:].strip()
        elif s.startswith("$$"):
            if s.endswith("$$") and len(s) > 4:
                cur.equations.append(s[2:-2].strip())
            else:
                eq_buf = [s[2:]]
        elif IMAGE.match(s):
            cap, path = IMAGE.match(s).groups()
            p = base / path
            if not p.is_file():
                raise ParseError(f"image not found: {p}")
            cur.images.append((str(p), cap.strip()))
        elif BULLET.match(line):
            ind, mark, txt = BULLET.match(line).groups()
            if cur.kind == "references":
                cur.refs.append(txt.strip())
            else:
                cur.bullets.append((min(len(ind.replace("\t", "  ")) // 2, 1), txt.strip()))
        elif cur.kind == "references":
            cur.refs.append(s)
        elif cur.bullets and line.startswith(" ") and cur.bullets[-1][0] >= 0:
            lvl, prev = cur.bullets[-1]                # wrapped bullet continuation
            cur.bullets[-1] = (lvl, prev + " " + s)
        else:
            cur.bullets.append((-1, s))
    flush_table()
    if eq_buf is not None:
        raise ParseError("unterminated $$ equation block")
    return Deck(meta, slides, sections)


def parse_file(path):
    p = Path(path)
    return parse(p.read_text(encoding="utf-8"), p.parent)
