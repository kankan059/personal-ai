@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" goto prepare
if exist ".mira-ready" goto launch
:prepare
call Setup.cmd
if errorlevel 1 exit /b 1
:launch
start "" ".venv\Scripts\pythonw.exe" -X utf8 mira_v4.py
