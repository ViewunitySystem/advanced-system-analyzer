#!/usr/bin/env python3
"""
One-Click Advanced System Analyzer
Simple startup script for the sophisticated system maintenance tool
"""

import os
import sys
import subprocess
import time

def main():
    """Main function - one-click system analysis"""
    print("🚀 Advanced System Analyzer & Maintenance Tool")
    print("=" * 60)
    print("🔍 Comprehensive system recognition and maintenance")
    print("📊 Real-time monitoring and analysis")
    print("🛠️  Automated cleanup and optimization")
    print("=" * 60)
    
    # Check if dependencies are installed
    try:
        import flask
        import psutil
        import rich
        print("✅ Dependencies found")
    except ImportError:
        print("📦 Installing dependencies...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
            print("✅ Dependencies installed successfully!")
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies")
            print("Please run: pip install -r requirements.txt")
            return
    
    # Start the web analyzer
    print("\n🌐 Starting Web Dashboard...")
    print("📍 Dashboard will be available at: http://localhost:5000")
    print("💡 Press Ctrl+C to stop the server")
    print("=" * 60)
    
    try:
        # Import and run the web app
        from advanced_app import app, socketio
        
        print("🚀 Server starting...")
        socketio.run(app, host='0.0.0.0', port=5000, debug=False)
        
    except ImportError as e:
        print(f"❌ Error: {e}")
        print("Please ensure all files are present in the current directory")
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

if __name__ == '__main__':
    main() 