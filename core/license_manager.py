import os
import json
from datetime import datetime

LICENSE_FILE_PATH = "config/license.json"

def get_default_license():
    return {
        "client_name": "العميل التجريبي",
        "store_id": "STORE-001",
        "expiry_date": "2026-12-31",
        "is_active": True,
        "max_cameras": 4,
        "features": ["people_counter", "heatmap", "queue_wait_time"]
    }

def save_license(license_data):
    os.makedirs(os.path.dirname(LICENSE_FILE_PATH), exist_ok=True)
    with open(LICENSE_FILE_PATH, 'w', encoding='utf-8') as f:
        json.dump(license_data, f, ensure_ascii=False, indent=4)

def load_license():
    if not os.path.exists(LICENSE_FILE_PATH):
        default = get_default_license()
        save_license(default)
        return default
    try:
        with open(LICENSE_FILE_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return get_default_license()

def verify_license():
    """
    Checks if the license is active and not expired.
    Returns (is_valid: bool, message: str)
    """
    lic = load_license()

    if not lic.get("is_active", True):
        return False, "⚠️ تم إيقاف تشغيل النظام من قبل المزود (عطل مؤقت بسبب الاشتراك أو عدم السداد). يرجى التواصل مع الدعم الفني."

    expiry_str = lic.get("expiry_date", "2099-12-31")
    try:
        expiry_date = datetime.strptime(expiry_str, "%Y-%m-%d")
        if datetime.now() > expiry_date:
            return False, f"⚠️ انتهت صلاحية ترخيص النظام بتاريخ ({expiry_str}). يرجى تجديد الاشتراك لاستمرار التشغيل."
    except ValueError:
        pass

    return True, "الترخيص ساري ومفعل."

if __name__ == "__main__":
    valid, msg = verify_license()
    print(f"License Status: {valid} — {msg}")
