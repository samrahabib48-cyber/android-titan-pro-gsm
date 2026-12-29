"""
Android Titan Pro Suite - Fastboot Management Engine
Handles A/B slot switching, fastbootd dynamic partitions, ARB anti-rollback inspection,
VBMeta patching, and flashing workflows.
"""

import subprocess
import shutil
import re
from typing import Dict, List, Optional, Any


class FastbootManager:
    def __init__(self, fastboot_path: Optional[str] = None):
        self.fb_bin = fastboot_path or shutil.which("fastboot") or "/opt/android-sdk/platform-tools/fastboot"

    def _run_cmd(self, args: List[str], device_id: Optional[str] = None, timeout: int = 30) -> Dict[str, Any]:
        """Execute fastboot command and parse stdout/stderr."""
        cmd = [self.fb_bin]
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
            # Fastboot writes most informational output to stderr
            combined = (res.stdout + "\n" + res.stderr).strip()
            return {
                "success": res.returncode == 0,
                "output": combined,
                "stdout": res.stdout.strip(),
                "stderr": res.stderr.strip(),
                "code": res.returncode
            }
        except subprocess.TimeoutExpired:
            return {"success": False, "output": f"Fastboot timed out after {timeout}s", "code": -1}
        except Exception as e:
            return {"success": False, "output": str(e), "code": -2}

    def get_devices(self) -> List[Dict[str, str]]:
        """List devices in Fastboot or FastbootD mode."""
        res = self._run_cmd(["devices"])
        if not res["success"] and not res["stdout"]:
            return []

        devices = []
        for line in res["stdout"].splitlines():
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) >= 2:
                devices.append({
                    "serial": parts[0],
                    "mode": parts[1]  # "fastboot" or "fastbootd"
                })
        return devices

    def get_all_variables(self, device_id: Optional[str] = None) -> Dict[str, str]:
        """Fetch all getvar variables."""
        res = self._run_cmd(["getvar", "all"], device_id=device_id)
        vars_dict = {}
        for line in res["output"].splitlines():
            match = re.search(r"\((?:bootloader)?\)\s*([^:]+):\s*(.*)", line)
            if match:
                k = match.group(1).strip()
                v = match.group(2).strip()
                vars_dict[k] = v
        return vars_dict

    def get_device_summary(self, device_id: Optional[str] = None) -> Dict[str, Any]:
        """Generate structured diagnostic summary of device in Fastboot."""
        vars_dict = self.get_all_variables(device_id)
        
        # Determine unlock status
        unlocked = vars_dict.get("unlocked", vars_dict.get("unlocked-status", "unknown")).lower()
        is_unlocked = unlocked in ["yes", "true", "1"]

        # Anti-rollback index
        arb_index = vars_dict.get("anti", vars_dict.get("rollback-index", "N/A"))

        # A/B slot info
        has_slot = vars_dict.get("has-slot:boot", vars_dict.get("slot-count", "1")) != "1"
        current_slot = vars_dict.get("current-slot", "a" if has_slot else "none")

        return {
            "product": vars_dict.get("product", "Unknown"),
            "board": vars_dict.get("board", vars_dict.get("hardware", "N/A")),
            "bootloader_version": vars_dict.get("version-bootloader", "N/A"),
            "baseband": vars_dict.get("version-baseband", "N/A"),
            "serial": vars_dict.get("serialno", "N/A"),
            "battery_voltage": vars_dict.get("battery-voltage", "N/A"),
            "is_unlocked": is_unlocked,
            "anti_rollback_version": arb_index,
            "is_ab_partition": has_slot,
            "current_slot": current_slot,
            "is_fastbootd": vars_dict.get("is-userspace", "no") == "yes",
            "max_download_size": vars_dict.get("max-download-size", "N/A")
        }

    def set_active_slot(self, slot: str, device_id: Optional[str] = None) -> Dict[str, Any]:
        """Switch active slot between 'a' and 'b'."""
        slot = slot.lower().strip()
        if slot not in ["a", "b"]:
            return {"success": False, "message": "Slot must be 'a' or 'b'"}
        res = self._run_cmd(["set_active", slot], device_id=device_id)
        return {
            "target_slot": slot,
            "success": res["success"],
            "output": res["output"]
        }

    def switch_to_fastbootd(self, device_id: Optional[str] = None) -> Dict[str, Any]:
        """Reboot into userspace FastbootD for Dynamic Partition flashing."""
        res = self._run_cmd(["reboot", "fastboot"], device_id=device_id)
        return {"success": res["success"], "output": res["output"]}

    def flash_partition(self, partition: str, image_path: str, disable_verity: bool = False, device_id: Optional[str] = None) -> Dict[str, Any]:
        """Flash specific partition image with optional AVB verity disabling."""
        args = ["flash"]
        if partition == "vbmeta" and disable_verity:
            args.extend(["--disable-verity", "--disable-verification"])
        args.extend([partition, image_path])

        res = self._run_cmd(args, device_id=device_id, timeout=120)
        return {
            "partition": partition,
            "success": res["success"],
            "output": res["output"]
        }

    def erase_format_partition(self, partition: str, format_fs: bool = False, device_id: Optional[str] = None) -> Dict[str, Any]:
        """Erase or format userdata/cache."""
        cmd = ["format" if format_fs else "erase", partition]
        res = self._run_cmd(cmd, device_id=device_id)
        return {"partition": partition, "success": res["success"], "output": res["output"]}

    def reboot(self, target: str = "system", device_id: Optional[str] = None) -> Dict[str, Any]:
        """Reboot fastboot to system, recovery, bootloader, or edl."""
        if target == "system":
            res = self._run_cmd(["reboot"], device_id=device_id)
        elif target == "recovery":
            res = self._run_cmd(["reboot", "recovery"], device_id=device_id)
        elif target == "bootloader":
            res = self._run_cmd(["reboot-bootloader"], device_id=device_id)
        elif target == "edl":
            res = self._run_cmd(["oem", "edl"], device_id=device_id)
        else:
            return {"success": False, "output": f"Unknown reboot target: {target}"}
        return {"success": res["success"], "output": res["output"]}
