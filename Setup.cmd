@echo off
setlocal
cd /d "%~dp0"
echo Mira 8.1 - Windows setup
echo Downloads Python 3.12 and Ollama if missing, packages and AI models.
echo Allow about 15 GB free disk space. Existing Ollama models are reused.
if /i not "%~1"=="--yes" pause
powershell.exe -NoProfile -Command "& { $ErrorActionPreference='Stop'; function FindPython { foreach($p in @((Get-Command python.exe -ErrorAction SilentlyContinue).Source, (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'), (Join-Path $env:ProgramFiles 'Python312\python.exe'), 'C:\Python312\python.exe')) { if($p -and $p -notmatch 'WindowsApps' -and (Test-Path -LiteralPath $p)) { if((& $p -c 'import sys,struct,tkinter;print(sys.version_info[:2]==(3,12) and struct.calcsize(chr(80))==8)') -eq 'True'){return $p} } } }; function InstallPackage($id) { winget install --id $id --exact --source winget --accept-source-agreements --accept-package-agreements; if($LASTEXITCODE -ne 0){throw ('Install '+$id+' manually and rerun setup.')} }; $py=FindPython; if(!$py){InstallPackage 'Python.Python.3.12'; $py=FindPython}; if(!$py){throw 'Python 3.12 x64 with Tk is required.'}; if(!(Get-Command ollama.exe -ErrorAction SilentlyContinue) -and !(Test-Path (Join-Path $env:LOCALAPPDATA 'Programs\Ollama\ollama.exe'))){InstallPackage 'Ollama.Ollama'}; if(!(Test-Path '.venv\Scripts\python.exe')){& $py -m venv .venv; if($LASTEXITCODE){exit 1}} }"
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -X utf8 install_mira.py
if errorlevel 1 goto failed
> .mira-ready echo 8.1.0
if errorlevel 1 goto failed
echo Ready. Open Start Behen AI.cmd to launch Mira.
if /i not "%~1"=="--yes" pause
exit /b 0
:failed
echo Setup incomplete. Check the error above and rerun Setup.cmd.
if /i not "%~1"=="--yes" pause
exit /b 1
