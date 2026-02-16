# 🚀 How to Launch cPanel Checker GUI

You now have **3 ways** to start the application:

---

## **Option 1: Batch File (Windows) - EASIEST** ⭐

### On Windows:
**Just double-click:** `run-gui.bat`

That's it! The GUI will open automatically.

---

## **Option 2: Bash Script (Linux/macOS/WSL)**

### First time setup:
```bash
chmod +x run-gui.sh
```

### Then launch:
```bash
./run-gui.sh
```

Or:
```bash
bash run-gui.sh
```

---

## **Option 3: Python Launcher (Universal - All Platforms)** 

### Works everywhere:
```bash
python launcher.py
```

Or:
```bash
python3 launcher.py
```

---

## **Quick Reference**

| Platform | Best Method | Command |
|----------|------------|---------|
| **Windows** | Double-click | `run-gui.bat` |
| **Windows (Terminal)** | Batch file | `run-gui.bat` |
| **Linux** | Bash script | `./run-gui.sh` |
| **macOS** | Bash script | `./run-gui.sh` |
| **WSL** | Bash script | `./run-gui.sh` |
| **Any OS** | Python launcher | `python launcher.py` |

---

## **What Each Launcher Does**

All three launchers automatically:
- ✓ Check Python version (3.8+)
- ✓ Verify dependencies installed
- ✓ Install missing packages
- ✓ Start the GUI
- ✓ Show helpful error messages

---

## **Creating a Desktop Shortcut**

### Windows - Easy Way:
1. Right-click `run-gui.bat` 
2. Select "Send to" → "Desktop (create shortcut)"
3. Double-click the shortcut on your desktop to run

### Windows - Advanced:
1. Right-click desktop → New → Shortcut
2. Target: `C:\full\path\to\run-gui.bat`
3. Start in: `C:\full\path\to\cpanel-checker\`
4. Click "Finish"

### macOS/Linux:
Create a launcher script or use an application launcher in your file manager.

---

## **Troubleshooting**

### Script won't run?
- **Windows**: Use Command Prompt or PowerShell, not Git Bash
- **Linux/macOS**: Make sure script is executable: `chmod +x run-gui.sh`
- **All**: Try the Python launcher: `python launcher.py`

### Python not found?
- Install Python from https://python.org
- **Windows**: Make sure to check "Add Python to PATH"
- **Verify**: Open a new terminal and run `python --version`

### Dependencies fail to install?
- Manually install: `pip install -r requirements-gui.txt`
- Use: `python launcher.py` for automatic retry

---

## **Running from Command Line**

### Windows Command Prompt:
```cmd
cd C:\path\to\cpanel-checker
run-gui.bat
```

### Windows PowerShell:
```powershell
cd C:\path\to\cpanel-checker
.\run-gui.bat
```

### Linux/macOS Terminal:
```bash
cd /path/to/cpanel-checker
./run-gui.sh
```

---

## **Advanced Options**

### Run in background (Linux/macOS):
```bash
nohup ./run-gui.sh > /dev/null 2>&1 &
```

### Run without waiting (Windows):
```batch
start run-gui.bat
```

### Run from anywhere (Windows):
Add the cpanel-checker folder to your PATH, then:
```cmd
run-gui.bat
```

---

## **Summary**

- **Windows Users**: Just double-click `run-gui.bat` 
- **Linux/macOS Users**: Run `./run-gui.sh`
- **Anyone**: Try `python launcher.py`

All three methods handle dependency checking and installation automatically!
