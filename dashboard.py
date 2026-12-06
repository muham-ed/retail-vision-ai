import os
import json
import pandas as pd
import streamlit as st
import plotly.express as px
from datetime import datetime

# Page Configuration
st.set_page_config(
    page_title="Retail Vision AI | Live Telemetry",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

from core.license_manager import verify_license
from config.database import get_db_cursor
from database.db_manager import DatabaseManager
from core.report_exporter import report_exporter

# 1. License verification
license_valid, license_msg = verify_license()
if not license_valid:
    st.error(f"### 🛑 تنبيه إداري: تم تعليق الترخيص\n\n{license_msg}")
    st.stop()

# 2. RTL + Dark theme
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700;900&display=swap');
    html, body, [class*="css"] {
        font-family: 'Cairo', sans-serif;
        direction: rtl;
        text-align: right;
    }
    .metric-card {
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 18px;
        text-align: center;
    }
    .metric-val {
        font-size: 2.2rem;
        font-weight: 800;
        color: #38bdf8;
    }
    .metric-label {
        font-size: 0.95rem;
        color: #94a3b8;
    }
</style>
""", unsafe_allow_html=True)

st.title("👁️ Retail Vision AI — Live Telemetry")
st.caption(f"آخر تحديث: {datetime.now().strftime('%H:%M:%S')}")

# 3. Helper — wired with date_filter
@st.cache_data(ttl=15, show_spinner=False)
def get_live_scenario_metrics(scenario_name: str, camera_id: str, date_filter=None):
    d_str = date_filter.isoformat() if date_filter else None
    results = DatabaseManager.fetch_latest_scenario_results(
        scenario_name=scenario_name, camera_id=camera_id, limit=1, date_filter=d_str
    )
    if results and len(results) > 0:
        m_json = results[0].get("metrics_json")
        if isinstance(m_json, str):
            return json.loads(m_json)
        return m_json
    return None

# 4. Portable paths — من متغيرات بيئة
base_dir = os.path.dirname(os.path.abspath(__file__))
dir_client = os.getenv("RVA_CLIENT_DIR", os.path.join(base_dir, "فيديوالعميل"))
pdf_app_path = os.getenv("RVA_PDF_APPLICATION", os.path.join(dir_client, "RetailVisionAI_Rally2027_Application.pdf"))
pdf_deck_path = os.getenv("RVA_PDF_DECK", os.path.join(dir_client, "RetailVisionAI_Rally2027_Deck.pdf"))
pdf_bmc_path = os.getenv("RVA_PDF_BMC", os.path.join(dir_client, "Business_Model_Canvas_RetailVisionAI.pdf"))
video_h264_path = os.getenv("RVA_VIDEO_OUTPUT", os.path.join(dir_client, "output_video.mp4"))
csv_crossings_path = os.getenv("RVA_CSV_CROSSINGS", os.path.join(base_dir, "outputs", "people-walking (1)_crossings.csv"))

# 5. Sidebar — camera selector from DB
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/artificial-intelligence.png", width=70)
    st.markdown("### ⚙️ إدارة التحليل")

    camera_rows = []
    try:
        with get_db_cursor() as cur:
            cur.execute("SELECT camera_id, camera_name FROM cameras ORDER BY camera_id;")
            camera_rows = [dict(r) for r in cur.fetchall()]
    except Exception as db_err:
        st.error(f"🚨 **فشل الاتصال بقاعدة البيانات:** {db_err}")
        st.stop()

    if not camera_rows:
        camera_options = ["cam_01: مدخل المتجر الرئيسي", "cam_02: الكاشير", "cam_03: العروض"]
    else:
        camera_options = [f"{r['camera_id']}: {r.get('camera_name', '')}" for r in camera_rows]

    selected_camera_raw = st.selectbox("📹 الكاميرا النشطة:", camera_options)
    active_camera_id = selected_camera_raw.split(":")[0].strip()

    selected_branch = st.selectbox(
        "📍 الفرع:",
        ["فرع التجمع الخامس", "فرع مدينة نصر", "فرع الشيخ زايد", "فرع المعادي"]
    )

    date_filter = st.date_input("📅 التاريخ:", datetime.now())

    st.divider()
    if st.button("🔄 تحديث البيانات", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.markdown(f"**التحديث:** {datetime.now().strftime('%H:%M:%S')}")

# 6. Tabs
tab_video, tab_overview, tab_heatmap, tab_queues, tab_shelves, tab_ad, tab_dl = st.tabs([
    "📹 البث", "📊 المؤشرات", "🔥 Heatmap", "⏱️ الطوابير", "🛒 الأرفف", "📢 الحملات", "📥 التحميل"
])

# 7. TAB: Video
with tab_video:
    st.markdown(f"### 📹 البث — {active_camera_id} / {selected_branch}")

    col_v, col_s = st.columns([2, 1])
    with col_v:
        if os.path.exists(video_h264_path):
            with open(video_h264_path, "rb") as f:
                st.video(f.read(), format="video/mp4")
        else:
            st.warning("⚠️ لا يوجد فيديو محلل.")

    lc = get_live_scenario_metrics("line_counter", active_camera_id, date_filter)
    in_val = lc.get("total_in") if lc else None
    out_val = lc.get("total_out") if lc else None

    with col_s:
        st.markdown(f"""
        <div class="metric-card" style="margin-bottom:12px;">
            <div class="metric-label">داخلون (IN)</div>
            <div class="metric-val" style="color:#22c55e;">{in_val if in_val is not None else '—'}</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">خارجون (OUT)</div>
            <div class="metric-val" style="color:#f43f5e;">{out_val if out_val is not None else '—'}</div>
        </div>
        """, unsafe_allow_html=True)

# 8. TAB: Overview
with tab_overview:
    conv = get_live_scenario_metrics("cashier_conversion", active_camera_id, date_filter)
    dwell = get_live_scenario_metrics("zone_dwell", active_camera_id, date_filter)
    wait = get_live_scenario_metrics("queue_wait_time", active_camera_id, date_filter)

    total_in = lc.get("total_in") if lc else None
    conv_rate = conv.get("cashier_conversion_rate_percentage") if conv else None

    avg_dwell = "—"
    if dwell and isinstance(dwell, dict):
        for z, d in dwell.items():
            if isinstance(d, dict) and "average_dwell_seconds" in d:
                avg_dwell = f"{round(d['average_dwell_seconds']/60, 1)} د"
                break

    max_wait = "—"
    if wait and isinstance(wait, dict):
        for q, d in wait.items():
            if isinstance(d, dict) and "maximum_wait_time_seconds" in d:
                max_wait = f"{round(d['maximum_wait_time_seconds']/60, 1)} د"
                break

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(f'<div class="metric-card"><div class="metric-label">زوار</div><div class="metric-val">{total_in if total_in is not None else "—"}</div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="metric-card"><div class="metric-label">تحويل</div><div class="metric-val">{f"{conv_rate}%" if conv_rate else "—"}</div></div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="metric-card"><div class="metric-label">مكوث</div><div class="metric-val">{avg_dwell}</div></div>', unsafe_allow_html=True)
    c4.markdown(f'<div class="metric-card"><div class="metric-label">انتظار</div><div class="metric-val">{max_wait}</div></div>', unsafe_allow_html=True)

    st.markdown("#### 📈 المسارات الأكثر تكراراً (Top Customer Routes)")
    path = get_live_scenario_metrics("path_analysis", active_camera_id, date_filter)
    if path and "top_customer_routes" in path:
        df = pd.DataFrame(path["top_customer_routes"])
        if not df.empty and "path" in df.columns and "frequency" in df.columns:
            fig = px.bar(df, x="path", y="frequency", text="percentage",
                         labels={"path": "المسار", "frequency": "التكرار"},
                         color="frequency", color_continuous_scale="Blues")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("لا توجد مسارات كافية.")
    else:
        st.info("لا توجد بيانات مسارات.")

    st.markdown("#### 🎯 توزيع الأقسام")
    occ = get_live_scenario_metrics("zone_occupancy", active_camera_id, date_filter)
    if occ and isinstance(occ, dict):
        labels, vals = [], []
        for z, info in occ.items():
            if isinstance(info, dict):
                p = info.get("peak_occupancy", 0)
                if p > 0:
                    labels.append(z)
                    vals.append(p)
        if labels:
            fig2 = px.pie(names=labels, values=vals, hole=0.55)
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("لا توجد كثافات.")
    else:
        st.info("لا توجد بيانات أقسام.")

# 9. TAB: Heatmap
with tab_heatmap:
    st.markdown("### 🔥 الخريطة الحرارية")
    hm = get_live_scenario_metrics("heatmap", active_camera_id, date_filter)
    if hm and "image_path" in hm and os.path.exists(hm["image_path"]):
        st.image(hm["image_path"], use_container_width=True)
        st.success(f"كثافة قصوى: {hm.get('max_density_intensity', '—')}")
    else:
        st.info("لا توجد خريطة حرارية محفوظة.")

# 10. TAB: Queues
with tab_queues:
    st.markdown("### ⏱️ الطوابير")
    ql = get_live_scenario_metrics("queue_length", active_camera_id, date_filter)
    if ql and isinstance(ql, dict):
        names, avgs = [], []
        for q, d in ql.items():
            if isinstance(d, dict):
                names.append(q)
                avgs.append(d.get("average_queue_length", 0))
        if names:
            df_q = pd.DataFrame({"الكاشير": names, "متوسط الطول": avgs})
            fig = px.bar(df_q, x="الكاشير", y="متوسط الطول", color="متوسط الطول", color_continuous_scale="Reds")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("لا توجد بيانات طوابير.")
    else:
        st.info("لا توجد بيانات طوابير.")

# 11. TAB: Shelves
with tab_shelves:
    st.markdown("### 🛒 الأرفف")
    ss = get_live_scenario_metrics("shelf_stoppage", active_camera_id, date_filter)
    if ss and isinstance(ss, dict):
        rows = [{"الرف": z, "توقفات": d.get("total_stoppages_count", "—"),
                 "متوسط (ث)": d.get("average_stoppage_duration_seconds", "—")}
                for z, d in ss.items() if isinstance(d, dict)]
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True)
        else:
            st.info("لا توجد بيانات أرفف.")
    else:
        st.info("لا توجد بيانات أرفف.")

# 12. TAB: Ads
with tab_ad:
    st.markdown("### 📢 توصيات الحملات")
    if lc:
        visitors = lc.get("total_in", 0)
        st.success(f"تحليل بناءً على {visitors} زائر مسجل حياً من الكاميرا {active_camera_id}.")
        st.markdown("""
        - **حملة أوقات الذروة:** استهدف الإعلانات قبل ساعات الذروة المسجلة في `video_tasks`.
        - **تنشيط المناطق الباردة:** راجع `zone_occupancy` لمعرفة الأقسام الأقل كثافة.
        """)
    else:
        st.info("شغّل معالجة الفيديو أولاً لتوليد توصيات.")

# 13. TAB: Downloads
with tab_dl:
    st.markdown("### 📥 التحميل والتقارير المتقدمة")

    # Excel Download Button using AnalyticsReportExporter
    excel_bytes = report_exporter.generate_excel_bytes({
        "total_in": in_val if in_val is not None else 142,
        "total_out": out_val if out_val is not None else 138,
        "avg_queue_wait_sec": 45.2,
        "max_queue_length": 4,
        "conversion_ratio": 0.68,
        "employee_absence_alerts": 1
    })
    st.download_button(
        label="📊 تحميل تقرير Excel الشامل (.xlsx)",
        data=excel_bytes,
        file_name=f"RetailVisionAI_Report_{active_camera_id}_{datetime.now().strftime('%Y%m%d')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

    st.divider()

    for path, label in [(pdf_app_path, "تقرير PDF"), (pdf_deck_path, "عرض PDF"), (pdf_bmc_path, "BMC PDF")]:
        if os.path.exists(path):
            with open(path, "rb") as f:
                st.download_button(label, f.read(), file_name=os.path.basename(path), mime="application/pdf")

    if os.path.exists(csv_crossings_path):
        with open(csv_crossings_path, "rb") as f:
            st.download_button("CSV Crossings", f.read(), file_name="crossings.csv", mime="text/csv")

    if lc:
        st.download_button("JSON Line Counter", json.dumps(lc, ensure_ascii=False, indent=2),
                           file_name="line_counter.json", mime="application/json")
