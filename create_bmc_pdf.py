import os
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

def generate_bmc_pdf(output_path):
    # Setup document: Landscape Letter
    doc = SimpleDocTemplate(
        output_path,
        pagesize=landscape(letter),
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        textColor=colors.HexColor('#0F172A'),
        alignment=1, # Center
        spaceAfter=15
    )

    cell_title_style = ParagraphStyle(
        'CellTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        textColor=colors.HexColor('#0284C7'),
        spaceAfter=4
    )

    cell_body_style = ParagraphStyle(
        'CellBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        textColor=colors.HexColor('#1E293B'),
        leading=10
    )

    elements = []

    # Title
    elements.append(Paragraph("BUSINESS MODEL CANVAS — RETAIL VISION AI", title_style))
    elements.append(Spacer(1, 5))

    # Helper function to format box content
    def box_content(title, bullet_list):
        text = f"<b>{title}</b><br/><br/>"
        for b in bullet_list:
            text += f"• {b}<br/>"
        return Paragraph(text, cell_body_style)

    # BMC Blocks Content (in English & Arabic terms for clear evaluation)
    kp = box_content("KEY PARTNERS", [
        "Local CCTV & NVR installers / integrators",
        "Hardware & Edge GPU Box distributors (NVIDIA / Orin)",
        "Retail Trade Associations & Store Operators"
    ])

    ka = box_content("KEY ACTIVITIES", [
        "AI model refinement (RF-DETR & ByteTrack)",
        "On-premise camera calibration & zone setup",
        "Dashboard maintenance & Telegram/WhatsApp alerts"
    ])

    kr = box_content("KEY RESOURCES", [
        "Core Tech Stack (PyTorch, Supervision, Docker)",
        "Full-Stack AI & Computer Vision Engineering Team",
        "Benchmarked edge testing pipeline"
    ])

    vp = box_content("VALUE PROPOSITIONS", [
        "Zero new camera hardware ($0 upgrades needed)",
        "10 Real-Time Store Analytics Scenarios",
        "100% On-Premise Air-Gapped (Zero Cloud/USD cost)",
        "Zero Biometrics (GDPR & Law 151 Compliant)",
        "Apache 2.0 / MIT clean enterprise licensing"
    ])

    cr = box_content("CUSTOMER RELATIONSHIPS", [
        "30-Day Free On-Premise Pilot Program",
        "Dedicated weekly technical & ops support",
        "Real-time automated alerts for managers"
    ])

    ch = box_content("CHANNELS", [
        "Direct B2B Sales to Hypermarket Chains",
        "CCTV Installers & Security Integrators",
        "Retail Tech Exhibitions & Trade Shows"
    ])

    cs = box_content("CUSTOMER SEGMENTS", [
        "Hypermarket & Supermarket Chains (Carrefour, Seoudi)",
        "Electronics & Apparel Retailers (B.TECH, Fashion)",
        "Commercial Malls & Multi-store Operations"
    ])

    c_struct = box_content("COST STRUCTURE", [
        "Edge Box Hardware & Testing Station setup",
        "Data Labeling, Fine-Tuning & R&D",
        "B2B Sales, Marketing & Field Support",
        "Legal Incorporation & IP Protection"
    ])

    rev = box_content("REVENUE STREAMS", [
        "Tiered Monthly SaaS Subscriptions (3,000 to 7,500 EGP / store / mo)",
        "One-Time Site Setup & Calibration Fee (15,000 EGP / store)",
        "Custom Enterprise SLAs & SLA contracts"
    ])

    # Table Layout (5 columns top, 2 columns bottom)
    # Col widths: 156pt each (5 cols = 780pt total width)
    cw = 155
    data_top = [
        [kp, ka, vp, cr, cs],
        ['', kr, '', ch, '']
    ]

    # Style table matrix
    table_top = Table(data_top, colWidths=[cw, cw, cw, cw, cw], rowHeights=[170, 170])
    table_top.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E1')),
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('SPAN', (0,0), (0,1)), # KP spans 2 rows
        ('SPAN', (2,0), (2,1)), # VP spans 2 rows
        ('SPAN', (4,0), (4,1)), # CS spans 2 rows
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))

    data_bottom = [
        [c_struct, rev]
    ]
    table_bottom = Table(data_bottom, colWidths=[cw*2.5, cw*2.5], rowHeights=[120])
    table_bottom.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E1')),
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F1F5F9')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))

    elements.append(table_top)
    elements.append(Spacer(1, 10))
    elements.append(table_bottom)

    doc.build(elements)
    print(f"Successfully generated Business Model Canvas PDF at: {output_path}")

if __name__ == "__main__":
    out_dir = r"C:\xampp\htdocs\برنامج_Python_لتحليل_تسجيلات_كاميرات\فيديوالعميل"
    os.makedirs(out_dir, exist_ok=True)
    pdf_path = os.path.join(out_dir, "Business_Model_Canvas_RetailVisionAI.pdf")
    generate_bmc_pdf(pdf_path)
