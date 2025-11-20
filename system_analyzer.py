#!/usr/bin/env python3
"""
Advanced System Analyzer and Maintenance Tool
A comprehensive one-click solution for system recognition and maintenance
Multi-platform support with security improvements
"""

import os
import sys
import json
import time
import psutil
import platform
import subprocess
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
import logging
from pathlib import Path
import socket
import hashlib
import secrets

# Rich imports for beautiful output
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.layout import Layout
from rich.live import Live
from rich.text import Text
from rich.align import Align

# System monitoring imports
import cpuinfo
try:
    import GPUtil
except ImportError:
    GPUtil = None

console = Console()

@dataclass
class SystemInfo:
    """System information data structure"""
    hostname: str
    os_name: str
    os_version: str
    architecture: str
    kernel: str
    uptime: str
    boot_time: datetime
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'hostname': self.hostname,
            'os_name': self.os_name,
            'os_version': self.os_version,
            'architecture': self.architecture,
            'kernel': self.kernel,
            'uptime': self.uptime,
            'boot_time': self.boot_time.isoformat() if self.boot_time else None
        }

@dataclass
class CPUInfo:
    """CPU information data structure"""
    name: str
    cores: int
    threads: int
    frequency: float
    usage_percent: float
    temperature: Optional[float]
    load_average: List[float]
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'name': self.name,
            'cores': self.cores,
            'threads': self.threads,
            'frequency': self.frequency,
            'usage_percent': self.usage_percent,
            'temperature': self.temperature,
            'load_average': self.load_average
        }

@dataclass
class MemoryInfo:
    """Memory information data structure"""
    total: int
    available: int
    used: int
    free: int
    cached: int
    buffers: int
    swap_total: int
    swap_used: int
    swap_free: int
    usage_percent: float
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'total': self.total,
            'available': self.available,
            'used': self.used,
            'free': self.free,
            'cached': self.cached,
            'buffers': self.buffers,
            'swap_total': self.swap_total,
            'swap_used': self.swap_used,
            'swap_free': self.swap_free,
            'usage_percent': self.usage_percent
        }

@dataclass
class DiskInfo:
    """Disk information data structure"""
    device: str
    mountpoint: str
    filesystem: str
    total: int
    used: int
    free: int
    usage_percent: float
    read_bytes: int
    write_bytes: int
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'device': self.device,
            'mountpoint': self.mountpoint,
            'filesystem': self.filesystem,
            'total': self.total,
            'used': self.used,
            'free': self.free,
            'usage_percent': self.usage_percent,
            'read_bytes': self.read_bytes,
            'write_bytes': self.write_bytes
        }

@dataclass
class NetworkInfo:
    """Network information data structure"""
    interface: str
    ip_address: str
    mac_address: str
    bytes_sent: int
    bytes_recv: int
    packets_sent: int
    packets_recv: int
    speed: float
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'interface': self.interface,
            'ip_address': self.ip_address,
            'mac_address': self.mac_address,
            'bytes_sent': self.bytes_sent,
            'bytes_recv': self.bytes_recv,
            'packets_sent': self.packets_sent,
            'packets_recv': self.packets_recv,
            'speed': self.speed
        }

@dataclass
class ProcessInfo:
    """Process information data structure"""
    pid: int
    name: str
    cpu_percent: float
    memory_percent: float
    memory_rss: int
    status: str
    create_time: float
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'pid': self.pid,
            'name': self.name,
            'cpu_percent': self.cpu_percent,
            'memory_percent': self.memory_percent,
            'memory_rss': self.memory_rss,
            'status': self.status,
            'create_time': self.create_time
        }

class AdvancedSystemAnalyzer:
    """Advanced system analyzer with comprehensive monitoring capabilities"""
    
    def __init__(self):
        self.console = Console()
        self.logger = self._setup_logging()
        self.system_info = None
        self.cpu_info = None
        self.memory_info = None
        self.disk_info = []
        self.network_info = []
        self.processes = []
        self.health_issues = []
        
        # Security: Generate session token
        self.session_token = secrets.token_hex(32)
        
        # Platform detection
        self.platform = platform.system().lower()
        self.is_windows = self.platform == "windows"
        self.is_macos = self.platform == "darwin"
        self.is_linux = self.platform == "linux"
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging with security considerations"""
        logger = logging.getLogger('SystemAnalyzer')
        logger.setLevel(logging.INFO)
        
        # Security: Don't log sensitive information
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        handler = logging.StreamHandler()
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
    
    def get_system_info(self) -> Optional[SystemInfo]:
        """Get comprehensive system information"""
        try:
            # Get hostname safely
            hostname = socket.gethostname()
            
            # Get OS information
            os_name = platform.system()
            os_version = platform.version()
            architecture = platform.machine()
            
            # Get kernel information
            if self.is_linux:
                kernel = platform.release()
            elif self.is_macos:
                kernel = subprocess.check_output(['uname', '-r']).decode().strip()
            elif self.is_windows:
                kernel = platform.release()
            else:
                kernel = "Unknown"
            
            # Get uptime
            if self.is_linux:
                with open('/proc/uptime', 'r') as f:
                    uptime_seconds = float(f.readline().split()[0])
                    uptime = str(timedelta(seconds=uptime_seconds))
            elif self.is_macos:
                uptime_seconds = subprocess.check_output(['sysctl', '-n', 'kern.boottime']).decode()
                # Parse boottime output
                uptime = "Available"  # Simplified for now
            elif self.is_windows:
                uptime_seconds = time.time() - psutil.boot_time()
                uptime = str(timedelta(seconds=uptime_seconds))
            else:
                uptime = "Unknown"
            
            # Get boot time
            boot_time = datetime.fromtimestamp(psutil.boot_time())
            
            return SystemInfo(
                hostname=hostname,
                os_name=os_name,
                os_version=os_version,
                architecture=architecture,
                kernel=kernel,
                uptime=uptime,
                boot_time=boot_time
            )
            
        except Exception as e:
            self.logger.error(f"Error getting system info: {e}")
            return None
    
    def get_cpu_info(self) -> Optional[CPUInfo]:
        """Get detailed CPU information"""
        try:
            # Get CPU info using cpuinfo
            cpu_info = cpuinfo.get_cpu_info()
            
            # Get CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Get CPU frequency
            if self.is_linux:
                try:
                    with open('/proc/cpuinfo', 'r') as f:
                        for line in f:
                            if line.startswith('cpu MHz'):
                                frequency = float(line.split(':')[1].strip())
                                break
                except:
                    frequency = psutil.cpu_freq().current if psutil.cpu_freq() else 0
            elif self.is_macos:
                try:
                    frequency = float(subprocess.check_output(['sysctl', '-n', 'hw.cpufrequency']).decode()) / 1000000
                except:
                    frequency = 0
            elif self.is_windows:
                frequency = psutil.cpu_freq().current if psutil.cpu_freq() else 0
            else:
                frequency = 0
            
            # Get CPU temperature (platform specific)
            temperature = None
            if self.is_linux:
                try:
                    # Try different temperature sources
                    temp_sources = [
                        '/sys/class/thermal/thermal_zone0/temp',
                        '/proc/acpi/thermal_zone/THM0/temperature',
                        '/sys/class/hwmon/hwmon0/temp1_input'
                    ]
                    for source in temp_sources:
                        if os.path.exists(source):
                            with open(source, 'r') as f:
                                temp = float(f.read().strip())
                                if temp > 1000:  # Convert from millidegrees
                                    temp /= 1000
                                temperature = temp
                                break
                except:
                    pass
            elif self.is_macos:
                try:
                    # macOS temperature reading (requires additional tools)
                    pass
                except:
                    pass
            elif self.is_windows:
                try:
                    # Windows temperature reading (requires additional tools)
                    pass
                except:
                    pass
            
            # Get load average
            if self.is_linux:
                load_avg = list(os.getloadavg())
            elif self.is_macos:
                load_avg = list(os.getloadavg())
            elif self.is_windows:
                # Windows doesn't have load average, use CPU usage instead
                load_avg = [cpu_percent / 100.0]
            else:
                load_avg = [0.0]
            
            return CPUInfo(
                name=cpu_info.get('brand_raw', 'Unknown CPU'),
                cores=psutil.cpu_count(logical=False) or 1,
                threads=psutil.cpu_count(logical=True) or 1,
                frequency=frequency,
                usage_percent=cpu_percent,
                temperature=temperature,
                load_average=load_avg
            )
            
        except Exception as e:
            self.logger.error(f"Error getting CPU info: {e}")
            return None
    
    def get_memory_info(self) -> Optional[MemoryInfo]:
        """Get detailed memory information"""
        try:
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            return MemoryInfo(
                total=memory.total,
                available=memory.available,
                used=memory.used,
                free=memory.free,
                cached=getattr(memory, 'cached', 0),
                buffers=getattr(memory, 'buffers', 0),
                swap_total=swap.total,
                swap_used=swap.used,
                swap_free=swap.free,
                usage_percent=memory.percent
            )
            
        except Exception as e:
            self.logger.error(f"Error getting memory info: {e}")
            return None
    
    def get_disk_info(self) -> List[DiskInfo]:
        """Get disk information for all mounted filesystems"""
        try:
            disk_info = []
            
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    io_counters = psutil.disk_io_counters(perdisk=True).get(partition.device, None)
                    
                    disk_info.append(DiskInfo(
                        device=partition.device,
                        mountpoint=partition.mountpoint,
                        filesystem=partition.fstype,
                        total=usage.total,
                        used=usage.used,
                        free=usage.free,
                        usage_percent=usage.percent,
                        read_bytes=io_counters.read_bytes if io_counters else 0,
                        write_bytes=io_counters.write_bytes if io_counters else 0
                    ))
                except Exception as e:
                    self.logger.warning(f"Error getting disk info for {partition.device}: {e}")
                    continue
            
            return disk_info
            
        except Exception as e:
            self.logger.error(f"Error getting disk info: {e}")
            return []
    
    def get_network_info(self) -> List[NetworkInfo]:
        """Get network interface information"""
        try:
            network_info = []
            
            for interface, addresses in psutil.net_if_addrs().items():
                try:
                    # Get IP address
                    ip_address = "N/A"
                    mac_address = "N/A"
                    
                    for addr in addresses:
                        if addr.family == socket.AF_INET:  # IPv4
                            ip_address = addr.address
                        elif addr.family == psutil.AF_LINK:  # MAC address
                            mac_address = addr.address
                    
                    # Get network I/O statistics
                    io_counters = psutil.net_io_counters(pernic=True).get(interface, None)
                    
                    if io_counters:
                        network_info.append(NetworkInfo(
                            interface=interface,
                            ip_address=ip_address,
                            mac_address=mac_address,
                            bytes_sent=io_counters.bytes_sent,
                            bytes_recv=io_counters.bytes_recv,
                            packets_sent=io_counters.packets_sent,
                            packets_recv=io_counters.packets_recv,
                            speed=0.0  # Would need to calculate over time
                        ))
                        
                except Exception as e:
                    self.logger.warning(f"Error getting network info for {interface}: {e}")
                    continue
            
            return network_info
            
        except Exception as e:
            self.logger.error(f"Error getting network info: {e}")
            return []
    
    def get_top_processes(self, limit: int = 10) -> List[ProcessInfo]:
        """Get top processes by resource usage"""
        try:
            processes = []
            
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'memory_info', 'status', 'create_time']):
                try:
                    processes.append(ProcessInfo(
                        pid=proc.info['pid'],
                        name=proc.info['name'],
                        cpu_percent=proc.info['cpu_percent'],
                        memory_percent=proc.info['memory_percent'],
                        memory_rss=proc.info['memory_info'].rss if proc.info['memory_info'] else 0,
                        status=proc.info['status'],
                        create_time=proc.info['create_time']
                    ))
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            # Sort by CPU usage and return top processes
            processes.sort(key=lambda x: x.cpu_percent, reverse=True)
            return processes[:limit]
            
        except Exception as e:
            self.logger.error(f"Error getting top processes: {e}")
            return []
    
    def analyze_system_health(self) -> Dict[str, Any]:
        """Analyze system health and identify issues"""
        try:
            issues = []
            
            # Check CPU usage with correct severity ordering
            if self.cpu_info:
                cpu_usage = self.cpu_info.usage_percent or 0
                if cpu_usage > 95:
                    issues.append({
                        'type': 'cpu_critical_usage',
                        'severity': 'critical',
                        'message': f'CPU usage is critical: {cpu_usage:.1f}%',
                        'recommendation': 'Immediate action required - close applications or restart system'
                    })
                elif cpu_usage > 90:
                    issues.append({
                        'type': 'cpu_high_usage',
                        'severity': 'warning',
                        'message': f'CPU usage is high: {cpu_usage:.1f}%',
                        'recommendation': 'Consider closing unnecessary applications'
                    })
            
            # Check memory usage with correct severity ordering
            if self.memory_info:
                mem_usage = self.memory_info.usage_percent or 0
                if mem_usage > 95:
                    issues.append({
                        'type': 'memory_critical_usage',
                        'severity': 'critical',
                        'message': f'Memory usage is critical: {mem_usage:.1f}%',
                        'recommendation': 'System may become unresponsive - restart recommended'
                    })
                elif mem_usage > 85:
                    issues.append({
                        'type': 'memory_high_usage',
                        'severity': 'warning',
                        'message': f'Memory usage is high: {mem_usage:.1f}%',
                        'recommendation': 'Consider closing applications or adding more RAM'
                    })
            
            # Check disk usage
            for disk in self.disk_info:
                if disk.usage_percent > 90:
                    issues.append({
                        'type': 'disk_high_usage',
                        'severity': 'critical',
                        'message': f'Disk usage is critical on {disk.mountpoint}: {disk.usage_percent:.1f}%',
                        'recommendation': f'Free up space on {disk.mountpoint}'
                    })
                elif disk.usage_percent > 80:
                    issues.append({
                        'type': 'disk_warning_usage',
                        'severity': 'warning',
                        'message': f'Disk usage is high on {disk.mountpoint}: {disk.usage_percent:.1f}%',
                        'recommendation': f'Consider cleaning up {disk.mountpoint}'
                    })
            
            # Check swap usage
            if self.memory_info and self.memory_info.swap_total > 0:
                swap_percent = (self.memory_info.swap_used / self.memory_info.swap_total) * 100
                if swap_percent > 80:
                    issues.append({
                        'type': 'swap_high_usage',
                        'severity': 'warning',
                        'message': f'Swap usage is high: {swap_percent:.1f}%',
                        'recommendation': 'Consider adding more RAM or optimizing memory usage'
                    })
            
            # Check for zombie processes
            zombie_count = len([p for p in self.processes if p.status == 'zombie'])
            if zombie_count > 0:
                issues.append({
                    'type': 'zombie_processes',
                    'severity': 'warning',
                    'message': f'Found {zombie_count} zombie processes',
                    'recommendation': 'Zombie processes may indicate system issues'
                })
            
            return {
                'issues': issues,
                'issue_count': len(issues),
                'critical_count': len([i for i in issues if i['severity'] == 'critical']),
                'warning_count': len([i for i in issues if i['severity'] == 'warning']),
                'overall_health': 'good' if len(issues) == 0 else 'warning' if len([i for i in issues if i['severity'] == 'critical']) == 0 else 'critical'
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing system health: {e}")
            return {
                'issues': [],
                'issue_count': 0,
                'critical_count': 0,
                'warning_count': 0,
                'overall_health': 'unknown'
            }
    
    def perform_system_cleanup(self) -> Dict[str, Any]:
        """Perform system cleanup operations"""
        try:
            cleanup_report = {
                'timestamp': datetime.now().isoformat(),
                'space_freed': 0,
                'files_removed': 0,
                'cache_cleared': 0,
                'logs_cleaned': 0,
                'temp_files_removed': 0,
                'errors': [],
                'operations': []
            }
            
            # Clean temporary files
            temp_dirs = []
            if self.is_linux:
                temp_dirs = ['/tmp', '/var/tmp']
            elif self.is_macos:
                temp_dirs = ['/tmp', '/var/tmp', os.path.expanduser('~/Library/Caches')]
            elif self.is_windows:
                temp_dirs = [os.environ.get('TEMP', ''), os.environ.get('TMP', '')]
            
            for temp_dir in temp_dirs:
                if os.path.exists(temp_dir):
                    try:
                        removed_in_dir = 0
                        # Security: Only remove files older than 7 days
                        cutoff_time = time.time() - (7 * 24 * 60 * 60)
                        
                        for root, dirs, files in os.walk(temp_dir):
                            for file in files:
                                file_path = os.path.join(root, file)
                                try:
                                    if os.path.getmtime(file_path) < cutoff_time:
                                        file_size = os.path.getsize(file_path)
                                        os.remove(file_path)
                                        cleanup_report['space_freed'] += file_size
                                        cleanup_report['temp_files_removed'] += 1
                                        cleanup_report['files_removed'] += 1
                                        removed_in_dir += 1
                                except (OSError, PermissionError):
                                    continue
                        if removed_in_dir:
                            cleanup_report['operations'].append(
                                f"Removed {removed_in_dir} stale temp files from {temp_dir}"
                            )
                    except Exception as e:
                        cleanup_report['errors'].append(f"Error cleaning {temp_dir}: {e}")
            
            # Clean package manager caches
            if self.is_linux:
                try:
                    # Clean apt cache
                    if os.path.exists('/var/cache/apt'):
                        result = subprocess.run(['apt-get', 'clean'], capture_output=True, text=True)
                        if result.returncode == 0:
                            cleanup_report['cache_cleared'] += 1
                            cleanup_report['operations'].append('Cleaned apt cache')
                except Exception as e:
                    cleanup_report['errors'].append(f"Error cleaning apt cache: {e}")
            
            elif self.is_macos:
                try:
                    # Clean Homebrew cache
                    result = subprocess.run(['brew', 'cleanup'], capture_output=True, text=True)
                    if result.returncode == 0:
                        cleanup_report['cache_cleared'] += 1
                        cleanup_report['operations'].append('Cleaned Homebrew cache')
                except Exception as e:
                    cleanup_report['errors'].append(f"Error cleaning Homebrew cache: {e}")
            
            elif self.is_windows:
                try:
                    # Clean Windows temp and prefetch
                    result = subprocess.run(['cleanmgr', '/sagerun:1'], capture_output=True, text=True)
                    if result.returncode == 0:
                        cleanup_report['cache_cleared'] += 1
                        cleanup_report['operations'].append('Ran Windows Disk Cleanup (cleanmgr)')
                except Exception as e:
                    cleanup_report['errors'].append(f"Error running Windows cleanup: {e}")
            
            # Convert bytes to MB
            cleanup_report['space_freed_mb'] = cleanup_report['space_freed'] / (1024 * 1024)
            
            return cleanup_report
            
        except Exception as e:
            self.logger.error(f"Error performing system cleanup: {e}")
            return {
                'timestamp': datetime.now().isoformat(),
                'space_freed': 0,
                'space_freed_mb': 0,
                'files_removed': 0,
                'cache_cleared': 0,
                'logs_cleaned': 0,
                'temp_files_removed': 0,
                'errors': [str(e)],
                'operations': []
            }
    
    def generate_performance_report(self) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        try:
            return {
                'timestamp': datetime.now().isoformat(),
                'system_info': self.system_info.to_dict() if self.system_info else None,
                'cpu_info': self.cpu_info.to_dict() if self.cpu_info else None,
                'memory_info': self.memory_info.to_dict() if self.memory_info else None,
                'disk_info': [disk.to_dict() for disk in self.disk_info],
                'network_info': [net.to_dict() for net in self.network_info],
                'top_processes': [proc.to_dict() for proc in self.processes[:10]],
                'health_analysis': self.analyze_system_health(),
                'session_token': self.session_token
            }
        except Exception as e:
            self.logger.error(f"Error generating performance report: {e}")
            return {'error': str(e)}
    
    def run_comprehensive_analysis(self) -> Dict[str, Any]:
        """Run comprehensive system analysis"""
        try:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=self.console
            ) as progress:
                
                # Get system information
                task = progress.add_task("Getting system information...", total=None)
                self.system_info = self.get_system_info()
                progress.update(task, description="System information collected")
                
                # Get CPU information
                task = progress.add_task("Analyzing CPU...", total=None)
                self.cpu_info = self.get_cpu_info()
                progress.update(task, description="CPU analysis completed")
                
                # Get memory information
                task = progress.add_task("Analyzing memory...", total=None)
                self.memory_info = self.get_memory_info()
                progress.update(task, description="Memory analysis completed")
                
                # Get disk information
                task = progress.add_task("Analyzing disk usage...", total=None)
                self.disk_info = self.get_disk_info()
                progress.update(task, description="Disk analysis completed")
                
                # Get network information
                task = progress.add_task("Analyzing network...", total=None)
                self.network_info = self.get_network_info()
                progress.update(task, description="Network analysis completed")
                
                # Get top processes
                task = progress.add_task("Analyzing processes...", total=None)
                self.processes = self.get_top_processes(20)
                progress.update(task, description="Process analysis completed")
                
                # Analyze system health
                task = progress.add_task("Analyzing system health...", total=None)
                health_analysis = self.analyze_system_health()
                progress.update(task, description="Health analysis completed")
            
            return {
                'system_info': self.system_info,
                'cpu_info': self.cpu_info,
                'memory_info': self.memory_info,
                'disk_info': self.disk_info,
                'network_info': self.network_info,
                'top_processes': self.processes,
                'health_analysis': health_analysis,
                'timestamp': datetime.now().isoformat(),
                'session_token': self.session_token
            }
            
        except Exception as e:
            self.logger.error(f"Error running comprehensive analysis: {e}")
            return {'error': str(e)}
    
    def display_results(self, results: Dict[str, Any]):
        """Display analysis results in a beautiful format"""
        try:
            # Create layout
            layout = Layout()
            layout.split_column(
                Layout(name="header", size=3),
                Layout(name="main"),
                Layout(name="footer", size=3)
            )
            
            # Header
            header = Panel(
                Align.center(
                    Text("🔍 Advanced System Analyzer - Analysis Results", style="bold blue")
                ),
                style="blue"
            )
            
            # Main content
            main_content = []
            
            # System Information
            if results.get('system_info'):
                sys_info = results['system_info']
                system_table = Table(title="🖥️ System Information")
                system_table.add_column("Property", style="cyan")
                system_table.add_column("Value", style="green")
                
                system_table.add_row("Hostname", sys_info.hostname)
                system_table.add_row("OS", f"{sys_info.os_name} {sys_info.os_version}")
                system_table.add_row("Architecture", sys_info.architecture)
                system_table.add_row("Kernel", sys_info.kernel)
                system_table.add_row("Uptime", sys_info.uptime)
                
                main_content.append(system_table)
            
            # CPU Information
            if results.get('cpu_info'):
                cpu_info = results['cpu_info']
                cpu_table = Table(title="⚡ CPU Information")
                cpu_table.add_column("Property", style="cyan")
                cpu_table.add_column("Value", style="green")
                
                cpu_table.add_row("Name", cpu_info.name)
                cpu_table.add_row("Cores", str(cpu_info.cores))
                cpu_table.add_row("Threads", str(cpu_info.threads))
                cpu_table.add_row("Frequency", f"{cpu_info.frequency:.2f} MHz")
                cpu_table.add_row("Usage", f"{cpu_info.usage_percent:.1f}%")
                if cpu_info.temperature:
                    cpu_table.add_row("Temperature", f"{cpu_info.temperature:.1f}°C")
                
                main_content.append(cpu_table)
            
            # Memory Information
            if results.get('memory_info'):
                mem_info = results['memory_info']
                mem_table = Table(title="💾 Memory Information")
                mem_table.add_column("Property", style="cyan")
                mem_table.add_column("Value", style="green")
                
                mem_table.add_row("Total", f"{mem_info.total / (1024**3):.2f} GB")
                mem_table.add_row("Used", f"{mem_info.used / (1024**3):.2f} GB")
                mem_table.add_row("Available", f"{mem_info.available / (1024**3):.2f} GB")
                mem_table.add_row("Usage", f"{mem_info.usage_percent:.1f}%")
                mem_table.add_row("Swap Total", f"{mem_info.swap_total / (1024**3):.2f} GB")
                mem_table.add_row("Swap Used", f"{mem_info.swap_used / (1024**3):.2f} GB")
                
                main_content.append(mem_table)
            
            # Health Analysis
            if results.get('health_analysis'):
                health = results['health_analysis']
                health_table = Table(title="🏥 System Health")
                health_table.add_column("Issue", style="cyan")
                health_table.add_column("Severity", style="red")
                health_table.add_column("Recommendation", style="yellow")
                
                for issue in health['issues']:
                    severity_style = "red" if issue['severity'] == 'critical' else "yellow"
                    health_table.add_row(
                        issue['message'],
                        f"[{severity_style}]{issue['severity'].upper()}[/{severity_style}]",
                        issue['recommendation']
                    )
                
                main_content.append(health_table)
            
            # Display all content
            for content in main_content:
                self.console.print(content)
                self.console.print()  # Empty line for spacing
            
            # Footer
            footer = Panel(
                Align.center(
                    Text(f"Analysis completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", style="dim")
                ),
                style="dim"
            )
            
            self.console.print(footer)
            
        except Exception as e:
            self.logger.error(f"Error displaying results: {e}")
            self.console.print(f"[red]Error displaying results: {e}[/red]")

def main():
    """Main function for CLI usage"""
    try:
        analyzer = AdvancedSystemAnalyzer()
        
        print("🔍 Advanced System Analyzer")
        print("=" * 50)
        
        # Run comprehensive analysis
        results = analyzer.run_comprehensive_analysis()
        
        if 'error' in results:
            print(f"❌ Analysis failed: {results['error']}")
            sys.exit(1)
        
        # Display results
        analyzer.display_results(results)
        
        # Offer cleanup
        print("\n🧹 Would you like to perform system cleanup? (y/n): ", end="")
        response = input().lower().strip()
        
        if response in ['y', 'yes']:
            print("🧹 Performing system cleanup...")
            cleanup_report = analyzer.perform_system_cleanup()
            
            print(f"✅ Cleanup completed!")
            print(f"📊 Space freed: {cleanup_report['space_freed_mb']:.2f} MB")
            print(f"🗑️ Files removed: {cleanup_report['temp_files_removed']}")
            print(f"🧽 Cache cleared: {cleanup_report['cache_cleared']} locations")
            
            if cleanup_report['errors']:
                print("⚠️ Errors during cleanup:")
                for error in cleanup_report['errors']:
                    print(f"  - {error}")
        
        print("\n✨ Analysis completed successfully!")
        
    except KeyboardInterrupt:
        print("\n\n⏹️ Analysis interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 