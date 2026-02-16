# Running cPanel Checker GUI

## Quick Start

### Windows Users
**Option 1: Double-click the launcher**
- Simply double-click `run-gui.bat` in the folder
- The GUI will start automatically

**Option 2: Command Prompt**
```bash
run-gui.bat
```

**Option 3: PowerShell**
```powershell
.\run-gui.bat
```

### Linux/macOS Users
**Option 1: Make script executable and run**
```bash
chmod +x run-gui.sh
./run-gui.sh
```

**Option 2: Run with bash**
```bash
bash run-gui.sh
```

### WSL (Windows Subsystem for Linux)
```bash
./run-gui.sh
```

---

## What These Scripts Do

Both `run-gui.bat` and `run-gui.sh` will:

1. ✓ Check if Python 3.8+ is installed
2. ✓ Verify all required dependencies are present
3. ✓ Automatically install missing packages (if needed)
4. ✓ Start the cPanel Checker GUI application
5. ✓ Display helpful error messages if something goes wrong

---

## Manual Installation (if scripts fail)

If the launcher scripts don't work, you can install dependencies manually:

```bash
pip install -r requirements-gui.txt
```

Then start the GUI:

```bash
python cpanel-checker-gui.py
```

---

## Requirements

- **Python 3.8** or higher
- **pip** package manager
- See `requirements-gui.txt` for Python dependencies

---

## Troubleshooting

### "Python is not installed"
- Install Python from https://python.org
- **Important on Windows**: Check "Add Python to PATH" during installation
- Verify by opening a new terminal and running: `python --version`

### "Module not found" errors
- Run the install command manually:
  ```bash
  pip install -r requirements-gui.txt
  ```

### Permission Denied (on Linux/macOS)
- Make the script executable:
  ```bash
  chmod +x run-gui.sh
  ```

### Script won't run on Windows
- Try right-clicking `run-gui.bat` and select "Run as Administrator"
- Or use Command Prompt/PowerShell directly

---

## Creating a Desktop Shortcut

### Windows
1. Right-click `run-gui.bat`
2. Send to → Desktop (create shortcut)
3. You can now double-click the shortcut on your desktop

### macOS
1. Open Finder
2. Create an Automator application that runs the bash script
3. Or create a shell script alias

---

## Running in the Background

### Windows
Create a file `run-gui-background.bat`:
```batch
@echo off
start "" python cpanel-checker-gui.py
```

### Linux/macOS
```bash
nohup ./run-gui.sh &
```

Or:
```bash
./run-gui.sh > /dev/null 2>&1 &
```
