#!/usr/bin/env python3
"""
Build standalone executable for VoiceChat P2P using PyInstaller.
Usage: python build.py
"""

import subprocess
import sys
import os
import shutil

def ensure_pyinstaller():
    """Install PyInstaller if not present."""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "show", "pyinstaller"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        print("PyInstaller not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

def clean():
    """Remove previous build artifacts."""
    for folder in ["build", "dist"]:
        if os.path.exists(folder):
            shutil.rmtree(folder)
    spec_file = "VoiceChat.spec"
    if os.path.exists(spec_file):
        os.remove(spec_file)

def build():
    """Run PyInstaller to create standalone executable."""
    options = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",                 # Single executable
        "--name", "VoiceChat",       # Output name
        "--clean",                   # Clean cache
        # "--windowed",              # Uncomment to hide console on Windows
        "main.py"
    ]

    print("Building with PyInstaller...")
    subprocess.check_call(options)

    exe_name = "VoiceChat" + (".exe" if sys.platform == "win32" else "")
    print(f"\n[OK] Build successful! Executable: dist/{exe_name}")
    print("Size: ~30-40 MB (includes Python + dependencies)")
    print("\nTo distribute:")
    print(f"  - Copy dist/VoiceChat{'' if sys.platform == 'win32' else ''} to other {sys.platform} machines")
    print("  - No Python or dependencies needed on target!")

def main():
    # Ensure we're in the right directory
    if not os.path.exists("main.py"):
        print("Error: main.py not found. Run this script from the voice_chat directory.")
        sys.exit(1)

    ensure_pyinstaller()
    clean()
    build()

if __name__ == "__main__":
    main()
