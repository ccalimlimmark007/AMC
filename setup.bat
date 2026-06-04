@echo off
setlocal

echo ================================================
echo Numerical Methods Solver Dependency Setup
echo ================================================

set "PYTHON_CMD=python"
where python >nul 2>&1
if errorlevel 1 (
    where py >nul 2>&1
    if errorlevel 1 (
        echo ERROR: Python 3 is not installed or not on PATH.
        echo Please install Python 3.11+ and add it to your PATH.
        pause
        exit /b 1
    )
    set "PYTHON_CMD=py -3"
)

%PYTHON_CMD% --version
if errorlevel 1 (
    echo ERROR: Failed to query Python version.
    pause
    exit /b 1
)

echo.
echo Upgrading pip...
%PYTHON_CMD% -m pip install --upgrade pip
if errorlevel 1 (
    echo ERROR: pip upgrade failed.
    pause
    exit /b 1
)

echo.
echo Creating virtual environment in .venv...
%PYTHON_CMD% -m venv .venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment.
    pause
    exit /b 1
)

call ".venv\Scripts\activate"
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment.
    pause
    exit /b 1
)

echo.
echo Upgrading pip inside .venv...
python -m pip install --upgrade pip
if errorlevel 1 (
    echo ERROR: pip upgrade inside virtual environment failed.
    pause
    exit /b 1
)

echo.
echo Installing required Python packages...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Package installation failed.
    pause
    exit /b 1
)

echo.
echo Setup complete!
echo Activate the environment with:
echo    .venv\Scripts\activate
echo Then run the app with:
echo    python app.py
pause
