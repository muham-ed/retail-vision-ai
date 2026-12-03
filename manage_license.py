import sys
from core.license_manager import load_license, save_license, verify_license

def print_help():
    print("=== RetailVisionAI License Manager (Kill Switch) ===")
    print("Usage:")
    print("  python manage_license.py status          -> Check current license status")
    print("  python manage_license.py disable         -> Remote Kill-Switch: Deactivate client system")
    print("  python manage_license.py enable          -> Activate client system")
    print("  python manage_license.py expiry YYYY-MM-DD -> Set new expiration date")

def main():
    if len(sys.argv) < 2:
        print_help()
        return

    command = sys.argv[1].lower()
    lic = load_license()

    if command == "status":
        valid, msg = verify_license()
        print(f"Client: {lic.get('client_name')}")
        print(f"Store ID: {lic.get('store_id')}")
        print(f"Active: {lic.get('is_active')}")
        print(f"Expiry Date: {lic.get('expiry_date')}")
        print(f"Verification: {msg}")

    elif command == "disable":
        lic["is_active"] = False
        save_license(lic)
        print("🔴 [SUCCESS] Remote Kill-Switch Triggered: System disabled on client machine.")

    elif command == "enable":
        lic["is_active"] = True
        save_license(lic)
        print("🟢 [SUCCESS] License Enabled: System is now active for the client.")

    elif command == "expiry":
        if len(sys.argv) < 3:
            print("Error: Please provide expiry date in YYYY-MM-DD format.")
            return
        new_date = sys.argv[2]
        lic["expiry_date"] = new_date
        save_license(lic)
        print(f"📅 [SUCCESS] Expiry date updated to: {new_date}")

    else:
        print_help()

if __name__ == "__main__":
    main()
