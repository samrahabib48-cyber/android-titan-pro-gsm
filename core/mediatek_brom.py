"""
Android Titan Pro Suite - MediaTek (MTK / Dimensity) BROM & Preloader Engine
Handles scatter file parsing, BROM handshake frames, DA (Download Agent) management,
and NVRAM / NVDATA backup calculation.
"""

import re
import os
from typing import Dict, List, Optional, Any


class MediaTekBROM:
    # MTK BROM Handshake Sync Bytes
    SYNC_BYTE_1 = 0xA0
    SYNC_BYTE_2 = 0x0A
    SYNC_BYTE_3 = 0x50
    SYNC_BYTE_4 = 0x05

    # BROM OpCodes
    CMD_GET_HW_CODE = 0xFD
    CMD_GET_HW_DICT = 0xFC
    CMD_GET_TARGET_CONFIG = 0xD8
    CMD_SEND_DA = 0xD7
    CMD_JUMP_DA = 0xD5

    # Known MTK Chipsets
    CHIPSETS = {
        0x0279: "MT6797 (Helio X20)",
        0x0321: "MT6735",
        0x0335: "MT6737",
        0x0658: "MT6768 (Helio P65/G85)",
        0x0707: "MT6765 (Helio P35/G35/G37)",
        0x0766: "MT6761 (Helio A22)",
        0x0788: "MT6785 (Helio G90T/G95)",
        0x0816: "MT6833 (Dimensity 700/6020)",
        0x0898: "MT6877 (Dimensity 900/1080/7050)",
        0x0989: "MT6893 (Dimensity 1200)",
        0x0996: "MT6983 (Dimensity 9000)"
    }

    def parse_scatter_file(self, content_or_path: str) -> Dict[str, Any]:
        """Parse standard MediaTek scatter configuration file."""
        try:
            if os.path.exists(content_or_path):
                with open(content_or_path, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read()
            else:
                text = content_or_path

            # Detect platform
            platform_match = re.search(r"platform:\s*([^\r\n]+)", text, re.IGNORECASE)
            storage_match = re.search(r"storage_type:\s*([^\r\n]+)", text, re.IGNORECASE)
            project_match = re.search(r"project:\s*([^\r\n]+)", text, re.IGNORECASE)

            # Split partitions
            partitions = []
            raw_parts = text.split("- partition_index:")
            for p in raw_parts[1:]:
                name_m = re.search(r"partition_name:\s*([^\r\n]+)", p)
                file_m = re.search(r"file_name:\s*([^\r\n]+)", p)
                start_m = re.search(r"linear_start_addr:\s*([^\r\n]+)", p)
                size_m = re.search(r"partition_size:\s*([^\r\n]+)", p)
                is_dl_m = re.search(r"is_download:\s*([^\r\n]+)", p)

                if name_m:
                    partitions.append({
                        "name": name_m.group(1).strip(),
                        "file_name": file_m.group(1).strip() if file_m else "NONE",
                        "start_address": start_m.group(1).strip() if start_m else "0x0",
                        "size": size_m.group(1).strip() if size_m else "0x0",
                        "is_download": is_dl_m.group(1).strip() if is_dl_m else "false"
                    })

            return {
                "success": True,
                "platform": platform_match.group(1).strip() if platform_match else "MTK Generic",
                "storage_type": storage_match.group(1).strip() if storage_match else "EMMC / UFS",
                "project": project_match.group(1).strip() if project_match else "Standard",
                "partition_count": len(partitions),
                "partitions": partitions
            }
        except Exception as e:
            return {"success": False, "error": f"Failed to parse scatter: {str(e)}"}

    def get_nvram_partitions(self) -> List[Dict[str, str]]:
        """Return essential partitions for IMEI / Baseband calibration."""
        return [
            {"partition": "nvram", "type": "Raw calibration data", "critical": "CRITICAL - Baseband / IMEI"},
            {"partition": "nvdata", "type": "Dynamic NV storage", "critical": "CRITICAL - Network locks & SIM"},
            {"partition": "nvcfg", "type": "NV configuration flags", "critical": "Recommended"},
            {"partition": "protect1", "type": "Radio frequency protect 1", "critical": "Recommended"},
            {"partition": "protect2", "type": "Radio frequency protect 2", "critical": "Recommended"},
            {"partition": "proinfo", "type": "Product info & serial", "critical": "High"}
        ]

    def identify_hw_code(self, code: int) -> str:
        """Lookup chip name from 16-bit hardware code."""
        return self.CHIPSETS.get(code, f"Unknown MTK Chipset (0x{code:04X})")

    def build_handshake_sequence(self) -> bytes:
        """Return sequence of handshake bytes to wake up MTK BROM."""
        return bytes([self.SYNC_BYTE_1, self.SYNC_BYTE_2, self.SYNC_BYTE_3, self.SYNC_BYTE_4])
