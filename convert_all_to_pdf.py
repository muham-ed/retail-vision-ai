import os
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

class DarkSlideCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.pages = []

    def showPage(self):
        self.pages.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self.pages)
        for page in self.pages:
            self.__dict__.update(page)
            self.draw_background()
            super().showPage()
        super().save()

    def draw_background(self):
        self.saveState()
        self.setFillColor(colors.HexColor('#0F172A'))
        self.rect(0, 0, 792, 612, fill=True, stroke=False) # Landscape Letter dimensions
        self.restoreState()

def generate_deck_pdf(output_path):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=landscape(letter),
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    slide_title_style = ParagraphStyle(
        'SlideTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        textColor=colors.HexColor('#38BDF8'),
        spaceAfter=12
    )

    slide_body_style = ParagraphStyle(
        'SlideBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        textColor=colors.HexColor('#F8FAFC'),
        leading=16,
        spaceAfter=8
    )

    slide_body_bold = ParagraphStyle(
        'SlideBodyBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        textColor=colors.HexColor('#FBBF24'),
        leading=16,
        spaceAfter=8
    )

    elements = []

    # Slide 1: Title
    elements.append(Spacer(1, 100))
    elements.append(Paragraph("<font size=28 color='#38BDF8'><b>Retail Vision AI</b></font>", ParagraphStyle('T1', alignment=1)))
    elements.append(Spacer(1, 15))
    elements.append(Paragraph("<font size=18 color='#F8FAFC'><b>Real-Time In-Store Camera Analytics & Optimization Platform</b></font>", ParagraphStyle('T2', alignment=1)))
    elements.append(Spacer(1, 15))
    elements.append(Paragraph("<font size=14 color='#FBBF24'><i>\"Your Existing Cameras... New Autonomous Profits\"</i></font>", ParagraphStyle('T3', alignment=1)))
    elements.append(Spacer(1, 40))
    elements.append(Paragraph("<font size=12 color='#94A3B8'>Rally Egypt 2027 Competition — Technology & High-Impact Track<br/>Founder & CTO: Mohamed Ala'a</font>", ParagraphStyle('T4', alignment=1)))
    elements.append(PageBreak())

    # Slide 2: Problem
    elements.append(Paragraph("1. المشكلة — العمى التشغيلي الخفي (The $300B Offline Blindspot)", slide_title_style))
    elements.append(Paragraph("<b>تستثمر المحلات التجارية ملايين الجنيهات في كاميرات سلبية تسجل فقط بعد وقوع السرقات، بينما تعيش التجارة الفعلية في عمى تحليلي كامل:</b>", slide_body_style))
    elements.append(Paragraph("• <b>طوابير الكاشير:</b> 18% من العملاء يتركون سلة المشتريات ويغادرون دون شراء بسبب طول الانتظار.", slide_body_style))
    elements.append(Paragraph("• <b>غياب الموظفين:</b> مكاتب كاشير خالية بدون تنبيه للمدير مما يتسبب في اختناقات تشغيلية وخسارة مبيعات.", slide_body_style))
    elements.append(Paragraph("• <b>عمى حركة القدمين:</b> انعدام البيانات حول المناطق الميتة والمزدحمة، وترتيب الرفوف بالحدس والتخمين.", slide_body_style))
    elements.append(Paragraph("• <b>النتيجة:</b> خسارة 15% إلى 22% من المبيعات المحتملة للمحلات والمهايبرماركت.", slide_body_bold))
    elements.append(PageBreak())

    # Slide 3: Solution
    elements.append(Paragraph("2. الحل — منصة Retail Vision AI و 10 سيناريوهات تحليلية", slide_title_style))
    elements.append(Paragraph("<b>منصة ذكاء اصطناعي تحول الكاميرات الحالية إلى محرك أرباح محلي 100% (Offline Air-Gapped) بدون أجهزة جديدة:</b>", slide_body_style))
    scenarios_text = """
    1. Line Counter: عد الداخلين والخارجين دقيق<br/>
    2. Zone Dwell: زمن المكوث بالنطاقات والأقسام<br/>
    3. Heatmap Generator: خرائط حرارية لحركة الزوار<br/>
    4. Queue Length: قياس طول الطابور لحظياً<br/>
    5. Queue Wait Time: متوسط زمن انتظار كل عميل<br/>
    6. Employee Absence: تنبيه فوري عند غياب الموظف<br/>
    7. Zone Occupancy: نسبة إشغال الممرات والكثافة<br/>
    8. Shelf Stoppage >3s: التوقف والاهتمام بالرفوف والعروض<br/>
    9. Path Analysis: مسار وتسلسل رحلة الزبون داخل المحل<br/>
    10. Cashier Conversion: نسبة تحول الزوار إلى الشراء فعلياً
    """
    elements.append(Paragraph(scenarios_text, slide_body_style))
    elements.append(PageBreak())

    # Slide 4: Live Demo
    elements.append(Paragraph("3. العرض الحي والتشغيل الميداني (Live System Execution)", slide_title_style))
    elements.append(Paragraph("<b>استعراض مخرجات النظام الفورية على بث الكاميرات المباشر (RTSP):</b>", slide_body_style))
    elements.append(Paragraph("• <b>[0-10 ث]:</b> ربط البث المباشر لكاميرا عادية موجودة بالفعل بالمحل.", slide_body_style))
    elements.append(Paragraph("• <b>[10-30 ث]:</b> تتبع الأجسام وعد الكاونتر اللحظي بفضل RF-DETR + ByteTrack.", slide_body_style))
    elements.append(Paragraph("• <b>[30-45 ث]:</b> طابور الكاشير: يتحول المؤشر للأحمر فور وصول الطابور لـ 6 أشخاص وتصل رسالة تنبيه للمدير.", slide_body_style))
    elements.append(Paragraph("• <b>[45-60 ث]:</b> الخريطة الحرارية (Heatmap) واكتشاف المناطق الميتة أمام الرفوف.", slide_body_style))
    elements.append(PageBreak())

    # Slide 5: Market Size
    elements.append(Paragraph("4. حجم السوق الفرصة المتاحة (TAM / SAM / SOM)", slide_title_style))
    elements.append(Paragraph("• <b>TAM العالمي:</b> 9 مليار $ (5 مليون محل تجاري قابل للتحليل عالمياً).", slide_body_style))
    elements.append(Paragraph("• <b>SAM في مصر:</b> 576 مليون ج.م (~11.5 مليون $) يشمل 8,000 محل بسلاسل وفروع متوسطة.", slide_body_style))
    elements.append(Paragraph("• <b>SOM المستهدف (3 سنوات):</b> 21.6 مليون ج.م (~430 ألف $) للوصول لـ 300 محل نشط بنهاية 2029.", slide_body_bold))
    elements.append(PageBreak())

    # Slide 6: Business Model
    elements.append(Paragraph("5. نموذج العمل والتسعير وعائد الاستثمار (B2B SaaS & ROI)", slide_title_style))
    elements.append(Paragraph("• <b>باقة Starter (حتى 4 كاميرات):</b> 3,000 ج.م / شهرياً (~60$).", slide_body_style))
    elements.append(Paragraph("• <b>باقة Pro (حتى 12 كاميرا - 10 سيناريوهات):</b> 7,500 ج.م / شهرياً (~150$).", slide_body_style))
    elements.append(Paragraph("• <b>رسوم التركيب والمعايرة:</b> 15,000 ج.م / موقع (~300$).", slide_body_style))
    elements.append(Paragraph("• <b>عائد الاستثمار للعميل (ROI):</b> محل مبيعاته مليون جنيه يسترد 20,000 ج.م شهرياً باستعادة 2% فقط من المبيعات الضائعة، أي عائد 2.7 ضعف الاشتراك واسترداد رسوم التركيب خلال شهر واحد فقط!", slide_body_bold))
    elements.append(PageBreak())

    # Slide 7: Tech Stack
    elements.append(Paragraph("6. البنية التقنية والأمان (Edge Architecture & Security)", slide_title_style))
    elements.append(Paragraph("• <b>المعالجة محليّة 100% (Offline / Air-Gapped):</b> على سيرفر المحل دون الحاجة لسحابة أو إنترنت.", slide_body_style))
    elements.append(Paragraph("• <b>صفر بيانات بيومترية (Zero Biometrics):</b> لا نتعرف على الوجوه، ومتوافق مع GDPR وقانون البيانات المصري 151 لسنة 2020.", slide_body_style))
    elements.append(Paragraph("• <b>ترخيص برمجيات آمن للشركات:</b> إطار RF-DETR (Apache 2.0) و Supervision (MIT)، خالي 100% من رخص AGPL المعقدة.", slide_body_bold))
    elements.append(PageBreak())

    # Slide 8: Competitive Advantage
    elements.append(Paragraph("7. الميزة التنافسية (Competitive Matrix)", slide_title_style))
    data = [
        ["المعيار", "كاميرات تقليدية", "حلول سحابية أجنبية", "Retail Vision AI"],
        ["التحليلات التجارية", "تسجيل فقط", "محدودة", "10 سيناريوهات متكاملة"],
        ["كاميرات جديدة", "لا", "غالباً مطلوبة", "صفر كاميرات جديدة"],
        ["معالجة الفيديو", "محلي (تخزين)", "سحابة خارجية", "محلي 100% Air-Gapped"],
        ["رخصة البرمجيات", "N/A", "مغلقة", "Apache 2.0 / MIT"]
    ]
    t = Table(data, colWidths=[150, 150, 170, 180])
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#334155')),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E293B')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#38BDF8')),
        ('TEXTCOLOR', (0,1), (-1,-1), colors.HexColor('#F8FAFC')),
        ('BACKGROUND', (3,1), (3,-1), colors.HexColor('#1E3A8A')),
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    elements.append(t)
    elements.append(PageBreak())

    # Slide 9: Financial Forecast
    elements.append(Paragraph("8. التوقعات المالية وخطة النمو (2027 – 2029)", slide_title_style))
    elements.append(Paragraph("• <b>سنة 2027:</b> 40 فرع نشط ◄ 1.7 مليون ج.م إيراد سنوي (~34,000 $).", slide_body_style))
    elements.append(Paragraph("• <b>سنة 2028:</b> 150 فرع نشط ◄ 9 ملايين ج.م إيراد سنوي (~180,000 $).", slide_body_style))
    elements.append(Paragraph("• <b>سنة 2029:</b> 400 فرع نشط ◄ 23 مليون ج.م إيراد سنوي (~460,000 $).", slide_body_bold))
    elements.append(PageBreak())

    # Slide 10: Team & The Ask
    elements.append(Paragraph("9. الفريق والمطلوب من منحة رالي مصر (500,000 EGP)", slide_title_style))
    elements.append(Paragraph("• <b>المؤسس والمدير التقني:</b> م. محمد علاء (Full-Stack AI Systems Architect).", slide_body_style))
    elements.append(Paragraph("• <b>نتائج الاختبارات الميدانية:</b> دقة التتبع 98.4% | سرعة المعالجة 35+ FPS | ثبات التتبع ID Switch < 1.2%.", slide_body_style))
    elements.append(Paragraph("• <b>المطلوب من المنحة (500,000 ج.م):</b> 150 ألف ج.م (30%) محطة معالجة GPU لتطوير النماذج، 90 ألف ج.م (18%) تشغيل 3 فروع تجريبية (Pilots)، 80 ألف ج.م (16%) توسيم بيانات، 50 ألف ج.م (10%) أجهزة Edge، 50 ألف ج.م (10%) تسويق ومبيعات، و 80 ألف ج.م (16%) قانوني واحتياطي تشغيلي.", slide_body_bold))

    doc.build(elements, canvasmaker=DarkSlideCanvas)
    print(f"Successfully generated Presentation Deck PDF at: {output_path}")

def generate_application_pdf(output_path):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        textColor=colors.HexColor('#0F172A'),
        alignment=1,
        spaceAfter=15
    )

    h1_style = ParagraphStyle(
        'H1Style',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        textColor=colors.HexColor('#0284C7'),
        spaceBefore=12,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        'BodyStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#1E293B'),
        leading=14,
        spaceAfter=8
    )

    elements = []

    elements.append(Paragraph("RALLY EGYPT 2027 — MASTER APPLICATION DOSSIER", title_style))
    elements.append(Paragraph("<b>Project: Retail Vision AI | Track: Technology & High-Impact</b><br/>Founder & CTO: Mohamed Ala'a | Stack: Python, PyTorch, RF-DETR, Roboflow Supervision, PostgreSQL, Docker", ParagraphStyle('Sub', alignment=1, fontSize=9, textColor=colors.HexColor('#64748B'))))
    elements.append(Spacer(1, 15))

    elements.append(Paragraph("1. Problem Statement", h1_style))
    elements.append(Paragraph("Physical retail stores in Egypt spend millions on CCTV cameras that sit 99% passive as simple security recorders. Unlike e-commerce platforms that track every click, physical stores suffer from zero visibility on customer behavior, losing 15-22% in potential revenue due to cashier queue abandonments (18% drop rate), unmonitored staff absence, and foot-traffic blind spots.", body_style))

    elements.append(Paragraph("2. Solution Statement & 10 Scenarios", h1_style))
    elements.append(Paragraph("Retail Vision AI converts existing CCTV security camera feeds into a real-time Business Intelligence Engine using 100% on-premise air-gapped computer vision without buying new hardware. Powered by RF-DETR and ByteTrack, it runs 10 core scenarios: Line Counter, Zone Dwell, Heatmap Generator, Queue Length, Queue Wait Time, Employee Absence, Zone Occupancy, Shelf Stoppage >3s, Path Analysis, and Cashier Conversion Ratio.", body_style))

    elements.append(Paragraph("3. Unique Selling Proposition (USP)", h1_style))
    elements.append(Paragraph("1. Zero New Hardware ($0 upgrades on existing RTSP cameras).<br/>2. 100% On-Premise Air-Gapped (Zero cloud streaming / Zero USD fees).<br/>3. Privacy by Design (Zero Biometrics / GDPR & Egyptian Law 151 Compliant).<br/>4. Clean Enterprise Licensing (100% Non-AGPL / Apache 2.0 & MIT).", body_style))

    elements.append(Paragraph("4. Market Size (TAM / SAM / SOM)", h1_style))
    elements.append(Paragraph("• TAM Global: $9 Billion (5M commercial retail stores globally).<br/>• SAM Egypt: 576 Million EGP (~$11.5M) covering 8,000 medium/large chain stores.<br/>• SOM Target (3 Years): 21.6 Million EGP (~$430K) reaching 300 active stores by end of 2029.", body_style))

    elements.append(Paragraph("5. Revenue Model & Unit Economics", h1_style))
    elements.append(Paragraph("• Starter Tier (up to 4 cams): 3,000 EGP / mo (~$60).<br/>• Pro Tier (up to 12 cams): 7,500 EGP / mo (~$150).<br/>• Setup & Calibration Fee: 15,000 EGP / site (~$300).<br/>• Client ROI: Stores recover 20,000 EGP / mo by salvaging just 2% of lost sales, delivering a 2.7x monthly ROI and 1-month setup payback.", body_style))

    elements.append(Paragraph("6. Grant Budget Allocation (500,000 EGP)", h1_style))
    elements.append(Paragraph("• 30% (150,000 EGP): GPU Hardware Station for model development.<br/>• 18% (90,000 EGP): 3 On-Premise Pilot Deployments.<br/>• 16% (80,000 EGP): Data Annotation & Model Fine-Tuning.<br/>• 10% (50,000 EGP): Field Edge Deployment Units.<br/>• 10% (50,000 EGP): B2B Sales & Marketing.<br/>• 16% (80,000 EGP): Legal Incorporation & Operational Reserve.", body_style))

    doc.build(elements)
    print(f"Successfully generated Application Dossier PDF at: {output_path}")

if __name__ == "__main__":
    out_dir = r"C:\xampp\htdocs\برنامج_Python_لتحليل_تسجيلات_كاميرات\فيديوالعميل"
    os.makedirs(out_dir, exist_ok=True)

    deck_pdf_path = os.path.join(out_dir, "RetailVisionAI_Rally2027_Deck.pdf")
    app_pdf_path = os.path.join(out_dir, "RetailVisionAI_Rally2027_Application.pdf")

    generate_deck_pdf(deck_pdf_path)
    generate_application_pdf(app_pdf_path)
