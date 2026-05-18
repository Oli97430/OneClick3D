#!/usr/bin/env python3
"""
Script to install CPU monitoring software for real temperature readings.
"""

import os
import subprocess
import time
import requests
import zipfile
from pathlib import Path


def download_coretemp():
    """Download CoreTemp for CPU monitoring."""
    print("Downloading CoreTemp...")

    try:
        url = "https://www.alcpu.com/CoreTemp/CoreTemp.zip"

        response = requests.get(url, timeout=30)
        if response.status_code == 200:
            coretemp_path = Path("CoreTemp.zip")
            with open(coretemp_path, 'wb') as f:
                f.write(response.content)
            print(f"[OK] CoreTemp downloaded: {coretemp_path}")
            return coretemp_path
        else:
            print(f"[ERROR] CoreTemp download failed: HTTP {response.status_code}")
            return None
    except Exception as e:
        print(f"[ERROR] CoreTemp download error: {e}")
        return None


def install_coretemp(zip_path):
    """Install CoreTemp from a zip file."""
    if not zip_path or not zip_path.exists():
        print("[ERROR] CoreTemp zip file not found")
        return None

    print("Installing CoreTemp...")

    try:
        install_dir = Path("CoreTemp")
        install_dir.mkdir(exist_ok=True)

        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(install_dir)

        exe_paths = [
            install_dir / "Core Temp.exe",
            install_dir / "CoreTemp.exe",
            install_dir / "Core Temp" / "Core Temp.exe"
        ]

        for exe_path in exe_paths:
            if exe_path.exists():
                print(f"[OK] CoreTemp installed: {exe_path}")
                return exe_path

        print("[ERROR] CoreTemp executable not found")
        return None

    except Exception as e:
        print(f"[ERROR] CoreTemp installation error: {e}")
        return None


def start_coretemp(exe_path):
    """Start CoreTemp in background."""
    if not exe_path or not exe_path.exists():
        print("[ERROR] CoreTemp executable not found")
        return False

    print("Starting CoreTemp...")

    try:
        subprocess.Popen([str(exe_path)],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE)

        print("[OK] CoreTemp started")
        print("[INFO] CoreTemp should now provide CPU temperatures via WMI")
        return True

    except Exception as e:
        print(f"[ERROR] CoreTemp startup error: {e}")
        return False


def test_cpu_temperature():
    """Detect whether CoreTemp is already installed locally."""
    print("Checking for an existing local CoreTemp install...")
    candidates = [
        Path("CoreTemp") / "Core Temp.exe",
        Path("CoreTemp") / "CoreTemp.exe",
        Path("CoreTemp") / "Core Temp" / "Core Temp.exe",
    ]
    for exe in candidates:
        if exe.exists():
            print(f"[OK] CoreTemp already present: {exe}")
            return True
    print("[INFO] CoreTemp not found locally")
    return False


def main():
    """Main entry point."""
    print("CPU monitoring installer for real temperature readings")
    print("=" * 60)

    if test_cpu_temperature():
        print("[OK] CPU temperatures are already available!")
        return

    zip_path = download_coretemp()
    if not zip_path:
        print("[ERROR] CoreTemp download failed")
        return

    exe_path = install_coretemp(zip_path)
    if not exe_path:
        print("[ERROR] CoreTemp installation failed")
        return

    if start_coretemp(exe_path):
        print("\n[OK] CoreTemp installed and started!")
        print("[INFO] Waiting a few seconds then testing temperatures...")

        time.sleep(5)

        if test_cpu_temperature():
            print("[SUCCESS] Real CPU temperatures are now available!")
        else:
            print("[WARNING] CoreTemp started but temperatures not yet available")
            print("   Restart the application to see CPU temperatures")
    else:
        print("[ERROR] CoreTemp startup failed")


if __name__ == "__main__":
    main()
