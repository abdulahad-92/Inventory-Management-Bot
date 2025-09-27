@echo off
echo Starting Rising Stars Enhanced Inventory Bot...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.10+ from https://python.org
    pause
    exit /b 1
)

REM Run the main launcher
python run_app.py

pause
