@echo off
echo Starting Attendance Management System (Development)...
cd /d "%~dp0"
if exist .venv\Scripts\activate.bat (
    call .venv\Scripts\activate.bat
)
python app.py
pause
