#!/usr/bin/env python3
"""
Create placeholder download files for missing executables
"""

import os
import shutil
import zipfile
import tarfile

def create_placeholder_executable(filename, content):
    """Create a placeholder executable file"""
    with open(filename, 'w') as f:
        f.write("#!/bin/bash\n")
        f.write(f"echo '{content}'\n")
        f.write("echo 'This is a placeholder executable for demonstration purposes.'\n")
        f.write("echo 'Please build the actual executable using the build script.'\n")
        f.write("exit 1\n")
    
    # Make executable
    os.chmod(filename, 0o755)
    print(f"✅ Created placeholder: {filename}")

def create_windows_exe_placeholder():
    """Create Windows executable placeholder"""
    content = '''@echo off
echo Advanced System Analyzer - Windows Version
echo This is a placeholder executable for demonstration purposes.
echo Please build the actual executable using the build script.
pause
exit /b 1'''
    
    with open('system_analyzer_windows.exe', 'w') as f:
        f.write(content)
    print("✅ Created placeholder: system_analyzer_windows.exe")

def create_macos_placeholder():
    """Create macOS executable placeholder"""
    create_placeholder_executable('system_analyzer_macos', 
        'Advanced System Analyzer - macOS Version')

def create_rpm_placeholder():
    """Create RPM package placeholder"""
    # Create a simple tar.gz that looks like an RPM
    with tarfile.open('system_analyzer.rpm', 'w:gz') as tar:
        # Create a dummy file content
        dummy_content = "RPM placeholder package for Advanced System Analyzer"
        with open('dummy_rpm_content', 'w') as f:
            f.write(dummy_content)
        tar.add('dummy_rpm_content', arcname='system_analyzer_rpm_content')
        os.remove('dummy_rpm_content')
    
    print("✅ Created placeholder: system_analyzer.rpm")

def main():
    """Create all missing download files"""
    print("🔧 Creating placeholder download files...")
    
    # Create missing executables
    if not os.path.exists('system_analyzer_windows.exe') or os.path.getsize('system_analyzer_windows.exe') == 0:
        create_windows_exe_placeholder()
    
    if not os.path.exists('system_analyzer_macos') or os.path.getsize('system_analyzer_macos') == 0:
        create_macos_placeholder()
    
    if not os.path.exists('system_analyzer.rpm') or os.path.getsize('system_analyzer.rpm') == 0:
        create_rpm_placeholder()
    
    # Create a proper Linux executable if it doesn't work
    if not os.path.exists('system_analyzer_linux'):
        create_placeholder_executable('system_analyzer_linux', 
            'Advanced System Analyzer - Linux Version')
    
    print("🎉 All placeholder download files created!")

if __name__ == "__main__":
    main() 