"""Create the IT 123 troubleshooting submission PDF."""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    Flowable, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "report" / "IT123_Troubleshooting_Report.pdf"
EVIDENCE = ROOT / "evidence"
PAGE = A4
CONTENT = PAGE[0] - 88
NAVY = colors.HexColor("#17324C")
BLUE = colors.HexColor("#146F96")
PALE = colors.HexColor("#EBF4F7")
GRAY = colors.HexColor("#526170")

styles = getSampleStyleSheet()
for name, font, size, leading, color, before, after in [
    ("Kicker14", "Helvetica-Bold", 8, 11, BLUE, 0, 5),
    ("Title14", "Helvetica-Bold", 18, 22, NAVY, 0, 10),
    ("Head14", "Helvetica-Bold", 11.5, 15, NAVY, 10, 5),
    ("Body14", "Helvetica", 9, 12.5, NAVY, 0, 6),
    ("Small14", "Helvetica", 7.8, 10, GRAY, 0, 5),
    ("Cell14", "Helvetica", 8.3, 11, NAVY, 0, 0),
    ("White14", "Helvetica-Bold", 8.3, 11, colors.white, 0, 0),
]:
    styles.add(ParagraphStyle(name=name, fontName=font, fontSize=size, leading=leading,
                              textColor=color, spaceBefore=before, spaceAfter=after))

def para(text, style="Body14"):
    return Paragraph(text, styles[style])

class TopScreenshot(Flowable):
    """Show the top of the original VirtualBox screenshot without altering it."""
    def __init__(self, path, width, source_visible_pixels):
        super().__init__()
        self.path = str(path)
        self.width = width
        self.full_height = width * 800 / 1280
        self.height = width * source_visible_pixels / 1280

    def draw(self):
        canvas = self.canv
        canvas.saveState()
        clip = canvas.beginPath()
        clip.rect(0, 0, self.width, self.height)
        canvas.clipPath(clip, stroke=0)
        canvas.drawImage(self.path, 0, self.height - self.full_height,
                         self.width, self.full_height)
        canvas.restoreState()

def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#CDDAE3"))
    canvas.line(44, 36, PAGE[0] - 44, 36)
    canvas.setFillColor(GRAY)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(44, 24, "IT 123 / Troubleshooting Lab / Ubuntu Server")
    canvas.drawRightString(PAGE[0] - 44, 24, f"Page {doc.page}")
    canvas.restoreState()

story = [
    para("LABORATORY REPORT / 12 DECEMBER 2026", "Kicker14"),
    para("Diagnosing an application startup failure", "Title14"),
    para("<b>Environment:</b> Existing Ubuntu Server 26.04.1 LTS VM in VirtualBox. "
         "The exercise used a new test app in /home/kadmin/it123-troubleshooting/. "
         "Existing network and web services were not changed."),
    para("Issue and cause", "Head14"),
    para("A small Python HTTP app was deliberately started without its required "
         "<font name='Courier'>message.txt</font> file. It exited instead of serving "
         "a health message on <font name='Courier'>127.0.0.1:8765</font>."),
    para("Steps taken", "Head14"),
    para("1. Created <font name='Courier'>app.py</font> in a separate lab directory. "
         "2. Left <font name='Courier'>message.txt</font> absent. "
         "3. Ran <font name='Courier'>nohup python3 -u app.py &gt;app.log 2&gt;&amp;1 &lt;/dev/null &amp;</font>."),
    para("Diagnosis with two tools", "Head14"),
    para("1. <b>curl</b> to http://127.0.0.1:8765/ failed with connection error 7. "
         "2. <b>ss</b> showed no TCP listener on port 8765. "
         "3. The Python log identified <b>FileNotFoundError</b> for the missing file."),
    para("Evidence 1 - Before the fix", "Head14"),
    TopScreenshot(EVIDENCE / "before-fix.png", CONTENT, 350),
    Spacer(1, 5),
    para("Genuine VirtualBox capture: curl refused the connection; ss showed no listener; "
         "the traceback identified the missing startup file.", "Small14"),

    PageBreak(),
    para("Fix and verification", "Title14"),
    para("Created <font name='Courier'>message.txt</font> with the expected health message "
         "and restarted the test app. The app is bound to the VM's loopback address only."),
    para("Fix: <font name='Courier'>printf 'IT 123 troubleshooting service healthy\\n' &gt; message.txt</font>. "
         "Restart: <font name='Courier'>nohup python3 -u app.py &gt;app.log 2&gt;&amp;1 &lt;/dev/null &amp;</font>. "
         "Repeated the same curl and ss checks."),
    Table([
        [para("Check", "White14"), para("Before", "White14"), para("After", "White14")],
        [para("curl", "Cell14"), para("Connection refused", "Cell14"),
         para("HTTP/1.0 200 OK; expected message", "Cell14")],
        [para("ss", "Cell14"), para("No listener on 8765", "Cell14"),
         para("LISTEN at 127.0.0.1:8765", "Cell14")],
        [para("App log/process", "Cell14"), para("Missing-file traceback", "Cell14"),
         para("Python process running and serving requests", "Cell14")],
    ], colWidths=[90, 155, CONTENT - 245], style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ])),
    Spacer(1, 12),
    para("Evidence 2 - After the fix", "Head14"),
    TopScreenshot(EVIDENCE / "after-fix.png", CONTENT, 315),
    Spacer(1, 5),
    para("Genuine VirtualBox capture: curl returned HTTP 200 and the health message; "
         "ss confirmed the loopback listener; the Python process was running.", "Small14"),
    para("<b>Conclusion:</b> The missing startup file caused the failure. Adding it "
         "resolved the issue. A final curl and ss check still passed after the VM login "
         "screen was restored. The corrected test app remains running on 127.0.0.1:8765."),
    para("Screenshot method: saved SSH command results were displayed on the Ubuntu console "
         "before capturing the VirtualBox screen. Full steps and commands are in the "
         "companion Markdown report.", "Small14"),
]

doc = SimpleDocTemplate(str(OUT), pagesize=PAGE, leftMargin=44, rightMargin=44,
                        topMargin=44, bottomMargin=52,
                        title="IT 123 Troubleshooting Lab Report")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
