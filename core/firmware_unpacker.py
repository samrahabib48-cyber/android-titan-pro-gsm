"""
Android Titan Pro Suite - Firmware Unpacker & ROM Lab Engine
Handles payload.bin analysis, super.img logical partition inspection,
LZ4 stream decompression, and VBMeta AVB flag patching.
"""

import struct
import os
from typing import Dict, List, Optional, Any


class FirmwareUnpacker:
    PAYLOAD_MAGIC = b"CrAU"
    SPARSE_MAGIC = 0xED26FF3A
    LP_METADATA_MAGIC = 0x616C674C  # "Lgla"

    def inspect_payload_bin(self, file_path: str) -> Dict[str, Any]:
        """Inspect OTA payload.bin header and structure."""
        if not os.path.exists(file_path):
            return {"valid": False, "error": f"File not found: {file_path}"}

        size = os.path.getsize(file_path)
        with open(file_path, "rb") as f:
            magic = f.read(4)
            if magic != self.PAYLOAD_MAGIC:
                return {
                    "valid": False,
                    "error": f"Invalid magic: {magic} (Expected CrAU). Not a valid Android OTA payload."
                }

            file_format_version = struct.unpack(">Q", f.read(8))[0]
            manifest_size = struct.unpack(">Q", f.read(8))[0]

        return {
            "valid": True,
            "filename": os.path.basename(file_path),
            "file_size_gb": f"{size / (1024**3):.2f} GB",
            "format_version": file_format_version,
            "manifest_size_bytes": manifest_size,
            "recommended_tool": "Android Titan Payload Extractor (delta-generator / protobuf decoder)"
        }

    def inspect_image_type(self, file_path: str) -> Dict[str, Any]:
        """Detect underlying container type: Sparse, Super Logical, EROFS, EXT4, or LZ4."""
        if not os.path.exists(file_path):
            return {"error": "File does not exist"}

        size = os.path.getsize(file_path)
        with open(file_path, "rb") as f:
            header = f.read(16)

        if len(header) < 4:
            return {"error": "File too small"}

        magic_u32 = struct.unpack("<I", header[0:4])[0]
        detected = "Unknown Raw Binary"

        if magic_u32 == self.SPARSE_MAGIC:
            detected = "Android Sparse Image (simg2img required)"
        elif magic_u32 == self.LP_METADATA_MAGIC:
            detected = "Android Super Dynamic Partition (lpunpack compatible)"
        elif header.startswith(b"\x04\x22\x4D\x18"):
            detected = "LZ4 Frame Compression (Samsung Firmware)"
        elif header.startswith(b"ANDROID!"):
            detected = "Android Boot Image (Kernel + Ramdisk)"
        elif header.startswith(b"AVB0"):
            detected = "Android VBMeta (Android Verified Boot 2.0)"
        elif len(header) >= 16 and header[10:12] == b"\x53\xef":
            detected = "EXT4 Filesystem Image"
        elif header.startswith(b"\xe2\xe1\xf5\xe0"):
            detected = "EROFS (Enhanced Read-Only Filesystem)"

        return {
            "filename": os.path.basename(file_path),
            "size_mb": f"{size / (1024 * 1024):.2f} MB",
            "detected_format": detected,
            "header_hex": header.hex()[:32]
        }

    def calculate_vbmeta_patch(self, vbmeta_path: str) -> Dict[str, Any]:
        """Analyze vbmeta.img and return AVB disable flags and patch offsets."""
        if not os.path.exists(vbmeta_path):
            return {"valid": False, "error": "VBMeta file not found"}

        with open(vbmeta_path, "rb") as f:
            data = f.read(256)

        if not data.startswith(b"AVB0"):
            return {"valid": False, "error": "Not a valid AVB 2.0 VBMeta image (Missing AVB0 magic)"}

        # Offset 123 (0x7B) in AVB0 header is the flags byte
        # Flag 0x01 = AVB_VBMETA_IMAGE_FLAGS_HASHTREE_DISABLED
        # Flag 0x02 = AVB_VBMETA_IMAGE_FLAGS_VERIFICATION_DISABLED
        current_flags = data[123]
        verity_disabled = bool(current_flags & 0x01)
        verification_disabled = bool(current_flags & 0x02)

        return {
            "valid": True,
            "filename": os.path.basename(vbmeta_path),
            "current_flags_hex": f"0x{current_flags:02X}",
            "verity_disabled": verity_disabled,
            "verification_disabled": verification_disabled,
            "fastboot_patch_command": f"fastboot --disable-verity --disable-verification flash vbmeta {os.path.basename(vbmeta_path)}",
            "recommended_flag_hex": "0x03 (Both Disabled - DM-Verity & Verification Off)"
        }
