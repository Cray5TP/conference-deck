<p align="center"><img src="assets/hero.png" alt="Markdown in. Editable deck out. 14 slides built in 0.18 s, 111 editable shapes." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-16_passing-00a888?style=flat-square" alt="16 tests passing">
  <img src="https://img.shields.io/badge/lint-5%2F5_planted_problems_caught-e76624?style=flat-square" alt="5 of 5 planted problems caught">
</p>

<h1 align="center">🎞️ A 14-slide conference deck in 0.18 s,<br>and every word is still editable.</h1>

<h3 align="center">confdeck turns one Markdown file plus your figures into a conference-style PowerPoint with real text boxes, native tables and numbered figures, then lints it.<br>Measured on the 14-slide example in this repo, not estimated.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>⚡ 0.18 s</h2><b>to build 14 slides</b><br><sub>median of 10 runs · 1.08 s from the shell incl. Python start</sub></td>
<td align="center" width="33%"><h2>✏️ 111</h2><b>editable shapes, 3,228 characters</b><br><sub>a screenshot-only deck of the same slides has 0</sub></td>
<td align="center" width="33%"><h2>🔎 5 / 5</h2><b>planted problems caught by lint</b><br><sub>0 false alarms · 0 findings on the clean deck</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/thumbs.png" alt="All 14 slides of the example deck rendered by PowerPoint" width="100%"></p>

<p align="center"><sub>The example deck (<code>examples/talk.md</code>, synthetic data only), rendered by PowerPoint. Slide types are inferred from the Markdown.</sub></p>

<p align="center"><img src="assets/slides.gif" alt="Flipping through the 14 slides" width="88%"></p>

## 🌱 New here?

Preparing a conference talk usually means dragging boxes around in PowerPoint for an afternoon. confdeck lets you write the talk as a plain text file (Markdown: `#` for a section, `-` for a bullet) and builds the whole PowerPoint for you. The slides are real PowerPoint objects, so you can still fix a typo on the day. It also checks the deck for common mistakes, like text that is too small or a figure with no caption. It suits researchers and anyone giving talks who would rather write than drag. The headline **0.18 s for 14 slides** is how long the build takes: less than a blink. **5 / 5** means we hid five mistakes in a test deck on purpose, and the checker found all five without raising a false alarm.

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: the Markdown source of the example talk. Right: six of the 14 slides `confdeck build` makes from it (rendered to PNG; the PowerPoint file itself keeps editable text boxes and tables). Regenerate with `python analysis/before_after.py`.

## 🤔 Why

Conference talks are mostly the same ten slide shapes: title, section divider, bullets, figure with a numbered caption, equation, table, key message, references, backup. Dragging them together by hand costs an afternoon, and exporting images makes the last-minute fix at the venue impossible. confdeck keeps the text, tables and captions as native PowerPoint objects, so you fix a typo in PowerPoint, not in your source.

| You write in Markdown | You get |
|---|---|
| front matter: `title`, `authors` (with affiliation numbers), `venue`, `date`, `theme` | title slide with superscript affiliations |
| `# Section` | divider slide + a tab across the top of every slide of that section |
| `## Title` + `- bullets` | bullet slide (font shrinks 26 → 18 pt to fit) |
| `![caption](fig.png)` | figure aspect-fit, auto "Fig. N." caption, alt text |
| figure + bullets | two-column slide |
| `$$ LaTeX $$` | equation (matplotlib mathtext, transparent PNG, LaTeX kept as alt text) |
| markdown table | native PowerPoint table |
| `> key: message` | accent band at the bottom of the slide |
| `Note: text` | speaker notes |
| `## References` + numbered list | numbered references, split over slides if long |
| `---backup---` | backup divider + "Backup" tab for everything after it |

Plus `confdeck lint talk.pptx`: font < 18 pt, more than 6 bullets, text that overflows its box (estimate), figures without captions, missing slide numbers.

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="Terminal: install, build the example, lint it, lint a deliberately bad deck" width="88%"></p>

```bash
git clone https://github.com/Cray5TP/conference-deck && cd conference-deck
pip install .

confdeck build examples/talk.md -o talk.pptx --16x9   # --theme navy|mono|forest, default is 4:3
confdeck lint talk.pptx                               # exit code 1 if anything is flagged
```

Needs Python 3.9+, `python-pptx`, `pyyaml`, `matplotlib`. No PowerPoint needed to build or lint. Minimal talk:

```markdown
---
title: "My talk"
authors: [{name: Jane Doe, aff: 1}]
affiliations: [Example University]
venue: Example Conference
date: 1 May 2027
---

# Results

## Main finding
- First point with E~g~ and cm^-1^ and **bold**
> key: One sentence the audience must keep
Note: What to say here.
```

Inline: `**bold**`, `^sup^`, `~sub~`, and `$\alpha$`-style Greek letters in bullets.

## 📊 Results

<table align="center">
<tr>
<td align="center" width="50%"><img src="assets/fig1-planted.png" alt="5 of 5 planted problems caught"><br><sub><b>Fig. 1</b> A deliberately bad deck with 5 planted problems: lint reports all 5 and nothing else.</sub></td>
<td align="center" width="50%"><img src="assets/fig2-editable.png" alt="111 editable shapes versus 0"><br><sub><b>Fig. 2</b> 111 editable shapes (3,228 characters) in the confdeck deck; 0 in a deck of slide screenshots.</sub></td>
</tr>
<tr>
<td align="center" width="50%"><img src="assets/fig3-build.png" alt="Build time of 10 runs"><br><sub><b>Fig. 3</b> Build time of the 14-slide example: median 0.176 s (min 0.145, max 0.226); lint takes 32 ms.</sub></td>
<td align="center" width="50%"><img src="assets/fig4-size.png" alt="File size 564 KB vs 751 KB"><br><sub><b>Fig. 4</b> File size: 564 KB editable vs 751 KB as 1280 px full-slide PNGs.</sub></td>
</tr>
</table>

**What good vs. bad looks like:** build time is better when lower, but anything under a few seconds is fine for a talk. The number that matters more is "editable shapes": more than 0 means you can click into the text and fix it, while 0 means the slides are just pictures. For the checker, you want "caught" high and "false alarms" at 0, since false alarms make you stop trusting it. File size is better when smaller; the editable file is smaller than the picture version.

How measured: `python analysis/bench.py` (output `analysis/results.json`), Windows 11, Python 3.12.8, python-pptx 1.0.2, 2026-12-13. Build time is parse + equation render + layout + save, 10 consecutive runs with the equation cache cleared. The planted deck (`analysis/bad.md`) has 3 problems written in Markdown (8 bullets, a figure without caption, a text that cannot fit) and 2 planted into the built file (a 12 pt run, a deleted slide-number field). The image-only deck is made from the PowerPoint-rendered thumbnails of the same 14 slides. Thumbnails: PowerPoint (COM) saved the deck as PDF and PyMuPDF converted it to PNG (`analysis/render_pptx.py`; it uses LibreOffice instead if `soffice` is on PATH). The slides in the thumbnail grid were checked by eye.

## ⚙️ How it works

1. `confdeck/parse.py` reads the front matter (YAML) and walks the Markdown line by line. `#` starts a section, `##` a slide; images, `$$` blocks, tables, `> key:` and `Note:` lines are attached to the current slide. The slide type is inferred from what the slide contains.
2. `confdeck/build.py` lays slides out in inches on a blank "Title Only" layout (so PowerPoint's outline view still has real titles), using python-pptx text boxes, a native table and pictures. Bullets use real PowerPoint bullet formatting; the slide number is a real slide-number field.
3. `confdeck/metrics.py` estimates text height (0.53 em average glyph width, 1.2 line spacing). The builder uses it to shrink fonts down to 18 pt; the linter uses the same estimate to flag overflow.
4. `confdeck/lint.py` reads any `.pptx` and reports problems per slide. Tabs, footer and slide numbers are exempt from the 18 pt rule.

Themes: `navy` (default, `#1F3864` + orange `#ED7D31` key band), `mono`, `forest`. Fonts: Arial, with Pretendard declared as the East Asian font.

## ⚠️ Limits

- Equations are pictures (matplotlib mathtext covers common LaTeX, not all). The LaTeX source is kept in the alt text; they are not native PowerPoint equations.
- The overflow check is an estimate, not a layout engine. It can miss tight cases and, rarely, flag a box that fits. Open the deck once before presenting.
- Layouts are fixed (no custom templates yet). Numbers in the README come from one machine and one example deck; build time depends on figure sizes.
- Thumbnails were rendered with PowerPoint on Windows. I did not render the deck in Keynote or Google Slides, and LibreOffice was not installed here, so that path is untested.
- Bullets nest one level deep; `^sup^`/`~sub~` markers do not nest.

## 📖 Words used here

- **Markdown**: a simple way to write formatted text with plain characters, for example `#` for a heading and `-` for a bullet.
- **PowerPoint / `.pptx`**: Microsoft's slide program and its file format.
- **Editable shapes / native objects**: text boxes, tables and numbers that PowerPoint itself understands, so you can click and change them. The opposite is a slide that is only a screenshot.
- **Lint / linter**: a checker that reads a finished file and points out likely mistakes, like a spell-checker for slide design.
- **Planted problems / false alarm**: mistakes we added to a test deck on purpose to see if the checker finds them. A false alarm is when it complains about something that is actually fine.
- **Front matter**: a small header at the top of the file with the title, authors and date.
- **Affiliation**: the university or company a speaker belongs to.
- **Superscript / subscript**: small raised or lowered characters, like the 2 in cm^2^ or the g in E~g~.
- **LaTeX / equation / mathtext**: LaTeX is a way to write math as text. matplotlib's mathtext draws it as a picture.
- **Alt text**: a text description stored with a picture, for screen readers and for keeping the source.
- **Aspect-fit**: scaling a picture to fit the space without stretching it.
- **pt (point)**: a unit for font size. Talk text under 18 pt is hard to read from the back of a room.
- **Speaker notes**: private notes for the presenter that the audience does not see.
- **Backup slides**: extra slides placed after the end, kept for questions.
- **Theme**: a ready-made color and font set.
- **Slide-number field**: a real PowerPoint field that numbers slides by itself.
- **Median / min / max**: the middle, fastest and slowest of the repeated runs.
- **Python / python-pptx / pyyaml / matplotlib**: the Python language and the libraries confdeck uses to write PowerPoint files, read the header, and draw equations.
- **PDF / PNG / COM / LibreOffice**: PDF and PNG are document and image formats. COM is how a program remotely controls PowerPoint on Windows; LibreOffice is a free office suite that can do the same job.
- **Keynote / Google Slides**: other slide programs, not tested here.

## ⭐ If this helped

A star helps others find it. Issues with a failing `talk.md` are the most useful bug reports.

## 📄 License

MIT, see [LICENSE](LICENSE). The example talk and all figures are synthetic and made for this repo.
