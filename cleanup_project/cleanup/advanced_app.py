#!/usr/bin/env python3
"""
Advanced System Analyzer Web Application
A sophisticated web interface for system recognition and maintenance
"""

import os
import json
import threading
import time
from datetime import datetime
from flask import Flask, render_template, jsonify, request, send_file
from flask_socketio import SocketIO, emit
from system_analyzer import AdvancedSystemAnalyzer
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global analyzer instance
analyzer = AdvancedSystemAnalyzer()
analysis_results = {}
is_analysis_running = False

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/docs')
def documentation():
    """Documentation page"""
    return render_template('documentation.html')

@app.route('/download/<platform>')
def download_executable(platform):
    """Download executable for different platforms"""
    try:
        if platform == 'linux':
            return send_file('system_analyzer_linux', as_attachment=True, download_name='system_analyzer_linux')
        elif platform == 'windows':
            return send_file('system_analyzer_windows.exe', as_attachment=True, download_name='system_analyzer_windows.exe')
        elif platform == 'macos':
            return send_file('system_analyzer_macos', as_attachment=True, download_name='system_analyzer_macos')
        elif platform == 'source':
            return send_file('cleanup_webapp_package.zip', as_attachment=True, download_name='system_analyzer_source.zip')
        elif platform == 'docker':
            return send_file('Dockerfile', as_attachment=True, download_name='Dockerfile')
        elif platform == 'deb':
            return send_file('system_analyzer.deb', as_attachment=True, download_name='system_analyzer.deb')
        elif platform == 'rpm':
            return send_file('system_analyzer.rpm', as_attachment=True, download_name='system_analyzer.rpm')
        elif platform == 'portable':
            return send_file('system_analyzer_portable.zip', as_attachment=True, download_name='system_analyzer_portable.zip')
        elif platform == 'help_guide':
            return send_file('HELP_GUIDE.md', as_attachment=True, download_name='HELP_GUIDE.md')
        elif platform == 'quick_reference':
            return send_file('QUICK_REFERENCE.md', as_attachment=True, download_name='QUICK_REFERENCE.md')
        elif platform == 'api_docs':
            return send_file('API_DOCUMENTATION.md', as_attachment=True, download_name='API_DOCUMENTATION.md')
        else:
            return jsonify({'error': 'Platform not supported'}), 404
    except FileNotFoundError:
        return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        logger.error(f"Download error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/system/analyze', methods=['POST'])
def start_analysis():
    """Start comprehensive system analysis"""
    global is_analysis_running, analysis_results
    
    if is_analysis_running:
        return jsonify({'error': 'Analysis already running'}), 400
    
    try:
        is_analysis_running = True
        
        # Run analysis in background thread
        def run_analysis():
            global analysis_results
            try:
                results = analyzer.run_comprehensive_analysis()
                analysis_results = results
                
                # Serialize results for WebSocket
                serializable_results = {}
                for key, value in results.items():
                    if hasattr(value, 'to_dict'):
                        serializable_results[key] = value.to_dict()
                    elif isinstance(value, list):
                        serializable_results[key] = [
                            item.to_dict() if hasattr(item, 'to_dict') else item 
                            for item in value
                        ]
                    elif isinstance(value, dict):
                        serializable_results[key] = {}
                        for k, v in value.items():
                            if hasattr(v, 'to_dict'):
                                serializable_results[key][k] = v.to_dict()
                            else:
                                serializable_results[key][k] = v
                    else:
                        serializable_results[key] = value
                
                # Emit results via WebSocket
                socketio.emit('analysis_complete', {
                    'status': 'success',
                    'results': serializable_results,
                    'timestamp': datetime.now().isoformat()
                })
            except Exception as e:
                logger.error(f"Analysis error: {e}")
                socketio.emit('analysis_complete', {
                    'status': 'error',
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                })
            finally:
                global is_analysis_running
                is_analysis_running = False
        
        thread = threading.Thread(target=run_analysis)
        thread.daemon = True
        thread.start()
        
        return jsonify({'status': 'started', 'message': 'Analysis started successfully'})
    
    except Exception as e:
        is_analysis_running = False
        logger.error(f"Error starting analysis: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/system/status')
def get_analysis_status():
    """Get current analysis status"""
    return jsonify({
        'is_running': is_analysis_running,
        'has_results': bool(analysis_results),
        'last_update': datetime.now().isoformat()
    })

@app.route('/api/system/results')
def get_analysis_results():
    """Get latest analysis results"""
    if not analysis_results:
        return jsonify({'error': 'No analysis results available'}), 404
    
    try:
        # Convert dataclass objects to dictionaries for JSON serialization
        serializable_results = {}
        for key, value in analysis_results.items():
            if hasattr(value, 'to_dict'):
                serializable_results[key] = value.to_dict()
            elif isinstance(value, list):
                serializable_results[key] = [
                    item.to_dict() if hasattr(item, 'to_dict') else item 
                    for item in value
                ]
            elif isinstance(value, dict):
                # Handle nested dictionaries
                serializable_results[key] = {}
                for k, v in value.items():
                    if hasattr(v, 'to_dict'):
                        serializable_results[key][k] = v.to_dict()
                    else:
                        serializable_results[key][k] = v
            else:
                serializable_results[key] = value
        
        return jsonify(serializable_results)
    except Exception as e:
        logger.error(f"Error serializing results: {e}")
        return jsonify({'error': f'Serialization error: {str(e)}'}), 500

@app.route('/api/system/cleanup', methods=['POST'])
def perform_cleanup():
    """Perform system cleanup"""
    try:
        cleanup_report = analyzer.perform_system_cleanup()
        return jsonify(cleanup_report)
    except Exception as e:
        logger.error(f"Cleanup error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/system/health')
def get_system_health():
    """Get quick system health check"""
    try:
        # Quick health check without full analysis
        analyzer.system_info = analyzer.get_system_info()
        analyzer.cpu_info = analyzer.get_cpu_info()
        analyzer.memory_info = analyzer.get_memory_info()
        analyzer.disk_info = analyzer.get_disk_info()
        analyzer.processes = analyzer.get_top_processes(limit=10)
        
        health_analysis = analyzer.analyze_system_health()
        
        # Return the same structure as the full analysis
        return jsonify({
            'system_info': analyzer.system_info.to_dict() if analyzer.system_info else None,
            'cpu_info': analyzer.cpu_info.to_dict() if analyzer.cpu_info else None,
            'memory_info': analyzer.memory_info.to_dict() if analyzer.memory_info else None,
            'disk_info': [disk.to_dict() for disk in analyzer.disk_info] if analyzer.disk_info else [],
            'processes': [process.to_dict() for process in analyzer.processes] if analyzer.processes else [],
            'health_analysis': health_analysis,
            'network_info': [],  # Empty for quick health check
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/system/processes')
def get_top_processes():
    """Get top processes"""
    try:
        processes = analyzer.get_top_processes(limit=20)
        return jsonify({
            'processes': [process.to_dict() for process in processes],
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Process list error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/system/network')
def get_network_info():
    """Get network information"""
    try:
        network_info = analyzer.get_network_info()
        return jsonify({
            'network': [net.to_dict() for net in network_info],
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Network info error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/reports/download')
def download_report():
    """Download analysis report as JSON"""
    if not analysis_results:
        return jsonify({'error': 'No analysis results available'}), 404
    
    try:
        report = analyzer.generate_performance_report()
        report_file = f"system_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        return send_file(report_file, as_attachment=True, download_name=report_file)
    except Exception as e:
        logger.error(f"Report download error: {e}")
        return jsonify({'error': str(e)}), 500

@socketio.on('connect')
def handle_connect():
    """Handle WebSocket connection"""
    logger.info('Client connected')
    emit('status', {'message': 'Connected to System Analyzer'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle WebSocket disconnection"""
    logger.info('Client disconnected')

@socketio.on('request_status')
def handle_status_request():
    """Handle status request via WebSocket"""
    emit('status_update', {
        'is_running': is_analysis_running,
        'has_results': bool(analysis_results),
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("🚀 Starting Advanced System Analyzer Web Application...")
    print("📊 Dashboard available at: http://localhost:5000")
    print("🔧 API endpoints available at: http://localhost:5000/api/")
    
    socketio.run(app, host='0.0.0.0', port=5001, debug=True) 