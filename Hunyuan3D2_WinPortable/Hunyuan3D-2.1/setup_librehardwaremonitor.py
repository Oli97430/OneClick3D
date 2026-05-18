#!/usr/bin/env python3
"""
Script to download and configure LibreHardwareMonitor automatically.
"""

import os
import subprocess
import requests
from pathlib import Path


def download_librehardwaremonitor():
    """Download LibreHardwareMonitor from GitHub releases."""
    print("[INFO] Downloading LibreHardwareMonitor...")

    lhm_dir = Path("LibreHardwareMonitor")
    lhm_dir.mkdir(exist_ok=True)

    # Download URL (source archive fallback removed — it doesn't contain a compiled exe)
    urls = [
        "https://github.com/LibreHardwareMonitor/LibreHardwareMonitor/releases/download/v0.9.3/LibreHardwareMonitor-net472.zip",
    ]

    for url in urls:
        try:
            print(f"Attempting download from: {url}")
            response = requests.get(url, timeout=30)
            if response.status_code == 200:
                zip_path = lhm_dir / "LibreHardwareMonitor.zip"
                with open(zip_path, 'wb') as f:
                    f.write(response.content)
                print(f"[OK] Download successful: {zip_path}")
                return zip_path
        except Exception as e:
            print(f"[ERROR] Error with {url}: {e}")
            continue

    print("[ERROR] Unable to download LibreHardwareMonitor")
    return None


def extract_and_setup(zip_path):
    """Extract and set up LibreHardwareMonitor."""
    if not zip_path or not zip_path.exists():
        print("[ERROR] ZIP file not found")
        return None

    print("[INFO] Extracting LibreHardwareMonitor...")

    try:
        import zipfile
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(zip_path.parent)
        print("[OK] Extraction complete")

        exe_paths = [
            zip_path.parent / "LibreHardwareMonitor.exe",
            zip_path.parent / "LibreHardwareMonitor-master" / "LibreHardwareMonitor.exe",
            zip_path.parent / "LibreHardwareMonitor" / "LibreHardwareMonitor.exe"
        ]

        for exe_path in exe_paths:
            if exe_path.exists():
                print(f"[OK] Executable found: {exe_path}")
                return exe_path

        print("[ERROR] LibreHardwareMonitor.exe not found")
        return None

    except Exception as e:
        print(f"[ERROR] Extraction error: {e}")
        return None


def start_librehardwaremonitor(exe_path):
    """Start LibreHardwareMonitor with the web server enabled."""
    if not exe_path or not exe_path.exists():
        print("[ERROR] Executable not found")
        return False

    print("[INFO] Starting LibreHardwareMonitor...")

    try:
        process = subprocess.Popen([str(exe_path)],
                                     stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE)

        print("[OK] LibreHardwareMonitor started")
        print("[INFO] To enable the web server:")
        print("   1. In LibreHardwareMonitor, go to Options")
        print("   2. Select 'Remote Web Server'")
        print("   3. Check 'Enable'")
        print("   4. The server will be accessible at http://localhost:8085")

        return True

    except Exception as e:
        print(f"[ERROR] Startup error: {e}")
        return False


def check_web_server():
    """Check if the LibreHardwareMonitor web server is active."""
    print("[INFO] Checking LibreHardwareMonitor web server...")

    try:
        response = requests.get("http://localhost:8085", timeout=5)
        if response.status_code == 200:
            print("[OK] LibreHardwareMonitor web server active at http://localhost:8085")
            return True
        else:
            print(f"[WARNING] Web server not accessible (status: {response.status_code})")
            return False
    except requests.exceptions.RequestException:
        print("[WARNING] LibreHardwareMonitor web server not accessible")
        print("   Make sure you have enabled 'Remote Web Server' in LibreHardwareMonitor")
        return False


def main():
    """Main entry point."""
    print("Automatic LibreHardwareMonitor setup for OneClick3D-2.1")
    print("=" * 70)

    if check_web_server():
        print("[OK] LibreHardwareMonitor is already configured and active!")
        return

    zip_path = download_librehardwaremonitor()
    if not zip_path:
        print("[ERROR] Download failed")
        return

    exe_path = extract_and_setup(zip_path)
    if not exe_path:
        print("[ERROR] Extraction failed")
        return

    if start_librehardwaremonitor(exe_path):
        print("\n[OK] Setup complete!")
        print("[INFO] Next steps:")
        print("   1. LibreHardwareMonitor should open")
        print("   2. Enable the web server in Options -> Remote Web Server")
        print("   3. Refresh the OneClick3D-2.1 application")
        print("   4. The monitoring widget will appear automatically")
    else:
        print("[ERROR] Startup failed")


if __name__ == "__main__":
    main()
