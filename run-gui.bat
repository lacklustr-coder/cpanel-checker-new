@echo off
setlocal enabledelayedexpansion

REM cPanel Checker GUI Launcher for Windows
REM This script checks dependencies and starts the GUI application

cls
echo.
echo ============================================
echo     cPanel Checker GUI - Launcher
echo ============================================
echo.

REM Check if Python is installed
echo [*] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [X] ERROR: Python is not installed or not in PATH.
    echo.
    echo Please install Python 3.8+ from https://python.org
    echo Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo [+] Python found: %PYTHON_VERSION%
echo.

REM Check if GUI file exists
if not exist "cpanel-checker-gui.py" (
    echo [X] ERROR: cpanel-checker-gui.py not found
    echo Please ensure you're running this from the cpanel-checker directory
    echo.
    pause
    exit /b 1
)

REM Check if required packages are installed
echo [*] Checking dependencies...
python -c "import customtkinter; import PIL; import matplotlib" >nul 2>&1
if errorlevel 1 (
    echo [!] Installing required packages...
    echo.
    if not exist "requirements-gui.txt" (
        echo [X] ERROR: requirements-gui.txt not found
        echo.
        pause
        exit /b 1
    )
    
    pip install -r requirements-gui.txt
    if errorlevel 1 (
        echo.
        echo [X] ERROR: Failed to install dependencies.
        echo Please run manually: pip install -r requirements-gui.txt
        echo.
        pause
        exit /b 1
    )
)

echo [+] All dependencies installed
echo.

REM Start the GUI
echo [+] Starting cPanel Checker GUI...
echo.

python cpanel-checker-gui.py
set GUI_EXIT_CODE=%errorlevel%

echo.
if %GUI_EXIT_CODE% equ 0 (
    echo [+] GUI closed successfully
) else (
    echo [X] GUI exited with error code: %GUI_EXIT_CODE%
)

echo.
pause
exit /b %GUI_EXIT_CODE%
