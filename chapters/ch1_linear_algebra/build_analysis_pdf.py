"""Render analysis.md as an A4 PDF using an available Unicode font."""

from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def main():
    directory = Path(__file__).resolve().parent
    candidates = [Path("C:/Windows/Fonts/arial.ttf"),
                  Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")]
    font = next((path for path in candidates if path.is_file()), None)
    if font is None:
        raise RuntimeError("Install Arial or DejaVu Sans for Vietnamese text.")
    pdfmetrics.registerFont(TTFont("ChapterBody", str(font)))
    body = ParagraphStyle("Body", fontName="ChapterBody", fontSize=10,
                          leading=12.6, alignment=TA_JUSTIFY, spaceAfter=5)
    title = ParagraphStyle("Title", parent=body, fontSize=14, leading=17,
                           alignment=0, spaceAfter=8)
    heading = ParagraphStyle("Heading", parent=body, fontSize=10.5, leading=13,
                             alignment=0, spaceBefore=3, spaceAfter=3, keepWithNext=True)
    story = []
    for block in (directory / "analysis.md").read_text(encoding="utf-8").split("\n\n"):
        block = block.strip()
        if not block:
            continue
        style = title if block.startswith("# ") else heading if block.startswith("## ") else body
        content = block.lstrip("# ") if block.startswith("#") else block
        story.append(Paragraph(escape(content).replace("\n", " "), style))
    def footer(canvas, doc):
        canvas.setFillColor(colors.HexColor("#555555"))
        canvas.setFont("ChapterBody", 8)
        canvas.drawString(38, 23, "Chương 1 — Phân tích thuật toán và phản tư — 03/12/2026")
        canvas.drawRightString(A4[0] - 38, 23, str(doc.page))
    document = SimpleDocTemplate(str(directory / "analysis.pdf"), pagesize=A4,
                                  leftMargin=38, rightMargin=38, topMargin=32, bottomMargin=38)
    document.build(story, onFirstPage=footer, onLaterPages=footer)
    print(directory / "analysis.pdf")


if __name__ == "__main__":
    main()
