#!/usr/bin/env python3
"""
International Advanced System Analyzer Web Application
Multi-language support with download statistics and security improvements
"""

import os
import json
import threading
import time
import secrets
import hashlib
from datetime import datetime
from typing import Any
from flask import Flask, render_template, jsonify, request, send_file, session, g
from flask_socketio import SocketIO, emit
from system_analyzer import AdvancedSystemAnalyzer
from i18n import i18n_manager
import logging
import platform
import subprocess

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Security: Generate a secure secret key
app.config['SECRET_KEY'] = secrets.token_hex(32)
app.config['SESSION_COOKIE_SECURE'] = False  # Set to True in production with HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

socketio = SocketIO(app, cors_allowed_origins="*")

# Global analyzer instance
analyzer = AdvancedSystemAnalyzer()
analysis_results = {}
is_analysis_running = False

def get_client_ip():
    """Get client IP address safely"""
    if request.headers.get('X-Forwarded-For'):
        forwarded_for = request.headers.get('X-Forwarded-For')
        if forwarded_for:
            return forwarded_for.split(',')[0].strip()
    return request.remote_addr

def get_user_agent():
    """Get user agent safely"""
    return request.headers.get('User-Agent', 'Unknown')

def serialize_analysis_results(data: Any) -> Any:
    """Convert analysis results into JSON-serializable structures"""
    if hasattr(data, 'to_dict'):
        return data.to_dict()
    if isinstance(data, list):
        return [serialize_analysis_results(item) for item in data]
    if isinstance(data, dict):
        return {key: serialize_analysis_results(value) for key, value in data.items()}
    return data

def detect_language():
    """Detect user's preferred language"""
    # Check session first
    if 'language' in session:
        return session['language']
    
    # Check Accept-Language header
    accept_lang = request.headers.get('Accept-Language', '')
    if accept_lang:
        # Parse Accept-Language header
        for lang in accept_lang.split(','):
            lang_code = lang.split(';')[0].strip().lower()
            if lang_code in i18n_manager.supported_languages:
                return lang_code
            # Check primary language code
            primary_lang = lang_code.split('-')[0]
            if primary_lang in i18n_manager.supported_languages:
                return primary_lang
    
    return 'en'

@app.before_request
def before_request():
    """Set up request context"""
    g.language = detect_language()
    g.i18n = i18n_manager
    
    # Record page view
    page = request.endpoint or 'unknown'
    i18n_manager.record_page_view(
        page=page,
        language=g.language,
        ip_address=get_client_ip(),
        user_agent=get_user_agent(),
        session_id=session.get('session_id')
    )

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('international_dashboard.html')

@app.route('/docs')
def documentation():
    """Documentation page"""
    return render_template('international_documentation.html')

@app.route('/api/language/<lang>')
def set_language(lang):
    """Set user's preferred language"""
    if lang in i18n_manager.supported_languages:
        session['language'] = lang
        return jsonify({'status': 'success', 'language': lang})
    return jsonify({'error': 'Unsupported language'}), 400

@app.route('/api/languages')
def get_languages():
    """Get supported languages"""
    languages = {}
    for lang_code in i18n_manager.supported_languages:
        languages[lang_code] = i18n_manager.get_language_name(lang_code)
    return jsonify(languages)

@app.route('/download/<platform>')
def download_executable(platform):
    """Download executable for different platforms with statistics"""
    try:
        # Record download
        i18n_manager.record_download(
            platform=platform,
            language=g.language,
            ip_address=get_client_ip(),
            user_agent=get_user_agent()
        )
        
        # Security: Validate platform parameter
        allowed_platforms = [
            'linux', 'windows', 'macos', 'source', 'docker', 
            'deb', 'rpm', 'portable', 'help_guide', 'quick_reference', 'api_docs'
        ]
        
        if platform not in allowed_platforms:
            return jsonify({'error': 'Invalid platform'}), 400
        
        # Map platform to file
        file_mapping = {
            'linux': ('system_analyzer_linux', 'system_analyzer_linux'),
            'windows': ('system_analyzer_windows.exe', 'system_analyzer_windows.exe'),
            'macos': ('system_analyzer_macos', 'system_analyzer_macos'),
            'source': ('cleanup_webapp_package.zip', 'system_analyzer_source.zip'),
            'docker': ('Dockerfile', 'Dockerfile'),
            'deb': ('system_analyzer.deb', 'system_analyzer.deb'),
            'rpm': ('system_analyzer.rpm', 'system_analyzer.rpm'),
            'portable': ('system_analyzer_portable.zip', 'system_analyzer_portable.zip'),
            'help_guide': ('HELP_GUIDE.md', 'HELP_GUIDE.md'),
            'quick_reference': ('QUICK_REFERENCE.md', 'QUICK_REFERENCE.md'),
            'api_docs': ('API_DOCUMENTATION.md', 'API_DOCUMENTATION.md')
        }
        
        if platform in file_mapping:
            file_path, download_name = file_mapping[platform]
            
            # Security: Check if file exists and is in allowed directory
            if not os.path.exists(file_path) or not os.path.isfile(file_path):
                return jsonify({'error': 'File not found'}), 404
            
            # Security: Prevent directory traversal
            if '..' in file_path or file_path.startswith('/'):
                return jsonify({'error': 'Invalid file path'}), 400
            
            return send_file(file_path, as_attachment=True, download_name=download_name)
        
        return jsonify({'error': 'Platform not supported'}), 404
        
    except Exception as e:
        logger.error(f"Download error: {e}")
        return jsonify({'error': 'Download failed'}), 500

@app.route('/api/statistics')
def get_statistics():
    """Get download and visitor statistics"""
    try:
        stats = i18n_manager.get_download_statistics()
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Statistics error: {e}")
        return jsonify({'error': 'Failed to get statistics'}), 500

@app.route('/api/system/analyze', methods=['POST'])
def start_analysis():
    """Start comprehensive system analysis"""
    global is_analysis_running, analysis_results
    
    if is_analysis_running:
        return jsonify({'error': g.i18n.get_text('analysis_already_running', g.language)}), 400
    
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
        
        return jsonify({
            'status': 'started', 
            'message': g.i18n.get_text('analysis_started', g.language)
        })
    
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
        return jsonify({'error': g.i18n.get_text('no_results_available', g.language)}), 404
    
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
        
        health_data = {
            'system_info': analyzer.system_info.to_dict() if analyzer.system_info else None,
            'cpu_info': analyzer.cpu_info.to_dict() if analyzer.cpu_info else None,
            'memory_info': analyzer.memory_info.to_dict() if analyzer.memory_info else None,
            'disk_info': [disk.to_dict() for disk in analyzer.disk_info] if analyzer.disk_info else []
        }
        
        return jsonify(health_data)
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/system/processes')
def get_top_processes():
    """Get top processes by resource usage"""
    try:
        limit = request.args.get('limit', 10, type=int)
        processes = analyzer.get_top_processes(limit)
        return jsonify([process.to_dict() for process in processes])
    except Exception as e:
        logger.error(f"Processes error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/system/network')
def get_network_info():
    """Get network information"""
    try:
        network_info = analyzer.get_network_info()
        return jsonify([net.to_dict() for net in network_info])
    except Exception as e:
        logger.error(f"Network error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/reports/download')
def download_report():
    """Download analysis report"""
    try:
        if not analysis_results:
            return jsonify({'error': g.i18n.get_text('no_results_available', g.language)}), 404
        
        # Generate report
        serializable_results = serialize_analysis_results(analysis_results)
        report_data = {
            'timestamp': datetime.now().isoformat(),
            'results': serializable_results,
            'language': g.language
        }
        
        # Create temporary report file
        report_file = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        return send_file(report_file, as_attachment=True, download_name=report_file)
        
    except Exception as e:
        logger.error(f"Report download error: {e}")
        return jsonify({'error': str(e)}), 500

@socketio.on('connect')
def handle_connect():
    """Handle WebSocket connection"""
    # Don't access g.language in WebSocket context - use default
    emit('connected', {'status': 'connected', 'language': 'en'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle WebSocket disconnection"""
    pass

@socketio.on('request_status')
def handle_status_request():
    """Handle status request via WebSocket"""
    emit('status_update', {
        'is_running': is_analysis_running,
        'has_results': bool(analysis_results),
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    # Security: Run on localhost only in production
    host = '127.0.0.1' if os.environ.get('FLASK_ENV') == 'production' else '0.0.0.0'
    port = int(os.environ.get('PORT', 5000))
    
    print(f"🚀 Starting International Advanced System Analyzer")
    print(f"🌐 Supported languages: {len(i18n_manager.supported_languages)}")
    print(f"📊 Download statistics enabled")
    print(f"🔒 Security features enabled")
    print(f"🌍 Access at: http://{host}:{port}")
    
    socketio.run(app, host=host, port=port, debug=False, allow_unsafe_werkzeug=True) 