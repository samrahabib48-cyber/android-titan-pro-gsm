"""
Android Titan Pro Suite - Qualcomm EDL (9008) Protocol & Partition Engine
Handles Qualcomm Sahara Handshake, Firehose XML generation, RawProgram/Patch parsing,
MBN programmer validation, and EDL Test Point database.
"""

import xml.etree.ElementTree as ET
import struct
import os
import re
from typing import Dict, List, Optional, Any


class QualcommEDL:
    # Sahara Protocol Command IDs
    SAHARA_CMD_HELLO = 0x01
    SAHARA_CMD_HELLO_RESP = 0x02
    SAHARA_CMD_READ_DATA = 0x03
    SAHARA_CMD_END_TRANSFER = 0x04
    SAHARA_CMD_DONE = 0x05
    SAHARA_CMD_DONE_RESP = 0x06
    SAHARA_CMD_RESET = 0x07
    SAHARA_CMD_RESET_RESP = 0x08
    SAHARA_CMD_MEMORY_DEBUG = 0x09
    SAHARA_CMD_MEMORY_READ = 0x0A
    SAHARA_CMD_READY = 0x0B
    SAHARA_CMD_SWITCH_MODE = 0x0C

    # Known EDL TestPoints reference database
    TESTPOINT_DATABASE = {
        "Xiaomi Redmi Note 10 (Sunny)": {
            "chipset": "Snapdragon 678 (SM6150)",
            "tp_method": "Short TP1 (near PMIC shield) to Ground and insert USB cable",
            "storage_type": "UFS 2.2",
            "firehose_name": "prog_firehose_ddr_sm6150.elf"
        },
        "Xiaomi Poco X3 Pro (Vayu)": {
            "chipset": "Snapdragon 860 (SM8150)",
            "tp_method": "Short dual gold dots next to battery connector to GND",
            "storage_type": "UFS 3.1",
            "firehose_name": "prog_firehose_ddr_sm8150.elf"
        },
        "Samsung Galaxy A52 (SM-A525F)": {
            "chipset": "Snapdragon 720G (SM7125)",
            "tp_method": "Short test point testpad adjacent to volume flex cable to chassis GND",
            "storage_type": "UFS 2.1",
            "firehose_name": "prog_firehose_ddr_sm7125.elf"
        },
        "OnePlus 8 / 8T (Instantnoodlep)": {
            "chipset": "Snapdragon 865 (SM8250)",
            "tp_method": "Hold Vol Up + Vol Down and plug USB (or short TP pad under camera shield)",
            "storage_type": "UFS 3.0",
            "firehose_name": "prog_firehose_ddr_sm8250.elf"
        },
        "Realme 7 Pro (RMX2170)": {
            "chipset": "Snapdragon 720G",
            "tp_method": "Short TP2 test dot near SIM tray to shield frame",
            "storage_type": "UFS 2.1",
            "firehose_name": "prog_firehose_ddr_sm720g.elf"
        }
    }

    def inspect_firehose_mbn(self, file_path: str) -> Dict[str, Any]:
        """Analyze Firehose MBN/ELF programmer binary."""
        if not os.path.exists(file_path):
            return {"valid": False, "error": f"File not found: {file_path}"}

        size = os.path.getsize(file_path)
        with open(file_path, "rb") as f:
            header = f.read(64)

        is_elf = header.startswith(b"\x7fELF")
        is_mbn = False
        arch = "Unknown"
        storage_hint = "eMMC/UFS"

        if is_elf:
            ei_class = header[4]
            arch = "64-bit ARM (AArch64)" if ei_class == 2 else "32-bit ARM"
        else:
            # Check MBN header magic
            if len(header) >= 40:
                magic = struct.unpack("<I", header[0:4])[0]
                if magic in [0x736d7367, 0x05, 0x06]:
                    is_mbn = True

        name = os.path.basename(file_path).lower()
        if "ufs" in name:
            storage_hint = "UFS"
        elif "emmc" in name:
            storage_hint = "eMMC"

        return {
            "valid": is_elf or is_mbn or size > 50000,
            "format": "ELF Executive" if is_elf else ("MBN Binary" if is_mbn else "Raw Firmware Loader"),
            "file_size_bytes": size,
            "file_size_formatted": f"{size / 1024:.1f} KB",
            "architecture": arch,
            "detected_storage": storage_hint,
            "filename": os.path.basename(file_path)
        }

    def parse_rawprogram_xml(self, xml_content_or_path: str) -> Dict[str, Any]:
        """Parse Qualcomm rawprogram0.xml to inspect partition maps."""
        try:
            if os.path.exists(xml_content_or_path):
                tree = ET.parse(xml_content_or_path)
                root = tree.getroot()
            else:
                root = ET.fromstring(xml_content_or_path)

            partitions = []
            for child in root.findall("program"):
                part_info = {
                    "label": child.get("label", "unknown"),
                    "filename": child.get("filename", ""),
                    "start_sector": child.get("start_sector", "0"),
                    "num_sectors": child.get("num_partition_sectors", "0"),
                    "sector_size": child.get("SECTOR_SIZE_IN_BYTES", "512"),
                    "physical_partition": child.get("physical_partition_number", "0")
                }
                partitions.append(part_info)

            return {
                "success": True,
                "total_partitions": len(partitions),
                "partitions": partitions
            }
        except Exception as e:
            return {"success": False, "error": f"Failed to parse XML: {str(e)}"}

    def generate_firehose_read_xml(self, partition_label: str, start_sector: str, num_sectors: str, sector_size: str = "4096", lun: str = "0") -> str:
        """Generate XML command string to dump a partition in Firehose."""
        return (
            f'<?xml version="1.0" ?>\n'
            f'<data>\n'
            f'  <program SECTOR_SIZE_IN_BYTES="{sector_size}" filename="{partition_label}_dump.bin" '
            f'num_partition_sectors="{num_sectors}" physical_partition_number="{lun}" '
            f'start_sector="{start_sector}" label="{partition_label}"/>\n'
            f'</data>'
        )

    def generate_firehose_erase_xml(self, start_sector: str, num_sectors: str, sector_size: str = "4096", lun: str = "0") -> str:
        """Generate XML command string to erase partition blocks in Firehose."""
        return (
            f'<?xml version="1.0" ?>\n'
            f'<data>\n'
            f'  <erase SECTOR_SIZE_IN_BYTES="{sector_size}" num_partition_sectors="{num_sectors}" '
            f'physical_partition_number="{lun}" start_sector="{start_sector}"/>\n'
            f'</data>'
        )

    def generate_firehose_reset_xml(self) -> str:
        """Generate XML to reset device from EDL to System."""
        return (
            '<?xml version="1.0" ?>\n'
            '<data>\n'
            '  <power value="reset"/>\n'
            '</data>'
        )

    def build_sahara_hello_response(self, version: int = 2) -> bytes:
        """Generate binary packet for Sahara Hello Response."""
        # Packet: [CMD 0x02 (4B)][Len 0x30 (4B)][Version (4B)][Compatible (4B)][Status (4B)][Mode (4B)][Reserved (24B)]
        pkt_len = 0x30
        status = 0x00  # Success
        mode = 0x00    # Image transfer pending
        reserved = b"\x00" * 24
        header = struct.pack("<IIIIII", self.SAHARA_CMD_HELLO_RESP, pkt_len, version, 1, status, mode)
        return header + reserved

    def get_testpoints(self) -> Dict[str, Any]:
        """Return the onboard EDL Testpoint guidance."""
        return self.TESTPOINT_DATABASE
