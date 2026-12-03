import os
import sys
import streamlit as st

# Page Configuration
st.set_page_config(
    page_title="Retail Vision AI | Audit & Control Center",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Styling
st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;900&display=swap');
    html, body, [class*="css"] {
        font-family: 'Cairo', sans-serif;
        direction: rtl;
        text-align: right;
    }
    .header-box {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        padding: 25px;
        border-radius: 16px;
        color: white;
        margin-bottom: 25px;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    .card {
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
    }
</style>
""",
    unsafe_allow_html=True,
)

# Header
st.markdown(
    """
<div class="header-box">
    <h1 style="margin: 0; font-size: 2.2rem; color: #f8fafc;">🛡️ Retail Vision AI — لوحة الفحص والتحكم الشامل</h1>
    <p style="margin: 5px 0 0 0; color: #94a3b8; font-size: 1.1rem;">
        واجهة داخلية لفحص جاهزية الملفات، إدارة التراخيص، وحساب عوائد البيع (لا تُرفع على GitHub العام)
    </p>
</div>
""",
    unsafe_allow_html=True,
)

# Import license manager
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from core.license_manager import load_license, save_license, verify_license

    LICENSE_AVAILABLE = True
except Exception:
    LICENSE_AVAILABLE = False

CRITICAL_FILES = [
    "main.py",
    "dashboard.py",
    "generate_invoice.py",
    "manage_license.py",
    "core/license_manager.py",
    "core/detector.py",
    "core/tracker.py",
    "core/worker.py",
    "core/video_processor.py",
    "config/settings.py",
    "config/database.py",
    "config/license.json",
    "scenarios/base_scenario.py",
    "scenarios/registry.py",
    "scenarios/scenario_01_line_counter.py",
    "scenarios/scenario_02_zone_dwell.py",
    "scenarios/scenario_03_heatmap.py",
    "scenarios/scenario_04_queue_length.py",
    "scenarios/scenario_05_queue_wait_time.py",
    "scenarios/scenario_06_employee_absence.py",
    "scenarios/scenario_07_zone_occupancy.py",
    "scenarios/scenario_08_shelf_stoppage.py",
    "scenarios/scenario_09_path_analysis.py",
    "scenarios/scenario_10_cashier_conversion.py",
    "Dockerfile",
    "docker-compose.yml",
    "README.md",
]

# Tabs
tab_audit, tab_license, tab_revenue, tab_sales = st.tabs(
    [
        "🔍 فحص ملفات المشروع (System Audit)",
        "🔐 إدارة الترخيص والـ Kill-Switch",
        "💰 حاسبة الأرباح وتوقعات البيزنس",
        "📋 دليل المبيعات والأسئلة الشائعة",
    ]
)

# TAB 1: SYSTEM AUDIT
with tab_audit:
    st.subheader("📁 فحص جاهزية وسلامة ملفات المشروع")
    col1, col2 = st.columns([3, 1])

    missing_count = 0
    found_count = 0

    with col1:
        for f in CRITICAL_FILES:
            exists = os.path.exists(os.path.abspath(f))
            if exists:
                found_count += 1
                st.markdown(f"✅ **{f}** — `متوفر`")
            else:
                missing_count += 1
                st.markdown(f"❌ **{f}** — `مفقود`")

    status_color = "#4ade80" if missing_count == 0 else "#facc15"
    status_text = "جاهز 100% 🟢" if missing_count == 0 else f"ناقص {missing_count} ملفات 🟡"

    with col2:
        st.markdown(
            f"""
        <div class="card">
            <h3>📊 إحصائيات الفحص</h3>
            <p><b>إجمالي الملفات:</b> {len(CRITICAL_FILES)}</p>
            <p><b>الملفات السليمة:</b> {found_count}</p>
            <p><b>الملفات المفقودة:</b> {missing_count}</p>
            <hr>
            <p style="color: {status_color}; font-weight: bold;">الحالة: {status_text}</p>
        </div>
        """,
            unsafe_allow_html=True,
        )

# TAB 2: LICENSE & KILL SWITCH
with tab_license:
    st.subheader("🔐 التحكم في تراخيص العملاء (أداة إدارة داخلية)")
    if LICENSE_AVAILABLE:
        lic = load_license()
        valid, msg = verify_license()

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(
                f"""
            <div class="card">
                <h4>بيانات الترخيص الحالي</h4>
                <p><b>اسم العميل:</b> {lic.get('client_name')}</p>
                <p><b>كود الفرع:</b> {lic.get('store_id')}</p>
                <p><b>تاريخ الانتهاء:</b> {lic.get('expiry_date')}</p>
                <p><b>الحالة النشطة:</b> {lic.get('is_active')}</p>
                <p><b>نتيجة التحقق:</b> {msg}</p>
            </div>
            """,
                unsafe_allow_html=True,
            )

        with c2:
            st.markdown("#### ⚡ أزرار التحكم الفوري")
            if st.button("🔴 تعطيل الترخيص (Disable / Kill-Switch)", use_container_width=True):
                lic["is_active"] = False
                save_license(lic)
                st.error("تم تعطيل الترخيص محلياً.")
                st.rerun()

            if st.button("🟢 تفعيل الترخيص (Enable System)", use_container_width=True):
                lic["is_active"] = True
                save_license(lic)
                st.success("تم تفعيل الترخيص بنجاح.")
                st.rerun()
    else:
        st.error("وحدة إدارة التراخيص (core/license_manager.py) غير متوفرة.")

# TAB 3: REVENUE CALCULATOR
with tab_revenue:
    st.subheader("💰 حاسبة العوائد والأرباح الشهرية (متطابقة مع dashboard.py)")
    stores_count = st.slider("عدد المتاجر / الفروع المشتركة:", 1, 100, 5)
    package_type = st.selectbox(
        "الباقة المختارة للعملاء:",
        [
            "الاقتصادية (1-2 كاميرا): 750 ج.م / شهر | تأسيس 4,500 ج.م",
            "Starter (حتى 4 كاميرات): 3,000 ج.م / شهر | تأسيس 15,000 ج.م",
            "Pro (حتى 12 كاميرا): 7,500 ج.م / شهر | تأسيس 15,000 ج.م",
        ],
    )

    if "الاقتصادية" in package_type:
        monthly_fee = 750
        setup_fee_per_store = 4500
    elif "Starter" in package_type:
        monthly_fee = 3000
        setup_fee_per_store = 15000
    else:
        monthly_fee = 7500
        setup_fee_per_store = 15000

    total_setup = stores_count * setup_fee_per_store
    total_monthly = stores_count * monthly_fee
    total_annual = total_monthly * 12

    c1, c2, c3 = st.columns(3)
    c1.metric("إجمالي رسوم التأسيس (مرة واحدة - بدون هاردوير)", f"{total_setup:,.0f} ج.م")
    c2.metric("الدخل المتكرر (شهرياً)", f"{total_monthly:,.0f} ج.م")
    c3.metric("الدخل المتكرر (سنوياً)", f"{total_annual:,.0f} ج.م")

# TAB 4: SALES FAQ
with tab_sales:
    st.subheader("📋 دليل الردود الدقيقة لفريق المبيعات (بدون مبالغات)")
    st.markdown(
        """
    1. **لو زبون دخل وخرج كذا مرة يتحسب كام؟**
       * *الرد الدقيق:* النظام يسجل كل عبور فعلي لخط الدخول كحركة مرور (Footfall)، ويمكن ضبط نافذة زمنية لتقليل تكرار عدّ الموظفين أو المترددين عند الباب.
    2. **هل الهاردوير/كارت الشاشة مشمول في الـ 15,000 ج.م؟**
       * *الرد الدقيق:* لا، رسوم التأسيس تغطي البرمجة والمعايرة والربط فقط؛ المعالجة الحية تتطلب جهازاً بكارت NVIDIA (يُستخدم سيرفر المتجر إن وجد أو يُسعّر Edge Box بشكل منفصل).
    3. **كيف يتم تأمين خصوصية فيديو المحل؟**
       * *الرد الدقيق:* المعالجة تتم محلياً 100% (Offline) داخل المتجر ولا يُرفع أي بث فيديو للإنترنت أو السحابة، ولا يتم التعرف على الوجوه.
    4. **هل يمكن البدء بتجربة قبل التعاقد السنوي؟**
       * *الرد الدقيق:* نعم، نوفر تجربة **Paid Pilot** لمدة أسبوعين بقيمة 3,000 ج.م تُخصم بالكامل من رسوم التأسيس عند توقيع العقد.
    """
    )