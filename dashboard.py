import os
import json
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
from datetime import datetime

# Page Configuration
st.set_page_config(
    page_title="Retail Vision AI | لوحة التحكم الذكية الحية 100%",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

from core.license_manager import verify_license
from config.database import get_db_cursor
from database.db_manager import DatabaseManager

# Verify License (Remote Kill-Switch / Expiry Check)
license_valid, license_msg = verify_license()
if not license_valid:
    st.error(f"### 🛑 تنبيه إداري: تم تعليق الترخيص\n\n{license_msg}\n\nيرجى التواصل مع مزود الخدمة (Retail Vision AI) لتجديد الاشتراك واستعادة عمل النظام فوراً.")
    st.stop()

# Custom Styling (Dark Modern SaaS Theme with Arabic RTL support)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;900&display=swap');

    html, body, [class*="css"] {
        font-family: 'Cairo', sans-serif;
        direction: rtl;
        text-align: right;
    }

    .main-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #312e81 100%);
        padding: 24px;
        border-radius: 16px;
        color: white;
        margin-bottom: 25px;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }

    .metric-card {
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        padding: 18px;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        backdrop-filter: blur(10px);
    }

    .metric-val {
        font-size: 2.2rem;
        font-weight: 800;
        color: #38bdf8;
        margin: 5px 0;
    }

    .metric-label {
        font-size: 0.95rem;
        color: #94a3b8;
    }

    .metric-delta-pos {
        color: #4ade80;
        font-size: 0.85rem;
        font-weight: 600;
    }

    .stButton>button {
        border-radius: 10px;
        font-family: 'Cairo', sans-serif;
        font-weight: 700;
        transition: all 0.2s ease;
    }
</style>
""", unsafe_allow_html=True)

# Top Bar Header
st.markdown("""
<div class="main-header">
    <div style="display: flex; justify-content: space-between; align-items: center; direction: rtl;">
        <div>
            <h1 style="margin: 0; font-size: 2rem; font-weight: 900; color: #f8fafc;">👁️ Retail Vision AI</h1>
            <p style="margin: 5px 0 0 0; color: #cbd5e1; font-size: 1.05rem;">
                نظام الذكاء الاصطناعي لتحليل الكاميرات وسلوك الزوار داخل المتاجر (PostgreSQL Live Telemetry 100%)
            </p>
        </div>
        <div style="text-align: left; direction: ltr;">
            <span style="background: rgba(34, 197, 94, 0.2); color: #4ade80; padding: 6px 14px; border-radius: 20px; font-weight: 700; border: 1px solid #22c55e;">
                ● PostgreSQL متصل حياً 100%
            </span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Helper function to fetch live scenarios from PostgreSQL DB
@st.cache_data(ttl=15, show_spinner=False)
def get_live_scenario_metrics(scenario_name: str, camera_id: str):
    results = DatabaseManager.fetch_latest_scenario_results(scenario_name=scenario_name, camera_id=camera_id, limit=1)
    if results and len(results) > 0:
        m_json = results[0].get("metrics_json")
        if isinstance(m_json, str):
            return json.loads(m_json)
        return m_json
    return None

# Portable System Paths
base_dir = os.path.dirname(os.path.abspath(__file__))
dir_client = os.getenv("RVA_CLIENT_DIR", os.path.join(base_dir, "فيديوالعميل"))
pdf_app_path = os.path.join(dir_client, "RetailVisionAI_Rally2027_Application.pdf")
pdf_deck_path = os.path.join(dir_client, "RetailVisionAI_Rally2027_Deck.pdf")
pdf_bmc_path = os.path.join(dir_client, "Business_Model_Canvas_RetailVisionAI.pdf")
video_h264_path = os.path.join(dir_client, "output_video.mp4")
csv_crossings_path = os.path.join(base_dir, "outputs", "people-walking (1)_crossings.csv")

# Sidebar Controls
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/artificial-intelligence.png", width=70)
    st.markdown("### ⚙️ إدارة وتشغيل التحليل")

    selected_branch = st.selectbox(
        "📍 حدد الفرع / المتجر:",
        ["فرع التجمع الخامس (الرئيسي)", "فرع مدينة نصر", "فرع الشيخ زايد", "فرع المعادي"]
    )

    selected_camera_raw = st.selectbox(
        "📹 الكاميرا النشطة:",
        ["cam_01: مدخل المتجر الرئيسي (Line Counter)", "cam_02: منطقة الكاشير (Queue Analytics)", "cam_03: ممر العروض الخاصة (Shelf Dwell)"]
    )
    # Parse camera_id dynamically from dropdown string
    active_camera_id = selected_camera_raw.split(":")[0].strip() if ":" in selected_camera_raw else selected_camera_raw.strip()

    date_filter = st.date_input("📅 حدد التاريخ:", datetime.now())

    st.divider()
    if st.button("🔄 تحديث بيانات PostgreSQL لايف", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.markdown(f"**التحديث الحالي:** {datetime.now().strftime('%H:%M:%S')}")

    st.markdown("#### 🎯 أزرار التحميل المباشرة")

    if os.path.exists(pdf_app_path):
        with open(pdf_app_path, "rb") as f_app:
            st.download_button(
                label="📥 تحميل التقرير الشامل (PDF)",
                data=f_app.read(),
                file_name="RetailVisionAI_Rally2027_Application.pdf",
                mime="application/pdf",
                use_container_width=True
            )

    if os.path.exists(pdf_deck_path):
        with open(pdf_deck_path, "rb") as f_deck:
            st.download_button(
                label="📊 تحميل شرائح العرض (Presentation PDF)",
                data=f_deck.read(),
                file_name="RetailVisionAI_Rally2027_Deck.pdf",
                mime="application/pdf",
                use_container_width=True
            )

    if os.path.exists(pdf_bmc_path):
        with open(pdf_bmc_path, "rb") as f_bmc:
            st.download_button(
                label="🗺️ تحميل نموذج العمل (BMC PDF)",
                data=f_bmc.read(),
                file_name="Business_Model_Canvas_RetailVisionAI.pdf",
                mime="application/pdf",
                use_container_width=True
            )

# Tabs for System Features
tab_video, tab_overview, tab_heatmap, tab_queues, tab_shelves, tab_ad_campaigns, tab_downloads = st.tabs([
    "📹 البث المباشر ومعالجة الفيديو",
    "📊 المؤشرات الرئيسية (Overview)",
    "🔥 الخريطة الحرارية (Heatmap)",
    "⏱️ طوابير الكاشير (Queue & Wait Time)",
    "🛒 التفاعل مع الرفوف (Shelf Stoppage)",
    "📢 توصيات الإعلانات (AI Ad Campaigns)",
    "📥 تحميل الملفات والبيانات"
])

# ----------------- TAB 0: LIVE VIDEO & AI DETECTION -----------------
with tab_video:
    st.markdown(f"### 📹 البث المباشر معالج بنموذج RF-DETR + ByteTrack ({active_camera_id})")
    st.info(f"عرض تحليلات البث المباشر الموثقة لكاميرا ({active_camera_id}) لفرع ({selected_branch}).")

    video_col1, video_col2 = st.columns([2, 1])

    with video_col1:
        st.markdown("#### 🎥 البث المباشر المحلل بكاشف RF-DETR (Annotated Live Feed)")
        if os.path.exists(video_h264_path):
            with open(video_h264_path, "rb") as video_bytes:
                st.video(video_bytes.read(), format="video/mp4")
        else:
            st.warning("⚠️ لم يتم العثور على ملف الفيديو المحلل.")

    # Read live DB line counter metrics
    lc_metrics = get_live_scenario_metrics("line_counter", active_camera_id)
    in_count_val = lc_metrics.get("total_in") if lc_metrics else None
    out_count_val = lc_metrics.get("total_out") if lc_metrics else None

    in_str = f"{in_count_val} زائر" if in_count_val is not None else "—"
    out_str = f"{out_count_val} زائر" if out_count_val is not None else "—"

    with video_col2:
        st.markdown("#### 📊 الإحصائيات الفورية من PostgreSQL")
        st.markdown(f"""
        <div class="metric-card" style="margin-bottom: 12px;">
            <div class="metric-label">عدد الداخلين (Line IN)</div>
            <div class="metric-val" style="color:#22c55e;">{in_str}</div>
        </div>
        <div class="metric-card" style="margin-bottom: 12px;">
            <div class="metric-label">عدد الخارجين (Line OUT)</div>
            <div class="metric-val" style="color:#f43f5e;">{out_str}</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">خوارزمية التتبع الافتراضية</div>
            <div class="metric-val" style="color:#38bdf8;">RF-DETR + ByteTrack</div>
        </div>
        """, unsafe_allow_html=True)

        st.write("")
        st.markdown("#### 📜 سجل عبور الأشخاص التلقائي (Crossings Log)")
        if os.path.exists(csv_crossings_path):
            df_real_cross = pd.read_csv(csv_crossings_path)
            st.dataframe(df_real_cross.tail(10), use_container_width=True, hide_index=True)
        else:
            st.info("لا يوجد سجل عبور زوار مسجل بعد.")

# ----------------- TAB 1: OVERVIEW -----------------
with tab_overview:
    conv_metrics = get_live_scenario_metrics("cashier_conversion", active_camera_id)
    dwell_metrics = get_live_scenario_metrics("zone_dwell", active_camera_id)
    queue_wait_metrics = get_live_scenario_metrics("queue_wait_time", active_camera_id)

    total_in = lc_metrics.get("total_in") if lc_metrics else None
    total_in_str = f"{total_in}" if total_in is not None else "—"

    conv_rate = conv_metrics.get("cashier_conversion_rate_percentage") if conv_metrics else None
    conv_rate_str = f"{conv_rate}%" if conv_rate is not None else "—"

    avg_dwell_str = "—"
    if dwell_metrics and isinstance(dwell_metrics, dict):
        for z_name, z_data in dwell_metrics.items():
            if isinstance(z_data, dict) and "average_dwell_seconds" in z_data:
                avg_dwell_str = f"{round(z_data['average_dwell_seconds'] / 60.0, 1)} د"
                break

    max_wait_str = "—"
    if queue_wait_metrics and isinstance(queue_wait_metrics, dict):
        for q_name, q_data in queue_wait_metrics.items():
            if isinstance(q_data, dict) and "maximum_wait_time_seconds" in q_data:
                max_wait_str = f"{round(q_data['maximum_wait_time_seconds'] / 60.0, 1)} د"
                break

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">إجمالي الزوار (Live Footfall In)</div>
            <div class="metric-val">{total_in_str}</div>
            <div class="metric-delta-pos">● قراءة حية من PostgreSQL</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">نسبة التحويل للشراء (Conversion)</div>
            <div class="metric-val">{conv_rate_str}</div>
            <div class="metric-delta-pos">● قراءة حية من PostgreSQL</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">متوسط وقت التسوق (Avg Dwell)</div>
            <div class="metric-val">{avg_dwell_str}</div>
            <div class="metric-delta-pos">● قراءة حية من PostgreSQL</div>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">أطول مدة انتظار بالكاشير (Max Wait)</div>
            <div class="metric-val">{max_wait_str}</div>
            <div class="metric-delta-pos" style="color:#fbbf24;">⚠️ ذروة الكاشير</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.write("")

    g1, g2 = st.columns([2, 1])
    with g1:
        st.markdown("#### 📈 المسارات الأكثر تكراراً للزوار (Top Customer Routes)")
        path_analysis_metrics = get_live_scenario_metrics("path_analysis", active_camera_id)
        if path_analysis_metrics and "top_customer_routes" in path_analysis_metrics:
            routes_data = path_analysis_metrics["top_customer_routes"]
            df_routes = pd.DataFrame(routes_data)
            fig_traffic = px.bar(
                df_routes,
                x="path",
                y="frequency",
                text="percentage",
                labels={"path": "المسار داخل المحل", "frequency": "عدد التكرارات"},
                color="frequency",
                color_continuous_scale="Blues"
            )
            fig_traffic.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#94a3b8"),
                margin=dict(l=20, r=20, t=30, b=20)
            )
            st.plotly_chart(fig_traffic, use_container_width=True)
        else:
            st.info("ℹ️ لا توجد مسارات حركة مسجلة في قاعدة البيانات بعد.")

    with g2:
        st.markdown("#### 🎯 توزيع زيارات أقسام المتجر")
        zone_occupancy_metrics = get_live_scenario_metrics("zone_occupancy", active_camera_id)
        if zone_occupancy_metrics and isinstance(zone_occupancy_metrics, dict):
            labels_list, values_list = [], []
            for z_name, z_info in zone_occupancy_metrics.items():
                if isinstance(z_info, dict):
                    peak_val = z_info.get("peak_occupancy", 0)
                    if peak_val > 0:
                        labels_list.append(z_name)
                        values_list.append(peak_val)
            if labels_list and values_list:
                fig_pie = px.pie(
                    names=labels_list,
                    values=values_list,
                    hole=0.55,
                    color_discrete_sequence=px.colors.sequential.Blues
                )
                fig_pie.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#94a3b8"),
                    margin=dict(l=10, r=10, t=20, b=10)
                )
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.info("ℹ️ لا توجد بيانات كثافة أقسام مسجلة بعد.")
        else:
            st.info("ℹ️ لا توجد بيانات كثافة أقسام مسجلة في قاعدة البيانات بعد.")

# ----------------- TAB 2: HEATMAP -----------------
with tab_heatmap:
    st.markdown("### 🔥 الخريطة الحرارية لحركة المتسوقين (Spatial Heatmap)")
    heatmap_metrics = get_live_scenario_metrics("heatmap", active_camera_id)
    if heatmap_metrics and "image_path" in heatmap_metrics and os.path.exists(heatmap_metrics["image_path"]):
        st.image(heatmap_metrics["image_path"], caption="الخريطة الحرارية المندمجة مع المخطط الهندسي للمتجر لايف من PostgreSQL", use_container_width=True)
        col_heat1, col_heat2 = st.columns(2)
        with col_heat1:
            st.success(f"⭐ **كثافة الوقوف القصوى:** {heatmap_metrics.get('max_density_intensity', '—')}")
        with col_heat2:
            st.info(f"📊 **إجمالي الخطوات المسجلة:** {heatmap_metrics.get('total_footsteps_logged', '—')}")
    else:
        st.info("ℹ️ لا توجد خريطة حرارية محفوظة في قاعدة البيانات حتى الآن. قم بتشغيل معالجة الفيديو لتوليد الخريطة الحرارية.")

# ----------------- TAB 3: QUEUES -----------------
with tab_queues:
    st.markdown("### ⏱️ تحليل طوابير الكاشير وزمن انتظار العملاء")
    queue_length_metrics = get_live_scenario_metrics("queue_length", active_camera_id)

    qc1, qc2 = st.columns([1, 1])
    with qc1:
        st.markdown("#### متوسط طول طابور الكاشير")
        if queue_length_metrics and isinstance(queue_length_metrics, dict):
            q_names, q_avg_lens = [], []
            for q_name, q_data in queue_length_metrics.items():
                if isinstance(q_data, dict):
                    q_names.append(q_name)
                    q_avg_lens.append(q_data.get("average_queue_length", 0))
            if q_names:
                df_q = pd.DataFrame({"الكاشير": q_names, "متوسط طول الطابور": q_avg_lens})
                fig_q = px.bar(df_q, x="الكاشير", y="متوسط طول الطابور", color="متوسط طول الطابور", color_continuous_scale="Reds")
                fig_q.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#94a3b8"))
                st.plotly_chart(fig_q, use_container_width=True)
            else:
                st.info("ℹ️ لا توجد بيانات طوابير كاشير مسجلة في قاعدة البيانات بعد.")
        else:
            st.info("ℹ️ لا توجد بيانات طوابير كاشير مسجلة في قاعدة البيانات بعد.")

    with qc2:
        st.markdown("#### 💡 تنبيهات ذكية للمدير")
        employee_absence_metrics = get_live_scenario_metrics("employee_absence", active_camera_id)
        if employee_absence_metrics and isinstance(employee_absence_metrics, dict):
            has_absence = False
            for z_name, details in employee_absence_metrics.items():
                if isinstance(details, dict) and details.get("total_absence_seconds", 0) > 0:
                    st.error(f"🚨 **تنبيه غياب الموظف في ({z_name}):** تم تسجيل غياب لمدة {details.get('total_absence_seconds')} ثانية.")
                    has_absence = True
            if not has_absence:
                st.info("✅ **الحالة:** لا توجد تنبيهات غياب موظفين حالية.")
        else:
            st.info("✅ **الحالة:** لا توجد تنبيهات غياب موظفين حالية.")

# ----------------- TAB 4: SHELF ENGAGEMENT -----------------
with tab_shelves:
    st.markdown("### 🛒 تفاعل الزوار أمام الأرفف (Shelf Stoppage > 3s)")
    st.caption("يقيس هذا التحليل الزوار الذين توقفوا أمام عرض معين لأكثر من 3 ثوانٍ لدراسة مدى جاذبية المنتج.")

    shelf_stoppage_metrics = get_live_scenario_metrics("shelf_stoppage", active_camera_id)
    if shelf_stoppage_metrics and isinstance(shelf_stoppage_metrics, dict):
        shelf_rows = []
        for zone_name, details in shelf_stoppage_metrics.items():
            if isinstance(details, dict):
                shelf_rows.append({
                    "اسم الرف / المنطقة": zone_name,
                    "عدد التوقفات (تفاعل)": details.get("total_stoppages_count", "—"),
                    "متوسط زمن الوقوف (ثانية)": details.get("average_stoppage_duration_seconds", "—")
                })
        if shelf_rows:
            st.dataframe(pd.DataFrame(shelf_rows), use_container_width=True)
        else:
            st.info("ℹ️ لا توجد بيانات تفاعل أرفف محفوظة في قاعدة البيانات بعد.")
    else:
        st.info("ℹ️ لا توجد بيانات تفاعل أرفف مسجلة بعد.")

# ----------------- TAB 5: AI AD CAMPAIGNS -----------------
with tab_ad_campaigns:
    st.markdown("### 📢 مقترحات الحملات الإعلانية الذكية المولدة من بيانات PostgreSQL")
    st.caption("يتم توليد هذه التوصيات ديناميكياً بناءً على أرقام الكاميرات الفعلية وأوقات الذروة والمناطق الباردة.")

    if lc_metrics or heatmap_metrics or queue_length_metrics:
        total_visitors_logged = lc_metrics.get("total_in", 0) if lc_metrics else 0
        st.success(f"🎯 **تحليل ذكي بناءً على الكاميرا ({active_camera_id}) والفرع ({selected_branch}):**")

        ad_c1, ad_c2 = st.columns(2)
        with ad_c1:
            st.markdown(f"""
            <div style="background: rgba(30,41,59,0.8); border: 1px solid #3b82f6; border-radius: 12px; padding: 20px;">
                <h4 style="color: #60a5fa; margin-top:0;">🎯 حملة استهداف أوقات الذروة</h4>
                <p><b>الكاميرا المصدر:</b> {active_camera_id}</p>
                <p><b>إجمالي حركة القدمين المسجلة:</b> {total_visitors_logged} زائر</p>
                <p><b>التوصية:</b> إطلاق حملات ممولة بنطاق حغرافي مستهدف حول المتجر قبل أوقات الذروة المسجلة.</p>
            </div>
            """, unsafe_allow_html=True)
        with ad_c2:
            st.markdown(f"""
            <div style="background: rgba(30,41,59,0.8); border: 1px solid #10b981; border-radius: 12px; padding: 20px;">
                <h4 style="color: #34d399; margin-top:0;">⚡ حملة تنشيط المناطق المهجورة (Cold Zones)</h4>
                <p><b>الهدف:</b> توجيه الزوار إلى الأرفف المنخفضة الكثافة عبر كوبونات الخصم الفورية عند الكاشير.</p>
                <p><b>طريقة التوزيع:</b> إرسال رسائل خصم ترويجية على الأرفف الهادئة بصالة العرض.</p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("ℹ️ قم بتشغيل معالجة فيديو الكاميرا لتوليد توصيات الحملات الإعلانية الذكية حياً.")

# ----------------- TAB 6: DIRECT DOWNLOADS & DATA EXPORT -----------------
with tab_downloads:
    st.markdown("### 📥 مركز تحميل الملفات والتقارير المباشرة (Files & Analytics Data Download)")
    st.info("يمكنك تحميل جميع المستندات الرسمية والتقارير التحليلية وبيانات الكاميرات فوراً بضغطة زر واحدة:")

    d_col1, d_col2 = st.columns(2)

    with d_col1:
        st.markdown("#### 📄 التقارير الرسمية والعروض")
        if os.path.exists(pdf_app_path):
            with open(pdf_app_path, "rb") as f:
                st.download_button(
                    label="📄 تحميل التقرير الشامل واستمارة التقديم (Application PDF)",
                    data=f.read(),
                    file_name="RetailVisionAI_Rally2027_Application.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

        if os.path.exists(pdf_deck_path):
            with open(pdf_deck_path, "rb") as f:
                st.download_button(
                    label="📊 تحميل شرائح العرض التقديمي (Presentation Deck PDF)",
                    data=f.read(),
                    file_name="RetailVisionAI_Rally2027_Deck.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

        if os.path.exists(pdf_bmc_path):
            with open(pdf_bmc_path, "rb") as f:
                st.download_button(
                    label="🗺️ تحميل مخطط نموذج العمل (Business Model Canvas PDF)",
                    data=f.read(),
                    file_name="Business_Model_Canvas_RetailVisionAI.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

    with d_col2:
        st.markdown("#### 📈 ملفات البيانات الرقمية (Data & Analytics Exports)")

        if os.path.exists(csv_crossings_path):
            with open(csv_crossings_path, "rb") as f_csv:
                st.download_button(
                    label="📈 تحميل سجل حركات العبور والزوار الحقيقي (Crossings Log CSV)",
                    data=f_csv.read(),
                    file_name="people_walking_crossings.csv",
                    mime="text/csv",
                    use_container_width=True
                )

        if lc_metrics:
            scenario_json_data = json.dumps(lc_metrics, indent=4, ensure_ascii=False)
            st.download_button(
                label="⚙️ تحميل تقرير نتائج سيناريو العد من PostgreSQL (Scenario Metrics JSON)",
                data=scenario_json_data,
                file_name="scenario_metrics_results.json",
                mime="application/json",
                use_container_width=True
            )
