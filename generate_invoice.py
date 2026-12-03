import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from datetime import datetime

def generate_invoice(client_name="شركة السوبرماركت الذكي", store_name="فرع التجمع الخامس", plan_name="باقة Pro (4 كاميرات + تحليل الطوابير)", setup_fee=3000, monthly_fee=1500, output_path="outputs/invoice_sample.pdf"):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'InvoiceTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        textColor=colors.HexColor('#0F172A'),
        alignment=2, # Right alignment for Arabic/RTL presentation or general professional look
        spaceAfter=10
    )

    header_style = ParagraphStyle(
        'HeaderStyle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        textColor=colors.HexColor('#334155'),
        leading=16
    )

    body_style = ParagraphStyle(
        'BodyStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#1E293B'),
        leading=14
    )

    elements = []

    # Header / Company Info
    elements.append(Paragraph("RETAIL VISION AI — فاتورة اشتراك وخدمات", title_style))
    elements.append(Paragraph("<b>الشركة المزودة:</b> Retail Vision AI للذكاء الاصطناعي وتحليل المتاجر", header_style))
    elements.append(Paragraph(f"<b>تاريخ الإصدار:</b> {datetime.now().strftime('%Y-%m-%d')}", header_style))
    elements.append(Paragraph("<b>رقم الفاتورة:</b> INV-2026-001", header_style))
    elements.append(Spacer(1, 15))

    # Client Info Table
    client_data = [
        [Paragraph(f"<b>اسم العميل:</b> {client_name}", body_style), Paragraph(f"<b>اسم المتجر:</b> {store_name}", body_style)],
        [Paragraph(f"<b>الباقة المختارة:</b> {plan_name}", body_style), Paragraph(f"<b>الحالة:</b> مستحق الدفع", body_style)]
    ]

    t_client = Table(client_data, colWidths=[250, 250])
    t_client.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F1F5F9')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    elements.append(t_client)
    elements.append(Spacer(1, 20))

    # Items Table
    table_data = [
        ["البند / الخدمة", "الكمية / المدة", "السعر (جنيه)"],
        ["رسوم التأسيس والتركيب والربط الميداني", "مرة واحدة", f"{setup_fee:,.2f}"],
        ["اشتراك النظام والتقارير الشهرية (SaaS)", "شهر واحد", f"{monthly_fee:,.2f}"],
        ["الإجمالي المستحق", "", f"{(setup_fee + monthly_fee):,.2f}"]
    ]

    t_items = Table(table_data, colWidths=[240, 130, 130])
    t_items.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0284C7')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 10),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#E0F2FE')),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#94A3B8')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('ALIGN', (1,0), (-1,-1), 'CENTER'),
    ]))
    elements.append(t_items)
    elements.append(Spacer(1, 30))

    # Payment Instructions
    elements.append(Paragraph("<b>طرق الدفع المتاحة:</b>", header_style))
    elements.append(Paragraph("1. تحويل لحساب البنك التجاري الدولي (CIB): ACC-XXXX-YYYY-ZZZZ", body_style))
    elements.append(Paragraph("2. محفظة إلكترونية / إنستاباي (InstaPay): retailai@instapay", body_style))
    elements.append(Paragraph("3. الدفع نقداً عند اكتمال التركيب والاستلام.", body_style))
    elements.append(Spacer(1, 25))

    elements.append(Paragraph("<i>شكراً لثقتكم في Retail Vision AI — نظام الذكاء الاصطناعي الأول لتطوير المتاجر.</i>", ParagraphStyle('Footer', parent=body_style, alignment=1, textColor=colors.HexColor('#64748B'))))

    doc.build(elements)
    print(f"Invoice successfully generated at: {output_path}")

if __name__ == "__main__":
    generate_invoice()
