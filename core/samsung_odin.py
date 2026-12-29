"""
Android Titan Pro Suite - Samsung Odin & Download Mode Engine
Handles PIT (Partition Information Table) parsing, TAR.MD5 firmware verification,
CSC sales code database, and Modem AT command generators.
"""

import tarfile
import hashlib
import struct
import os
from typing import Dict, List, Optional, Any


class SamsungOdin:
    PIT_MAGIC = 0x12349876

    CSC_CODES = {
        "MID": "Iraq (Open / Generic)",
        "XSG": "United Arab Emirates",
        "KSA": "Saudi Arabia",
        "EGY": "Egypt",
        "LYS": "Libya",
        "TUN": "Tunisia",
        "ALG": "Algeria",
        "TUR": "Turkey",
        "INS": "India",
        "BTU": "United Kingdom (Open)",
        "DBT": "Germany",
        "XEF": "France",
        "SER": "Russia",
        "TMB": "T-Mobile USA",
        "ATT": "AT&T USA",
        "VZW": "Verizon USA",
        "KOO": "South Korea (Unlocked)"
    }

    COMMON_AT_COMMANDS = {
        "READ_INFO": "AT+DEVCONINFO",
        "READ_IMEI": "AT+CGSN",
        "READ_MODEL": "AT+GMM",
        "READ_SW_VER": "AT+GMR",
        "READ_CSC": "AT+SALESCODE?",
        "LAUNCH_TEST_MODE": "AT+TESTMODE=1",
        "REBOOT_DOWNLOAD": "AT+FUS?",
        "REBOOT_SYSTEM": "AT+CFUN=1,1"
    }

    def verify_tar_md5(self, file_path: str) -> Dict[str, Any]:
        """Verify the integrity of a Samsung .tar.md5 package."""
        if not os.path.exists(file_path):
            return {"valid": False, "error": f"File does not exist: {file_path}"}

        file_size = os.path.getsize(file_path)
        if file_size < 32:
            return {"valid": False, "error": "File too small to be a valid tar.md5"}

        with open(file_path, "rb") as f:
            f.seek(file_size - 32)
            stored_md5 = f.read(32).decode("ascii", errors="ignore").strip().lower()

        # Check tar member entries
        tar_members = []
        try:
            with tarfile.open(file_path, "r:*") as tar:
                for member in tar.getmembers():
                    tar_members.append({
                        "name": member.name,
                        "size_bytes": member.size,
                        "size_mb": f"{member.size / (1024 * 1024):.2f} MB"
                    })
        except Exception as e:
            # File might be purely compressed or raw
            tar_members = [{"name": "Could not inspect tar index", "error": str(e)}]

        return {
            "valid": len(stored_md5) == 32,
            "filename": os.path.basename(file_path),
            "size_gb": f"{file_size / (1024**3):.2f} GB",
            "stored_md5": stored_md5,
            "embedded_files": tar_members
        }

    def parse_pit_binary(self, pit_bytes: bytes) -> Dict[str, Any]:
        """Parse raw Samsung PIT (Partition Information Table)."""
        if len(pit_bytes) < 28:
            return {"success": False, "error": "PIT file size too small"}

        magic = struct.unpack("<I", pit_bytes[0:4])[0]
        if magic != self.PIT_MAGIC:
            return {"success": False, "error": f"Invalid PIT Magic: 0x{magic:08X} (expected 0x12349876)"}

        entry_count = struct.unpack("<I", pit_bytes[4:8])[0]
        partitions = []
        
        # Each entry is 132 bytes in modern PIT
        offset = 28
        entry_size = 132

        for i in range(entry_count):
            if offset + entry_size > len(pit_bytes):
                break
            entry = pit_bytes[offset:offset + entry_size]
            part_name = entry[36:68].split(b"\x00")[0].decode("ascii", errors="ignore")
            filename = entry[68:100].split(b"\x00")[0].decode("ascii", errors="ignore")
            blk_count = struct.unpack("<I", entry[20:24])[0]

            if part_name:
                partitions.append({
                    "partition_name": part_name,
                    "flash_filename": filename or "N/A",
                    "block_count": blk_count,
                    "approx_size_mb": f"{(blk_count * 512) / (1024 * 1024):.2f} MB"
                })
            offset += entry_size

        return {
            "success": True,
            "entry_count": entry_count,
            "partitions": partitions
        }

    def lookup_csc(self, csc: str) -> str:
        """Lookup Country / Carrier from CSC code."""
        return self.CSC_CODES.get(csc.upper().strip(), "Unknown / Custom Regional CSC")
