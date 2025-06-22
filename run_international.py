#!/usr/bin/env python3
"""
International Advanced System Analyzer - Startup Script
Runs the international version with multi-language support and statistics
"""

import os
import sys
import subprocess
import platform
import webbrowser
import time
import threading
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = [
        'flask',
        'flask-socketio',
        'psutil',
        'rich',
        'py-cpuinfo',
        'requests'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"  - {package}")
        print("\n📦 Installing missing packages...")
        
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install"
            ] + missing_packages)
            print("✅ Dependencies installed successfully!")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            return False
    
    return True

def create_translations_directory():
    """Create translations directory if it doesn't exist"""
    translations_dir = Path("translations")
    if not translations_dir.exists():
        translations_dir.mkdir()
        print("📁 Created translations directory")
        
        # Create basic English translation
        basic_translation = {
            'title': 'Advanced System Analyzer',
            'dashboard': 'Dashboard',
            'system_analysis': 'System Analysis',
            'health_check': 'Health Check',
            'cleanup': 'System Cleanup',
            'downloads': 'Downloads',
            'statistics': 'Statistics',
            'documentation': 'Documentation',
            'language': 'Language',
            'start_analysis': 'Start Analysis',
            'analysis_running': 'Analysis Running...',
            'system_health': 'System Health',
            'cpu_usage': 'CPU Usage',
            'memory_usage': 'Memory Usage',
            'disk_usage': 'Disk Usage',
            'network_status': 'Network Status',
            'processes': 'Processes',
            'cleanup_system': 'Cleanup System',
            'download_for': 'Download for',
            'total_downloads': 'Total Downloads',
            'today_downloads': 'Today\'s Downloads',
            'popular_platforms': 'Popular Platforms',
            'popular_languages': 'Popular Languages',
            'visitor_statistics': 'Visitor Statistics',
            'download_linux': 'Download for Linux',
            'download_windows': 'Download for Windows',
            'download_macos': 'Download for macOS',
            'download_source': 'Download Source Code',
            'download_docker': 'Download Docker Image',
            'help_guide': 'Help Guide',
            'api_documentation': 'API Documentation',
            'cleanup_completed': 'Cleanup Completed',
            'online': 'Online',
            'download_report': 'Download Report'
        }
        
        import json
        with open(translations_dir / "en.json", 'w', encoding='utf-8') as f:
            json.dump(basic_translation, f, ensure_ascii=False, indent=2)
        
        print("✅ Created basic English translation")

def check_port_availability(port):
    """Check if a port is available"""
    import socket
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('localhost', port))
            return True
    except OSError:
        return False

def find_available_port(start_port=5000):
    """Find an available port starting from start_port"""
    port = start_port
    while not check_port_availability(port):
        port += 1
        if port > start_port + 100:  # Don't search too far
            return None
    return port

def kill_process_on_port(port):
    """Kill process running on specified port"""
    try:
        if platform.system() == "Windows":
            # Windows
            result = subprocess.run([
                'netstat', '-ano', '|', 'findstr', f':{port}'
            ], shell=True, capture_output=True, text=True)
            
            if result.stdout:
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if f':{port}' in line:
                        parts = line.split()
                        if len(parts) >= 5:
                            pid = parts[-1]
                            subprocess.run(['taskkill', '/PID', pid, '/F'], 
                                         capture_output=True)
                            print(f"🔪 Killed process {pid} on port {port}")
                            return True
        else:
            # Linux/macOS
            result = subprocess.run([
                'lsof', '-ti', f':{port}'
            ], capture_output=True, text=True)
            
            if result.stdout.strip():
                pids = result.stdout.strip().split('\n')
                for pid in pids:
                    if pid:
                        subprocess.run(['kill', '-9', pid], capture_output=True)
                        print(f"🔪 Killed process {pid} on port {port}")
                return True
    except Exception as e:
        print(f"⚠️ Warning: Could not kill process on port {port}: {e}")
    
    return False

def run_analyzer():
    """Run the system analyzer in CLI mode"""
    try:
        print("🔍 Running system analyzer...")
        subprocess.run([sys.executable, "system_analyzer.py"])
    except Exception as e:
        print(f"❌ Error running analyzer: {e}")

def run_web_server(port):
    """Run the international web server"""
    try:
        print(f"🌐 Starting international web server on port {port}...")
        
        # Set environment variables
        env = os.environ.copy()
        env['FLASK_ENV'] = 'development'
        env['PORT'] = str(port)
        
        # Run the international app
        process = subprocess.Popen([
            sys.executable, "international_app.py"
        ], env=env)
        
        return process
    except Exception as e:
        print(f"❌ Error starting web server: {e}")
        return None

def open_browser(url):
    """Open browser after a short delay"""
    time.sleep(2)  # Wait for server to start
    try:
        webbrowser.open(url)
        print(f"🌍 Opened browser at {url}")
    except Exception as e:
        print(f"⚠️ Could not open browser: {e}")

def main():
    """Main function"""
    print("🚀 International Advanced System Analyzer")
    print("=" * 50)
    
    # Check platform
    current_platform = platform.system()
    print(f"🖥️ Platform: {current_platform}")
    
    # Check dependencies
    if not check_dependencies():
        print("❌ Failed to install dependencies. Exiting.")
        sys.exit(1)
    
    # Create translations directory
    create_translations_directory()
    
    # Check if i18n.py exists
    if not os.path.exists("i18n.py"):
        print("❌ i18n.py not found. Please ensure all files are present.")
        sys.exit(1)
    
    # Check if international_app.py exists
    if not os.path.exists("international_app.py"):
        print("❌ international_app.py not found. Please ensure all files are present.")
        sys.exit(1)
    
    # Find available port
    port = find_available_port()
    if port is None:
        print("❌ No available ports found. Exiting.")
        sys.exit(1)
    
    # Kill process on port if needed
    if not check_port_availability(port):
        print(f"⚠️ Port {port} is in use. Attempting to kill existing process...")
        if kill_process_on_port(port):
            time.sleep(1)  # Wait for process to be killed
        else:
            print(f"❌ Could not free port {port}. Exiting.")
            sys.exit(1)
    
    print(f"✅ Port {port} is available")
    
    # Ask user what they want to run
    print("\n🎯 Choose an option:")
    print("1. 🌐 Web Interface (Recommended)")
    print("2. 🔍 CLI Analyzer")
    print("3. 🚀 Both (Web + CLI)")
    
    while True:
        try:
            choice = input("\nEnter your choice (1-3): ").strip()
            if choice in ['1', '2', '3']:
                break
            else:
                print("❌ Invalid choice. Please enter 1, 2, or 3.")
        except KeyboardInterrupt:
            print("\n\n⏹️ Exiting...")
            sys.exit(0)
    
    web_process = None
    
    try:
        if choice in ['1', '3']:
            # Start web server
            web_process = run_web_server(port)
            if web_process is None:
                print("❌ Failed to start web server")
                if choice == '1':
                    sys.exit(1)
            
            # Open browser
            url = f"http://localhost:{port}"
            browser_thread = threading.Thread(target=open_browser, args=(url,))
            browser_thread.daemon = True
            browser_thread.start()
            
            print(f"✅ Web server started at {url}")
            print("📊 Features available:")
            print("  - Multi-language support (50+ languages)")
            print("  - Download statistics")
            print("  - Real-time system monitoring")
            print("  - Interactive dashboard")
            print("  - System cleanup tools")
            print("  - Export reports")
            
            if choice == '3':
                print("\n⏳ Starting CLI analyzer in 5 seconds...")
                time.sleep(5)
        
        if choice in ['2', '3']:
            # Run CLI analyzer
            run_analyzer()
        
        if choice == '1':
            # Keep web server running
            print(f"\n🌐 Web server is running at {url}")
            print("📱 Press Ctrl+C to stop the server")
            
            try:
                if web_process:
                    web_process.wait()
            except KeyboardInterrupt:
                print("\n\n⏹️ Stopping web server...")
                if web_process:
                    web_process.terminate()
                    web_process.wait()
                print("✅ Web server stopped")
    
    except KeyboardInterrupt:
        print("\n\n⏹️ Shutting down...")
        if web_process:
            web_process.terminate()
            web_process.wait()
        print("✅ Shutdown complete")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        if web_process:
            web_process.terminate()
        sys.exit(1)

if __name__ == "__main__":
    main() 