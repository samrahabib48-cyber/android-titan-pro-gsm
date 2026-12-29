"""
Android Titan Pro Suite - Local Hardware Bridge API Server (FastAPI)
Connects Web UI, desktop wrappers, and external clients to physical USB/ADB/Fastboot hardware.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List

from core.adb_manager import ADBManager
from core.fastboot_manager import FastbootManager
from core.qualcomm_edl import QualcommEDL
from core.mediatek_brom import MediaTekBROM
from core.samsung_odin import SamsungOdin
from core.firmware_unpacker import FirmwareUnpacker
from core.serial_at import SerialATManager
from core.driver_doctor import DriverDoctor

app = FastAPI(
    title="Android Titan Pro Hardware API",
    description="Unified hardware gateway for multi-brand Android servicing",
    version="6.0.0-MULTI"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

adb = ADBManager()
fb = FastbootManager()
edl = QualcommEDL()
brom = MediaTekBROM()
odin = SamsungOdin()
rom = FirmwareUnpacker()
serial = SerialATManager()
doctor = DriverDoctor()


class ShellRequest(BaseModel):
    command: str
    device_id: Optional[str] = None


class RebootRequest(BaseModel):
    mode: str
    device_id: Optional[str] = None


class SlotRequest(BaseModel):
    slot: str
    device_id: Optional[str] = None


class ATRequest(BaseModel):
    command: str
    port: Optional[str] = None


from fastapi.responses import FileResponse
import os


@app.get("/")
def read_root():
    if os.path.exists("index.html"):
        return FileResponse("index.html")
    return {
        "suite": "Android Titan Pro",
        "version": "6.0.0-MULTI",
        "status": "ONLINE",
        "supported_brands": ["Samsung", "Xiaomi", "Qualcomm", "MediaTek", "Unisoc", "Huawei", "Google"]
    }


@app.get("/api/status")
def get_api_status():
    return {
        "suite": "Android Titan Pro",
        "version": "6.0.0-MULTI",
        "status": "ONLINE",
        "supported_brands": ["Samsung", "Xiaomi", "Qualcomm", "MediaTek", "Unisoc", "Huawei", "Google"]
    }



# --- ADB Endpoints ---
@app.get("/api/adb/devices")
def get_adb_devices():
    return {"devices": adb.get_devices()}


@app.get("/api/adb/info")
def get_adb_info(device_id: Optional[str] = None):
    return adb.get_device_info(device_id)


@app.get("/api/adb/battery")
def get_adb_battery(device_id: Optional[str] = None):
    return adb.get_battery_info(device_id)


@app.get("/api/adb/root")
def get_root_status(device_id: Optional[str] = None):
    return adb.check_root_status(device_id)


@app.post("/api/adb/reboot")
def reboot_device(req: RebootRequest):
    return adb.reboot_device(req.mode, req.device_id)


@app.post("/api/adb/shell")
def execute_shell(req: ShellRequest):
    return adb.execute_shell(req.command, req.device_id)


# --- Fastboot Endpoints ---
@app.get("/api/fastboot/devices")
def get_fastboot_devices():
    return {"devices": fb.get_devices()}


@app.get("/api/fastboot/summary")
def get_fastboot_summary(device_id: Optional[str] = None):
    return fb.get_device_summary(device_id)


@app.post("/api/fastboot/slot")
def set_active_slot(req: SlotRequest):
    return fb.set_active_slot(req.slot, req.device_id)


@app.post("/api/fastboot/fastbootd")
def switch_fastbootd(device_id: Optional[str] = None):
    return fb.switch_to_fastbootd(device_id)


# --- Qualcomm Endpoints ---
@app.get("/api/qualcomm/testpoints")
def get_qualcomm_testpoints():
    return edl.get_testpoints()


# --- MediaTek Endpoints ---
@app.get("/api/mediatek/nvram_partitions")
def get_nvram_partitions():
    return {"partitions": brom.get_nvram_partitions()}


# --- Samsung Endpoints ---
@app.get("/api/samsung/csc")
def get_samsung_csc():
    return {"csc_database": odin.CSC_CODES}


# --- Serial & AT Endpoints ---
@app.get("/api/serial/ports")
def get_serial_ports():
    return {"ports": serial.scan_ports()}


@app.post("/api/serial/at")
def execute_at_command(req: ATRequest):
    return serial.simulate_at_response(req.command)


# --- Driver Doctor Endpoints ---
@app.get("/api/driver/catalog")
def get_driver_catalog():
    return {"catalog": doctor.get_supported_modes_catalog()}


@app.get("/api/driver/scan")
def scan_hardware():
    return {"connected_hardware": doctor.scan_usb_hardware()}


# --- v4.0 Famous Box & Secret Codes Endpoints ---
from core.box_catalog import (
    SECRET_CODES,
    BOX_COMMANDS,
    AT_COMMANDS,
    CSC_DATABASE,
    MTK_CHIPSETS,
    VID_PID_CATALOG,
    TESTPOINTS,
    DEBLOAT_LIST,
)


@app.get("/api/v4/codes")
def get_secret_codes(brand: Optional[str] = None, category: Optional[str] = None, q: Optional[str] = None):
    items = SECRET_CODES
    if brand and brand.upper() != "ALL":
        items = [c for c in items if c["brand"].lower() == brand.lower()]
    if category and category.upper() != "ALL":
        items = [c for c in items if c["cat"].lower() == category.lower()]
    if q:
        ql = q.lower()
        items = [c for c in items if ql in c["code"].lower() or ql in c["title"].lower() or ql in c["desc"].lower()]
    return {"count": len(items), "codes": items}


@app.get("/api/v4/boxes")
def get_box_commands(box: Optional[str] = None, mode: Optional[str] = None, q: Optional[str] = None):
    items = BOX_COMMANDS
    if box and box.upper() != "ALL":
        items = [b for b in items if b["box"].lower() == box.lower()]
    if mode and mode.upper() != "ALL":
        items = [b for b in items if b["mode"].lower() == mode.lower()]
    if q:
        ql = q.lower()
        items = [b for b in items if ql in b["cmd"].lower() or ql in b["title"].lower() or ql in b["box"].lower()]
    return {"count": len(items), "commands": items}


@app.get("/api/v4/at_library")
def get_at_library():
    return {"count": len(AT_COMMANDS), "commands": AT_COMMANDS}


@app.get("/api/v4/csc")
def get_csc_v4():
    return {"count": len(CSC_DATABASE), "csc": CSC_DATABASE}


@app.get("/api/v4/vidpid")
def get_vidpid_v4():
    return {"count": len(VID_PID_CATALOG), "catalog": VID_PID_CATALOG}


@app.get("/api/v4/mtk_chipsets")
def get_mtk_chipsets():
    return {"count": len(MTK_CHIPSETS), "chipsets": MTK_CHIPSETS}


@app.get("/api/v4/testpoints")
def get_testpoints_v4():
    return {"count": len(TESTPOINTS), "testpoints": TESTPOINTS}


@app.get("/api/v4/debloat")
def get_debloat_list():
    return {"count": len(DEBLOAT_LIST), "packages": DEBLOAT_LIST}


# --- v6.0 Multi-Brand Models & Drivers Hub Endpoints ---
from core.box_catalog import SUPPORTED_MODELS, DRIVER_LIBRARIES


@app.get("/api/v6/models")
def get_supported_models_v6(brand: Optional[str] = None, soc: Optional[str] = None, q: Optional[str] = None):
    items = SUPPORTED_MODELS
    if brand and brand.upper() != "ALL":
        items = [m for m in items if m["brand"].lower() == brand.lower()]
    if soc and soc.upper() != "ALL":
        items = [m for m in items if m["fam"].lower() == soc.lower()]
    if q:
        ql = q.lower()
        items = [m for m in items if ql in m["name"].lower() or ql in m["code"].lower() or ql in m["soc"].lower()]
    return {"count": len(items), "models": items}


@app.get("/api/v6/drivers")
def get_drivers_hub_v6():
    return {"count": len(DRIVER_LIBRARIES), "drivers": DRIVER_LIBRARIES}
