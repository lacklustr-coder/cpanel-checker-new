# Launcher Files Summary

## Files Created

### **1. run-gui.bat** (Windows Batch)
- **Best for**: Windows users
- **How to use**: Double-click the file
- **Features**:
  - Automatically checks Python installation
  - Verifies all dependencies
  - Installs missing packages
  - Shows helpful error messages

### **2. run-gui.sh** (Bash Script)
- **Best for**: Linux, macOS, and WSL users
- **How to use**: 
  ```bash
  chmod +x run-gui.sh    # First time only
  ./run-gui.sh
  ```
- **Features**:
  - Cross-platform compatible
  - POSIX shell syntax
  - Colored output for easy reading
  - Graceful error handling

### **3. launcher.py** (Universal Python)
- **Best for**: Any platform, most reliable
- **How to use**:
  ```bash
  python launcher.py
  ```
- **Features**:
  - Works everywhere (Windows/Linux/macOS)
  - Pure Python, no dependencies
  - Automatic pip install support
  - Best fallback option

### **4. create-shortcut.py** (Windows Only)
- **Best for**: Creating Desktop shortcuts on Windows
- **How to use**:
  ```bash
  python create-shortcut.py
  ```
- **Creates**: Desktop shortcut for easy one-click launch
- **Features**:
  - Uses pywin32 or PowerShell
  - Automatically installs pywin32 if needed
  - Sets working directory correctly

---

## Quick Start by Platform

### Windows
```bash
# Option 1: Double-click
run-gui.bat

# Option 2: Command Prompt
cmd /c run-gui.bat

# Option 3: Create Desktop shortcut first
python create-shortcut.py
# Then double-click "cPanel Checker" on Desktop
```

### Linux / macOS / WSL
```bash
# Make executable (first time)
chmod +x run-gui.sh

# Run
./run-gui.sh
```

### Any Platform
```bash
python launcher.py
```

---

## What Each Launcher Does

All launchers automatically:
1. ✓ Check Python 3.8+ is installed
2. ✓ Verify dependencies from requirements-gui.txt
3. ✓ Install missing packages via pip
4. ✓ Start cpanel-checker-gui.py
5. ✓ Display helpful error messages

---

## Desktop Shortcut (Windows)

### Automatic Method:
```bash
python create-shortcut.py
```

### Manual Method:
1. Right-click `run-gui.bat`
2. "Send to" → "Desktop (create shortcut)"

### Custom Icon:
- Right-click shortcut → Properties
- Change icon from `run-gui.bat`

---

## Environment Variables

**Note**: The following environment variables are documented for future implementation but are not currently supported by the launcher scripts:

```bash
# Override Python command (planned feature)
export PYTHON_CMD=python3    # Linux/macOS
set PYTHON_CMD=python3       # Windows

# Skip dependency check (planned feature - not recommended)
export SKIP_CHECK=1

# Run with verbose output (planned feature)
export VERBOSE=1
```

---

## Troubleshooting

### "Python not found"
- Install from https://python.org
- Windows: Check "Add Python to PATH"
- Verify: `python --version`

### "Module not found"
```bash
pip install -r requirements-gui.txt
```

### "Permission denied" (Linux/macOS)
```bash
chmod +x run-gui.sh
./run-gui.sh
```

### "batch file is not recognized" (Windows)
- Use full path: `C:\path\to\run-gui.bat`
- Or use Python launcher: `python launcher.py`

---

## Best Practices

1. **Windows**: Use `run-gui.bat` (simplest)
2. **Linux/macOS**: Use `run-gui.sh` (native)
3. **Unsure**: Use `launcher.py` (most reliable)
4. **Desktop shortcut**: Run `create-shortcut.py` once

---

## File Locations

Ensure you're running from the cpanel-checker directory:

```
cpanel-checker/
├── run-gui.bat          ← Windows launcher
├── run-gui.sh           ← Unix launcher
├── launcher.py          ← Universal launcher
├── create-shortcut.py   ← Windows shortcut creator
├── cpanel-checker-gui.py     ← Main GUI app
├── cpanel-checker.py         ← Core checker
├── requirements-gui.txt      ← Python dependencies
└── ... other files
```

---

## Additional Resources

- **LAUNCH_GUIDE.md** - Complete launch instructions
- **RUNNING.md** - Detailed running guide
- **README.md** - Project documentation
- **requirements-gui.txt** - Python dependencies list

---

## Support

If launchers don't work:

1. Try `python launcher.py`
2. Install dependencies manually: `pip install -r requirements-gui.txt`
3. Run directly: `python cpanel-checker-gui.py`
4. Check Python version: `python --version` (need 3.8+)

All launchers create a good user experience and handle errors gracefully!
