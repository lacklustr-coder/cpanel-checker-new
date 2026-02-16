@echo off
setlocal enabledelayedexpansion
for /f "tokens=*" %%i in ('python -c "import sys; print(sys.executable)"') do set PYTHON_PATH=%%i

if "%PYTHON_PATH%"=="" (
    echo Python not found in PATH. Please install Python.
    pause
    exit /b 1
)

cd /d "%~dp0"
start "" "%PYTHON_PATH%" wordpress-checker-gui.py
