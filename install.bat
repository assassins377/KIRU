@echo off
setlocal
cd /d "%~dp0"
set "PYVER="
py -3.12 --version >nul 2>&1 && set "PYVER=-3.12"
if not defined PYVER py -3.11 --version >nul 2>&1 && set "PYVER=-3.11"
if not defined PYVER (
  echo Python 3.11 or 3.12 is required. Install one from python.org.
  pause
  exit /b 1
)
py %PYVER% -m venv .venv || exit /b 1
".venv\Scripts\python.exe" -m pip install --upgrade pip || exit /b 1
".venv\Scripts\python.exe" -m pip install -e . || exit /b 1
echo.
echo KIRU installed. Install FFmpeg and run start.bat.
pause
