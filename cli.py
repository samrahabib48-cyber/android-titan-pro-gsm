"""
Android Titan Pro Suite - Interactive Terminal Interface
A high-performance CLI for professional Android technicians and software engineers.
"""

import sys
import os
import json
from typing import Optional

from core.adb_manager import ADBManager
from core.fastboot_manager import FastbootManager
from core.qualcomm_edl import QualcommEDL
from core.mediatek_brom import MediaTekBROM
from core.samsung_odin import SamsungOdin
from core.firmware_unpacker import FirmwareUnpacker
from core.serial_at import SerialATManager
from core.driver_doctor import DriverDoctor

# Terminal color codes
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
MAGENTA = "\033[95m"
BOLD = "\033[1m"
RESET = "\033[0m"


def print_banner():
    banner = f"""{CYAN}{BOLD}
    ===================================================================
     █████╗ ███╗   ██╗██████╗ ██████╗  ██████╗ ██╗██████╗ 
    ██╔══██╗████╗  ██║██╔══██╗██╔══██╗██╔═══██╗██║██╔══██╗
    ███████║██╔██╗ ██║██║  ██║██████╔╝██║   ██║██║██║  ██║
    ██╔══██║██║╚██╗██║██║  ██║██╔══██╗██║   ██║██║██║  ██║
    ██║  ██║██║ ╚████║██████╔╝██║  ██║╚██████╔╝██║██████╔╝
    ╚═╝  ╚═╝╚═╝  ╚═══╝╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚═╝╚═════╝ 
                 ████████╗██╗████████╗ █████╗ ███╗   ██╗
                 ╚══██╔══╝██║╚══██╔══╝██╔══██╗████╗  ██║
                    ██║   ██║   ██║   ███████║██╔██╗ ██║
                    ██║   ██║   ██║   ██╔══██║██║╚██╗██║
                    ██║   ██║   ██║   ██║  ██║██║ ╚████║
                    ╚═╝   ╚═╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═══╝
    --- TITAN PRO GSM MULTI-BRAND SERVICING & REPAIR SUITE v3.5 ---
    ==================================================================={RESET}
    """
    print(banner)


class TitanCLI:
    def __init__(self):
        self.adb = ADBManager()
        self.fb = FastbootManager()
        self.edl = QualcommEDL()
        self.brom = MediaTekBROM()
        self.odin = SamsungOdin()
        self.rom = FirmwareUnpacker()
        self.serial = SerialATManager()
        self.doctor = DriverDoctor()

    def run(self):
        while True:
            print_banner()
            print(f"{BOLD}[1]{RESET} {GREEN}ADB Universal Studio{RESET} (Diagnostics, Battery, Packages, Reboot)")
            print(f"{BOLD}[2]{RESET} {GREEN}Fastboot Dynamic Studio{RESET} (GetVar, A/B Slot, FastbootD, Flash)")
            print(f"{BOLD}[3]{RESET} {CYAN}Qualcomm EDL (9008){RESET} (Sahara, Firehose, XML Parser, Testpoints)")
            print(f"{BOLD}[4]{RESET} {CYAN}MediaTek (MTK / Dimensity){RESET} (Scatter Parser, NVRAM, BROM)")
            print(f"{BOLD}[5]{RESET} {MAGENTA}Samsung Odin & MTP{RESET} (TAR.MD5, PIT Binary, CSC, AT Commands)")
            print(f"{BOLD}[6]{RESET} {YELLOW}ROM & Firmware Lab{RESET} (Payload.bin, Super Dynamic, VBMeta AVB)")
            print(f"{BOLD}[7]{RESET} {YELLOW}AT Modem & Diag Terminal{RESET} (Serial Port Scanner & Macros)")
            print(f"{BOLD}[8]{RESET} {CYAN}USB Driver Doctor{RESET} (VID/PID Scanner & Troubleshooting)")
            print(f"{BOLD}[0]{RESET} {RED}Exit Suite{RESET}\n")

            choice = input(f"{BOLD}Titan-Pro > {RESET}").strip()

            if choice == "1":
                self.menu_adb()
            elif choice == "2":
                self.menu_fastboot()
            elif choice == "3":
                self.menu_edl()
            elif choice == "4":
                self.menu_mtk()
            elif choice == "5":
                self.menu_samsung()
            elif choice == "6":
                self.menu_rom_lab()
            elif choice == "7":
                self.menu_at_terminal()
            elif choice == "8":
                self.menu_driver_doctor()
            elif choice == "0":
                print(f"\n{GREEN}Exiting Android Titan Pro Suite. Goodbye!{RESET}\n")
                break
            else:
                input(f"{RED}Invalid selection. Press Enter to continue...{RESET}")

    def menu_adb(self):
        print(f"\n{CYAN}--- ADB Universal Studio ---{RESET}")
        devices = self.adb.get_devices()
        print(f"Connected Devices: {len(devices)}")
        for d in devices:
            print(f" - Serial: {d['serial']} | State: {d['state']} | Model: {d['model']}")

        if not devices:
            print(f"{YELLOW}[DEMO MODE] Running sample inspection simulation:{RESET}")
            sample_info = {
                "brand": "Samsung / Xiaomi / Google",
                "model": "Flagship Pro Device",
                "android_version": "14 / 15",
                "sdk_level": "34",
                "security_patch": "2026-12-01",
                "cpu_abi": "arm64-v8a",
                "knox_status": "0 (Valid)"
            }
            print(json.dumps(sample_info, indent=2))
        else:
            dev_id = devices[0]["serial"]
            print(f"\nFetching hardware specs for {dev_id}...")
            info = self.adb.get_device_info(dev_id)
            print(json.dumps(info, indent=2))
            
            print(f"\nBattery status:")
            bat = self.adb.get_battery_info(dev_id)
            print(json.dumps(bat, indent=2))

        input(f"\n{BOLD}Press Enter to return to main menu...{RESET}")

    def menu_fastboot(self):
        print(f"\n{CYAN}--- Fastboot Dynamic Studio ---{RESET}")
        devices = self.fb.get_devices()
        print(f"Devices in Fastboot/FastbootD: {len(devices)}")
        for d in devices:
            print(f" - Serial: {d['serial']} | Mode: {d['mode']}")

        print(f"\nAvailable Quick Commands:")
        print(" [a] Check A/B Slot status")
        print(" [b] Switch to FastbootD (Userspace)")
        print(" [c] Flash VBMeta with AVB flags disabled")
        print(" [r] Reboot to System")
        input(f"\n{BOLD}Press Enter to return to main menu...{RESET}")

    def menu_edl(self):
        print(f"\n{CYAN}--- Qualcomm EDL 9008 Studio ---{RESET}")
        tps = self.edl.get_testpoints()
        print(f"Loaded {len(tps)} Hardware Testpoint Guides:")
        for name, data in tps.items():
            print(f"\n{BOLD}Device:{RESET} {name}")
            print(f"  Chipset: {data['chipset']} | Storage: {data['storage_type']}")
            print(f"  TestPoint: {data['tp_method']}")
            print(f"  Loader: {data['firehose_name']}")

        input(f"\n{BOLD}Press Enter to return to main menu...{RESET}")

    def menu_mtk(self):
        print(f"\n{CYAN}--- MediaTek BROM & Scatter Studio ---{RESET}")
        parts = self.brom.get_nvram_partitions()
        print(f"{BOLD}Critical Partition Backup Guide for MTK Baseband/IMEI:{RESET}")
        for p in parts:
            print(f" - {p['partition']:12} | {p['critical']:30} | {p['type']}")

        input(f"\n{BOLD}Press Enter to return to main menu...{RESET}")

    def menu_samsung(self):
        print(f"\n{MAGENTA}--- Samsung Odin & MTP Studio ---{RESET}")
        print("CSC Regional Codes Reference:")
        for csc, name in list(self.odin.CSC_CODES.items())[:8]:
            print(f" - {csc:5}: {name}")
        input(f"\n{BOLD}Press Enter to return to main menu...{RESET}")

    def menu_rom_lab(self):
        print(f"\n{YELLOW}--- ROM & Firmware Lab ---{RESET}")
        print("Supported firmware containers:")
        print(" 1. OTA payload.bin (Delta/Full OTA unpacker)")
        print(" 2. Android Super Logical Partitions (Dynamic super.img)")
        print(" 3. Samsung TAR.MD5 packages with LZ4 decompression")
        print(" 4. VBMeta AVB2 disable-verity flag generator")
        input(f"\n{BOLD}Press Enter to return to main menu...{RESET}")

    def menu_at_terminal(self):
        print(f"\n{YELLOW}--- AT Modem & Diag Terminal ---{RESET}")
        ports = self.serial.scan_ports()
        print(f"Active Serial Ports: {len(ports)}")
        for p in ports:
            print(f" - {p['port']}: {p['description']}")

        print("\nTesting AT Modem Simulation:")
        for key, cmd in [("DEVICE_INFO", "AT+DEVCONINFO"), ("READ_MODEL", "AT+GMM")]:
            resp = self.serial.simulate_at_response(cmd)
            print(f"{CYAN}> {cmd}{RESET}")
            for l in resp["lines"][1:]:
                print(f"  {l}")

        input(f"\n{BOLD}Press Enter to return to main menu...{RESET}")

    def menu_driver_doctor(self):
        print(f"\n{CYAN}--- USB Driver Doctor ---{RESET}")
        catalog = self.doctor.get_supported_modes_catalog()
        print(f"Supported Hardware VID/PID Catalog ({len(catalog)} protocols):")
        for item in catalog:
            print(f" [{item['hwid']}] {item['vendor']:10} | {item['mode']:25} | {item['name']}")

        input(f"\n{BOLD}Press Enter to return to main menu...{RESET}")


if __name__ == "__main__":
    cli = TitanCLI()
    cli.run()
