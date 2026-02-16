#!/usr/bin/env python3
"""
Universal cPanel Checker GUI Launcher
Works on Windows, Linux, and macOS
"""

import sys
import subprocess
import os
from pathlib import Path

def check_python_version():
    """Check if Python version is 3.8 or higher"""
    if sys.version_info < (3, 8):
        print(f"[✗] ERROR: Python 3.8+ required, but you have Python {sys.version_info.major}.{sys.version_info.minor}")
        return False
    print(f"[✓] Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = ['customtkinter', 'PIL', 'matplotlib', 'requests', 'colorama', 'termcolor']
    missing_packages = []
    
    print("[*] Checking dependencies...")
    for package in required_packages:
        try:
            __import__(package)
            print(f"  [✓] {package}")
        except ImportError:
            print(f"  [✗] {package} - MISSING")
            missing_packages.append(package)
    
    return missing_packages

def install_dependencies(missing_packages):
    """Install missing packages"""
    if not missing_packages:
        print("[✓] All dependencies installed")
        return True
    
    print(f"\n[!] Installing {len(missing_packages)} missing package(s)...")
    
    # Map import names to pip package names
    package_mapping = {
        'customtkinter': 'customtkinter',
        'PIL': 'Pillow',
        'matplotlib': 'matplotlib',
        'requests': 'requests',
        'colorama': 'colorama',
        'termcolor': 'termcolor'
    }
    
    pip_packages = [package_mapping.get(pkg, pkg) for pkg in missing_packages]
    
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + pip_packages)
        print("[✓] Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("[✗] Failed to install dependencies")
        print(f"    Please run manually: pip install -r requirements-gui.txt")
        return False

def check_gui_file():
    """Check if the GUI file exists"""
    gui_file = Path(__file__).parent / 'cpanel-checker-gui.py'
    if not gui_file.exists():
        print(f"[✗] ERROR: cpanel-checker-gui.py not found in {gui_file.parent}")
        return False
    print(f"[✓] GUI file found: {gui_file.name}")
    return True

def launch_gui():
    """Launch the GUI application"""
    gui_file = Path(__file__).parent / 'cpanel-checker-gui.py'
    
    print("\n[✓] Starting cPanel Checker GUI...\n")
    print("=" * 50)
    
    try:
        subprocess.run([sys.executable, str(gui_file)], check=True)
        print("\n" + "=" * 50)
        print("[✓] GUI closed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print("\n" + "=" * 50)
        print(f"[✗] GUI exited with error code: {e.returncode}")
        return False
    except KeyboardInterrupt:
        print("\n[*] GUI interrupted by user")
        return True
    except Exception as e:
        print(f"\n[✗] ERROR: Failed to start GUI: {e}")
        return False

def main():
    """Main launcher routine"""
    print("\n╔════════════════════════════════════════════╗")
    print("║    cPanel Checker GUI - Launcher           ║")
    print("╚════════════════════════════════════════════╝\n")
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Check GUI file exists
    if not check_gui_file():
        sys.exit(1)
    
    # Check dependencies
    missing = check_dependencies()
    if missing:
        if not install_dependencies(missing):
            sys.exit(1)
    else:
        print("[✓] All dependencies installed")
    
    # Launch GUI
    print()
    success = launch_gui()
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[*] Launcher interrupted")
        sys.exit(0)
    except Exception as e:
        print(f"\n[✗] Launcher error: {e}")
        sys.exit(1)
