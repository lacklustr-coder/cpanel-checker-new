#!/bin/bash

# cPanel Checker GUI Launcher
# This script checks dependencies and starts the GUI application

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "╔════════════════════════════════════════════╗"
echo "║    cPanel Checker GUI - Launcher           ║"
echo "╚════════════════════════════════════════════╝"
echo

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Python is installed
echo -e "${YELLOW}[*]${NC} Checking Python installation..."
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo -e "${RED}[✗]${NC} ERROR: Python is not installed."
    echo "Please install Python 3.8+ from https://python.org"
    exit 1
fi

# Use python3 if available, otherwise python
PYTHON_CMD="python3"
if ! command -v python3 &> /dev/null; then
    PYTHON_CMD="python"
fi

echo -e "${GREEN}[✓]${NC} Python found: $($PYTHON_CMD --version)"
echo

# Check if GUI file exists
if [ ! -f "cpanel-checker-gui.py" ]; then
    echo -e "${RED}[✗]${NC} ERROR: cpanel-checker-gui.py not found in $SCRIPT_DIR"
    exit 1
fi

# Check if required packages are installed
echo -e "${YELLOW}[*]${NC} Checking dependencies..."
$PYTHON_CMD -c "import customtkinter; import PIL; import matplotlib" &> /dev/null
if [ $? -ne 0 ]; then
    echo -e "${YELLOW}[!]${NC} Installing required packages..."
    if [ -f "requirements-gui.txt" ]; then
        pip_cmd="pip3"
        if ! command -v pip3 &> /dev/null; then
            pip_cmd="pip"
        fi
        
        if ! $pip_cmd install -r requirements-gui.txt; then
            echo -e "${RED}[✗]${NC} ERROR: Failed to install dependencies."
            echo "Please run manually: $pip_cmd install -r requirements-gui.txt"
            exit 1
        fi
    else
        echo -e "${RED}[✗]${NC} ERROR: requirements-gui.txt not found"
        exit 1
    fi
fi

echo -e "${GREEN}[✓]${NC} All dependencies installed"
echo

# Start the GUI
echo -e "${GREEN}[✓]${NC} Starting cPanel Checker GUI..."
echo

# Handle Ctrl+C gracefully
trap 'echo -e "\n${YELLOW}[*]${NC} GUI closed by user"; exit 0' SIGINT

$PYTHON_CMD cpanel-checker-gui.py
exit_code=$?

if [ $exit_code -eq 0 ]; then
    echo -e "${GREEN}[✓]${NC} GUI closed successfully"
else
    echo -e "${RED}[✗]${NC} GUI exited with error code: $exit_code"
fi

exit $exit_code
