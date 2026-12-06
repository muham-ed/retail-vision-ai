"""
Unit tests for NotificationManager and AnalyticsReportExporter.
"""

import os
import pytest
from core.notification_manager import NotificationManager
from core.report_exporter import AnalyticsReportExporter


def test_notification_manager_dry_run():
    mgr = NotificationManager(dry_run=True)
    res_tg = mgr.send_telegram_alert("Test Alert", token="123456", chat_id="987654")
    assert res_tg is True

    res_wh = mgr.send_webhook_alert({"event": "test"}, url="http://example.com/webhook")
    assert res_wh is True

    res_event = mgr.trigger_event_alert("employee_absence", {"camera_id": "cam_01", "message": "الموظف غائب"})
    assert res_event["telegram"] is True
    assert res_event["webhook"] is True


def test_excel_report_exporter():
    exporter = AnalyticsReportExporter(store_name="فرع تجريبي")
    metrics = {
        "total_in": 250,
        "total_out": 240,
        "avg_queue_wait_sec": 32.5,
        "max_queue_length": 3,
        "conversion_ratio": 0.75,
        "employee_absence_alerts": 0
    }

    excel_bytes = exporter.generate_excel_bytes(metrics)
    assert len(excel_bytes) > 0
    assert isinstance(excel_bytes, bytes)

    # Test file export
    test_out_path = "outputs/test_report.xlsx"
    res_path = exporter.export_to_file(test_out_path, metrics)
    assert os.path.exists(res_path)
    if os.path.exists(res_path):
        os.remove(res_path)
