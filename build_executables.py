#!/usr/bin/env python3
"""
Build Executables for Advanced System Analyzer
Creates standalone executables for Linux, Windows, and macOS
"""

import os
import sys
import platform
import subprocess
import shutil
from pathlib import Path
import json

class ExecutableBuilder:
    """Build executables for different platforms"""
    
    def __init__(self):
        self.current_platform = platform.system().lower()
        self.build_dir = "build"
        self.dist_dir = "dist"
        self.spec_file = "system_analyzer.spec"
        
        # Ensure build directories exist
        os.makedirs(self.build_dir, exist_ok=True)
        os.makedirs(self.dist_dir, exist_ok=True)
    
    def check_dependencies(self):
        """Check if PyInstaller is installed"""
        try:
            import PyInstaller
            print(f"✅ PyInstaller {PyInstaller.__version__} found")
            return True
        except ImportError:
            print("❌ PyInstaller not found. Installing...")
            subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"])
            return True
    
    def create_spec_file(self, platform_name):
        """Create PyInstaller spec file for the platform"""
        spec_content = f'''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['system_analyzer.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('templates', 'templates'),
        ('translations', 'translations'),
        ('i18n.py', '.'),
        ('international_app.py', '.'),
        ('HELP_GUIDE.md', '.'),
        ('QUICK_REFERENCE.md', '.'),
        ('API_DOCUMENTATION.md', '.'),
        ('README.md', '.')
    ],
    hiddenimports=[
        'flask',
        'flask_socketio',
        'socketio',
        'engineio',
        'psutil',
        'cpuinfo',
        'rich',
        'rich.console',
        'rich.table',
        'rich.progress',
        'rich.panel',
        'rich.layout',
        'rich.live',
        'rich.text',
        'rich.align',
        'sqlite3',
        'json',
        'threading',
        'datetime',
        'pathlib',
        'logging',
        'secrets',
        'hashlib'
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='system_analyzer_{platform_name}',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='system_analyzer_{platform_name}',
)
'''
        
        with open(self.spec_file, 'w') as f:
            f.write(spec_content)
        
        print(f"✅ Created spec file for {platform_name}")
    
    def build_executable(self, platform: str, spec_file: str) -> bool:
        """Build executable for specific platform"""
        try:
            print(f"🔨 Building for {platform}...")
            
            # Use different commands based on platform
            if platform == 'linux':
                cmd = [sys.executable, '-m', 'PyInstaller', '--clean', '--noconfirm', spec_file]
            elif platform == 'windows':
                cmd = [sys.executable, '-m', 'PyInstaller', '--clean', '--noconfirm', spec_file]
            elif platform == 'macos':
                cmd = [sys.executable, '-m', 'PyInstaller', '--clean', '--noconfirm', spec_file]
            else:
                print(f"❌ Unknown platform: {platform}")
                return False
            
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.getcwd())
            
            if result.returncode == 0:
                print(f"✅ Build successful for {platform}")
                return True
            else:
                print(f"❌ Build failed for {platform}: {result.stderr}")
                return False
            
        except Exception as e:
            print(f"❌ Error building for {platform}: {e}")
            return False
    
    def build_all_platforms(self):
        """Build executables for all platforms"""
        print("🚀 Starting build process for all platforms...")
        
        if not self.check_dependencies():
            return False
        
        platforms = ["linux", "windows", "macos"]
        success_count = 0
        
        for platform_name in platforms:
            if self.build_executable(platform_name, self.spec_file):
                success_count += 1
                
                # Move executable to dist directory
                source_path = f"dist/system_analyzer_{platform_name}/system_analyzer_{platform_name}"
                if platform_name == "windows":
                    source_path += ".exe"
                
                if os.path.exists(source_path):
                    dest_path = f"dist/system_analyzer_{platform_name}"
                    if platform_name == "windows":
                        dest_path += ".exe"
                    
                    shutil.move(source_path, dest_path)
                    print(f"✅ Executable moved to {dest_path}")
        
        print(f"🎉 Build completed! {success_count}/{len(platforms)} platforms successful")
        return success_count == len(platforms)
    
    def create_packages(self):
        """Create distribution packages"""
        print("📦 Creating distribution packages...")
        
        # Create source package
        source_files = [
            'system_analyzer.py',
            'international_app.py',
            'i18n.py',
            'templates/',
            'translations/',
            'requirements.txt',
            'README.md',
            'HELP_GUIDE.md',
            'QUICK_REFERENCE.md',
            'API_DOCUMENTATION.md'
        ]
        
        # Create portable package
        portable_files = [
            'dist/system_analyzer_linux',
            'dist/system_analyzer_windows.exe',
            'dist/system_analyzer_macos',
            'templates/',
            'translations/',
            'README.md',
            'HELP_GUIDE.md',
            'QUICK_REFERENCE.md'
        ]
        
        # Create Docker package
        dockerfile_content = '''FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    gcc \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \\
    CMD curl -f http://localhost:5000/api/system/health || exit 1

# Run the application
CMD ["python", "international_app.py"]
'''
        
        with open('Dockerfile', 'w') as f:
            f.write(dockerfile_content)
        
        print("✅ Created Dockerfile")
        
        # Create DEB package structure
        deb_dir = "system_analyzer_deb"
        os.makedirs(f"{deb_dir}/DEBIAN", exist_ok=True)
        os.makedirs(f"{deb_dir}/usr/local/bin", exist_ok=True)
        os.makedirs(f"{deb_dir}/usr/local/share/system_analyzer", exist_ok=True)
        
        # DEB control file
        control_content = '''Package: system-analyzer
Version: 1.0.0
Section: utils
Priority: optional
Architecture: amd64
Depends: python3 (>= 3.8), python3-pip
Maintainer: System Analyzer Team <support@systemanalyzer.com>
Description: Advanced System Analyzer and Maintenance Tool
 A comprehensive one-click solution for system recognition and maintenance.
 Supports multiple languages and provides detailed system analysis.
'''
        
        with open(f"{deb_dir}/DEBIAN/control", 'w') as f:
            f.write(control_content)
        
        print("✅ Created DEB package structure")
        
        # Create RPM package structure
        rpm_dir = "system_analyzer_rpm"
        os.makedirs(f"{rpm_dir}/SPECS", exist_ok=True)
        os.makedirs(f"{rpm_dir}/SOURCES", exist_ok=True)
        os.makedirs(f"{rpm_dir}/RPMS", exist_ok=True)
        
        # RPM spec file
        spec_content = '''Name:           system-analyzer
Version:        1.0.0
Release:        1%{?dist}
Summary:        Advanced System Analyzer and Maintenance Tool

License:        MIT
URL:            https://github.com/systemanalyzer/system-analyzer
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  python3-devel
Requires:       python3 >= 3.8

%description
A comprehensive one-click solution for system recognition and maintenance.
Supports multiple languages and provides detailed system analysis.

%prep
%autosetup

%build
%py3_build

%install
%py3_install

%files
%license LICENSE
%doc README.md HELP_GUIDE.md QUICK_REFERENCE.md
%{python3_sitelib}/%{name}
%{python3_sitelib}/%{name}-%{version}*

%changelog
* Wed Jan 01 2025 System Analyzer Team <support@systemanalyzer.com> - 1.0.0-1
- Initial release
'''
        
        with open(f"{rpm_dir}/SPECS/system-analyzer.spec", 'w') as f:
            f.write(spec_content)
        
        print("✅ Created RPM package structure")
        
        # Create requirements.txt if it doesn't exist
        if not os.path.exists('requirements.txt'):
            requirements_content = '''flask>=3.0.0
flask-socketio>=5.0.0
psutil>=5.8.0
rich>=13.0.0
py-cpuinfo>=8.0.0
requests>=2.25.0
pyinstaller>=5.0.0
'''
            with open('requirements.txt', 'w') as f:
                f.write(requirements_content)
            print("✅ Created requirements.txt")
    
    def cleanup(self):
        """Clean up build artifacts"""
        print("🧹 Cleaning up build artifacts...")
        
        # Remove build directory
        if os.path.exists(self.build_dir):
            shutil.rmtree(self.build_dir)
        
        # Remove spec file
        if os.path.exists(self.spec_file):
            os.remove(self.spec_file)
        
        # Remove __pycache__ directories
        for root, dirs, files in os.walk('.'):
            for dir_name in dirs:
                if dir_name == '__pycache__':
                    shutil.rmtree(os.path.join(root, dir_name))
        
        print("✅ Cleanup completed")

def main():
    """Main build function"""
    print("🔧 Advanced System Analyzer - Build System")
    print("=" * 50)
    
    builder = ExecutableBuilder()
    
    # Check if we're on the right platform for cross-compilation
    if builder.current_platform == "linux":
        print("🐧 Building on Linux - can build for all platforms")
    elif builder.current_platform == "windows":
        print("🪟 Building on Windows - limited cross-compilation")
    elif builder.current_platform == "darwin":
        print("🍎 Building on macOS - limited cross-compilation")
    else:
        print(f"❓ Unknown platform: {builder.current_platform}")
    
    # Create packages
    builder.create_packages()
    
    # Build executables
    success = builder.build_all_platforms()
    
    if success:
        print("\n🎉 All builds completed successfully!")
        print("\n📁 Generated files:")
        print("  - dist/system_analyzer_linux")
        print("  - dist/system_analyzer_windows.exe")
        print("  - dist/system_analyzer_macos")
        print("  - Dockerfile")
        print("  - requirements.txt")
        print("  - Package structures (DEB/RPM)")
        
        # Show file sizes
        print("\n📊 File sizes:")
        for platform in ["linux", "windows", "macos"]:
            filename = f"dist/system_analyzer_{platform}"
            if platform == "windows":
                filename += ".exe"
            
            if os.path.exists(filename):
                size = os.path.getsize(filename)
                size_mb = size / (1024 * 1024)
                print(f"  - {filename}: {size_mb:.1f} MB")
    else:
        print("\n❌ Some builds failed. Check the output above for details.")
    
    # Cleanup
    builder.cleanup()
    
    print("\n✨ Build process completed!")

if __name__ == "__main__":
    main() 