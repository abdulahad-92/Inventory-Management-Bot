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

REM Check if enhanced inventory_realistic.xlsx exists
if not exist "data\inventory_realistic.xlsx" (
    echo Creating enhanced sample inventory data...
    python create_enhanced_sample_data.py
    echo.
)

REM Check if Ollama is running
ollama list >nul 2>&1
if errorlevel 1 (
    echo Warning: Ollama is not running
    echo Please start Ollama with: ollama serve
    echo.
)

REM Start the Streamlit app
echo Starting Streamlit application (Enhanced)...
echo The app will open in your default browser at http://localhost:8501
echo.
echo Press Ctrl+C to stop the application
echo.

python -m streamlit run src\inventory_bot_enhanced.py

pause
