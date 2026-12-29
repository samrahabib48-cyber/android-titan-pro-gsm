"""
Android Titan Pro Suite - USB Hardware & Driver Doctor
Detects USB Vendor & Product IDs (VID/PID), diagnoses driver binding issues,
and provides precise driver remediation advice for technicians.
"""

import subprocess
import shutil
import re
from typing import Dict, List, Optional, Any


class DriverDoctor:
    HARDWARE_ID_MAP = {
        # Google / Generic Android
        ("18d1", "4ee7"): {"vendor": "Google", "name": "Android ADB Interface", "mode": "ADB Normal", "status": "Ready"},
        ("18d1", "4ee2"): {"vendor": "Google", "name": "Android MTP + ADB", "mode": "ADB Composite", "status": "Ready"},
        ("18d1", "d00d"): {"vendor": "Google", "name": "Android Fastboot Device", "mode": "Fastboot / Bootloader", "status": "Ready"},

        # Qualcomm
        ("05c6", "9008"): {"vendor": "Qualcomm", "name": "HS-USB QDLoader 9008", "mode": "EDL (Emergency Download)", "status": "EDL Mode Active"},
        ("05c6", "9006"): {"vendor": "Qualcomm", "name": "HS-USB Diagnostics 9006", "mode": "Bulk Diagnostic Mode", "status": "Diag Port Active"},
        ("05c6", "901d"): {"vendor": "Qualcomm", "name": "HS-USB Diagnostics 901D", "mode": "Diagnostic Serial", "status": "Diag Active"},

        # MediaTek
        ("0e8d", "0003"): {"vendor": "MediaTek", "name": "MTK USB Port", "mode": "BROM Mode (BootROM)", "status": "BROM Ready"},
        ("0e8d", "2000"): {"vendor": "MediaTek", "name": "MTK DA USB VCOM", "mode": "Preloader Mode", "status": "Preloader Active"},

        # Samsung
        ("04e8", "6860"): {"vendor": "Samsung", "name": "SAMSUNG Mobile USB Composite", "mode": "MTP + ADB", "status": "Normal MTP/ADB"},
        ("04e8", "685d"): {"vendor": "Samsung", "name": "SAMSUNG Mobile USB Download", "mode": "Odin Download Mode", "status": "Download Mode Active"},

        # Huawei
        ("12d1", "107e"): {"vendor": "Huawei", "name": "Android ADB / HiSuite", "mode": "Huawei Multi-Tool", "status": "Active"},

        # Unisoc / Spreadtrum
        ("1782", "4d00"): {"vendor": "Unisoc / SPD", "name": "SCI USB2Serial / Diag", "mode": "SPD FDL / Diag Mode", "status": "Ready"}
    }

    def scan_usb_hardware(self) -> List[Dict[str, Any]]:
        """Scan system USB devices using lsusb."""
        lsusb = shutil.which("lsusb")
        if not lsusb:
            return []

        try:
            res = subprocess.run([lsusb], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=5)
            devices = []
            for line in res.stdout.splitlines():
                # Line format: Bus 001 Device 002: ID 05c6:9008 Qualcomm, Inc. ...
                match = re.search(r"ID\s+([0-9a-fA-F]{4}):([0-9a-fA-F]{4})\s*(.*)", line)
                if match:
                    vid = match.group(1).lower()
                    pid = match.group(2).lower()
                    desc = match.group(3).strip()

                    known = self.HARDWARE_ID_MAP.get((vid, pid), None)
                    devices.append({
                        "vid": vid,
                        "pid": pid,
                        "hwid": f"{vid}:{pid}",
                        "raw_description": desc,
                        "recognized": known is not None,
                        "vendor": known["vendor"] if known else "Generic USB",
                        "device_name": known["name"] if known else desc,
                        "mode": known["mode"] if known else "Standard USB Peripheral",
                        "status": known["status"] if known else "Connected"
                    })
            return devices
        except Exception:
            return []

    def get_supported_modes_catalog(self) -> List[Dict[str, str]]:
        """Return full catalog of supported technician hardware modes."""
        catalog = []
        for (vid, pid), info in self.HARDWARE_ID_MAP.items():
            catalog.append({
                "hwid": f"{vid}:{pid}".upper(),
                "vendor": info["vendor"],
                "name": info["name"],
                "mode": info["mode"],
                "driver_recommendation": f"Install {info['vendor']} Official USB Driver (WinUSB / LibUSB-Win32 / QDLoader)"
            })
        return catalog
