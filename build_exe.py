"""
FocusPlay Executable Builder
============================
This script uses PyInstaller to create a standalone Windows executable.

Usage:
    python build_exe.py

The executable will be created in the 'dist/FocusPlay' folder.
"""

import subprocess
import sys
import os

def main():
    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # PyInstaller command
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--name=FocusPlay',
        '--windowed',  # No console window
        '--noconfirm',  # Overwrite output directory
        '--clean',  # Clean cache before building
        
        # Add data files (cascade XML files and logo)
        f'--add-data=haarcascade_frontalface_alt2.xml;.',
        f'--add-data=haarcascade_frontalface_default.xml;.',
        f'--add-data=logo.png;.',
        
        # Hidden imports that PyInstaller might miss
        '--hidden-import=PIL._tkinter_finder',
        '--hidden-import=customtkinter',
        
        # Collect all customtkinter data files
        '--collect-all=customtkinter',
        
        # Main entry point
        'gui.py'
    ]
    
    print("=" * 60)
    print("Building FocusPlay Executable...")
    print("=" * 60)
    print(f"\nCommand: {' '.join(cmd)}\n")
    
    # Run PyInstaller
    result = subprocess.run(cmd, cwd=script_dir)
    
    if result.returncode == 0:
        print("\n" + "=" * 60)
        print("BUILD SUCCESSFUL!")
        print("=" * 60)
        print(f"\nExecutable location: {os.path.join(script_dir, 'dist', 'FocusPlay', 'FocusPlay.exe')}")
        print("\nYou can now:")
        print("1. Navigate to the 'dist/FocusPlay' folder")
        print("2. Run 'FocusPlay.exe' to start the application")
        print("3. Zip the entire 'FocusPlay' folder to share with others")
    else:
        print("\n" + "=" * 60)
        print("BUILD FAILED!")
        print("=" * 60)
        print("Please check the error messages above.")
        sys.exit(1)

if __name__ == '__main__':
    main()
