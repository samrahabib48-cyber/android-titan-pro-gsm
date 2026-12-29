"""
Android Titan Pro GSM Suite v6.0 - Zero-Dependency Lite HTTP Server
Uses ONLY the Python standard library (http.server) so it runs immediately
on Android Termux (Python 3.14+) without compiling pydantic-core or Rust.
"""

import json
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from core.adb_manager import ADBManager
from core.box_catalog import (
    AT_COMMANDS,
    BOX_COMMANDS,
    CSC_DATABASE,
    DEBLOAT_LIST,
    DRIVER_LIBRARIES,
    MTK_CHIPSETS,
    SECRET_CODES,
    SUPPORTED_MODELS,
    TESTPOINTS,
    VID_PID_CATALOG,
)
from core.driver_doctor import DriverDoctor
from core.fastboot_manager import FastbootManager
from core.mediatek_brom import MediaTekBROM
from core.qualcomm_edl import QualcommEDL
from core.samsung_odin import SamsungOdin
from core.serial_at import SerialATManager

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

adb = ADBManager()
fb = FastbootManager()
edl = QualcommEDL()
brom = MediaTekBROM()
odin = SamsungOdin()
serial = SerialATManager()
doctor = DriverDoctor()


def _first(qs, key, default=None):
    vals = qs.get(key)
    return vals[0] if vals else default


class TitanLiteHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, rel_path):
        safe_path = os.path.normpath(os.path.join(BASE_DIR, rel_path.lstrip("/")))
        if not safe_path.startswith(BASE_DIR) or not os.path.isfile(safe_path):
            self._send_json({"error": "Not found"}, 404)
            return
        mime, _ = mimetypes.guess_type(safe_path)
        if safe_path.endswith(".json"):
            mime = "application/json; charset=utf-8"
        elif safe_path.endswith(".js"):
            mime = "application/javascript; charset=utf-8"
        elif safe_path.endswith(".html"):
            mime = "text/html; charset=utf-8"
        with open(safe_path, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", mime or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        try:
            if path in ("/", "/index.html"):
                return self._send_file("index.html")
            if path in ("/manifest.json", "/sw.js", "/webusb_adb.js") or path.startswith("/icons/"):
                return self._send_file(path)

            if path == "/api/status":
                return self._send_json({
                    "suite": "Android Titan Pro",
                    "version": "6.0.0-LITE",
                    "engine": "stdlib-http",
                    "status": "ONLINE",
                    "supported_brands": ["Samsung", "Xiaomi", "Qualcomm", "MediaTek", "Unisoc", "Huawei", "Google"],
                })

            # ADB
            if path == "/api/adb/devices":
                return self._send_json({"devices": adb.get_devices()})
            if path == "/api/adb/info":
                return self._send_json(adb.get_device_info(_first(qs, "serial") or _first(qs, "device_id")))
            if path == "/api/adb/battery":
                return self._send_json(adb.get_battery_info(_first(qs, "serial") or _first(qs, "device_id")))
            if path == "/api/adb/root":
                return self._send_json(adb.check_root_status(_first(qs, "serial") or _first(qs, "device_id")))

            # Fastboot
            if path == "/api/fastboot/devices":
                return self._send_json({"devices": fb.get_devices()})
            if path in ("/api/fastboot/summary", "/api/fastboot/vars"):
                return self._send_json(fb.get_device_summary(_first(qs, "serial") or _first(qs, "device_id")))

            # Core catalogs
            if path == "/api/qualcomm/testpoints":
                return self._send_json(edl.get_testpoints())
            if path == "/api/mediatek/nvram_partitions":
                return self._send_json({"partitions": brom.get_nvram_partitions()})
            if path == "/api/samsung/csc":
                return self._send_json({"csc_database": odin.CSC_CODES})
            if path == "/api/serial/ports":
                return self._send_json({"ports": serial.scan_ports()})
            if path == "/api/driver/catalog":
                return self._send_json({"catalog": doctor.get_supported_modes_catalog()})
            if path == "/api/driver/scan":
                return self._send_json({"connected_hardware": doctor.scan_usb_hardware()})

            # v4/v6 endpoints
            if path == "/api/v4/codes":
                items = SECRET_CODES
                brand, cat, q = _first(qs, "brand"), _first(qs, "category"), _first(qs, "q")
                if brand and brand.upper() != "ALL":
                    items = [c for c in items if c["brand"].lower() == brand.lower()]
                if cat and cat.upper() != "ALL":
                    items = [c for c in items if c["cat"].lower() == cat.lower()]
                if q:
                    ql = q.lower()
                    items = [c for c in items if ql in c["code"].lower() or ql in c["title"].lower() or ql in c["desc"].lower()]
                return self._send_json({"count": len(items), "codes": items})
            if path == "/api/v4/boxes":
                items = BOX_COMMANDS
                box, mode, q = _first(qs, "box"), _first(qs, "mode"), _first(qs, "q")
                if box and box.upper() != "ALL":
                    items = [b for b in items if b["box"].lower() == box.lower()]
                if mode and mode.upper() != "ALL":
                    items = [b for b in items if b["mode"].lower() == mode.lower()]
                if q:
                    ql = q.lower()
                    items = [b for b in items if ql in b["cmd"].lower() or ql in b["title"].lower() or ql in b["box"].lower()]
                return self._send_json({"count": len(items), "commands": items})
            if path == "/api/v4/at_library":
                return self._send_json({"count": len(AT_COMMANDS), "commands": AT_COMMANDS})
            if path == "/api/v4/csc":
                return self._send_json({"count": len(CSC_DATABASE), "csc": CSC_DATABASE})
            if path == "/api/v4/vidpid":
                return self._send_json({"count": len(VID_PID_CATALOG), "catalog": VID_PID_CATALOG})
            if path == "/api/v4/mtk_chipsets":
                return self._send_json({"count": len(MTK_CHIPSETS), "chipsets": MTK_CHIPSETS})
            if path == "/api/v4/testpoints":
                return self._send_json({"count": len(TESTPOINTS), "testpoints": TESTPOINTS})
            if path == "/api/v4/debloat":
                return self._send_json({"count": len(DEBLOAT_LIST), "packages": DEBLOAT_LIST})
            if path == "/api/v6/models":
                items = SUPPORTED_MODELS
                brand, soc, q = _first(qs, "brand"), _first(qs, "soc"), _first(qs, "q")
                if brand and brand.upper() != "ALL":
                    items = [m for m in items if m["brand"].lower() == brand.lower()]
                if soc and soc.upper() != "ALL":
                    items = [m for m in items if m["fam"].lower() == soc.lower()]
                if q:
                    ql = q.lower()
                    items = [m for m in items if ql in m["name"].lower() or ql in m["code"].lower() or ql in m["soc"].lower()]
                return self._send_json({"count": len(items), "models": items})
            if path == "/api/v6/drivers":
                return self._send_json({"count": len(DRIVER_LIBRARIES), "drivers": DRIVER_LIBRARIES})

            self._send_json({"error": f"Unknown endpoint: {path}"}, 404)
        except Exception as exc:
            self._send_json({"success": False, "error": str(exc)}, 500)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        length = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except Exception:
            body = {}

        try:
            if path == "/api/adb/reboot":
                return self._send_json(adb.reboot_device(body.get("mode", "system"), body.get("device_id")))
            if path == "/api/adb/shell":
                return self._send_json(adb.execute_shell(body.get("command", ""), body.get("device_id")))
            if path == "/api/fastboot/slot":
                return self._send_json(fb.set_active_slot(body.get("slot", "a"), body.get("device_id")))
            if path == "/api/fastboot/fastbootd":
                return self._send_json(fb.switch_to_fastbootd(body.get("device_id")))
            if path == "/api/serial/at":
                return self._send_json(serial.simulate_at_response(body.get("command", "AT")))
            self._send_json({"error": f"Unknown POST endpoint: {path}"}, 404)
        except Exception as exc:
            self._send_json({"success": False, "error": str(exc)}, 500)

    def log_message(self, fmt, *args):
        print(f"[TITAN] {self.address_string()} - {fmt % args}")


def run_lite_server(host="127.0.0.1", port=8000):
    server = ThreadingHTTPServer((host, port), TitanLiteHandler)
    print(f"Starting Android Titan Pro Lite Server (zero dependencies) on http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()


if __name__ == "__main__":
    run_lite_server()
