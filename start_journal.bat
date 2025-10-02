@echo off
REM Bayesian Brain Journal GUI Launcher for Windows

echo 🧠 Launching Bayesian Brain Journal GUI...

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.
    pause
    exit /b 1
)

REM Check if tkinter is available
python -c "import tkinter" >nul 2>&1
if errorlevel 1 (
    echo ❌ tkinter not available. Please ensure tkinter is installed with Python.
    pause
    exit /b 1
)

REM Change to script directory
cd /d "%~dp0"

REM Launch the GUI
echo ✅ Starting GUI application...
python launch_gui.py

echo 👋 GUI closed. Happy journaling!
pause
