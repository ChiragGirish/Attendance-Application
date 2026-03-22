@echo off
echo Starting Attendance Management System (Production)...
cd /d "%~dp0"
if exist .venv\Scripts\activate.bat (
    call .venv\Scripts\activate.bat
)
waitress-serve --host=0.0.0.0 --port=8000 app:app
pause
