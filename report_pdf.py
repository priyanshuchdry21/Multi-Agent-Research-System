"""Export the original Writer Chain's complete report as a paginated PDF."""
from io import BytesIO
from pathlib import Path
import re
from xml.sax.saxutils import escape
import reportlab
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable

def _fonts():
    system=Path("/usr/share/fonts/truetype/dejavu")
    built_in=Path(reportlab.__file__).parent/"fonts"
    for name,file,fallback in [("RMBody","DejaVuSans.ttf","Vera.ttf"),("RMBold","DejaVuSans-Bold.ttf","VeraBd.ttf")]:
        if name not in pdfmetrics.getRegisteredFontNames():
            location=system/file
            if not location.is_file():location=built_in/fallback
            pdfmetrics.registerFont(TTFont(name,str(location)))
    pdfmetrics.registerFontFamily("RMBody",normal="RMBody",bold="RMBold",italic="RMBody",boldItalic="RMBold")

def _text(value):
    if isinstance(value,str):return value
    if isinstance(value,list):return "\n".join(str(b if isinstance(b,str) else b.get("text","")) for b in value if isinstance(b,(str,dict)))
    return str(value)

def _inline(text):
    return re.sub(r"\*\*(.+?)\*\*",r"<b>\1</b>",escape(text))

def make_report_pdf(topic,report):
    _fonts()
    buf=BytesIO()
    doc=SimpleDocTemplate(buf,pagesize=A4,leftMargin=20*mm,rightMargin=20*mm,topMargin=22*mm,bottomMargin=19*mm,
                          title="ResearchMind - "+str(topic),author="ResearchMind")
    body=ParagraphStyle("Body",fontName="RMBody",fontSize=10,leading=15,spaceAfter=6,textColor=colors.HexColor("#25242a"),splitLongWords=True)
    title=ParagraphStyle("Title",parent=body,fontName="RMBold",fontSize=20,leading=25,spaceAfter=12)
    heading=ParagraphStyle("Heading",parent=body,fontName="RMBold",fontSize=13,leading=18,spaceBefore=12,spaceAfter=7,keepWithNext=True)
    bullet=ParagraphStyle("Bullet",parent=body,leftIndent=12,firstLineIndent=-8)
    story=[Paragraph("ResearchMind | Research Report",body),Paragraph(escape(str(topic)),title),HRFlowable(width="100%",color=colors.HexColor("#ff8c32")),Spacer(1,10)]
    for raw in _text(report).splitlines():
        line=raw.strip()
        if not line:
            story.append(Spacer(1,4));continue
        head=re.match(r"^#{1,6}\s+(.+)$",line)
        if head:story.append(Paragraph(_inline(head[1]),heading));continue
        if re.match(r"^[-*+]\s+",line):story.append(Paragraph("• "+_inline(line[2:]),bullet));continue
        if re.fullmatch(r"[-*_]{3,}",line):story.append(HRFlowable(width="100%",color=colors.HexColor("#dddddd")));continue
        story.append(Paragraph(_inline(line),body))
    def page(canvas,doc):
        canvas.setFont("RMBody",8);canvas.setFillColor(colors.HexColor("#777777"))
        canvas.drawString(20*mm,12*mm,"ResearchMind")
        canvas.drawRightString(A4[0]-20*mm,12*mm,f"Page {doc.page}")
    doc.build(story,onFirstPage=page,onLaterPages=page)
    return buf.getvalue()
