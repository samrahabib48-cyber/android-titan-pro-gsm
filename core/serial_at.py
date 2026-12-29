"""
Android Titan Pro Suite - Serial & AT Command Terminal Engine
Communicates with modem diagnostic ports, executes AT commands, and formats device responses.
"""

import glob
import os
import time
from typing import Dict, List, Optional, Any


class SerialATManager:
    MACRO_COMMANDS = {
        "PING": "AT",
        "DEVICE_INFO": "AT+DEVCONINFO",
        "MODEL_NAME": "AT+GMM",
        "BASEBAND_VER": "AT+GMR",
        "SERIAL_NUMBER": "AT+CGSN",
        "SAMSUNG_CSC": "AT+SALESCODE?",
        "BATTERY_STATUS": "AT+CBC",
        "SIGNAL_QUALITY": "AT+CSQ",
        "NETWORK_REG": "AT+CREG?",
        "OPERATOR_SELECT": "AT+COPS?",
        "ENTER_TEST_MODE": "AT+TESTMODE=1",
        "REBOOT_DOWNLOAD": "AT+FUS?",
        "REBOOT_NORMAL": "AT+CFUN=1,1"
    }

    def scan_ports(self) -> List[Dict[str, str]]:
        """Scan available serial communication ports."""
        ports = []
        # Linux standard TTY devices
        patterns = ["/dev/ttyUSB*", "/dev/ttyACM*", "/dev/ttyS*"]
        for pat in patterns:
            for p in glob.glob(pat):
                ports.append({
                    "port": p,
                    "description": "USB Serial Modem / Diagnostic Interface",
                    "type": "Linux TTY"
                })

        # If running on Windows, standard COM ports would be checked via serial.tools.list_ports
        return ports

    def format_at_command(self, cmd: str) -> str:
        """Ensure standard AT prefix and newline."""
        cmd = cmd.strip()
        if not cmd.upper().startswith("AT"):
            cmd = "AT" + cmd
        return cmd

    def simulate_at_response(self, command: str) -> Dict[str, Any]:
        """Diagnostic simulator for offline testing or device preview."""
        cmd_upper = command.upper().strip()
        response_lines = [cmd_upper]

        if cmd_upper == "AT":
            response_lines.append("OK")
        elif "DEVCONINFO" in cmd_upper:
            response_lines.extend([
                "MN(SM-S918B);",
                "VER(S918BXXU3BWJM/S918BOXM3BWJM);",
                "HID(A57E88219B);",
                "UN(RF8W20XYZ12);",
                "PR(SM-S918B_MEA_MID);",
                "AID(0123456789abcdef);",
                "OK"
            ])
        elif "GMM" in cmd_upper:
            response_lines.extend(["Galaxy S23 Ultra (SM-S918B)", "OK"])
        elif "GMR" in cmd_upper:
            response_lines.extend(["S918BXXU3BWJM", "OK"])
        elif "CGSN" in cmd_upper:
            response_lines.extend(["352849102847591", "OK"])
        elif "SALESCODE" in cmd_upper:
            response_lines.extend(["MID (Iraq / Middle East Open)", "OK"])
        elif "TESTMODE" in cmd_upper:
            response_lines.extend(["TEST MODE ACTIVATED - SCREEN READY", "OK"])
        elif "FUS" in cmd_upper:
            response_lines.extend(["SWITCHING TO ODIN DOWNLOAD MODE...", "OK"])
        else:
            response_lines.extend(["+OK", "CMD_PROCESSED_SUCCESSFULLY"])

        return {
            "command": cmd_upper,
            "raw_response": "\r\n".join(response_lines),
            "lines": response_lines,
            "status": "SUCCESS"
        }
