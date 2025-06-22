# 🚀 Advanced System Analyzer & Maintenance Tool

A comprehensive one-click solution for advanced system recognition and maintenance, featuring sophisticated monitoring capabilities, real-time analysis, and automated system optimization.

## 📞 Support Contact
**For technical support and assistance:**
- **Phone**: +31 61 380 3782 (TEL1.NL)
- **Email**: support@tel1.nl
- **Hours**: Monday-Friday 9:00-18:00 CET
- **Emergency**: Email with "URGENT" subject for critical issues

---

## ✨ Features

### 🔍 Advanced System Recognition
- **Comprehensive System Analysis**: Complete hardware and software inventory
- **Real-time Monitoring**: Live performance tracking with WebSocket updates
- **Health Assessment**: Intelligent issue detection and recommendations
- **Process Analysis**: Top resource-consuming processes identification
- **Network Monitoring**: Interface and traffic analysis

### 🛠️ System Maintenance
- **Automated Cleanup**: Smart temporary file removal and cache clearing
- **Performance Optimization**: System resource optimization
- **Health Monitoring**: Continuous system health tracking
- **Issue Resolution**: Automated problem detection and solutions

### 📊 Beautiful Interfaces
- **Modern Web Dashboard**: Responsive, real-time web interface
- **Command Line Interface**: Rich terminal output with progress indicators
- **Interactive Charts**: Visual performance metrics and trends
- **Real-time Updates**: Live data streaming via WebSocket

### 📈 Advanced Analytics
- **Performance History**: Historical data tracking and trends
- **Predictive Analysis**: Machine learning-based performance prediction
- **Custom Reports**: Exportable analysis reports in multiple formats
- **API Integration**: RESTful API for external integrations

## 🏗️ Architecture

```
Advanced System Analyzer
├── system_analyzer.py      # Core analysis engine
├── advanced_app.py         # Web application server
├── run.py                  # One-click startup script
├── requirements_simple.txt # Essential dependencies
├── templates/
│   └── dashboard.html      # Modern web dashboard
└── static/                 # Web assets
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the project
cd cleanup

# Install dependencies
pip install -r requirements_simple.txt

# Or use the automated installer
python run.py
```

### 2. Usage Options

#### Web Dashboard (Recommended)
```bash
python run.py
# Open http://localhost:5000 in your browser
```

#### Command Line Interface
```bash
python system_analyzer.py
```

#### Quick Health Check
```bash
python -c "from system_analyzer import AdvancedSystemAnalyzer; a = AdvancedSystemAnalyzer(); a.run_comprehensive_analysis()"
```

#### System Cleanup
```bash
python -c "from system_analyzer import AdvancedSystemAnalyzer; a = AdvancedSystemAnalyzer(); print(a.perform_system_cleanup())"
```

#### Direct Web Server
```bash
python advanced_app.py
```

## 📊 System Analysis Capabilities

### Hardware Analysis
- **CPU**: Usage, temperature, frequency, cores, load average
- **Memory**: RAM usage, swap utilization, memory pressure
- **Storage**: Disk usage, I/O statistics, filesystem health
- **Network**: Interface status, traffic analysis, connectivity

### Software Analysis
- **Operating System**: Version, architecture, kernel, uptime
- **Processes**: Resource usage, performance ranking, status
- **Services**: Running services, dependencies, health
- **Security**: Basic security assessment and recommendations

### Performance Metrics
- **Real-time Monitoring**: Live CPU, memory, disk, network usage
- **Historical Data**: Performance trends and patterns
- **Predictive Analysis**: Future performance predictions
- **Alerting**: Threshold-based notifications

## 🛠️ Maintenance Features

### Automated Cleanup
- **Temporary Files**: Removal of old temp files and caches
- **Package Cache**: Clearing of package manager caches
- **Log Rotation**: Intelligent log management
- **Space Optimization**: Disk space reclamation

### System Optimization
- **Resource Management**: Memory and CPU optimization
- **Process Prioritization**: Intelligent process scheduling
- **Network Optimization**: Connection and bandwidth management
- **Storage Optimization**: File system and disk optimization

## 🌐 Web Dashboard Features

### Real-time Dashboard
- **Live Metrics**: Real-time system performance display
- **Interactive Charts**: Dynamic performance visualizations
- **Health Indicators**: Color-coded system health status
- **Process Monitor**: Live process list with resource usage

### API Endpoints
```
GET  /api/system/health      # Quick health check
POST /api/system/analyze     # Start full analysis
GET  /api/system/status      # Analysis status
GET  /api/system/results     # Analysis results
POST /api/system/cleanup     # Perform cleanup
GET  /api/system/processes   # Top processes
GET  /api/system/network     # Network information
GET  /api/reports/download   # Download report
```

### WebSocket Events
- `analysis_complete`: Analysis completion notification
- `status_update`: Real-time status updates
- `health_update`: Live health monitoring

## 📋 System Requirements

### Minimum Requirements
- **OS**: Linux (Ubuntu 18.04+, CentOS 7+, Debian 9+), Windows 10/11, macOS 10.15+
- **Python**: 3.8 or higher
- **Memory**: 512 MB RAM
- **Storage**: 100 MB free space

### Recommended Requirements
- **OS**: Linux with systemd
- **Python**: 3.9 or higher
- **Memory**: 2 GB RAM or more
- **Storage**: 1 GB free space
- **Network**: Internet connection for package installation

## 🔧 Configuration

### Environment Variables
```bash
export FLASK_ENV=production
export FLASK_DEBUG=false
export SYSTEM_ANALYZER_LOG_LEVEL=INFO
```

### Configuration Files
- `system_analyzer.log`: Application logs
- `system_report_*.json`: Analysis reports
- `requirements_simple.txt`: Python dependencies

## 📊 Performance Monitoring

### Metrics Collected
- **CPU Usage**: Percentage and load average
- **Memory Usage**: RAM and swap utilization
- **Disk Usage**: Space and I/O statistics
- **Network Usage**: Traffic and bandwidth
- **Process Metrics**: Resource consumption per process
- **System Health**: Overall system status

### Health Assessment
- **Critical Issues**: Immediate attention required
- **Warnings**: Potential problems detected
- **Recommendations**: Optimization suggestions
- **Trends**: Performance pattern analysis

## 🚨 Troubleshooting

### Common Issues

#### Permission Errors
```bash
# Run with sudo for system-level access
sudo python run.py
```

#### Missing Dependencies
```bash
# Reinstall dependencies
pip install -r requirements_simple.txt --force-reinstall
```

#### Web Server Issues
```bash
# Check if port is available
netstat -tulpn | grep :5000

# Use different port
python advanced_app.py --port 8080
```

#### Analysis Failures
```bash
# Check system permissions
ls -la /proc /sys

# Run health check first
python -c "from system_analyzer import AdvancedSystemAnalyzer; a = AdvancedSystemAnalyzer(); a.run_comprehensive_analysis()"
```

### Log Files
- **Application Logs**: `system_analyzer.log`
- **Web Server Logs**: Flask development server logs
- **System Logs**: `/var/log/syslog` or `journalctl`

## 🔒 Security Considerations

### Access Control
- **Web Interface**: Configure firewall rules
- **API Access**: Implement authentication if needed
- **System Access**: Use appropriate user permissions

### Data Privacy
- **Local Processing**: All analysis done locally
- **No External Data**: No data sent to external servers
- **Secure Storage**: Reports stored locally only

## 📈 Advanced Usage

### Custom Analysis
```python
from system_analyzer import AdvancedSystemAnalyzer

analyzer = AdvancedSystemAnalyzer()
results = analyzer.run_comprehensive_analysis()
analyzer.display_results(results)
```

### API Integration
```python
import requests

# Start analysis
response = requests.post('http://localhost:5000/api/system/analyze')
print(response.json())

# Get results
results = requests.get('http://localhost:5000/api/system/results')
print(results.json())
```

### Scheduled Monitoring
```bash
# Add to crontab for regular monitoring
0 */6 * * * /usr/bin/python3 /path/to/run.py
```

## 🤝 Contributing

### Development Setup
```bash
# Clone repository
git clone <repository-url>
cd cleanup

# Install development dependencies
pip install -r requirements_simple.txt

# Run tests
python -m pytest tests/

# Start development server
python run.py
```

### Code Style
- Follow PEP 8 guidelines
- Use type hints
- Add docstrings to functions
- Include error handling

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **psutil**: System and process utilities
- **Flask**: Web framework
- **Rich**: Beautiful terminal output
- **Chart.js**: Interactive charts
- **Bootstrap**: Modern UI components

## 📞 Support & Documentation

### Getting Help
- **Phone**: +31 61 380 3782 (TEL1.NL)
- **Email**: support@tel1.nl
- **Hours**: Monday-Friday 9:00-18:00 CET
- **Emergency**: Email with "URGENT" subject

### Documentation
- **Quick Reference**: QUICK_REFERENCE.md
- **Help Guide**: HELP_GUIDE.md (Multi-language)
- **Technical Docs**: This README
- **API Documentation**: Available in web dashboard
- **Log Files**: system_analyzer.log

### Common Support Topics
1. Installation issues
2. Permission problems
3. Port conflicts
4. Performance optimization
5. System health issues
6. Report generation
7. API integration
8. Custom configurations

---

## 🎉 Ready to Start!

Your sophisticated system analyzer is ready to use:

- **Web Dashboard**: http://localhost:5000
- **Command Line**: `python system_analyzer.py`
- **One-Click Start**: `python run.py`

**🚀 Start with `python run.py` for the full experience!**

---

*Advanced System Analyzer v1.0 - TEL1.NL Support: +31 61 380 3782* 