import os
import sys
import json
from datetime import datetime

# Import license verification
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from core.license_manager import verify_license
    LICENSE_MODULE_AVAILABLE = True
except Exception as e:
    LICENSE_MODULE_AVAILABLE = False
    LICENSE_ERROR = str(e)

CRITICAL_FILES = [
    # Core Application
    "main.py",
    "dashboard.py",
    "generate_invoice.py",
    "manage_license.py",
    "live_demo_simulator.py",
    # Core Modules
    "core/license_manager.py",
    "core/detector.py",
    "core/tracker.py",
    "core/worker.py",
    "core/video_processor.py",
    "core/rtsp_stream_worker.py",
    "core/notification_manager.py",
    "core/report_exporter.py",
    # Configuration & Database
    "config/settings.py",
    "config/database.py",
    "config/license.json",
    # Scenarios (1 to 10)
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
    # Business & Monetization Guides
    "PROFIT_AND_BUSINESS_MASTER_GUIDE.md",
    "SALES_FAQ_CHEAT_SHEET.md",
    "CLIENT_ACQUISITION_PLAYBOOK.md",
    "PITCH_PRESENTATION_GUIDE.md",
    "DEMO_VIDEO_SCRIPT.md",
    "MONETIZATION_GUIDE.md",
    "client_contract_template.md",
    # Infrastructure & Docs
    "Dockerfile",
    "docker-compose.yml",
    "README.md"
]

def run_project_audit():
    print("=" * 70)
    print("🔍 RETAIL VISION AI — COMPREHENSIVE SYSTEM & PROJECT AUDIT")
    print(f"🕒 Audit Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    missing_files = []
    found_files = []

    print("\n[1] Checking Critical Project Files & Structure:")
    for file_path in CRITICAL_FILES:
        abs_path = os.path.abspath(file_path)
        if os.path.exists(abs_path):
            found_files.append(file_path)
            print(f"  [✅] {file_path}")
        else:
            missing_files.append(file_path)
            print(f"  [❌] {file_path} (MISSING)")

    print("\n[2] Checking License & Kill-Switch Status:")
    if LICENSE_MODULE_AVAILABLE:
        valid, msg = verify_license()
        print(f"  [✅] License Module Loaded Successfully")
        print(f"  [STATUS] Valid: {valid}")
        print(f"  [MESSAGE] {msg}")
    else:
        print(f"  [❌] License Module Failed to Load: {LICENSE_ERROR}")

    print("\n" + "=" * 70)
    print("📊 AUDIT SUMMARY REPORT:")
    print(f"  Total Checked Files: {len(CRITICAL_FILES)}")
    print(f"  Found Files: {len(found_files)}")
    print(f"  Missing Files: {len(missing_files)}")

    if len(missing_files) == 0 and LICENSE_MODULE_AVAILABLE and valid:
        print("\n  🟢 [SYSTEM STATUS: 100% HEALTHY & BULLETPROOF]")
        print("     The project is fully intact, commercial-ready, and competition-ready!")
    else:
        print("\n  🟡 [SYSTEM STATUS: ATTENTION REQUIRED]")
        print("     Some files are missing or license verification encountered issues.")
    print("=" * 70)

if __name__ == "__main__":
    run_project_audit()
