"""Build the style-guide PDF of one DrLi3d version folder.
usage: python3 make_pdf.py v1-kinetic-robot   (reads README.md, script.txt, images/*.jpg)"""
import os, sys, glob, re
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle, Preformatted
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

ROOT = os.path.dirname(os.path.abspath(__file__))
folder = os.path.join(ROOT, sys.argv[1])
name = sys.argv[1]
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVM", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"))
from reportlab.lib.fonts import addMapping
addMapping("DV", 0, 0, "DV"); addMapping("DV", 1, 0, "DVB"); addMapping("DV", 0, 1, "DV"); addMapping("DV", 1, 1, "DVB")
ss = getSampleStyleSheet()
H1 = ParagraphStyle("h1", parent=ss["Title"], fontName="DVB", fontSize=22, spaceAfter=8)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="DVB", textColor=colors.HexColor("#ff6a1a"))
B = ParagraphStyle("b", parent=ss["BodyText"], fontName="DV", fontSize=9.5, leading=13.5)
MONO = ParagraphStyle("m", parent=ss["Code"], fontName="DVM", fontSize=8.5, leading=11)

def inline(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"`(.+?)`", r"<font face='DVM'>\1</font>", t)

def md_to_flow(md):
    out = []
    lines = md.splitlines(); i = 0
    while i < len(lines):
        l = lines[i]; st = l.strip()
        if not st: i += 1; continue
        if st.startswith("```"):
            j = i + 1; buf = []
            while j < len(lines) and not lines[j].strip().startswith("```"): buf.append(lines[j]); j += 1
            out.append(Preformatted("\n".join(buf), MONO)); i = j + 1; continue
        if st.startswith("# "): out.append(Paragraph(inline(st[2:]), H1)); i += 1; continue
        if st.startswith("## "): out.append(Paragraph(inline(st[3:]), H2)); i += 1; continue
        if st.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                r = lines[i].strip()
                if not re.match(r"^\|[-| :]+\|$", r): rows.append([c.strip() for c in r.strip("|").split("|")])
                i += 1
            t = Table([[Paragraph(inline(c), B) for c in r] for r in rows], repeatRows=1)
            t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.3, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eeeeee")), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
            out.append(t); out.append(Spacer(1, 6)); continue
        if st.startswith(("- ", "* ")):
            out.append(Paragraph("• " + inline(st[2:]), B)); i += 1; continue
        buf = []
        while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith(("#", "|", "- ", "* ", "```")):
            buf.append(lines[i].strip()); i += 1
        out.append(Paragraph(inline(" ".join(buf)), B)); out.append(Spacer(1, 4))
    return out

story = []
readme = open(os.path.join(folder, "README.md")).read()
story += md_to_flow(readme)
story.append(PageBreak())
story.append(Paragraph("Voiceover script", H2))
story.append(Paragraph(inline(open(os.path.join(folder, "script.txt")).read()).replace("\n", "<br/>"), B))
imgs = sorted(glob.glob(os.path.join(folder, "images", "*.jpg")))
stills = [p for p in imgs if "still" in os.path.basename(p) or os.path.basename(p).startswith("preview_v")]
boards = [p for p in imgs if "board" in os.path.basename(p) or "contact" in os.path.basename(p)]
if stills:
    story.append(PageBreak()); story.append(Paragraph("Key frames from the video", H2))
    row = []
    for p in stills:
        row.append(Image(p, width=34 * mm, height=60 * mm))
        if len(row) == 5:
            story.append(Table([row])); story.append(Spacer(1, 4)); row = []
    if row: story.append(Table([row]))
for p in boards:
    story.append(PageBreak()); story.append(Paragraph(os.path.basename(p).replace("_", " ").replace(".jpg", ""), H2))
    from PIL import Image as PI
    w, h = PI.open(p).size
    W = 180 * mm; story.append(Image(p, width=W, height=W * h / w if W * h / w < 250 * mm else 250 * mm))
out = os.path.join(folder, f"DrLi3d_{name}_styleguide.pdf")
SimpleDocTemplate(out, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=15 * mm, bottomMargin=15 * mm,
                  title=f"DrLi3d {name} style guide").build(story)
print("wrote", out)
