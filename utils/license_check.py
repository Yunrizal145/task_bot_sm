"""
License check and validation module
Validates machine ID and license activation
"""
import os
import json
import hashlib
import platform
from datetime import datetime

LICENSE_FILE = "license.key"


def get_machine_id():
    """Generate unique machine ID berdasarkan hardware info Windows/Linux"""
    try:
        s = platform.node() + platform.processor() + platform.system()
        return hashlib.sha256(s.encode()).hexdigest()[:16].upper()
    except Exception:
        return "UNKNOWN-MACHINE"


def verify_license():
    """Verifikasi apakah lisensi valid dan aktif"""
    if not os.path.exists(LICENSE_FILE):
        return False, "Lisensi belum terdaftar."
    
    try:
        with open(LICENSE_FILE, "r") as f:
            data = json.load(f)
            if data.get("machine_id") == get_machine_id() and data.get("active"):
                return True, f"Lisensi Aktif | Key: {data.get('key', 'N/A')}"
    except Exception as e:
        return False, f"Error validasi lisensi: {str(e)}"
    
    return False, "Lisensi tidak valid atau tidak cocok dengan perangkat ini."


def activate_license(key: str):
    """Aktivasi lisensi baru"""
    machine_id = get_machine_id()
    
    # Validasi format key
    if key == "demo" or key.startswith("PRSOCIAL-"):
        data = {
            "machine_id": machine_id,
            "key": key if key.startswith("PRSOCIAL-") else "PRSOCIAL-DEMO-FREE",
            "active": True,
            "activated_at": datetime.now().isoformat()
        }
        try:
            with open(LICENSE_FILE, "w") as f:
                json.dump(data, f, indent=4)
            return True, "Aktivasi berhasil! Selamat datang di Task Bot SM."
        except Exception as e:
            return False, f"Error saat aktivasi: {str(e)}"
    
    return False, "Key lisensi tidak valid. Format: PRSOCIAL-XXXXX atau 'demo'."


def get_license_info():
    """Ambil informasi lisensi saat ini"""
    is_valid, msg = verify_license()
    machine_id = get_machine_id()
    
    return {
        "valid": is_valid,
        "message": msg,
        "machine_id": machine_id,
        "has_license_file": os.path.exists(LICENSE_FILE)
    }
