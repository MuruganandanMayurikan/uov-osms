@echo off
setlocal
cd /d "%~dp0"
title University of Vavuniya - OSMS

echo ==================================================
echo  University of Vavuniya - Office Status System
echo ==================================================
echo.

where py >nul 2>nul
if errorlevel 1 (
  echo ERROR: Python Launcher was not found.
  echo Install Python 3.11, 3.12, 3.13 or 3.14 from https://www.python.org/downloads/
  echo During installation, enable Python Launcher and Add Python to PATH.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo [1/5] Creating local Python environment...
  py -m venv .venv
  if errorlevel 1 goto failed
)

echo [2/5] Installing required packages...
.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto failed

echo [3/5] Applying database migrations...
.venv\Scripts\python.exe manage.py migrate
if errorlevel 1 goto failed

echo [4/5] Preparing sample departments, offices and demo accounts...
.venv\Scripts\python.exe manage.py seed_demo
if errorlevel 1 goto failed

echo [5/5] Starting the application...
start "OSMS Browser" http://127.0.0.1:8000/
.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000

goto end

:failed
echo.
echo SETUP FAILED. Read the error above.
echo Check that Python is installed and that this computer has internet access for first-time package installation.
pause
exit /b 1

:end
endlocal
