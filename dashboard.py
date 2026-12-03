"""
Retail Vision AI - Interactive Web Dashboard, Live Video Demo & Sales Closing Center
Built with Streamlit for high-contrast readability, real analytics integration, and B2B closing.
"""

import os
from datetime import datetime
import numpy as np
import pandas as pd
import streamlit as st

try:
    import plotly.express as px
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

from core.license_manager import verify_license
from core.analytics_reporter import AnalyticsReporter
from core.ad_campaign_manager import AIAdCampaignManager

# Page Configuration
st.set_page_config(
    page_title="Retail Vision AI | لوحة التحكم والمبيعات",
    page_icon=":material/visibility:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Verify License (Local License Check)
license_valid, license_msg = verify_license()
if not license_valid:
    st.error(
        f"### تنبيه إداري: تم تعليق الترخيص\n\n{license_msg}\n\n"
        "يرجى التواصل مع مزود الخدمة (Retail Vision AI) لتجديد الاشتراك واستعادة عمل النظام فوراً."
    )
    st.stop()


@st.cache_data(ttl=300)
def load_crossings_data(csv_path: str) -> pd.DataFrame:
    if os.path.exists(csv_path):
        return pd.read_csv(csv_path)
    return pd.DataFrame(columns=["Timestamp (sec)", "Formatted Time", "Frame Index", "Track ID", "Direction"])


@st.cache_data(ttl=300)
def load_video_bytes(video_path: str) -> bytes | None:
    if os.path.exists(video_path):
        with open(video_path, "rb") as f:
            return f.read()
    return None


@st.cache_data(ttl=300)
def generate_sample_heatmap_grid() -> np.ndarray:
    rng = np.random.default_rng(42)
    grid_size = (30, 50)
    heat_data = np.zeros(grid_size)
    heat_data[10:18, 20:28] += 80   # Promotional shelf
    heat_data[2:8, 5:15] += 95     # Store entrance
    heat_data[22:28, 40:48] += 70  # Cashier queue
    heat_data += rng.normal(5, 2, grid_size)
    return np.clip(heat_data, 0, 100)


# Top Header
with st.container(border=True):
    col_title, col_status = st.columns([4, 1])
    with col_title:
        st.title("Retail Vision AI")
        st.caption("منصة الذكاء الاصطناعي لتحليل كاميرات المراقبة وسلوك المتسوقين داخل المتاجر (أوفلاين 100% وحماية كاملة للخصوصية)")
    with col_status:
        st.success("الترخيص نشط", icon=":material/check_circle:")

# Sidebar Controls
with st.sidebar:
    st.header("إدارة وتشغيل التحليل", divider="blue")

    selected_branch = st.selectbox(
        "حدد الفرع / المتجر",
        [
            "فرع سموحة (الإسكندرية)",
            "فرع رشدي (الإسكندرية)",
            "فرع التجمع الخامس (القاهرة)",
            "فرع بورسعيد الرئيسي",
        ],
    )

    selected_camera = st.selectbox(
        "الكاميرا النشطة",
        [
            "Cam_01: مدخل المتجر الرئيسي (Line Counter)",
            "Cam_02: منطقة الكاشير (Queue Analytics)",
            "Cam_03: ممر العروض الخاصة (Shelf Dwell)",
            "Cam_04: الخريطة الحرارية الشاملة (Heatmap)",
        ],
    )

    date_filter = st.date_input("تاريخ التقرير", datetime.now())

    st.divider()
    st.subheader("أدوات التشغيل")
    st.caption("لتشغيل المعالجة الفعلية عبر CUDA/GPU نفّذ من سطر الأوامر:")
    st.code("python main.py worker", language="bash")
    if st.button("تحديث البيانات المخزنة", icon=":material/refresh:"):
        st.cache_data.clear()
        st.rerun()

# Main Navigation Tabs (Demo Video & Real CSV first for client meetings)
tab_video, tab_closing, tab_overview, tab_heatmap, tab_queues, tab_shelves, tab_swot_ads = st.tabs([
    "فيديو الديمو والعد الفعلي",
    "حاسبة العائد وإغلاق العقود",
    "المؤشرات الرئيسية (محاكاة)",
    "الخريطة الحرارية (محاكاة)",
    "طوابير الكاشير (محاكاة)",
    "تفاعل الرفوف (محاكاة)",
    "تقرير SWOT والإعلانات (محاكاة)",
])

# ----------------- TAB 1 (DEFAULT): LIVE DEMO VIDEO & REAL LOGS -----------------
with tab_video:
    st.subheader("فيديو العرض الحي وسجل العبور الفعلي")
    st.info(
        "هذا التبويب يعرض مخرجات حقيقية من محرك RF-DETR + ByteTrack مضغوطة بصيغة H.264 للعرض على الويب والموبايل.",
        icon=":material/videocam:",
    )

    whatsapp_video_path = "outputs/RetailVisionAI_Demo_WhatsApp_Ready.mp4"
    fallback_video_path = "outputs/people-walking (1)_clean_output.mp4"
    active_video_path = whatsapp_video_path if os.path.exists(whatsapp_video_path) else fallback_video_path

    col_vid, col_log = st.columns([3, 2])
    with col_vid:
        with st.container(border=True):
            video_bytes = load_video_bytes(active_video_path)
            if video_bytes:
                st.video(video_bytes)
                st.download_button(
                    label="تحميل فيديو الديمو لإرساله على الواتساب",
                    data=video_bytes,
                    file_name="RetailVisionAI_Demo_WhatsApp_Ready.mp4",
                    mime="video/mp4",
                    icon=":material/download:",
                    type="primary",
                )
            else:
                st.warning("ملف فيديو الديمو غير موجود حالياً في مجلد outputs/.")

    with col_log:
        with st.container(border=True):
            st.markdown("**سجل العبور الفعلي المستخرج بالذكاء الاصطناعي**")
            csv_df = load_crossings_data("outputs/people-walking (1)_crossings.csv")
            if not csv_df.empty:
                in_total = int((csv_df["Direction"] == "IN").sum())
                out_total = int((csv_df["Direction"] == "OUT").sum())
                with st.container(horizontal=True):
                    st.metric("الداخلين (IN)", in_total, border=True)
                    st.metric("الخارجين (OUT)", out_total, border=True)
                st.dataframe(csv_df, hide_index=True, height=300)
            else:
                st.caption("شغّل سكريبت المعالجة أو main.py لعرض سجل العبور الفعلي هنا.")

# ----------------- TAB 2: ROI CALCULATOR & SALES CLOSING -----------------
with tab_closing:
    st.subheader("حاسبة العائد للعميل وتجهيز عرض السعر وإغلاق العقد")
    st.caption("الأسعار الموحدة للشركة (مع خيار Paid Pilot لمدة أسبوعين بـ 3,000 ج.م تُخصم من التأسيس عند التعاقد).")

    col_inp, col_out = st.columns([1, 1])
    with col_inp:
        with st.container(border=True):
            client_name = st.text_input("اسم المتجر / العميل", value="سوبرماركت الخير")
            monthly_sales = st.number_input(
                "متوسط المبيعات الشهرية للمحل (ج.م)",
                min_value=50000,
                max_value=50000000,
                value=1000000,
                step=50000,
            )
            cameras_count = st.slider("عدد الكاميرات المطلوب تحليلها", min_value=1, max_value=32, value=4)
            recovery_pct = st.slider(
                "نسبة التحسن التقديرية في المبيعات (% - سيناريو استرشادي)",
                min_value=1.0,
                max_value=10.0,
                value=2.0,
                step=0.5,
            )
            include_pilot = st.checkbox("تضمين عرض الـ Paid Pilot (3,000 ج.م لأسبوعين - يُخصم عند التعاقد)", value=True)

    # Unified Pricing Matrix (synced with audit_dashboard.py & commercial pitch)
    if cameras_count <= 2:
        pkg_name = "الباقة الاقتصادية (1-2 كاميرا)"
        setup_fee = 4500
        monthly_fee = 750
    elif cameras_count <= 4:
        pkg_name = "باقة Starter (حتى 4 كاميرات)"
        setup_fee = 15000
        monthly_fee = 3000
    elif cameras_count <= 12:
        pkg_name = "باقة Pro (حتى 12 كاميرا - 10 سيناريوهات)"
        setup_fee = 15000
        monthly_fee = 7500
    else:
        pkg_name = f"باقة Enterprise ({cameras_count} كاميرا)"
        setup_fee = cameras_count * 1100
        monthly_fee = cameras_count * 500

    recovered_revenue = int(monthly_sales * (recovery_pct / 100.0))
    net_monthly_gain = recovered_revenue - monthly_fee
    sales_commission = int(setup_fee * 0.15)

    with col_out:
        with st.container(border=True):
            st.markdown(f"**الباقة المناسبة:** `{pkg_name}`")
            with st.container(horizontal=True):
                st.metric("رسوم التأسيس (مرة واحدة)", f"{setup_fee:,} ج.م", border=True)
                st.metric("الاشتراك الشهري", f"{monthly_fee:,} ج.م", border=True)
            with st.container(horizontal=True):
                st.metric("عائد إضافي تقديري/شهر", f"{recovered_revenue:,} ج.م", f"+{recovery_pct}%", border=True)
                st.metric("صافي الأثر التقديري", f"{net_monthly_gain:,} ج.م", border=True)
            st.success(
                f"عمولة مندوب المبيعات (15% من التأسيس عند التحصيل الفعلي): {sales_commission:,} ج.م",
                icon=":material/payments:",
            )

    pilot_line = (
        "5. خيار البدء بالتجربة المدفوعة (Paid Pilot): 3,000 ج.م لمدة أسبوعين على عينة فيديو أو كاميرا واحدة (يُخصم بالكامل من رسوم التأسيس عند التعاقد السنوي).\n"
        if include_pilot
        else ""
    )

    proposal_text = f"""عرض فني ومالي مقدم إلى: {client_name}
مقدم من: شركة Retail Vision AI لتحليل كاميرات المراقبة بالذكاء الاصطناعي

1. الباقة المقترحة: {pkg_name}
2. عدد الكاميرات: {cameras_count} كاميرا (الربط على الكاميرات الحالية عبر RTSP دون تغيير الكاميرات).
3. الخصوصية والأمان: معالجة محلية 100% أوفلاين داخل المتجر بدون رفع فيديو للإنترنت وبدون التعرف على الوجوه.
4. التكلفة الاستثمارية للسوفتوير والإعداد:
   - رسوم التأسيس والمعايرة والربط (مرة واحدة): {setup_fee:,} ج.م
   - الاشتراك الشهري للنظام والدعم الفني: {monthly_fee:,} ج.م / شهرياً
   * ملاحظة الهاردوير: يتطلب التشغيل اللحظي وحدة معالجة مزودة بكارت شاشة NVIDIA (يتم استخدام سيرفر المتجر إن وجد أو توفير Edge Box بتكلفته الفعلية منفصلة).
{pilot_line}6. تقدير استرشادي للعائد:
   - في حال استرداد {recovery_pct}% من الفرص البيعية الضائعة، يحقق المتجر عائداً إضافياً تقديرياً قدره {recovered_revenue:,} ج.م شهرياً.
"""
    with st.container(border=True):
        st.markdown("**نص العرض التجاري الجاهز للإرسال على الواتساب**")
        st.code(proposal_text, language="text")
        st.download_button(
            label="تحميل العرض التجاري كملف نصي للعميل",
            data=proposal_text.encode("utf-8"),
            file_name=f"Offer_{client_name.replace(' ', '_')}.txt",
            mime="text/plain",
            icon=":material/description:",
        )

# ----------------- TAB 3: OVERVIEW (SIMULATED PREVIEW) -----------------
with tab_overview:
    st.warning("تنبيه: البيانات في هذا التبويب هي بيانات محاكاة استرشادية للعرض (Sample Preview) وليست مربوطة بقاعدة البيانات الحية بعد.")
    with st.container(horizontal=True):
        st.metric("إجمالي الزوار الداخلين (IN)", "1,482", "+14% مقارنة بالأمس", border=True)
        st.metric("نسبة التحويل للشراء", "34.6%", "+3.2% تحسن", border=True)
        st.metric("متوسط زمن التسوق", "14.8 دقيقة", "+2.1 دقيقة", border=True)
        st.metric("أطول انتظار بالكاشير", "4.2 دقيقة", "ذروة 7م - 9م", delta_color="inverse", border=True)

    g1, g2 = st.columns([2, 1])
    with g1:
        with st.container(border=True):
            st.subheader("حركة تدفق الزوار على مدار الساعة (نموذج استرشادي)")
            hours = [f"{h:02d}:00" for h in range(10, 24)]
            df_hourly = pd.DataFrame({
                "الساعة": hours,
                "الداخلين (In)": [45, 60, 95, 120, 85, 110, 160, 210, 245, 190, 115, 75, 40, 25],
                "الخارجين (Out)": [30, 48, 80, 115, 90, 105, 140, 195, 230, 205, 130, 80, 45, 30],
            })
            st.line_chart(df_hourly, x="الساعة", y=["الداخلين (In)", "الخارجين (Out)"])

    with g2:
        with st.container(border=True):
            st.subheader("توزيع زيارات أقسام المتجر (نموذج استرشادي)")
            dept_df = pd.DataFrame({
                "القسم": ["البقالة والمشروبات", "ممر العروض", "المنظفات", "الكاشير", "المجمدات"],
                "نسبة الزيارة %": [38, 25, 15, 14, 8],
            })
            st.bar_chart(dept_df, x="القسم", y="نسبة الزيارة %")

# ----------------- TAB 4: HEATMAP (SIMULATED PREVIEW) -----------------
with tab_heatmap:
    st.warning("تنبيه: الخريطة الحرارية التالية هي نموذج محاكاة توضيحي وليست مستخرجة من كاميرا حية.")
    st.subheader("الخريطة الحرارية لحركة المتسوقين (Spatial Heatmap)")

    heat_data = generate_sample_heatmap_grid()
    if HAS_PLOTLY:
        fig_heat = px.imshow(
            heat_data,
            color_continuous_scale="Turbo",
            labels=dict(x="طول صالة المتجر (متر)", y="عرض صالة المتجر (متر)", color="كثافة الوقوف"),
            aspect="auto",
        )
        fig_heat.update_layout(margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig_heat)
    else:
        st.dataframe(pd.DataFrame(heat_data))

# ----------------- TAB 5: QUEUES (SIMULATED PREVIEW) -----------------
with tab_queues:
    st.warning("تنبيه: بيانات الطوابير التالية هي محاكاة توضيحية للعرض.")
    st.subheader("تحليل طوابير الكاشير وزمن انتظار العملاء")
    qc1, qc2 = st.columns(2)
    with qc1:
        with st.container(border=True):
            st.markdown("**متوسط طول الطابور بالساعة**")
            q_df = pd.DataFrame({
                "الساعة": [f"{h:02d}:00" for h in range(12, 23)],
                "عدد المنتظرين": [2, 3, 2, 4, 6, 8, 9, 7, 5, 3, 1],
            })
            st.bar_chart(q_df, x="الساعة", y="عدد المنتظرين")
    with qc2:
        with st.container(border=True):
            st.markdown("**مثال على تنبيهات الاختناق**")
            st.error("تنبيه اختناق: الساعة 8:00 مساءً تجاوز الطابور 8 أشخاص بزمن انتظار 4.5 دقيقة.")
            st.info("التوصية التشغيلية: فتح كاشير إضافي خلال ساعات الذروة (7:30 م - 9:30 م).")

# ----------------- TAB 6: SHELF ENGAGEMENT (SIMULATED PREVIEW) -----------------
with tab_shelves:
    st.warning("تنبيه: بيانات الأرفف التالية هي محاكاة توضيحية للعرض.")
    st.subheader("تفاعل الزوار أمام الأرفف (Shelf Stoppage > 3s)")
    shelf_df = pd.DataFrame({
        "الرف / المنتج المعروض": [
            "عرض زيت وقلي التوفير",
            "رف الأرز والمكرونة الممتاز",
            "مشروبات الطاقة والعصائر",
            "قسم الشوكولاتة والحلويات",
            "منظفات ومساحيق الغسيل",
        ],
        "عدد المتوقفين": [342, 289, 215, 180, 142],
        "متوسط زمن الوقوف (ثانية)": [18.4, 14.2, 8.5, 11.0, 9.6],
        "نسبة التحويل للشراء": ["72%", "64%", "31%", "48%", "55%"],
    })
    st.dataframe(shelf_df, hide_index=True)

# ----------------- TAB 7: SWOT & AI AD CAMPAIGNS (SIMULATED PREVIEW) -----------------
with tab_swot_ads:
    st.warning("تنبيه: يعتمد التحليل التالي على أرقام المحاكاة الاسترشادية المذكورة في التبويبات السابقة.")
    st.subheader("تقرير SWOT الذكي وتوليد الحملات الإعلانية")

    col_swot, col_ads = st.columns(2)
    with col_swot:
        with st.container(border=True):
            st.markdown("**تحليل SWOT التلقائي للمتجر**")
            reporter = AnalyticsReporter({
                "in_count": 1482,
                "conversion_rate": 34.6,
                "shelf_stoppage_count": 342,
                "dead_zones": ["الركن الخلفي الأيمن - قسم المجمدات"],
            })
            swot_result = reporter.generate_swot_report()["SWOT_Analysis"]
            st.success("**نقاط القوة:**\n- " + "\n- ".join(swot_result["Strengths"]))
            st.info("**الفرص المتاحة:**\n- " + "\n- ".join(swot_result["Opportunities"]))
            st.warning("**التحديات والمخاطر:**\n- " + "\n- ".join(swot_result["Threats"]))

    with col_ads:
        with st.container(border=True):
            st.markdown("**مولد الحملات الإعلانية من بيانات الكاميرات**")
            ad_mgr = AIAdCampaignManager(store_name=selected_branch)
            campaigns = ad_mgr.generate_campaign_from_analytics({
                "peak_hour": "19:00 - 21:00",
                "slow_hour": "13:00 - 15:00",
                "top_zone": "ممر العروض التوفيرية",
            })
            for camp in campaigns["campaigns"]:
                st.markdown(f"**{camp['campaign_name']}**")
                st.write(camp["ad_copy"])
                st.caption(f"الميزانية المقترحة: {camp['suggested_budget_egp']} ج.م | العائد المتوقع: {camp['expected_roi']}")
                st.divider()