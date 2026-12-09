@echo off
chcp 65001 >nul
title Studio Tool - ghep giong doc va xuat MP4
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  echo [LOI] Chua cai Python. Tai tai https://www.python.org/downloads/ ^(nho tick "Add python.exe to PATH"^).
  pause
  exit /b 1
)
where ffmpeg >nul 2>nul
if errorlevel 1 (
  echo Chua co FFmpeg - dang cai bang winget...
  winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
  echo Cai xong FFmpeg. Hay DONG cua so nay va bam lai Tao_phim_MP4.bat
  pause
  exit /b 0
)
python -m pip install --quiet --disable-pip-version-check edge-tts pyttsx3
python studio_mux.py %*
