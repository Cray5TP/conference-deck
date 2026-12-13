import pytest
from pptx import Presentation
from pptx.util import Pt

from confdeck.build import build_deck
from confdeck.cli import main
from confdeck.lint import lint
from confdeck.parse import ParseError, parse, parse_file, plain

from conftest import EXAMPLE

FIG = str(EXAMPLE.parent / "figures" / "fig2_tauc.png")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("deck") / "talk.pptx"
    n, warns = build_deck(EXAMPLE, out, wide=True)
    return out, n, warns


# ---- parsing --------------------------------------------------------------
def test_parse_example_layouts():
    deck = parse_file(EXAMPLE)
    kinds = [s.layout for s in deck.slides]
    assert kinds[0] == "title"
    assert {"section", "bullets", "equation", "table", "figure", "two-column", "references"} <= set(kinds)
    assert deck.sections == ["Background", "Method", "Results", "Backup"]
    assert len(deck.slides) == 14


def test_parse_front_matter_and_backup():
    deck = parse_file(EXAMPLE)
    assert deck.meta["theme"] == "navy" and len(deck.meta["authors"]) == 2
    assert [s.backup for s in deck.slides][-2:] == [True, True]
    assert not deck.slides[3].backup


def test_parse_key_notes_table_equation():
    deck = parse_file(EXAMPLE)
    s = {x.title: x for x in deck.slides}
    assert s["Why the bandgap matters"].key.startswith("One spectrum")
    assert s["Why the bandgap matters"].notes
    assert len(s["Which exponent, which plot?"].table) == 4          # header + 3 rows, separator removed
    assert s["The Tauc relation"].equations[0].startswith("(\\alpha")
    assert len(s["References"].refs) == 3


def test_parse_errors(tmp_path):
    with pytest.raises(ParseError):
        parse("just text before any heading")
    with pytest.raises(ParseError):
        parse("## A\n![x](missing.png)")
    with pytest.raises(ParseError):
        parse("## A\n$$ x = 1")


def test_inline_markers():
    assert plain("E~g~ is **key** and x^2^ and $\\alpha h\\nu$") == "Eg is key and x2 and α hν"


# ---- build ----------------------------------------------------------------
def test_pptx_opens_with_14_slides(built):
    out, n, warns = built
    assert n == 14 and len(Presentation(str(out)).slides) == 14
    assert warns == []


def test_figure_numbering_and_captions(built):
    prs = Presentation(str(built[0]))
    caps = [sh.text_frame.text for sl in prs.slides for sh in sl.shapes if sh.name.startswith("Caption")]
    assert [c.split(".")[0] + "." + c.split(".")[1] for c in caps] == ["Fig. 1", "Fig. 2", "Fig. 3", "Fig. 4"]


def test_text_is_native_and_editable(built):
    prs = Presentation(str(built[0]))
    body = prs.slides[2]
    text = " ".join(sh.text_frame.text for sh in body.shapes if sh.has_text_frame)
    assert "Why the bandgap matters" in text and "Tauc plot tutorial" in text
    assert any(sh.has_table for sh in prs.slides[4].shapes)           # native table
    pics = [sh for sl in prs.slides for sh in sl.shapes if sh.shape_type == 13]
    assert len(pics) == 5                                              # 4 figures + 1 equation, nothing else


def test_notes_and_tabs(built):
    prs = Presentation(str(built[0]))
    assert "UV-Vis" in prs.slides[2].notes_slide.notes_text_frame.text
    tabs = [sh for sh in prs.slides[2].shapes if sh.name.startswith("Chrome Tab")]
    assert [t.text_frame.text for t in tabs] == ["Background", "Method", "Results", "Backup"]


@pytest.mark.parametrize("theme", ["navy", "mono", "forest"])
def test_themes_and_4x3(tmp_path, theme):
    n, _ = build_deck(EXAMPLE, tmp_path / "t.pptx", theme=theme)
    prs = Presentation(str(tmp_path / "t.pptx"))
    assert n == 14 and prs.slide_width == Pt(720)        # 10 in wide = 4:3
    assert lint(tmp_path / "t.pptx") == []


def test_references_split_across_slides(tmp_path):
    refs = "\n".join(f"{i}. " + "Long reference text " * 12 for i in range(1, 9))
    md = tmp_path / "r.md"
    md.write_text(f"---\ntitle: T\n---\n# S\n## References\n{refs}\n", encoding="utf-8")
    n, _ = build_deck(md, tmp_path / "r.pptx")
    assert n > 3                                         # title + divider + at least two reference slides
    assert not [f for f in lint(tmp_path / "r.pptx") if f.rule == "too-many-bullets"]


# ---- lint -----------------------------------------------------------------
def test_lint_clean_on_example(built):
    assert lint(built[0]) == []


def test_lint_catches_planted_problems(tmp_path):
    md = tmp_path / "bad.md"
    bullets = "\n".join(f"- point {i}" for i in range(8))
    md.write_text(f"---\ntitle: Bad\n---\n# S\n## Many\n{bullets}\n## Fig\n![]({FIG})\n"
                  f"## Long\n- {'word ' * 400}\n", encoding="utf-8")
    out = tmp_path / "bad.pptx"
    build_deck(md, out)
    prs = Presentation(str(out))
    for sh in prs.slides[2].shapes:                       # slide 3 ("Many"): shrink one run to 12 pt
        if sh.name == "Body":
            sh.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
    for sh in list(prs.slides[3].shapes):                 # slide 4 ("Fig"): drop its slide number
        if sh.name == "Chrome SlideNumber":
            sh._element.getparent().remove(sh._element)
    prs.save(str(out))
    rules = {(f.slide, f.rule) for f in lint(out)}
    assert {(3, "too-many-bullets"), (3, "font-size"), (4, "no-caption"), (4, "no-slide-number"),
            (5, "overflow")} <= rules


def test_cli(tmp_path, capsys):
    out = tmp_path / "x.pptx"
    assert main(["build", str(EXAMPLE), "-o", str(out), "--16x9"]) == 0
    assert main(["lint", str(out)]) == 0
    assert "no problems" in capsys.readouterr().out
    assert main(["build", str(tmp_path / "nope.md")]) == 2
