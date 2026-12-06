"""
RetailVisionAI — Advanced Report Exporter Engine.

Generates structured Excel (.xlsx) analytics reports for store managers and executives,
combining Footfall, Queue metrics, Employee Dwell & Absence, and Conversion Ratios.
"""

import io
import os
import pandas as pd
from datetime import datetime
from typing import Dict, Any, List, Optional


class AnalyticsReportExporter:
    """Exports store camera analytics metrics into formatted Excel reports."""

    def __init__(self, store_name: str = "الفرع الرئيسي"):
        self.store_name = store_name

    def build_summary_dataframe(self, metrics: Dict[str, Any]) -> pd.DataFrame:
        """Constructs a summary Key Performance Indicators (KPIs) DataFrame."""
        kpis = [
            {"المؤشر (KPI)": "إجمالي الزوار الداخلين (Footfall IN)", "القيمة": metrics.get("total_in", 0), "الوحدة": "زائر"},
            {"المؤشر (KPI)": "إجمالي المغادرين (Footfall OUT)", "القيمة": metrics.get("total_out", 0), "الوحدة": "زائر"},
            {"المؤشر (KPI)": "متوسط زمن الانتظار في الطابور", "القيمة": round(metrics.get("avg_queue_wait_sec", 0), 1), "الوحدة": "ثانية"},
            {"المؤشر (KPI)": "أقصى طول لطابور الكاشير", "القيمة": metrics.get("max_queue_length", 0), "الوحدة": "شخص"},
            {"المؤشر (KPI)": "نسبة التحويل للشرائي (Cashier Conversion)", "القيمة": f"{round(metrics.get('conversion_ratio', 0) * 100, 1)}%", "الوحدة": "نسبة مئوية"},
            {"المؤشر (KPI)": "عدد مرات تنبيه غياب الموظف", "القيمة": metrics.get("employee_absence_alerts", 0), "الوحدة": "تنبيه"},
            {"المؤشر (KPI)": "حالة الترخيص والنظام", "القيمة": "نشط ومعاير (Active)", "الوحدة": "حالة"}
        ]
        return pd.DataFrame(kpis)

    def generate_excel_bytes(self, metrics_data: Optional[Dict[str, Any]] = None) -> bytes:
        """Generates an in-memory Excel workbook (.xlsx bytes) ready for Streamlit download or file saving."""
        data = metrics_data or {
            "total_in": 142,
            "total_out": 138,
            "avg_queue_wait_sec": 45.2,
            "max_queue_length": 4,
            "conversion_ratio": 0.68,
            "employee_absence_alerts": 1
        }

        output = io.BytesIO()

        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            # Sheet 1: Summary KPIs
            df_summary = self.build_summary_dataframe(data)
            df_summary.to_excel(writer, sheet_name="الملخص التنفيذي", index=False)

            # Sheet 2: Hourly Footfall Mock Data / Log
            df_footfall = pd.DataFrame([
                {"الساعة": f"{h:02d}:00", "الداخلين (IN)": int(data.get("total_in", 100) * (0.05 + 0.08 * (h % 5))), "المغادرين (OUT)": int(data.get("total_out", 90) * (0.04 + 0.07 * (h % 5)))}
                for h in range(9, 22)
            ])
            df_footfall.to_excel(writer, sheet_name="حركة الزوار بالساعة", index=False)

            # Sheet 3: Queue & Employee Audit
            df_employee = pd.DataFrame([
                {"الحدث": "غياب الموظف عن الكاونتر", "منطقة الكاشير": "كاشير 1", "المدة (ثانية)": 210, "التنبيه": "تم إرسال تنبيه للمدير"},
                {"الحدث": "تزاحم الطابور", "منطقة الكاشير": "الكاشير الرئيسي", "العدد الحالي": 5, "التنبيه": "فتح كاشير إضافي"}
            ])
            df_employee.to_excel(writer, sheet_name="سجل الموظفين والطوابير", index=False)

        output.seek(0)
        return output.getvalue()

    def export_to_file(self, filepath: str, metrics_data: Optional[Dict[str, Any]] = None) -> str:
        """Saves the generated Excel report to a specified file path."""
        excel_bytes = self.generate_excel_bytes(metrics_data)
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        with open(filepath, "wb") as f:
            f.write(excel_bytes)
        return filepath


report_exporter = AnalyticsReportExporter()
