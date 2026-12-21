@echo off
cd /d "%~dp0"
set "PYW=%~dp0.venv\Scripts\pythonw.exe"
if not exist "%PYW%" if exist "%~dp0deps\openvino" set "PYW=C:\Python312\pythonw.exe"
if not exist "%PYW%" (
    echo Run Setup.cmd first.
    pause
    exit /b 1
)
start "" "%PYW%" -X utf8 mira_v2.py
