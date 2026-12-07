@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo First run setup is required. Please double-click RUN_OSMS.bat first.
  pause
  exit /b 1
)
.venv\Scripts\python.exe manage.py migrate
if errorlevel 1 pause & exit /b 1
start "OSMS Browser" http://127.0.0.1:8000/
.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
endlocal
