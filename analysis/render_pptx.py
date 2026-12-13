"""Render a .pptx to PNG thumbnails. LibreOffice if installed, else PowerPoint via COM (Windows).

    python render_pptx.py talk.pptx outdir [width_px]
Writes outdir/talk.pdf and outdir/slide-01.png ... (PDF -> PNG with PyMuPDF).
"""
import shutil
import subprocess
import sys
from pathlib import Path

import pymupdf as fitz  # PyMuPDF

PS = r"""
param($src, $dst)
$started = -not (Get-Process POWERPNT -ErrorAction SilentlyContinue)
$app = New-Object -ComObject PowerPoint.Application
$pres = $app.Presentations.Open($src, $true, $false, $false)
$pres.SaveAs($dst, 32)
$pres.Close()
if ($started) { $app.Quit() }
"""


def to_pdf(pptx: Path, out: Path) -> str:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if soffice:
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(out), str(pptx)], check=True)
        return "LibreOffice"
    ps1 = out / "_render.ps1"
    ps1.write_text(PS, encoding="utf-8")
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1),
                    str(pptx.resolve()), str((out / (pptx.stem + ".pdf")).resolve())], check=True)
    ps1.unlink()
    return "PowerPoint (COM)"


def main(pptx, outdir, width=1280):
    pptx, out = Path(pptx), Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    used = to_pdf(pptx, out)
    doc = fitz.open(out / (pptx.stem + ".pdf"))
    for i, page in enumerate(doc, 1):
        page.get_pixmap(matrix=fitz.Matrix(width / page.rect.width, width / page.rect.width)).save(out / f"slide-{i:02d}.png")
    print(f"{used}: {len(doc)} slides -> {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1280)
