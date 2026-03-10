@echo off
REM Build script for Windows - double-click to run
echo Building VoiceChat P2P...
call venv\Scripts\activate
pip install pyinstaller
python build.py
pause