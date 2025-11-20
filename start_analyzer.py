#!/usr/bin/env python3
"""
Advanced System Analyzer Startup Script
Provides multiple options for running the sophisticated system maintenance tool
"""

import os
import sys
import subprocess
import argparse
import time
from pathlib import Path

def print_banner():
    """Print the application banner"""
    banner = """
    ╔══════════════════════════════════════════════════════════════════════════════╗
    ║                                                                              ║
    ║  🚀 Advanced System Analyzer & Maintenance Tool 🚀                          ║
    ║                                                                              ║
    ║  A comprehensive one-click solution for system recognition and maintenance  ║
    ║                                                                              ║
    ║  Features:                                                                   ║
    ║  • Advanced system recognition and monitoring                               ║
    ║  • Real-time performance analysis                                           ║
    ║  • Automated system cleanup and optimization                               ║
    ║  • Health monitoring and issue detection                                    ║
    ║  • Beautiful web dashboard with real-time updates                          ║
    ║  • Comprehensive reporting and data export                                 ║
    ║                                                                              ║
    ╚══════════════════════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_dependencies():
    """Check if all required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'flask', 'flask_socketio', 'psutil', 'cpuinfo', 'rich', 
        'matplotlib', 'pandas', 'numpy', 'requests'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - Missing")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        print("📦 Installing missing packages...")
        
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
            print("✅ Dependencies installed successfully!")
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies. Please run: pip install -r requirements.txt")
            return False
    
    return True

def run_cli_analyzer():
    """Run the command-line system analyzer"""
    print("\n🖥️  Starting Command-Line System Analyzer...")
    print("=" * 60)
    
    try:
        from system_analyzer import main as analyzer_main
        analyzer_main()
    except ImportError as e:
        print(f"❌ Error importing system analyzer: {e}")
        return False
    except Exception as e:
        print(f"❌ Error running analyzer: {e}")
        return False
    
    return True

def run_web_analyzer(host='0.0.0.0', port=5000, debug=False):
    """Run the web-based system analyzer"""
    print(f"\n🌐 Starting Web-Based System Analyzer...")
    print(f"📍 Server will be available at: http://{host}:{port}")
    print("=" * 60)
    
    try:
        # Set environment variables
        os.environ['FLASK_ENV'] = 'development' if debug else 'production'
        
        # Import and run the web app
        from advanced_app import app, socketio
        
        print("🚀 Starting Flask server...")
        print("📊 Dashboard: http://localhost:5000")
        print("🔧 API Endpoints: http://localhost:5000/api/")
        print("📱 Real-time updates via WebSocket")
        print("\n💡 Press Ctrl+C to stop the server")
        print("=" * 60)
        
        socketio.run(app, host=host, port=port, debug=debug)
        
    except ImportError as e:
        print(f"❌ Error importing web app: {e}")
        return False
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
        return True
    except Exception as e:
        print(f"❌ Error running web server: {e}")
        return False

def run_quick_health_check():
    """Run a quick system health check"""
    print("\n🏥 Running Quick System Health Check...")
    print("=" * 60)
    
    try:
        from system_analyzer import AdvancedSystemAnalyzer
        
        analyzer = AdvancedSystemAnalyzer()
        
        # Quick health check
        analyzer.system_info = analyzer.get_system_info()
        analyzer.cpu_info = analyzer.get_cpu_info()
        analyzer.memory_info = analyzer.get_memory_info()
        analyzer.disk_info = analyzer.get_disk_info()
        
        health_analysis = analyzer.analyze_system_health()
        
        # Display results
        analyzer.display_results({
            'system_info': analyzer.system_info,
            'cpu_info': analyzer.cpu_info,
            'memory_info': analyzer.memory_info,
            'disk_info': analyzer.disk_info,
            'health_analysis': health_analysis,
            'top_processes': [],
            'network_info': [],
            'cleanup_report': {}
        })
        
        return True
        
    except Exception as e:
        print(f"❌ Error during health check: {e}")
        return False

def run_system_cleanup():
    """Run system cleanup operations"""
    print("\n🧹 Running System Cleanup...")
    print("=" * 60)
    
    try:
        from system_analyzer import AdvancedSystemAnalyzer
        
        analyzer = AdvancedSystemAnalyzer()
        cleanup_report = analyzer.perform_system_cleanup()
        
        operations = cleanup_report.get('operations', [])
        errors = cleanup_report.get('errors', [])
        
        print("✅ Cleanup completed!")
        print(f"📊 Space freed: {cleanup_report['space_freed'] / (1024**2):.2f} MB")
        print(f"🔧 Operations performed: {len(operations)}")
        print(f"❌ Errors encountered: {len(errors)}")
        
        if operations:
            print("\n📋 Operations performed:")
            for op in operations:
                print(f"  ✅ {op}")
        
        if errors:
            print("\n⚠️  Errors encountered:")
            for error in errors:
                print(f"  ❌ {error}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during cleanup: {e}")
        return False

def show_help():
    """Show help information"""
    help_text = """
    🚀 Advanced System Analyzer & Maintenance Tool
    
    Usage Options:
    
    1. Command Line Interface (CLI):
       python start_analyzer.py --cli
       - Full system analysis with beautiful terminal output
       - Real-time progress indicators
       - Comprehensive system health report
    
    2. Web Dashboard:
       python start_analyzer.py --web
       - Modern web interface with real-time updates
       - Interactive charts and graphs
       - API endpoints for integration
       - Downloadable reports
    
    3. Quick Health Check:
       python start_analyzer.py --health
       - Fast system health assessment
       - Immediate issue detection
       - Quick recommendations
    
    4. System Cleanup:
       python start_analyzer.py --cleanup
       - Automated system cleanup
       - Temporary file removal
       - Cache clearing
       - Space optimization
    
    5. Install Dependencies:
       python start_analyzer.py --install
       - Install all required packages
       - Check system compatibility
    
    Additional Options:
    --host HOST          Web server host (default: 0.0.0.0)
    --port PORT          Web server port (default: 5000)
    --debug              Enable debug mode for web server
    
    Examples:
    python start_analyzer.py --web --debug
    python start_analyzer.py --cli
    python start_analyzer.py --health
    python start_analyzer.py --cleanup
    """
    print(help_text)

def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description='Advanced System Analyzer & Maintenance Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=show_help()
    )
    
    parser.add_argument('--cli', action='store_true', help='Run command-line interface')
    parser.add_argument('--web', action='store_true', help='Run web dashboard')
    parser.add_argument('--health', action='store_true', help='Run quick health check')
    parser.add_argument('--cleanup', action='store_true', help='Run system cleanup')
    parser.add_argument('--install', action='store_true', help='Install dependencies')
    parser.add_argument('--host', default='0.0.0.0', help='Web server host')
    parser.add_argument('--port', type=int, default=5000, help='Web server port')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    args = parser.parse_args()
    
    # Print banner
    print_banner()
    
    # Check if any mode is specified
    if not any([args.cli, args.web, args.health, args.cleanup, args.install]):
        print("❌ No mode specified. Use --help for usage information.")
        show_help()
        return
    
    # Install dependencies if requested
    if args.install:
        if not check_dependencies():
            return
        print("✅ Dependencies check completed!")
        return
    
    # Check dependencies for other operations
    if not check_dependencies():
        print("❌ Please install dependencies first: python start_analyzer.py --install")
        return
    
    # Run selected mode
    success = False
    
    if args.cli:
        success = run_cli_analyzer()
    elif args.web:
        success = run_web_analyzer(args.host, args.port, args.debug)
    elif args.health:
        success = run_quick_health_check()
    elif args.cleanup:
        success = run_system_cleanup()
    
    if success:
        print("\n✅ Operation completed successfully!")
    else:
        print("\n❌ Operation failed. Check the error messages above.")
        sys.exit(1)

if __name__ == '__main__':
    main() 