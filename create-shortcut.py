#!/usr/bin/env python3
"""
Create Windows Desktop Shortcut for cPanel Checker GUI
Requires: Windows only
"""

import sys
import os
from pathlib import Path

def create_windows_shortcut():
    """Create a Windows .lnk shortcut on the desktop"""
    try:
        import win32com.client
    except ImportError:
        print("[!] pywin32 not installed. Installing...")
        import subprocess
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pywin32'])
            import win32com.client
        except (subprocess.CalledProcessError, OSError) as e:
            print(f"[✗] Failed to install pywin32: {e}")
            return False
    
    # Get paths
    script_dir = Path(__file__).parent.resolve()
    desktop = Path.home() / 'Desktop'
    target_batch = script_dir / 'run-gui.bat'
    shortcut_path = desktop / 'cPanel Checker.lnk'
    
    # Check if batch file exists
    if not target_batch.exists():
        print(f"[✗] ERROR: {target_batch} not found")
        return False
    
    # Create shortcut
    print("[*] Creating Windows shortcut...")
    
    try:
        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut = shell.CreateShortCut(str(shortcut_path))
        shortcut.TargetPath = str(target_batch)
        shortcut.WorkingDirectory = str(script_dir)
        shortcut.IconLocation = str(target_batch) + ", 0"
        shortcut.Description = "cPanel Checker GUI - Advanced Multi-threaded cPanel Credential Testing Tool"
        shortcut.save()
        
        print(f"[✓] Shortcut created on Desktop: {shortcut_path.name}")
        print(f"[✓] You can now double-click it to run the GUI!")
        return True
        
    except Exception as e:
        print(f"[✗] Failed to create shortcut: {e}")
        return False

def create_powershell_shortcut():
    """Create shortcut using PowerShell (no dependencies)"""
    import subprocess
    
    script_dir = Path(__file__).parent.resolve()
    desktop = Path.home() / 'Desktop'
    target_batch = script_dir / 'run-gui.bat'
    shortcut_path = desktop / 'cPanel Checker.lnk'
    
    if not target_batch.exists():
        print(f"[✗] ERROR: {target_batch} not found")
        return False
    
    print("[*] Creating shortcut using PowerShell...")
    
    # Escape single quotes in paths to prevent PowerShell injection
    shortcut_path_escaped = str(shortcut_path).replace("'", "''")
    target_batch_escaped = str(target_batch).replace("'", "''")
    script_dir_escaped = str(script_dir).replace("'", "''")
    
    ps_script = f"""
    $Shell = New-Object -ComObject WScript.Shell
    $Shortcut = $Shell.CreateShortCut('{shortcut_path_escaped}')
    $Shortcut.TargetPath = '{target_batch_escaped}'
    $Shortcut.WorkingDirectory = '{script_dir_escaped}'
    $Shortcut.Description = 'cPanel Checker GUI - Advanced Multi-threaded cPanel Credential Testing Tool'
    $Shortcut.Save()
    """
    
    try:
        subprocess.run(
            ['powershell', '-NoProfile', '-Command', ps_script],
            check=True,
            capture_output=True
        )
        print(f"[✓] Shortcut created on Desktop: {shortcut_path.name}")
        print(f"[✓] You can now double-click it to run the GUI!")
        return True
    except Exception as e:
        print(f"[✗] Failed to create shortcut: {e}")
        return False

def main():
    print("\n╔════════════════════════════════════════════╗")
    print("║    Windows Shortcut Creator                ║")
    print("╚════════════════════════════════════════════╝\n")
    
    if sys.platform != 'win32':
        print("[✗] ERROR: This script only works on Windows")
        print("[*] On Linux/macOS, create a launcher script manually")
        sys.exit(1)
    
    desktop = Path.home() / 'Desktop'
    if not desktop.exists():
        print("[✗] ERROR: Desktop folder not found")
        sys.exit(1)
    
    print("[*] Windows detected")
    print(f"[*] Desktop: {desktop}")
    print()
    
    # Try pywin32 first, fall back to PowerShell
    success = create_windows_shortcut()
    
    if not success:
        print("\n[*] Trying alternative method...")
        success = create_powershell_shortcut()
    
    if success:
        print("\n[✓] Done! You can now launch cPanel Checker by clicking the Desktop shortcut!")
    else:
        print("\n[!] Manual shortcut creation:")
        print("  1. Right-click Desktop → New → Shortcut")
        print(f"  2. Target: {Path(__file__).parent / 'run-gui.bat'}")
        print(f"  3. Start in: {Path(__file__).parent}")
        sys.exit(1)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[*] Cancelled")
        sys.exit(0)
    except Exception as e:
        print(f"\n[✗] Error: {e}")
        sys.exit(1)
