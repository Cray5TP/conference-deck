"""Writes the README image sources (HTML) from analysis/results.json, the real terminal output and the
rendered slide thumbnails. Run order:
    python analysis/render_pptx.py examples/talk.pptx analysis/render
    python analysis/bench.py
    python assets/src/gen.py && python assets/src/render.py && python assets/src/gif.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from confdeck.parse import parse_file  # noqa: E402

R = json.loads((ROOT / "analysis" / "results.json").read_text(encoding="utf-8"))
TERM = (HERE / "terminal.txt").read_text(encoding="utf-8").splitlines()
SL = "../../analysis/render/slide-{:02d}.png"
deck = parse_file(ROOT / "examples" / "talk.md")
LAYOUT = [s.layout.replace("two-column", "figure + bullets") for s in deck.slides]
sh, io = R["shapes"], R["image_only_deck"]
pl = R["planted_problems"]
med = R["build_seconds_median"]
HEAD = '<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css"><style>.frame>*{{position:relative}}{css}</style></head><body>'


def page(name, css, body, script=""):
    (HERE / f"{name}.html").write_text(HEAD.format(css=css) + body + script + "</body></html>", encoding="utf-8")


# ---- hero --------------------------------------------------------------------------------------
page("hero", """
.frame{width:1280px;height:640px;padding:64px 72px;display:grid;grid-template-columns:1.25fr 1fr;gap:56px;align-items:center}
h1{font:800 60px/1.04 Inter;letter-spacing:-.035em;margin:22px 0 20px}
h1 em{font-style:normal;background:linear-gradient(90deg,var(--sonnet),var(--fable));-webkit-background-clip:text;color:transparent}
p.sub{font:400 21px/1.45 Inter;color:var(--text-secondary);max-width:560px}
.chips{display:flex;flex-wrap:wrap;gap:10px;margin-top:34px}
.stat{padding:36px 36px 30px;position:relative}
.stat .big{font:700 92px/1 'JetBrains Mono';letter-spacing:-.04em;margin:14px 0 10px}
.stat .lbl{font:500 18px/1.4 Inter}
.stat .note{font:400 14px/1.5 Inter;color:var(--text-secondary);margin-top:6px}
.bars{margin-top:26px;display:grid;gap:10px}
.bar{height:14px;border-radius:4px;min-width:3px}
.row{display:flex;justify-content:space-between;font:500 13px 'JetBrains Mono';color:var(--text-secondary);margin-bottom:5px}
.row b{color:var(--text-primary);font-weight:500}
.badge{position:absolute;top:22px;right:22px;font:600 12px 'JetBrains Mono';color:#0b0c0e;background:var(--haiku);padding:5px 9px;border-radius:6px}
""", f"""<div class="frame">
<div>
  <div class="eyebrow">talk.md + figures/ · confdeck</div>
  <h1>Markdown in.<br><em>Editable</em><br>deck out.</h1>
  <p class="sub">One Markdown file becomes a conference-style PowerPoint: real text boxes, native tables, numbered figures, section tabs. A linter checks it before you present.</p>
  <div class="chips">
    <span class="chip"><span class="dot" style="background:var(--sonnet)"></span>Fig. N captions</span>
    <span class="chip"><span class="dot" style="background:var(--opus)"></span>section tabs</span>
    <span class="chip"><span class="dot" style="background:var(--haiku)"></span>confdeck lint</span>
  </div>
</div>
<div class="card stat">
  <span class="badge">MEASURED</span>
  <div class="eyebrow">14 slides · median of {R['build_runs']} builds</div>
  <div class="big">{med:.2f} s</div>
  <div class="lbl">to build it · {sh['native_editable']} editable shapes</div>
  <div class="bars">
    <div><div class="row"><span>confdeck deck</span><b>{sh['native_editable']} editable shapes</b></div><div class="bar" style="background:var(--sonnet);width:100%"></div></div>
    <div><div class="row"><span>same slides as screenshots</span><b>{io['shapes']['native_editable']}</b></div><div class="bar" style="background:var(--opus);width:0%"></div></div>
  </div>
  <div class="note">Windows 11, Python {R['python']}, {R['date']}. Reproduce: <span class="mono" style="color:var(--text-primary)">python analysis/bench.py</span></div>
</div>
</div>""")

# ---- thumbnails grid ---------------------------------------------------------------------------
tiles = "".join(
    f'<div class="t"><div class="im"><img src="{SL.format(i + 1)}"></div><div class="lab"><span class="n">{i + 1:02d}</span><span class="k">{LAYOUT[i]}</span></div></div>'
    for i in range(len(LAYOUT)))
page("thumbs", """
.frame{width:1280px;height:960px;padding:34px 40px}
.g{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}
.im{border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#fff}
.im img{width:100%;display:block}
.lab{display:flex;justify-content:space-between;margin-top:6px}
.n{font:600 13px 'JetBrains Mono';color:var(--text-primary)}
.k{font:500 12px 'JetBrains Mono';color:var(--sonnet)}
.c{background:var(--surface-1);border:1px solid var(--line);border-radius:8px;padding:20px;display:flex;flex-direction:column;justify-content:center;height:168px}
.c b{font:700 34px/1 'JetBrains Mono';letter-spacing:-.03em}
.c span{font:500 15px/1.4 Inter;color:var(--text-secondary);margin-top:8px}
""", f"""<div class="frame"><div class="g">{tiles}
<div class="c"><b>{sh['slides']} slides</b><span>built from one Markdown file, rendered by PowerPoint</span></div>
<div class="c"><b>{R['lint_findings_on_example']} findings</b><span>confdeck lint on this deck. Every text box is editable.</span></div>
</div></div>""")

# ---- results figures ---------------------------------------------------------------------------
FIG = """
.frame{width:1280px;height:640px;padding:48px 64px}
h2{font:700 34px/1.15 Inter;letter-spacing:-.02em;margin:14px 0 26px}
.mono{font-family:'JetBrains Mono'}
.row{display:flex;justify-content:space-between;font:500 20px 'JetBrains Mono';color:var(--text-secondary);margin-bottom:8px}
.row b{color:var(--text-primary);font-weight:600}
.bar{height:34px;border-radius:6px;min-width:4px}
.grid{display:grid;gap:22px}
"""
names = {"too-many-bullets": "more than 6 bullets", "no-caption": "figure without caption",
         "overflow": "text overflows its box", "font-size": "font below 18 pt", "no-slide-number": "missing slide number"}
rows = ""
for line in pl["all"]:
    rule = line.split("[")[1].split("]")[0]
    rows += (f'<div class="r"><span class="ok">caught</span><span class="nm">{names[rule]}</span>'
             f'<span class="sl">{line.split(":")[0]}</span></div>')
page("fig1-planted", FIG + """
.r{display:grid;column-gap:24px;grid-template-columns:130px 1fr 130px;align-items:center;padding:14px 20px;border-bottom:1px solid var(--line);font:500 24px Inter}
.ok{font:700 18px 'JetBrains Mono';color:#0b0c0e;background:var(--haiku);padding:5px 12px;border-radius:6px;text-align:center}
.sl{font:500 20px 'JetBrains Mono';color:var(--text-secondary);text-align:right}
.card{padding:6px 0}
""", f"""<div class="frame"><div class="eyebrow">deliberately bad deck · {pl['planted']} planted problems</div>
<h2>{pl['caught']} of {pl['planted']} caught, {pl['extra_findings']} false alarms,<br>{R['lint_findings_on_example']} findings on the clean deck</h2>
<div class="card">{rows}</div></div>""")

page("fig2-editable", FIG, f"""<div class="frame"><div class="eyebrow">same 14 slides, two ways</div>
<h2>{sh['native_editable']} editable shapes instead of {io['shapes']['pictures']} pictures</h2>
<div class="grid">
<div><div class="row"><span>confdeck: text boxes + native table</span><b>{sh['native_editable']}</b></div><div class="bar" style="background:var(--sonnet);width:100%"></div></div>
<div><div class="row"><span>screenshots in a deck: editable shapes</span><b>{io['shapes']['native_editable']}</b></div><div class="bar" style="background:var(--opus);width:0.5%"></div></div>
<div><div class="row"><span>confdeck: editable characters</span><b>{sh['editable_chars']:,}</b></div><div class="bar" style="background:var(--sonnet);width:100%"></div></div>
<div><div class="row"><span>screenshots in a deck: editable characters</span><b>{io['shapes']['editable_chars']}</b></div><div class="bar" style="background:var(--opus);width:0.5%"></div></div>
</div>
<div class="eyebrow" style="margin-top:22px">confdeck keeps {sh['pictures']} pictures: 4 figures and 1 equation</div></div>""")

mx = max(R["build_seconds_all"])
cols = "".join(
    f'<div style="flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:8px">'
    f'<span class="mono" style="font-size:15px;color:var(--text-secondary)">{t:.2f}</span>'
    f'<div style="width:100%;height:{t / mx * 250:.0f}px;background:var(--sonnet);border-radius:6px 6px 0 0"></div></div>'
    for t in R["build_seconds_all"])
page("fig3-build", FIG, f"""<div class="frame"><div class="eyebrow">14-slide example, {R['build_runs']} consecutive builds, seconds</div>
<h2>{med:.2f} s median in Python, {R['cli_wall_seconds_median']:.2f} s from the command line<br>(interpreter start included)</h2>
<div style="display:flex;gap:10px;align-items:flex-end;height:300px;border-bottom:2px solid var(--line)">{cols}</div>
<div class="eyebrow" style="margin-top:14px">lint of the finished deck: {R['lint_seconds_median'] * 1000:.0f} ms median</div></div>""")

kb, kbi = R["pptx_bytes"] / 1024, io["bytes"] / 1024
page("fig4-size", FIG, f"""<div class="frame"><div class="eyebrow">file size, same 14 slides</div>
<h2>{kb:.0f} KB and fully editable,<br>vs {kbi:.0f} KB as full-slide PNGs</h2>
<div class="grid" style="margin-top:34px">
<div><div class="row"><span>confdeck .pptx</span><b>{kb:.0f} KB</b></div><div class="bar" style="background:var(--sonnet);width:{kb / kbi * 100:.0f}%"></div></div>
<div><div class="row"><span>image-only .pptx (1280 px PNGs)</span><b>{kbi:.0f} KB</b></div><div class="bar" style="background:var(--opus);width:100%"></div></div>
</div>
<div class="eyebrow" style="margin-top:30px">Figures are embedded at 300 dpi; the screenshots are only 1280 px wide.</div></div>""")

# ---- slides GIF --------------------------------------------------------------------------------
imgs = "".join(f'<img id="s{i}" src="{SL.format(i + 1)}">' for i in range(len(LAYOUT)))
page("slides", """
.frame{width:960px;height:540px;padding:26px 48px 0}
.stage{position:relative;width:864px;height:486px;border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#fff}
.stage img{position:absolute;inset:0;width:100%;opacity:0}
.cap{position:absolute;left:48px;bottom:6px;font:500 15px 'JetBrains Mono';color:var(--text-secondary)}
.cap b{color:var(--text-primary);font-weight:600}
""", f'<div class="frame"><div class="stage">{imgs}</div><div class="cap" id="c"></div></div>',
     f"""<script>
const K={json.dumps(LAYOUT)}, STEP=0.9;
function render(t){{
  const i=Math.min(K.length-1,Math.floor(t/STEP)), f=Math.min(1,(t-i*STEP)/0.15);
  for(let j=0;j<K.length;j++){{const e=document.getElementById('s'+j);
    e.style.opacity=j==i?f:(j==i-1?1:0); e.style.zIndex=j==i?2:1;}}
  document.getElementById('c').innerHTML='<b>slide '+String(i+1).padStart(2,'0')+' / '+K.length+'</b> · '+K[i];
}}
render(0);
</script>""")

# ---- terminal GIF (real captured output) -------------------------------------------------------
out = {"build": TERM[1], "lint_ok": TERM[2], "bad": TERM[3:]}
bad = "\n".join(
    (f"<span class='d'>{l}</span>" if "problem(s)" not in l else f"<span class='o'>{l}</span>") for l in out["bad"])
cmds = [
    ("pip install -q .", ""),
    ("confdeck --version", TERM[0]),
    ("confdeck build examples/talk.md -o talk.pptx --16x9", out["build"].replace("<", "&lt;")),
    ("confdeck lint talk.pptx", f"<span class='p'>{out['lint_ok']}</span>"),
    ("confdeck lint analysis/out/bad.pptx", bad),
]
L = ",\n ".join(f'["cmd", {json.dumps(c)}], ["out", {json.dumps(o)}]' if o else f'["cmd", {json.dumps(c)}]' for c, o in cmds)
page("terminal", """
.frame{width:960px;height:600px;padding:28px}
.win{height:100%;display:flex;flex-direction:column;overflow:hidden}
.bar{height:38px;display:flex;align-items:center;gap:8px;padding:0 14px;border-bottom:1px solid var(--line)}
.bar i{width:12px;height:12px;border-radius:50%;background:#3a3a3a}
.bar span{margin-left:10px;font:500 12px 'JetBrains Mono';color:var(--text-tertiary)}
pre{flex:1;padding:18px 20px;font:400 13.5px/1.62 'JetBrains Mono';color:#cfcfcf;white-space:pre;overflow:hidden}
.p{color:var(--haiku)} .c{color:var(--text-primary)} .d{color:var(--text-secondary)} .o{color:var(--sonnet);font-weight:700}
.cur{display:inline-block;width:8px;height:16px;background:#cfcfcf;vertical-align:-3px}
""", '<div class="frame"><div class="card win"><div class="bar"><i></i><i></i><i></i><span>~/conference-deck — bash</span></div><pre id="t"></pre></div></div>',
     """<script>
const L=[""" + L + """];
const CPS=38, PAUSE=0.7;
const plan=[];let t0=0.5;
for(const [k,s] of L){ if(k=="cmd"){plan.push([k,s,t0]);t0+=s.length/CPS+0.35;} else {plan.push([k,s,t0]);t0+=PAUSE+(s.split("\\n").length>3?2.2:0.4);} }
function esc(x){return x.replace(/&/g,"&amp;").replace(/</g,"&lt;")}
function render(t){
  let h="",typing=false;
  for(const [k,s,a] of plan){
    if(t<a) break;
    if(k=="cmd"){const n=Math.min(s.length,Math.floor((t-a)*CPS)); h+=`<span class='p'>$</span> <span class='c'>${esc(s.slice(0,n))}</span>`; if(n<s.length){typing=true;break;} h+="\\n";}
    else h+=s+"\\n";
  }
  if(!typing) h+=`<span class='p'>$</span> `;
  h+=`<span class="cur" style="opacity:${typing||Math.floor(t*2)%2==0?1:0}"></span>`;
  document.getElementById('t').innerHTML=h;
}
render(0);
</script>""")
print("wrote html")
