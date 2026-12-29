#!/data/data/com.termux/files/usr/bin/bash
# Android Titan Pro GSM Suite v6.0 — Termux One-Click Setup & Server Launcher
set -e

echo "============================================================"
echo "  ⚡ Titan Pro GSM Suite v6.0 — Android Termux Setup"
echo "============================================================"

if command -v pkg >/dev/null 2>&1; then
  echo "[1/3] Updating Termux packages & installing python + android-tools..."
  pkg update -y
  pkg install -y python android-tools git
else
  echo "[INFO] Not running inside Termux; checking python3..."
fi

echo "[2/3] Installing Python dependencies..."
pip install --upgrade pip >/dev/null 2>&1 || true
pip install -r requirements.txt

echo "[3/3] Starting Titan Pro local API & Web UI on http://127.0.0.1:8000"
echo "      Open http://127.0.0.1:8000 in Chrome on your Android phone."
python3 main.py --server --port 8000
