android --helpandroid --helpandroid --helpandroid --helpandroid --helpandroid --helpandroid --helpimport os
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.oxml.ns import qn

from docx import Document
from docx.shared import Pt as DocxPt, RGBColor as DocxRGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

# High-Contrast Eye-Friendly Light Corporate Palette
LIGHT_BG = RGBColor(255, 255, 255)      # #FFFFFF Pure White (Easy to read in daylight & mobile)
CARD_BG = RGBColor(248, 250, 252)       # #F8FAFC Soft Slate Card
CARD_BORDER = RGBColor(203, 213, 225)   # #CBD5E1 Clean Border
TEXT_DARK = RGBColor(15, 23, 42)        # #0F172A Deep Navy Ink
TEXT_BODY = RGBColor(30, 41, 59)        # #1E293B Crisp Charcoal
TEXT_MUTED = RGBColor(71, 85, 105)      # #475569 Readable Slate
ACCENT_BLUE = RGBColor(29, 78, 216)     # #1D4ED8 Royal Blue
ACCENT_GREEN = RGBColor(4, 120, 87)     # #047857 Deep Emerald
ACCENT_AMBER = RGBColor(180, 83, 9)     # #B45309 Rich Amber
ACCENT_RED = RGBColor(185, 28, 28)      # #B91C1C Crisp Red
HEADER_BAR_BG = RGBColor(239, 246, 255) # #EFF6FF Soft Blue Tint

ARABIC_FONT = "Arial"


def _set_rtl(paragraph, font_size=14, bold=False, color=TEXT_BODY, align=PP_ALIGN.RIGHT):
    """Configures true RTL direction in OpenXML (<a:pPr rtl='1'/>) so Arabic + English never scramble on mobile."""
    paragraph.alignment = align
    paragraph.font.name = ARABIC_FONT
    paragraph.font.size = Pt(font_size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = color
    pPr = paragraph._p.get_or_add_pPr()
    pPr.set("rtl", "1")
    for r in paragraph.runs:
        r.font.name = ARABIC_FONT


def _set_slide_bg(slide, color=LIGHT_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_header(slide, title_text, subtitle_text):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_BLUE
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.32), Inches(11.733), Inches(1.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p = tf.paragraphs[0]
    p.text = title_text
    _set_rtl(p, font_size=26, bold=True, color=TEXT_DARK, align=PP_ALIGN.RIGHT)

    if subtitle_text:
        p2 = tf.add_paragraph()
        p2.text = subtitle_text
        _set_rtl(p2, font_size=14, bold=True, color=ACCENT_BLUE, align=PP_ALIGN.RIGHT)


def _add_card(slide, left, top, width, height, bg_color=CARD_BG, border_color=CARD_BORDER):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.color.rgb = border_color
    shape.line.width = Pt(1.25)
    return shape


def create_pptx_deck(output_path):
    """Creates the high-contrast light-theme Rally Egypt 2027 Deck (Mobile & RTL safe, zero tofu boxes)."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # SLIDE 1: Title
    slide1 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(slide1, LIGHT_BG)

    _add_card(slide1, Inches(1.2), Inches(1.1), Inches(10.933), Inches(5.3), bg_color=HEADER_BAR_BG, border_color=ACCENT_BLUE)
    tb1 = slide1.shapes.add_textbox(Inches(1.6), Inches(1.5), Inches(10.133), Inches(4.5))
    tf1 = tb1.text_frame
    tf1.word_wrap = True

    p = tf1.paragraphs[0]
    p.text = "Retail Vision AI"
    _set_rtl(p, font_size=40, bold=True, color=ACCENT_BLUE, align=PP_ALIGN.CENTER)

    p = tf1.add_paragraph()
    p.text = "\nتحويل كاميرات المراقبة السلبية إلى محرك أرباح ذكي ومستقل"
    _set_rtl(p, font_size=24, bold=True, color=TEXT_DARK, align=PP_ALIGN.CENTER)

    p = tf1.add_paragraph()
    p.text = "\n«كاميراتك الحالية.. أرباح جديدة»"
    _set_rtl(p, font_size=22, bold=True, color=ACCENT_GREEN, align=PP_ALIGN.CENTER)

    p = tf1.add_paragraph()
    p.text = "\nمسابقة رالي مصر 2027 — مسار التكنولوجيا والابتكار ذو الأثر العالي\nالمؤسس والمدير التقني: م. محمد علاء"
    _set_rtl(p, font_size=16, bold=False, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    # SLIDE 2: Problem
    slide2 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(slide2, LIGHT_BG)
    _add_header(slide2, "المشكلة — العمى التشغيلي والخسائر المباشرة", "Physical Retail Blind Spot — $300B+ Global Losses")

    card_w = Inches(3.6)
    card_h = Inches(4.8)

    problems = [
        (Inches(0.8), "1. طوابير الكاشير", ACCENT_RED,
         "\n• 18% من الزبائن يتركون المشتريات بسبب طول الانتظار.\n• غياب قياس زمن الانتظار لحظياً.\n• تسرب الأرباح في ساعات الذروة."),
        (Inches(4.8), "2. غياب الموظفين", ACCENT_BLUE,
         "\n• كاونترات خالية بدون تنبيه فوري للمدير.\n• استجابة بطيئة للازدحام المفاجئ.\n• تعطل الخدمة وفقدان رضا الزوار."),
        (Inches(8.8), "3. عمى حركة الزوار", ACCENT_AMBER,
         "\n• انعدام البيانات حول المناطق الميتة والمزدحمة.\n• ترتيب الرفوف وتوزيع العمالة بالتخمين.\n• خسارة 15% إلى 22% من المبيعات المحتملة.")
    ]

    for left_x, title, title_color, body in problems:
        _add_card(slide2, left_x, Inches(1.8), card_w, card_h)
        tb = slide2.shapes.add_textbox(left_x + Inches(0.2), Inches(2.05), card_w - Inches(0.4), card_h - Inches(0.5))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        _set_rtl(p, font_size=20, bold=True, color=title_color, align=PP_ALIGN.RIGHT)

        for line in body.strip().split("\n"):
            p2 = tf.add_paragraph()
            p2.text = line
            _set_rtl(p2, font_size=15, bold=False, color=TEXT_BODY, align=PP_ALIGN.RIGHT)

    # SLIDE 3: Solution
    slide3 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(slide3, LIGHT_BG)
    _add_header(slide3, "الحل — منصة Retail Vision AI و 10 سيناريوهات تحليلية", "AI Business Intelligence on Existing CCTV Networks")

    _add_card(slide3, Inches(0.8), Inches(1.8), Inches(11.733), Inches(5.0))
    tb = slide3.shapes.add_textbox(Inches(1.1), Inches(2.0), Inches(11.133), Inches(4.6))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "المنصة تحوّل الكاميرات الحالية إلى أرقام وتنبيهات بدون أي هاردوير جديد وبمعالجة محلية 100%:"
    _set_rtl(p, font_size=16, bold=True, color=ACCENT_BLUE, align=PP_ALIGN.RIGHT)

    scenarios = [
        "1. عداد الزوار (Line Counter): حساب الداخلين والخارجين بدقة تتجاوز 95%.",
        "2. زمن المكوث (Zone Dwell): مدة بقاء العملاء داخل كل قسم.",
        "3. الخريطة الحرارية (Heatmap): كشف المناطق المزدحمة والمناطق الميتة.",
        "4. طول الطابور وزمن الانتظار (Queue & Wait Time): تنبيه قبل هروب العملاء.",
        "5. غياب الموظف (Employee Absence): تنبيه فوري إذا خلا الكاونتر أكثر من 3 دقائق.",
        "6. التفاعل مع الرفوف (Shelf Stoppage): رصد من وقف أكثر من 3 ثوانٍ ولم يشترِ.",
        "7. مسار العميل ونسبة التحويل (Path & Conversion): مقارنة الزوار بعدد المشترين."
    ]
    for sc in scenarios:
        p = tf.add_paragraph()
        p.text = f"• {sc}"
        _set_rtl(p, font_size=14, bold=False, color=TEXT_BODY, align=PP_ALIGN.RIGHT)

    # SLIDE 4: Live Demo Script
    slide4 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(slide4, LIGHT_BG)
    _add_header(slide4, "العرض الحي — التشغيل التجريبي ومخرجات النظام", "Live System Execution & Visual Analytics Demo")

    _add_card(slide4, Inches(0.8), Inches(1.8), Inches(11.733), Inches(5.0))
    tb = slide4.shapes.add_textbox(Inches(1.1), Inches(2.05), Inches(11.133), Inches(4.5))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "خطوات العرض التوضيحي للعميل ولجنة التحكيم (فيديو الديمو المدمج):"
    _set_rtl(p, font_size=20, bold=True, color=ACCENT_BLUE, align=PP_ALIGN.RIGHT)

    demo_steps = [
        "1) من 0 إلى 10 ثانية: تشغيل بث الكاميرا الحالية للمتجر (ربط مباشر مع Dahua و Hikvision).",
        "2) من 10 إلى 30 ثانية: كشف وتتبع الأشخاص وعدّ الداخلين والخارجين لحظياً بدون التعرف على الوجوه.",
        "3) من 30 إلى 45 ثانية: مراقبة طابور الكاشير؛ عند وصول الطابور إلى 7 أشخاص يظهر إنذار أحمر لفتح كاشير ثانٍ.",
        "4) من 45 إلى 60 ثانية: الخريطة الحرارية للمتجر وتقرير SWOT لرفع المبيعات في المناطق الهادئة."
    ]
    for step in demo_steps:
        p = tf.add_paragraph()
        p.text = f"\n{step}"
        _set_rtl(p, font_size=16, bold=False, color=TEXT_BODY, align=PP_ALIGN.RIGHT)

    # SLIDE 5: Market Size
    slide5 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(slide5, LIGHT_BG)
    _add_header(slide5, "حجم السوق والفرصة المتاحة", "Market Size — TAM / SAM / SOM Breakdown")

    m_w, m_h = Inches(3.6), Inches(4.8)
    markets = [
        (Inches(0.8), "TAM — السوق العالمي", "9 مليار دولار", ACCENT_BLUE, "\n5 ملايين محل تجاري بكاميرات قابلة للتحليل عالمياً."),
        (Inches(4.8), "SAM — سوق مصر المتاح", "576 مليون ج.م", ACCENT_GREEN, "\n8,000 فرع وسلسلة تجارية متوسطة وكبيرة في مصر."),
        (Inches(8.8), "SOM — هدفنا (3 سنوات)", "21.6 مليون ج.م", ACCENT_AMBER, "\n300 محل نشط بنهاية عام 2029.")
    ]
    for left_x, m_title, m_val, m_col, m_desc in markets:
        _add_card(slide5, left_x, Inches(1.8), m_w, m_h)
        tb = slide5.shapes.add_textbox(left_x + Inches(0.2), Inches(2.1), m_w - Inches(0.4), m_h - Inches(0.6))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = m_title
        _set_rtl(p, font_size=18, bold=True, color=TEXT_DARK, align=PP_ALIGN.CENTER)

        p2 = tf.add_paragraph()
        p2.text = f"\n{m_val}"
        _set_rtl(p2, font_size=26, bold=True, color=m_col, align=PP_ALIGN.CENTER)

        p3 = tf.add_paragraph()
        p3.text = m_desc
        _set_rtl(p3, font_size=14, bold=False, color=TEXT_BODY, align=PP_ALIGN.CENTER)

    # SLIDE 6: Business Model & Commercial Pricing
    slide6 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(slide6, LIGHT_BG)
    _add_header(slide6, "نموذج العمل والباقات وعائد العميل (ROI)", "B2B SaaS Pricing & Client Return on Investment")

    _add_card(slide6, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.0))
    tb = slide6.shapes.add_textbox(Inches(1.05), Inches(2.05), Inches(5.2), Inches(4.5))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "الباقات المعتمدة (تأسيس + اشتراك شهري)"
    _set_rtl(p, font_size=18, bold=True, color=ACCENT_BLUE, align=PP_ALIGN.RIGHT)

    for line in [
        "• الباقة الاقتصادية (محل صغير): تأسيس 4,500 ج.م | شهري 750 ج.م",
        "• باقة Starter (حتى 4 كاميرات): تأسيس 15,000 ج.م | شهري 5,000 ج.م",
        "• باقة Pro (حتى 12 كاميرا): تأسيس 15,000 ج.م | شهري 7,500 ج.م",
        "• باقة Enterprise (+12 كاميرا): مقايسة مخصصة (500 ج.م/كاميرا شهرياً)"
    ]:
        p2 = tf.add_paragraph()
        p2.text = f"\n{line}"
        _set_rtl(p2, font_size=14, bold=False, color=TEXT_BODY, align=PP_ALIGN.RIGHT)

    _add_card(slide6, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0), bg_color=HEADER_BAR_BG, border_color=ACCENT_BLUE)
    tb = slide6.shapes.add_textbox(Inches(7.05), Inches(2.05), Inches(5.2), Inches(4.5))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "عائد الاستثمار للعميل (ROI)"
    _set_rtl(p, font_size=18, bold=True, color=ACCENT_GREEN, align=PP_ALIGN.RIGHT)

    for line in [
        "محل مبيعاته 1,000,000 ج.م شهرياً بباقة Pro (7,500 ج.م):",
        "• تقليل ضياع المبيعات بنسبة 2% فقط = 20,000 ج.م مبيعات مستردة.",
        "• صافي الربح المضاف = +12,500 ج.م شهرياً.",
        "• العائد = 2.7 ضعف الاشتراك الشهري، واسترداد التأسيس في شهر واحد!"
    ]:
        p2 = tf.add_paragraph()
        p2.text = f"\n{line}"
        _set_rtl(p2, font_size=14, bold=False, color=TEXT_BODY, align=PP_ALIGN.RIGHT)

    # SLIDE 7: Technical Architecture
    slide7 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(slide7, LIGHT_BG)
    _add_header(slide7, "البنية التقنية والخصوصية بالتصميم", "Edge-Native Architecture & Clean Licensing")

    _add_card(slide7, Inches(0.8), Inches(1.8), Inches(11.733), Inches(5.0))
    tb = slide7.shapes.add_textbox(Inches(1.1), Inches(2.05), Inches(11.133), Inches(4.5))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "مسار المعالجة المحلي (Edge AI Pipeline):"
    _set_rtl(p, font_size=18, bold=True, color=ACCENT_BLUE, align=PP_ALIGN.RIGHT)

    p = tf.add_paragraph()
    p.text = "\nبث الكاميرات (RTSP)  -->  خادم محلي (RF-DETR + ByteTrack)  -->  PostgreSQL 15  -->  لوحة التحكم"
    _set_rtl(p, font_size=15, bold=True, color=ACCENT_GREEN, align=PP_ALIGN.CENTER)

    for line in [
        "الخصوصية والأمان:",
        "• معالجة محلية 100% داخل المحل بدون إرسال أي فيديو إلى الإنترنت.",
        "• صفر بيانات بيومترية (لا نتعرف على الوجوه)، متوافق تماماً مع قانون 151 لسنة 2020.",
        "التوافق القانوني ورخص البرمجيات:",
        "• إطار عمل RF-DETR (Apache 2.0) و Supervision + ByteTrack (MIT) بدون قيود AGPL."
    ]:
        p2 = tf.add_paragraph()
        p2.text = f"\n{line}"
        _set_rtl(p2, font_size=14, bold=False, color=TEXT_BODY, align=PP_ALIGN.RIGHT)

    # SLIDE 8: Competitive Matrix
    slide8 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(slide8, LIGHT_BG)
    _add_header(slide8, "الميزة التنافسية والمقارنة مع السوق", "Competitive Differentiation Matrix")

    rows, cols = 6, 4
    table_shape = slide8.shapes.add_table(rows, cols, Inches(0.8), Inches(1.8), Inches(11.733), Inches(4.8))
    table = table_shape.table

    headers = ["المعيار", "كاميرات تقليدية", "حلول سحابية أجنبية", "Retail Vision AI"]
    data = [
        ["التحليلات التجارية", "تسجيل سلبي فقط", "محدودة وباهظة", "10 سيناريوهات متكاملة"],
        ["تغيير الكاميرات", "لا", "غالباً مطلوبة", "صفر كاميرات جديدة"],
        ["مكان المعالجة", "محلي (تخزين فقط)", "سحابة خارجية", "محلي 100% Air-Gapped"],
        ["العمل بدون إنترنت", "نعم", "لا تعمل", "نعم يعمل 100% Offline"],
        ["رخصة البرمجيات", "غير متاح", "مغلقة ومكلفة", "Apache 2.0 / MIT"]
    ]

    for col_idx, h_text in enumerate(headers):
        cell = table.cell(0, col_idx)
        cell.text = h_text
        cell.fill.solid()
        cell.fill.fore_color.rgb = ACCENT_BLUE
        for p in cell.text_frame.paragraphs:
            _set_rtl(p, font_size=14, bold=True, color=LIGHT_BG, align=PP_ALIGN.CENTER)

    for row_idx, row_data in enumerate(data):
        for col_idx, val in enumerate(row_data):
            cell = table.cell(row_idx + 1, col_idx)
            cell.text = val
            cell.fill.solid()
            cell.fill.fore_color.rgb = HEADER_BAR_BG if col_idx == 3 else (LIGHT_BG if row_idx % 2 == 0 else CARD_BG)
            for p in cell.text_frame.paragraphs:
                _set_rtl(p, font_size=14, bold=(col_idx in (0, 3)), color=ACCENT_BLUE if col_idx == 3 else TEXT_BODY, align=PP_ALIGN.CENTER)

    # SLIDE 9: Financial Forecast
    slide9 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(slide9, LIGHT_BG)
    _add_header(slide9, "التوقعات المالية وخطة النمو (2027 – 2029)", "Financial Growth & Active Stores Projection")

    chart_data = CategoryChartData()
    chart_data.categories = ['2027', '2028', '2029']
    chart_data.add_series('الإيراد السنوي التقديري (مليون ج.م)', (1.7, 9.0, 23.0))

    chart = slide9.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.8), Inches(1.8), Inches(6.5), Inches(4.8), chart_data
    ).chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.TOP
    chart.legend.include_in_layout = False

    _add_card(slide9, Inches(7.6), Inches(1.8), Inches(4.9), Inches(4.8))
    tb = slide9.shapes.add_textbox(Inches(7.85), Inches(2.05), Inches(4.4), Inches(4.3))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "مستهدفات الفروع والنمو:"
    _set_rtl(p, font_size=18, bold=True, color=ACCENT_BLUE, align=PP_ALIGN.RIGHT)

    for line in [
        "• 2027: 40 فرعاً نشطاً -> 1.7 مليون ج.م",
        "• 2028: 150 فرعاً نشطاً -> 9 ملايين ج.م",
        "• 2029: 400 فرع نشط -> 23 مليون ج.م"
    ]:
        p2 = tf.add_paragraph()
        p2.text = f"\n{line}"
        _set_rtl(p2, font_size=14, bold=False, color=TEXT_BODY, align=PP_ALIGN.RIGHT)

    # SLIDE 10: Team & The Ask
    slide10 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(slide10, LIGHT_BG)
    _add_header(slide10, "الفريق والمطلوب من منحة رالي مصر", "Founding Team & 500,000 EGP Grant Allocation")

    _add_card(slide10, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0))
    tb = slide10.shapes.add_textbox(Inches(1.05), Inches(2.05), Inches(5.1), Inches(4.5))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "المؤسس والمدير التقني"
    _set_rtl(p, font_size=19, bold=True, color=ACCENT_BLUE, align=PP_ALIGN.RIGHT)

    for line in [
        "م. محمد علاء",
        "• مهندس نظم ذكاء اصطناعي متكاملة (AI Systems Architect).",
        "• نتائج الاختبارات: دقة التتبع 98.4% | سرعة 35+ FPS (GPU)."
    ]:
        p2 = tf.add_paragraph()
        p2.text = f"\n{line}"
        _set_rtl(p2, font_size=14, bold=False, color=TEXT_BODY, align=PP_ALIGN.RIGHT)

    _add_card(slide10, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0))
    tb = slide10.shapes.add_textbox(Inches(7.05), Inches(2.05), Inches(5.2), Inches(4.5))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "خطة توزيع المنحة (500,000 ج.م)"
    _set_rtl(p, font_size=19, bold=True, color=ACCENT_AMBER, align=PP_ALIGN.RIGHT)

    for line in [
        "• 150,000 ج.م (30%): محطة GPU لتطوير النماذج",
        "• 90,000 ج.م (18%): تشغيل 3 محلات تجريبية",
        "• 80,000 ج.م (16%): تجميع وتوسيم البيانات",
        "• 50,000 ج.م (10%): أجهزة Edge للنشر الميداني",
        "• 50,000 ج.م (10%): تسويق وبناء مبيعات B2B",
        "• 80,000 ج.م (16%): قانوني واحتياطي تشغيلي"
    ]:
        p2 = tf.add_paragraph()
        p2.text = f"\n{line}"
        _set_rtl(p2, font_size=13, bold=False, color=TEXT_BODY, align=PP_ALIGN.RIGHT)

    prs.save(output_path)
    print(f"Successfully generated LIGHT-THEME RTL PPTX deck at: {output_path}")


def create_client_sales_deck(output_path):
    """Creates a dedicated B2B Client Sales Pitch Deck (High-Contrast Light Theme, Mobile & RTL safe)."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # SLIDE 1: Cover
    s1 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(s1, LIGHT_BG)
    _add_card(s1, Inches(1.2), Inches(1.1), Inches(10.933), Inches(5.3), bg_color=HEADER_BAR_BG, border_color=ACCENT_BLUE)
    tb = s1.shapes.add_textbox(Inches(1.6), Inches(1.6), Inches(10.133), Inches(4.4))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "Retail Vision AI"
    _set_rtl(p, font_size=42, bold=True, color=ACCENT_BLUE, align=PP_ALIGN.CENTER)

    p = tf.add_paragraph()
    p.text = "\nحوّل كاميرات محلك الحالية إلى مستشار مبيعات وأرباح ذكي"
    _set_rtl(p, font_size=25, bold=True, color=TEXT_DARK, align=PP_ALIGN.CENTER)

    p = tf.add_paragraph()
    p.text = "\nبدون تغيير كاميرات  •  أوفلاين 100%  •  حماية تامة للخصوصية"
    _set_rtl(p, font_size=18, bold=True, color=ACCENT_GREEN, align=PP_ALIGN.CENTER)

    p = tf.add_paragraph()
    p.text = "\nالعرض التجاري الرسمي لأصحاب المتاجر والسلاسل التجارية"
    _set_rtl(p, font_size=15, bold=False, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    # SLIDE 2: Why Store Owners Lose Sales
    s2 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(s2, LIGHT_BG)
    _add_header(s2, "لماذا تخسر المتاجر 15% إلى 22% من مبيعاتها يومياً؟", "الكاميرات العادية تسجل السرقات فقط — نظامنا يكشف الأرباح الضائعة")

    cards = [
        (Inches(0.8), "1. زوار بدون شراء", ACCENT_BLUE,
         "\nبرنامج الكاشير يعد الفلوس فقط، ولا يخبرك كم زبون دخل المحل وخرج بيده فاضية ولماذا!"),
        (Inches(4.8), "2. هروب من الطابور", ACCENT_RED,
         "\nانتظار العميل أكثر من 4 دقائق عند الكاشير يدفعه لترك البضاعة والمغادرة دون تنبيه للمدير."),
        (Inches(8.8), "3. أرفف ومناطق ميتة", ACCENT_AMBER,
         "\nبضاعة مهمة موضوعة في ركن ميت لا يمر منه الزبائن، بينما يزدحم الجميع في ممر واحد.")
    ]
    for lx, t, c, b in cards:
        _add_card(s2, lx, Inches(1.8), Inches(3.6), Inches(4.7))
        tb = s2.shapes.add_textbox(lx + Inches(0.25), Inches(2.15), Inches(3.1), Inches(4.0))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = t
        _set_rtl(p, font_size=21, bold=True, color=c, align=PP_ALIGN.RIGHT)
        p2 = tf.add_paragraph()
        p2.text = b
        _set_rtl(p2, font_size=16, bold=False, color=TEXT_BODY, align=PP_ALIGN.RIGHT)

    # SLIDE 3: What We Deliver
    s3 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(s3, LIGHT_BG)
    _add_header(s3, "ماذا يقدم لك النظام على كاميراتك الحالية؟", "توافق تام مع Dahua و Hikvision وجميع كاميرات الـ IP")

    _add_card(s3, Inches(0.8), Inches(1.8), Inches(11.733), Inches(5.0))
    tb = s3.shapes.add_textbox(Inches(1.1), Inches(2.05), Inches(11.133), Inches(4.5))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "أهم التحليلات اليومية التي تصلك في تقرير واضح على الموبايل واللابتوب:"
    _set_rtl(p, font_size=17, bold=True, color=ACCENT_BLUE, align=PP_ALIGN.RIGHT)

    feats = [
        "1. عداد الزوار (IN / OUT): مقارنة الداخلين بعدد الفواتير لحساب نسبة التحويل.",
        "2. الخريطة الحرارية (Heatmap): معرفة الأماكن الذهبية والمناطق الميتة بالمحل.",
        "3. تنبيهات طوابير الكاشير: إشعار فوري لفتح كاشير إضافي قبل هروب الزبائن.",
        "4. التفاعل مع الرفوف (Shelf Stoppage): معرفة الرفوف التي يقف أمامها الزبائن ولا يشترون.",
        "5. مراقبة الكاونتر وغياب الموظف: تنبيه إذا خلا الكاونتر أكثر من 3 دقائق.",
        "6. تقارير SWOT + توصيات الإعلانات: استغلال ساعات الركود لزيادة المبيعات."
    ]
    for f_txt in feats:
        p = tf.add_paragraph()
        p.text = f"\n• {f_txt}"
        _set_rtl(p, font_size=15, bold=False, color=TEXT_BODY, align=PP_ALIGN.RIGHT)

    # SLIDE 4: Packages & Pricing
    s4 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(s4, LIGHT_BG)
    _add_header(s4, "الباقات والأسعار الرسمية", "استثمار بسيط يسترد تكلفته في أول شهر تشغيل")

    tiers = [
        (Inches(0.7), "الباقة الاقتصادية", "محل صغير (1 - 2 كاميرا)", "4,500 ج.م تأسيس\n750 ج.م / شهرياً", ACCENT_GREEN,
         "• عداد الزوار IN/OUT\n• تقارير الذروة اليومية\n• أرخص من كوبَي قهوة يومياً"),
        (Inches(3.85), "باقة Starter", "متجر متوسط (حتى 4 كاميرات)", "15,000 ج.م تأسيس\n5,000 ج.م / شهرياً", ACCENT_BLUE,
         "• عداد الزوار + الطوابير\n• الخريطة الحرارية\n• سيرفر Edge محلي + معايرة"),
        (Inches(7.0), "باقة Pro (الأكثر طلباً)", "سلاسل ومتاجر (حتى 12 كاميرا)", "15,000 ج.م تأسيس\n7,500 ج.م / شهرياً", ACCENT_AMBER,
         "• الـ 10 سيناريوهات كاملة\n• تحليل الرفوف وغياب الموظفين\n• تقارير SWOT وحملات إعلانية"),
        (Inches(10.15), "باقة Enterprise", "هايبر ماركت (+12 كاميرا)", "1,100 ج.م/كاميرا تأسيس\n500 ج.م/كاميرا شهرياً", TEXT_DARK,
         "• معاينة ومقايسة فنية مجانية\n• اختيار الكاميرات الحيوية فقط\n• دعم فني مخصص للفروع")
    ]

    for lx, t_name, t_sub, t_price, t_col, t_body in tiers:
        _add_card(s4, lx, Inches(1.8), Inches(2.9), Inches(5.0))
        tb = s4.shapes.add_textbox(lx + Inches(0.15), Inches(2.0), Inches(2.6), Inches(4.6))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = t_name
        _set_rtl(p, font_size=18, bold=True, color=t_col, align=PP_ALIGN.CENTER)

        p2 = tf.add_paragraph()
        p2.text = f"{t_sub}\n"
        _set_rtl(p2, font_size=12, bold=False, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

        p3 = tf.add_paragraph()
        p3.text = f"\n{t_price}\n"
        _set_rtl(p3, font_size=15, bold=True, color=TEXT_DARK, align=PP_ALIGN.CENTER)

        for b_line in t_body.split("\n"):
            p4 = tf.add_paragraph()
            p4.text = b_line
            _set_rtl(p4, font_size=12, bold=False, color=TEXT_BODY, align=PP_ALIGN.RIGHT)

    # SLIDE 5: 48-Hour Free Pilot CTA
    s5 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(s5, LIGHT_BG)
    _add_card(s5, Inches(1.2), Inches(1.4), Inches(10.933), Inches(4.7), bg_color=HEADER_BAR_BG, border_color=ACCENT_GREEN)
    tb = s5.shapes.add_textbox(Inches(1.6), Inches(1.8), Inches(10.133), Inches(3.9))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "ابدأ بتجربة مجانية 48 ساعة في متجرك بدون أي مخاطرة!"
    _set_rtl(p, font_size=26, bold=True, color=ACCENT_GREEN, align=PP_ALIGN.CENTER)

    for line in [
        "1. نعاين كاميراتك الحالية مجاناً دون أي تعديل في الأسلاك.",
        "2. نركب التحليل لمدة 48 ساعة أو نحلل عينة مسجلة من محلك.",
        "3. تستلم تقريراً حقيقياً بالأرقام والخريطة الحرارية — وإذا أعجبك العائد نبدأ التعاقد فوراً."
    ]:
        p2 = tf.add_paragraph()
        p2.text = f"\n{line}"
        _set_rtl(p2, font_size=17, bold=False, color=TEXT_BODY, align=PP_ALIGN.RIGHT)

    prs.save(output_path)
    print(f"Successfully generated LIGHT-THEME RTL Client Sales Deck at: {output_path}")


if __name__ == "__main__":
    out_dir = r"C:\xampp\htdocs\برنامج_Python_لتحليل_تسجيلات_كاميرات\فيديوالعميل"
    os.makedirs(out_dir, exist_ok=True)

    pptx_path = os.path.join(out_dir, "RetailVisionAI_Rally2027_Deck.pptx")
    sales_pptx_path = os.path.join(out_dir, "RetailVisionAI_Client_Pitch_Deck_Light.pptx")

    create_pptx_deck(pptx_path)
    create_client_sales_deck(sales_pptx_path)
