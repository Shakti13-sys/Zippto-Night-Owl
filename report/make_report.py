"""One PDF for submission: CFO memo (page 1) followed by findings, the 12 answers, method and limits.
    python report/make_report.py"""
import io
import re
from pathlib import Path
from xml.sax.saxutils import escape

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Table

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "documentation"
FONTS = Path("/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont("R", FONTS / "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("B", FONTS / "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFontFamily("R", normal="R", bold="B", italic="R", boldItalic="B")
BODY = ParagraphStyle("body", fontName="R", fontSize=8.5, leading=11.5, spaceAfter=4)
CELL = ParagraphStyle("cell", parent=BODY, fontSize=6.6, leading=8.4, spaceAfter=0)
HEADS = [ParagraphStyle(f"h{i}", parent=BODY, fontName="B", fontSize=s, leading=s * 1.3, spaceBefore=8)
         for i, s in enumerate([14, 11, 9.5], 1)]


def inline(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", escape(text)).replace("`", "")
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)


def flow(markdown):
    out, rows = [], []
    markdown = re.sub(r"```.*?```", "", markdown, flags=re.S)          # SQL lives in the repository
    for line in markdown.splitlines() + [""]:
        if line.startswith("|"):
            if not re.fullmatch(r"\|[-| :]+\|?", line):
                rows.append([Paragraph(inline(c.strip()), CELL) for c in line.strip("|").split("|")])
            continue
        if rows:
            t = Table(rows, repeatRows=1, colWidths=[770 / len(rows[0])] * len(rows[0]))
            t.setStyle([("GRID", (0, 0), (-1, -1), 0.3, colors.lightgrey), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke)])
            out.append(t)
            rows = []
        if not line.strip() or line.startswith(">"):
            continue
        head = re.match(r"(#{1,3}) (.*)", line)
        if head:
            out.append(Paragraph(inline(head[2]), HEADS[len(head[1]) - 1]))
        elif line.startswith("- "):
            out.append(Paragraph(inline(line[2:]), BODY, bulletText="•"))
        else:
            out.append(Paragraph(inline(line), BODY))
    return out


story = []
for name in ["results_and_findings.md", "business_questions.md", "methodology.md", "known_limitations.md", "ai_usage_log.md"]:
    story += flow((DOCS / name).read_text(encoding="utf-8")) + [PageBreak()]
buffer = io.BytesIO()
SimpleDocTemplate(buffer, pagesize=landscape(A4), leftMargin=36, rightMargin=36, topMargin=30, bottomMargin=30).build(story[:-1])
writer = PdfWriter()
for source in [DOCS / "cfo_memo.pdf", buffer]:
    for page in PdfReader(source).pages:
        writer.add_page(page)
out = ROOT / "report" / "Night_Owl_Report.pdf"
writer.write(out)
print(out, len(writer.pages), "pages")
