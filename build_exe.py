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


def print_banner(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def print_build_result(success, script_dir):
    if success:
        print_banner("BUILD SUCCESSFUL!")
        print(f"\nExecutable location: {os.path.join(script_dir, 'dist', 'FocusPlay', 'FocusPlay.exe')}")
        print("\nYou can now:")
        print("1. Navigate to the 'dist/FocusPlay' folder")
        print("2. Run 'FocusPlay.exe' to start the application")
        print("3. Zip the entire 'FocusPlay' folder to share with others")
        return

    print_banner("BUILD FAILED!")
    print("Please check the error messages above.")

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

        # Hidden imports that PyInstaller might miss
        '--hidden-import=PIL._tkinter_finder',
        '--hidden-import=customtkinter',
        
        # Collect all customtkinter data files
        '--collect-all=customtkinter',
        
        # Main entry point
        'gui.py'
    ]

    # Add required and optional data files safely.
    data_files = [
        'haarcascade_frontalface_alt2.xml',
        'haarcascade_frontalface_default.xml',
    ]
    optional_data_files = ['logo.png']

    insert_index = 7  # Right after --clean
    for data_file in data_files + optional_data_files:
        full_path = os.path.join(script_dir, data_file)
        if os.path.exists(full_path):
            cmd.insert(insert_index, f'--add-data={data_file};.')
            insert_index += 1
    
    print_banner("Building FocusPlay Executable...")
    print(f"\nCommand: {' '.join(cmd)}\n")
    
    # Run PyInstaller
    result = subprocess.run(cmd, cwd=script_dir)
    
    if result.returncode == 0:
        print_build_result(True, script_dir)
    else:
        print_build_result(False, script_dir)
        sys.exit(1)

if __name__ == '__main__':
    main()
