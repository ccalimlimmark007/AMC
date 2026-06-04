@echo off
setlocal enabledelayedexpansion

echo --------------------------------------------------
echo AMC project setup for VS Code
echo --------------------------------------------------

REM Check Python availability
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not on PATH.
    echo Install Python 3.10+ and enable the "Add Python to PATH" option.
    pause
    exit /b 1
)

REM Create virtual environment if needed
if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment in .venv...
    python -m venv .venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment.
        pause
        exit /b 1
    )
) else (
    echo Virtual environment already exists.
)

REM Activate virtual environment
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment.
    pause
    exit /b 1
)

echo Upgrading pip...
python -m pip install --upgrade pip >nul 2>&1
if errorlevel 1 (
    echo ERROR: pip upgrade failed.
    pause
    exit /b 1
)

echo Installing required Python packages...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Package installation failed.
    pause
    exit /b 1
)

echo Verifying tkinter availability...
python -c "import tkinter" >nul 2>&1
if errorlevel 1 (
    echo WARNING: tkinter is not available in this Python installation.
    echo Install Python with Tcl/Tk support or reinstall using the official Windows installer.
) else (
    echo tkinter is available.
)

echo
echo Setup complete.
echo To start using the project:
echo   1) call .venv\Scripts\activate.bat
echo   2) python BisectionGUI.py
echo
echo If you want to run console versions instead, use python Bisection.py, Newtons.py, or Secant.py.
pause
