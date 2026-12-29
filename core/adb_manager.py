"""
Android Titan Pro Suite - ADB Management Engine
Provides comprehensive device diagnostics, app management, reboot controls, and system inspection.
"""

import subprocess
import shutil
import re
from typing import Dict, List, Optional, Any


class ADBManager:
    def __init__(self, adb_path: Optional[str] = None):
        self.adb_bin = adb_path or shutil.which("adb") or "/opt/android-sdk/platform-tools/adb"

    def _run_cmd(self, args: List[str], device_id: Optional[str] = None, timeout: int = 15) -> Dict[str, Any]:
        """Execute ADB command and return structured result."""
        cmd = [self.adb_bin]
        if device_id:
            cmd.extend(["-s", device_id])
        cmd.extend(args)

        try:
            res = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=timeout
            )
            return {
                "success": res.returncode == 0,
                "stdout": res.stdout.strip(),
                "stderr": res.stderr.strip(),
                "code": res.returncode
            }
        except subprocess.TimeoutExpired:
            return {"success": False, "stdout": "", "stderr": f"Command timed out after {timeout}s", "code": -1}
        except FileNotFoundError:
            return {"success": False, "stdout": "", "stderr": f"ADB binary not found at '{self.adb_bin}'", "code": -2}
        except Exception as e:
            return {"success": False, "stdout": "", "stderr": str(e), "code": -3}

    def get_devices(self) -> List[Dict[str, str]]:
        """List all connected ADB devices with status."""
        res = self._run_cmd(["devices", "-l"])
        if not res["success"]:
            return []

        devices = []
        lines = res["stdout"].splitlines()
        for line in lines[1:]:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) >= 2:
                dev_id = parts[0]
                state = parts[1]
                details = " ".join(parts[2:])
                
                # Extract model if available
                model_match = re.search(r"model:(\S+)", details)
                device_match = re.search(r"device:(\S+)", details)
                
                devices.append({
                    "serial": dev_id,
                    "state": state,
                    "model": model_match.group(1) if model_match else "Unknown",
                    "device": device_match.group(1) if device_match else "Generic",
                    "raw_info": details
                })
        return devices

    def get_device_info(self, device_id: Optional[str] = None) -> Dict[str, Any]:
        """Read detailed device specifications via getprop."""
        res = self._run_cmd(["shell", "getprop"], device_id=device_id)
        if not res["success"]:
            return {"error": res["stderr"]}

        props = {}
        for line in res["stdout"].splitlines():
            match = re.match(r"\[(.*?)\]:\s*\[(.*?)\]", line.strip())
            if match:
                props[match.group(1)] = match.group(2)

        return {
            "model": props.get("ro.product.model", "N/A"),
            "brand": props.get("ro.product.brand", "N/A"),
            "manufacturer": props.get("ro.product.manufacturer", "N/A"),
            "board": props.get("ro.board.platform", props.get("ro.boot.hardware", "N/A")),
            "android_version": props.get("ro.build.version.release", "N/A"),
            "sdk_level": props.get("ro.build.version.sdk", "N/A"),
            "security_patch": props.get("ro.build.version.security_patch", "N/A"),
            "build_id": props.get("ro.build.display.id", "N/A"),
            "fingerprint": props.get("ro.build.fingerprint", "N/A"),
            "cpu_abi": props.get("ro.product.cpu.abi", "N/A"),
            "bootloader": props.get("ro.bootloader", "N/A"),
            "serial": props.get("ro.serialno", props.get("ro.boot.serialno", "N/A")),
            "knox_status": props.get("ro.boot.warranty_bit", "0 (Valid / Knox intact)"),
            "carrier_csc": props.get("ro.csc.sales_code", props.get("ril.sales_code", "N/A"))
        }

    def get_battery_info(self, device_id: Optional[str] = None) -> Dict[str, Any]:
        """Fetch real-time battery voltage, temp, and health."""
        res = self._run_cmd(["shell", "dumpsys", "battery"], device_id=device_id)
        if not res["success"]:
            return {"error": res["stderr"]}

        info = {}
        for line in res["stdout"].splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                info[k.strip()] = v.strip()

        temp_raw = info.get("temperature", "0")
        try:
            temp_c = float(temp_raw) / 10.0
        except ValueError:
            temp_c = 0.0

        return {
            "level": f"{info.get('level', 'N/A')}%",
            "health": info.get("health", "Unknown"),
            "status": info.get("status", "Unknown"),
            "temperature_celsius": f"{temp_c:.1f}°C",
            "voltage": f"{info.get('voltage', 'N/A')} mV",
            "technology": info.get("technology", "Li-ion"),
            "charging": info.get("AC powered", "false") == "true" or info.get("USB powered", "false") == "true"
        }

    def check_root_status(self, device_id: Optional[str] = None) -> Dict[str, Any]:
        """Verify root access (Magisk / KernelSU / SuperSU)."""
        res = self._run_cmd(["shell", "which", "su"], device_id=device_id)
        has_su = res["success"] and len(res["stdout"]) > 0
        
        root_type = "None"
        if has_su:
            magisk_res = self._run_cmd(["shell", "magisk", "-v"], device_id=device_id)
            if magisk_res["success"]:
                root_type = f"Magisk ({magisk_res['stdout']})"
            else:
                ksu_res = self._run_cmd(["shell", "ksud", "-V"], device_id=device_id)
                if ksu_res["success"]:
                    root_type = f"KernelSU ({ksu_res['stdout']})"
                else:
                    root_type = "Standard SU Binary"

        return {
            "is_rooted": has_su,
            "root_type": root_type,
            "su_path": res["stdout"] if has_su else None
        }

    def list_packages(self, device_id: Optional[str] = None, filter_type: str = "all") -> List[str]:
        """List installed packages with filter: all, 3rd_party (-3), system (-s)."""
        args = ["shell", "pm", "list", "packages"]
        if filter_type == "3rd_party":
            args.append("-3")
        elif filter_type == "system":
            args.append("-s")

        res = self._run_cmd(args, device_id=device_id)
        if not res["success"]:
            return []

        packages = []
        for line in res["stdout"].splitlines():
            if line.startswith("package:"):
                packages.append(line.replace("package:", "").strip())
        return sorted(packages)

    def uninstall_debloat_package(self, package_name: str, device_id: Optional[str] = None) -> Dict[str, Any]:
        """Safely uninstall bloatware package for current user (user 0)."""
        res = self._run_cmd(["shell", "pm", "uninstall", "-k", "--user", "0", package_name], device_id=device_id)
        return {
            "package": package_name,
            "success": "Success" in res["stdout"],
            "output": res["stdout"] or res["stderr"]
        }

    def reboot_device(self, mode: str = "system", device_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Reboot device into designated mode:
        system, recovery, bootloader, edl (Qualcomm), download (Samsung), sideload.
        """
        valid_modes = {
            "system": [],
            "recovery": ["recovery"],
            "bootloader": ["bootloader"],
            "fastboot": ["fastboot"],
            "edl": ["edl"],
            "download": ["download"],
            "sideload": ["sideload"]
        }

        if mode not in valid_modes:
            return {"success": False, "error": f"Invalid mode '{mode}'. Choose from: {list(valid_modes.keys())}"}

        args = ["reboot"] + valid_modes[mode]
        res = self._run_cmd(args, device_id=device_id)
        return {
            "target_mode": mode,
            "success": res["success"],
            "message": f"Device rebooted to {mode}" if res["success"] else res["stderr"]
        }

    def execute_shell(self, command: str, device_id: Optional[str] = None) -> Dict[str, Any]:
        """Run custom shell command."""
        return self._run_cmd(["shell", command], device_id=device_id)
