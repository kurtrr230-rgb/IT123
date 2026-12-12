"""Build the completed Week 13 PDF from genuine evidence."""
from pathlib import Path
from xml.sax.saxutils import escape
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
OUTPUT = ROOT / "report" / "IT123_Week13_Report.pdf"
PAGE = landscape(A4)
WIDTH = PAGE[0] - 72
NAVY, BLUE, PALE, GRAY = [colors.HexColor(x) for x in ("#19324B", "#146F96", "#EAF3F7", "#526170")]
styles = getSampleStyleSheet()
for name, font, size, leading, color in [
    ("Kicker13", "Helvetica-Bold", 8, 11, BLUE),
    ("Title13", "Helvetica-Bold", 20, 24, NAVY),
    ("Section13", "Helvetica-Bold", 13, 17, NAVY),
    ("Body13", "Helvetica", 9, 12.5, NAVY),
    ("Small13", "Helvetica", 7.8, 10, GRAY),
    ("Cell13", "Helvetica", 8, 10.5, NAVY),
    ("Head13", "Helvetica-Bold", 8, 10.5, colors.white),
]:
    styles.add(ParagraphStyle(name=name, fontName=font, fontSize=size, leading=leading, textColor=color, spaceAfter=5))

def p(value, style="Body13"):
    return Paragraph(value, styles[style])

def grid(headers, rows, widths):
    data = [[p(escape(str(x)), "Head13") for x in headers]]
    data += [[p(escape(str(x)), "Cell13") for x in row] for row in rows]
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return table

def shot(name, caption, max_width, max_height):
    path = EVIDENCE / name
    with PILImage.open(path) as source:
        pixel_width, pixel_height = source.size
    scale = min(max_width / pixel_width, max_height / pixel_height)
    picture = Image(str(path), width=pixel_width * scale, height=pixel_height * scale, hAlign="CENTER")
    return KeepTogether([picture, Spacer(1, 4), p(escape(caption), "Small13")])

def paired(left, right, captions, height=220):
    cells = [shot(left, captions[0], 350, height)._content,
             shot(right, captions[1], 350, height)._content]
    pair = Table([cells], colWidths=[WIDTH / 2, WIDTH / 2])
    pair.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 4),
                              ("RIGHTPADDING", (0, 0), (-1, -1), 4)]))
    return pair

def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#CFDDE5"))
    canvas.line(36, 31, PAGE[0] - 36, 31)
    canvas.setFillColor(GRAY)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(36, 18, "IT 123  /  Week 13  /  Virtualization and Cloud Computing")
    canvas.drawRightString(PAGE[0] - 36, 18, f"Page {doc.page}")
    canvas.restoreState()

story = [
    p("LABORATORY REPORT  /  12 DECEMBER 2026", "Kicker13"),
    p("Week 13: Virtualization and Cloud Computing", "Title13"),
    p("<b>Scope:</b> Existing Ubuntu Server VM in VirtualBox and one new Ubuntu EC2 VM in AWS. The AWS VM was stopped after verification to conserve Free plan credits."),
    p("1. Local VirtualBox VM", "Section13"),
    p("I reused the existing <b>ubuntu_server</b> VM. VirtualBox 7.2.16 boots Ubuntu Server 26.04.1 LTS from its virtual disk; the installer ISO is ejected. Installation was completed in an earlier lab."),
    grid(["Setting", "Verified value"], [
        ("Guest", "Ubuntu Server 26.04.1 LTS (64-bit); hostname it123"),
        ("Resources", "2,048 MB RAM; 2 virtual CPUs"),
        ("Storage", "25 GiB dynamic VDI; base disk about 6 GiB on host"),
        ("Network", "Adapter 1 NAT; guest 10.0.2.15/24 on enp0s3"),
    ], [150, WIDTH - 150]),
    Spacer(1, 5),
    p("<b>Steps taken:</b> 1. Checked VM settings. 2. Started the guest and reset it once after a CPU soft-lockup warning. 3. Logged in and checked OS and hostname. 4. Pinged 1.1.1.1 (2/2 replies). 5. Resolved example.com. 6. Created and read ~/week13/local.txt (Week13-local-test). 7. Checked the existing web service (HTTP 200), then signed out."),
    p("A fresh setup would install VirtualBox, create an Ubuntu 64-bit VM with 2 GB RAM, two CPUs and a dynamic VDI, attach an Ubuntu Server ISO, install the OS, eject the ISO, and reboot. Those creation steps were done before this lab.", "Small13"),

    PageBreak(),
    p("Local VM: VirtualBox settings", "Title13"),
    shot("virtualbox-manager-settings.png", "VirtualBox Manager: existing Ubuntu VM configuration.", WIDTH, 265),
    PageBreak(),
    p("Local VM: verification screenshots", "Title13"),
    paired("vm-operations.png", "vm-dns-app.png", [
        "Guest IP, successful internet ping, and test file read back.",
        "DNS resolution, local HTTP 200, and file check.",
    ], height=225),
    Spacer(1, 12),
    shot("vm-console-verified.png", "Ubuntu Server login and operating-system check.", 350, 190),

    PageBreak(),
    p("2. AWS Free account and VM deployment", "Title13"),
    p("The student completed AWS email, identity, and payment verification. AWS Settings showed the <b>Free plan</b>, $0 due, $100 credits remaining, and a plan end date of 12 June 2027 when checked. The account was not upgraded."),
    grid(["Cloud setting", "Observed configuration"], [
        ("Region", "Asia Pacific (Sydney), ap-southeast-2"),
        ("Compute", "Week13-Ubuntu; Canonical Ubuntu Server 26.04 LTS; t3.micro; 2 vCPU; 1 GiB RAM"),
        ("Storage", "8 GiB gp3 root disk"),
        ("Connection", "Public IPv4 while running; EC2 Instance Connect as ubuntu; no long-lived key pair"),
        ("Access", "SSH/TCP 22 from AWS-managed EC2 Instance Connect prefix list only"),
    ], [150, WIDTH - 150]),
    Spacer(1, 5),
    p("<b>Launch sequence:</b> Selected the Ubuntu image and instance type marked Free Tier eligible. The first quick-launch attempt rejected the prefix-list name as a malformed CIDR and created no VM. I added the actual prefix-list ID to the security group, verified its single SSH inbound rule, and launched successfully. No HTTP/HTTPS inbound ports or IAM role were added."),
    shot("aws-launch-success.jpg", "AWS confirmed the successful EC2 instance launch.", 350, 265),

    PageBreak(),
    p("Cloud VM: connection and health", "Title13"),
    p("The instance reached Running. AWS reported passing System, Instance, and EBS health checks. Browser SSH through EC2 Instance Connect succeeded."),
    paired("aws-ssh-rule.jpg", "aws-health-checks.jpg", [
        "Only SSH from the AWS-managed EC2 Instance Connect prefix list was allowed.",
        "All three AWS status checks passed.",
    ], height=240),
    Spacer(1, 10),
    shot("aws-instance-status.jpg", "EC2 instance overview while the Ubuntu VM was running.", 300, 180),

    PageBreak(),
    p("Cloud VM: operations", "Title13"),
    p("In the Ubuntu terminal, I created ~/week13/cloud.txt and read back <b>Week13-cloud-test</b>. I created index.html, ran a temporary Python HTTP server bound to 127.0.0.1:8000, received <b>HTTP/1.0 200 OK</b>, and stopped it. The page was not exposed to the internet."),
    paired("aws-terminal-file.jpg", "aws-terminal-app.jpg", [
        "Cloud terminal: successful file creation and read back.",
        "Cloud terminal: local test application returned HTTP 200.",
    ], height=310),
    Spacer(1, 8),
    p("I inspected EC2 Monitoring. CPU, network, and CPU-credit charts were present, but the new instance had too little history for a meaningful time series. Detailed monitoring stayed disabled."),

    PageBreak(),
    p("Cloud services and final state", "Title13"),
    p("I inspected the S3 object-storage console and the Aurora and RDS database dashboard. No S3 bucket or RDS database was created; RDS showed 0 DB instances in Sydney."),
    paired("aws-s3-dashboard.jpg", "aws-rds-dashboard.jpg", [
        "S3 console exploration; no bucket was required for the exercise.",
        "RDS dashboard: 0 database instances.",
    ], height=195),
    Spacer(1, 8),
    paired("aws-monitoring.jpg", "aws-instance-stopped.jpg", [
        "EC2 Monitoring tab inspected after launch.",
        "Final AWS state: Stopped. The attached EBS disk remains.",
    ], height=195),

    PageBreak(),
    p("3. Local virtualization compared with cloud", "Title13"),
    grid(["Factor", "VirtualBox on laptop", "AWS EC2"], [
        ("Setup", "Manage VM settings, ISO, disk, and host hardware.", "AWS provisions VM, network, and disk in the selected region."),
        ("Availability", "Runs only while laptop and VirtualBox run.", "Can stay online independently while running."),
        ("Network", "NAT gives outbound internet; local console works offline.", "Internet, public IP, and restricted SSH rule needed for remote access."),
        ("Recovery", "VDI and snapshots stay on laptop.", "EBS disk and optional snapshots remain in AWS account."),
        ("Cost", "Uses laptop RAM, disk, power, and time.", "Compute, EBS, public IP, and traffic consume Free plan credits."),
    ], [105, (WIDTH - 105) / 2, (WIDTH - 105) / 2]),
    Spacer(1, 12),
    p("<b>Suitable uses:</b> VirtualBox fits offline practice, OS installation, and snapshots on a personal machine. EC2 fits a service that must run while the laptop is off, shared remote access, and cloud operations. Cloud resources require access and credit monitoring."),
    p("<b>Final status:</b> Local Ubuntu VM verified. AWS Ubuntu VM launched and tested, then stopped. Its 8 GiB EBS disk remains and can continue using credits. The Week 13 report and evidence were prepared for the course GitHub repository. Moodle submission remains for the student."),
    p("Sources: https://docs.aws.amazon.com/us_en/awsaccountbilling/latest/aboutv2/free-tier-plans.html  |  https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-connect-prerequisites.html", "Small13"),
]
doc = SimpleDocTemplate(str(OUTPUT), pagesize=PAGE, leftMargin=36, rightMargin=36, topMargin=32, bottomMargin=44, title="IT 123 Week 13 Laboratory Report")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUTPUT)
