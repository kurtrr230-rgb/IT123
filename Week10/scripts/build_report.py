"""Build the IT 123 Week 10 Ubuntu adaptation report from VM evidence."""

from io import BytesIO
from pathlib import Path

import pypdfium2 as pdfium
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "report" / "IT123_Week10_Ubuntu_Firewall_VPN_Lab.pdf"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
NAVY = colors.HexColor("#17324d")
BLUE = colors.HexColor("#226c97")
STYLES = getSampleStyleSheet()
STYLES.add(ParagraphStyle(name="ReportTitle", parent=STYLES["Title"], fontName="Helvetica-Bold", fontSize=21, leading=25, textColor=NAVY, spaceAfter=7))
STYLES.add(ParagraphStyle(name="ReportSub", parent=STYLES["Normal"], fontSize=11, leading=15, textColor=BLUE, spaceAfter=12))
STYLES.add(ParagraphStyle(name="Section", parent=STYLES["Heading2"], fontSize=12, leading=15, textColor=NAVY, spaceBefore=11, spaceAfter=5))
STYLES.add(ParagraphStyle(name="Body9", parent=STYLES["BodyText"], fontSize=9.2, leading=13, spaceAfter=7))
STYLES.add(ParagraphStyle(name="Caption", parent=STYLES["Normal"], fontSize=8, leading=10, textColor=colors.HexColor("#40556a"), spaceBefore=3, spaceAfter=10))
STYLES.add(ParagraphStyle(name="Small", parent=STYLES["Normal"], fontSize=8, leading=11, spaceAfter=3))
STYLES.add(ParagraphStyle(name="CodeBlock", parent=STYLES["Code"], fontName="Courier", fontSize=8.2, leading=11, leftIndent=9, rightIndent=6, borderColor=colors.HexColor("#d9e5ec"), borderWidth=0.4, borderPadding=7, backColor=colors.HexColor("#f6f9fb"), spaceBefore=3, spaceAfter=8))
STORY = []


def para(value, style="Body9"):
    STORY.append(Paragraph(value, STYLES[style]))


def section(value):
    para(value, "Section")


def code(value):
    STORY.append(Preformatted(value, STYLES["CodeBlock"]))


def table(rows, widths):
    item = Table([[Paragraph(cell, STYLES["Small"]) for cell in row] for row in rows], colWidths=widths, repeatRows=1, hAlign="LEFT")
    item.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e3edf5")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.HexColor("#aac2d3")),
    ]))
    STORY.append(item)


def figure(filename, crop, caption):
    source = ROOT / "screenshots" / filename
    with PILImage.open(source) as original:
        frame = original.crop(crop)
        data = BytesIO()
        frame.save(data, "PNG")
    data.seek(0)
    width = 490
    height = width * frame.height / frame.width
    STORY.append(KeepTogether([
        Image(data, width=width, height=height),
        Paragraph(caption, STYLES["Caption"]),
    ]))


def footer(canvas, doc):
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#62778a"))
    canvas.drawString(48, 27, "IT 123  |  Week 10  |  Ubuntu firewall and VPN lab")
    canvas.drawRightString(A4[0] - 48, 27, f"Page {doc.page}")


para("IT 123 - Week 10 Lab Report", "ReportTitle")
para("Firewall and VPN configuration - Ubuntu Server adaptation", "ReportSub")
para("<b>Student:</b> Not provided &nbsp;&nbsp; <b>VM:</b> ubuntu_server &nbsp;&nbsp; <b>OS:</b> Ubuntu 26.04.1 LTS &nbsp;&nbsp; <b>Date:</b> 12 October 2026")
para("<b>Scope:</b> The supplied guide is for Windows OS. At the student's request, the existing Ubuntu VM was used instead. UFW provided firewall rules, and WireGuard provided a local encrypted VPN test. Windows Defender and the Windows built-in VPN screens are outside this report.")

section("1. Baseline and isolated test network")
para("UFW was already active with incoming traffic denied and outgoing traffic allowed. The existing SSH, Apache, DNS, DHCP, and FTPS services were left in place. A temporary Linux network namespace represented a test client inside the same VM; it was not a second VM or an external provider.")
table([
    ["Link", "Ubuntu server", "Isolated test client"],
    ["Underlying Ethernet", "198.18.10.1/30", "198.18.10.2/30"],
    ["WireGuard tunnel", "10.77.10.1/30", "10.77.10.2/30"],
], [178, 157, 160])
STORY.append(Spacer(1, 8))
para("A pre-existing VirtualBox snapshot named <b>Week10-before-firewall-vpn</b> was available. The test script checked that its names and ports were free, then created the isolated interfaces without changing the VM's NAT interface or default route.")

section("2. Firewall rules and traffic tests")
para("For inbound traffic, the client timed out against the test HTTP server on port 18080. A UFW allow rule limited to the test interface and source address made the request succeed. Removing that rule blocked it again.")
code("ufw allow in on w10under0 from 198.18.10.2 to 198.18.10.1 port 18080 proto tcp")
para("For outbound traffic, the VM's default policy was already allow. A temporary deny rule for only the test peer and port 18081 made a previously working request time out. Removing the deny rule restored access. This demonstrated outbound rule behavior without changing the system-wide policy.")
code("ufw deny out on w10under0 to 198.18.10.2 port 18081 proto tcp")
figure("01-firewall-tests.png", (0, 0, 830, 385), "Figure 1. Actual UFW rule lines and application results: inbound allowed/blocked and outbound blocked/allowed.")

STORY.append(PageBreak())
section("3. WireGuard VPN connection and access test")
para("The Windows guide calls for a VPN provider address and credentials; none were supplied. I installed <b>wireguard-tools</b> and generated temporary keys inside the VM. A WireGuard server and client used the isolated Ethernet link on UDP 51820. UFW allowed that UDP traffic only from the test peer and allowed the protected HTTP resource only from the tunnel client's address.")
table([
    ["State", "Observed result"],
    ["Before VPN", "Tunnel-only resource at 10.77.10.1:18082 inaccessible"],
    ["Connected", "2/2 ping replies; current handshake; nonzero transfer counters; protected page retrieved"],
    ["Disconnected", "Client interface DOWN; protected page inaccessible"],
    ["Reconnected", "Protected page retrieved again"],
], [124, 371])
STORY.append(Spacer(1, 10))
figure("02-vpn-connected-disconnected.png", (0, 0, 805, 510), "Figure 2. WireGuard handshake, successful tunnel access, disconnected status, and access restored after reconnecting.")

STORY.append(PageBreak())
section("4. Firewall protection around the tunnel")
para("The temporary rule set allowed UDP 51820 only over the test underlay and HTTP 18082 only from the tunnel client. The protected service was bound to the tunnel address, not to the VM's VirtualBox NAT address.")
figure("03-vpn-firewall-rules.png", (0, 0, 900, 480), "Figure 3. Temporary UFW rules for the WireGuard transport and tunnel-only resource, followed by successful cleanup.")

section("5. Final state and limitations")
para("The script removed the temporary rules, test servers, namespace, interfaces, tunnel, and private keys. An exact comparison of UFW output before and after returned <b>MATCH</b>. All five existing services remained active, and Apache returned HTTP 200. WireGuard tools remain installed for a repeatable lab run.")
figure("04-final-state.png", (0, 0, 790, 305), "Figure 4. Final check: original UFW configuration matches, no test resources remain, and existing services are healthy.")
para("This was a local, temporary encrypted tunnel within one Ubuntu VM. It did <b>not</b> establish a public VPN account, route internet traffic, or change the VM's public IP. It does not substitute for Windows-specific screenshots if the assessment requires them. Moodle submission was not performed.")
para("<b>Evidence:</b> The repository's <b>Week10/evidence/</b> folder contains the baseline, UFW before/after output, full live test log, and final checks. <b>Week10/scripts/run_ubuntu_lab.sh</b> reproduces the procedure and cleans up automatically. No passwords or private keys are included.")
para("<b>Source:</b> Student-provided three-page <i>Week 10 - Laboratory Guide - Firewall and VPN Configuration (Windows OS)</i>.")

doc = SimpleDocTemplate(str(OUTPUT), pagesize=A4, leftMargin=48, rightMargin=48, topMargin=43, bottomMargin=47)
doc.build(STORY, onFirstPage=footer, onLaterPages=footer)

render_dir = ROOT.parent / "tmp" / "week10-pdf-qa"
render_dir.mkdir(parents=True, exist_ok=True)
pdf = pdfium.PdfDocument(str(OUTPUT))
for page_number, page in enumerate(pdf, 1):
    page.render(scale=1.25).to_pil().save(render_dir / f"page-{page_number}.png")
print(f"Created {OUTPUT}; {len(pdf)} pages; render at {render_dir}")
