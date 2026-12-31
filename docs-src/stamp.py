import os, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from kpaths import *  # repo paths (kpaths.py)
import io, sys, pypdf
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
raw, out, left, center, title = sys.argv[1:6]
pdfmetrics.registerFont(TTFont('Pop', font('Poppins-Regular.ttf')))
pdfmetrics.registerFont(TTFont('PopB', font('Poppins-Medium.ttf')))
# pages are edited inside the writer (pypdf 5+; merging into reader pages was removed in pypdf 7)
w = pypdf.PdfWriter(clone_from=raw); N = len(w.pages); W, H = 210 * mm, 297 * mm
for i, pg in enumerate(w.pages):
    if i > 0:
        b = io.BytesIO(); c = canvas.Canvas(b, pagesize=(W, H)); y = 8 * mm
        c.setStrokeColorRGB(.83, .68, .25); c.setLineWidth(.8); c.line(14 * mm, y + 7 * mm, W - 14 * mm, y + 7 * mm)
        c.setFillColorRGB(.83, .68, .25); c.circle(17.5 * mm, y + 1.6 * mm, 3.7 * mm, stroke=0, fill=1)
        c.drawImage(str(LOGO), 14.2 * mm, y - 1.7 * mm, 6.6 * mm, 6.6 * mm, mask='auto')
        c.setFillColorRGB(.05, .08, .19); c.setFont('PopB', 8); c.drawString(23 * mm, y, left)
        c.setFont('Pop', 8); c.setFillColorRGB(.4, .42, .5); c.drawCentredString(W / 2 + 10 * mm, y, center)
        c.setFont('PopB', 8); c.setFillColorRGB(.05, .08, .19); c.drawRightString(W - 14 * mm, y, f'{i + 1} / {N}')
        c.save(); b.seek(0); pg.merge_page(pypdf.PdfReader(b).pages[0])
w.add_metadata({'/Title': title, '/Author': 'Anshuva Samanta'}); w.write(out); print(out, N, 'pages')
