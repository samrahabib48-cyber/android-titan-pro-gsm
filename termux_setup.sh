#!/data/data/com.termux/files/usr/bin/bash
# Android Titan Pro GSM Suite v6.0 — Termux One-Click Setup & Launcher
# Zero pip compilation needed (uses built-in Python stdlib lite_server.py!)
set -e

echo "============================================================"
echo "  ⚡ Titan Pro GSM Suite v6.0 — Android Termux Setup"
echo "============================================================"

if command -v pkg >/dev/null 2>&1; then
  echo "[1/3] Updating ALL Termux packages (prevents libprotobuf/adb ABI mismatch)..."
  pkg update -y
  pkg upgrade -y -o Dpkg::Options::="--force-confold"
  echo "[2/3] Installing python & android-tools (+ libprotobuf sync)..."
  pkg install -y python android-tools libprotobuf abseil-cpp git
  pkg reinstall -y android-tools libprotobuf >/dev/null 2>&1 || true
else
  echo "[INFO] Not running inside Termux; skipping pkg install."
fi

echo "[3/3] Starting Titan Pro Zero-Dependency Server on http://127.0.0.1:8000"
echo "      No pydantic-core / Rust build needed!"
echo "      Open http://127.0.0.1:8000 in Chrome on your Android phone."
python3 main.py --server --lite --port 8000
