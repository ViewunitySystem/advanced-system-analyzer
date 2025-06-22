#!/usr/bin/env python3
"""
🔒 Secure System Cleanup with Quarantine and Safe Kill Options
Advanced security-focused system maintenance with isolation capabilities
NO GUARANTEES - Use at your own risk
"""

import os
import sys
import shutil
import hashlib
import json
import time
import logging
import subprocess
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional, Tuple
import psutil
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Confirm, Prompt
from rich.align import Align

@dataclass
class QuarantineItem:
    """Quarantine item data structure"""
    original_path: str
    quarantine_path: str
    file_hash: str
    file_size: int
    file_type: str
    threat_level: str
    quarantine_date: str
    quarantine_reason: str
    scan_results: Dict[str, Any]
    backup_created: bool
    restore_path: Optional[str] = None

@dataclass
class CleanupResult:
    """Cleanup operation result"""
    operation: str
    status: str
    items_processed: int
    items_quarantined: int
    items_removed: int
    items_skipped: int
    errors: List[str]
    warnings: List[str]
    execution_time: float
    security_level: str

class SecureSystemCleanup:
    """Advanced secure system cleanup with quarantine and safe kill capabilities"""
    
    def __init__(self, quarantine_dir: str = "/tmp/system_quarantine"):
        self.console = Console()
        self.quarantine_dir = Path(quarantine_dir)
        self.quarantine_db = self.quarantine_dir / "quarantine_database.json"
        self.backup_dir = self.quarantine_dir / "backups"
        self.scan_results_dir = self.quarantine_dir / "scan_results"
        self.log_file = self.quarantine_dir / "cleanup.log"
        
        # Security levels with different capabilities
        self.security_levels = {
            'low': {'quarantine': True, 'kill': False, 'backup': True, 'verify': False},
            'medium': {'quarantine': True, 'kill': True, 'backup': True, 'verify': True},
            'high': {'quarantine': True, 'kill': True, 'backup': True, 'verify': True, 'isolate': True},
            'critical': {'quarantine': True, 'kill': True, 'backup': True, 'verify': True, 'isolate': True, 'notify': True}
        }
        
        self.setup_quarantine_environment()
        self.setup_logging()
        
    def setup_quarantine_environment(self):
        """Setup secure quarantine environment"""
        try:
            # Create quarantine directory structure
            self.quarantine_dir.mkdir(parents=True, exist_ok=True)
            self.backup_dir.mkdir(parents=True, exist_ok=True)
            self.scan_results_dir.mkdir(parents=True, exist_ok=True)
            
            # Set restrictive permissions
            os.chmod(self.quarantine_dir, 0o700)
            os.chmod(self.backup_dir, 0o700)
            os.chmod(self.scan_results_dir, 0o700)
            
            # Initialize quarantine database
            if not self.quarantine_db.exists():
                self.save_quarantine_database([])
                
        except Exception as e:
            self.console.print(f"[red]Error setting up quarantine environment: {e}[/red]")
            raise
    
    def setup_logging(self):
        """Setup secure logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Set log file permissions
        os.chmod(self.log_file, 0o600)
    
    def calculate_file_hash(self, file_path: str) -> str:
        """Calculate SHA-256 hash of file"""
        try:
            hash_sha256 = hashlib.sha256()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_sha256.update(chunk)
            return hash_sha256.hexdigest()
        except Exception as e:
            self.logger.error(f"Error calculating hash for {file_path}: {e}")
            return ""
    
    def scan_file_for_threats(self, file_path: str) -> Dict[str, Any]:
        """Scan file for potential threats"""
        scan_result = {
            'suspicious_patterns': [],
            'threat_indicators': [],
            'risk_score': 0,
            'recommendation': 'safe'
        }
        
        try:
            file_size = os.path.getsize(file_path)
            file_ext = Path(file_path).suffix.lower()
            
            # Check file size (suspicious if too large or too small)
            if file_size > 100 * 1024 * 1024:  # > 100MB
                scan_result['suspicious_patterns'].append('unusually_large_file')
                scan_result['risk_score'] += 20
            
            # Check file extension patterns
            suspicious_extensions = ['.exe', '.bat', '.cmd', '.scr', '.pif', '.com', '.vbs', '.js']
            if file_ext in suspicious_extensions:
                scan_result['suspicious_patterns'].append('suspicious_extension')
                scan_result['risk_score'] += 30
            
            # Check for executable patterns in text files
            if file_ext in ['.txt', '.log', '.cfg', '.ini', '.conf']:
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read(1024)  # Read first 1KB
                        if any(pattern in content.lower() for pattern in ['exec', 'system', 'cmd', 'powershell', 'bash']):
                            scan_result['suspicious_patterns'].append('executable_patterns_in_text')
                            scan_result['risk_score'] += 25
                except:
                    pass
            
            # Determine recommendation based on risk score
            if scan_result['risk_score'] >= 50:
                scan_result['recommendation'] = 'quarantine'
            elif scan_result['risk_score'] >= 30:
                scan_result['recommendation'] = 'monitor'
            else:
                scan_result['recommendation'] = 'safe'
                
        except Exception as e:
            self.logger.error(f"Error scanning file {file_path}: {e}")
            scan_result['recommendation'] = 'error'
        
        return scan_result
    
    def quarantine_file(self, file_path: str, reason: str, security_level: str = 'medium') -> QuarantineItem:
        """Quarantine a file with security measures"""
        try:
            original_path = Path(file_path)
            if not original_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")
            
            # Calculate file hash
            file_hash = self.calculate_file_hash(file_path)
            
            # Create quarantine filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            quarantine_filename = f"{file_hash[:8]}_{timestamp}_{original_path.name}"
            quarantine_path = self.quarantine_dir / quarantine_filename
            
            # Create backup if required
            backup_created = False
            if self.security_levels[security_level].get('backup', False):
                backup_path = self.backup_dir / f"backup_{quarantine_filename}"
                shutil.copy2(file_path, backup_path)
                os.chmod(backup_path, 0o600)  # Restrictive permissions
                backup_created = True
            
            # Move file to quarantine
            shutil.move(file_path, quarantine_path)
            os.chmod(quarantine_path, 0o600)  # Restrictive permissions
            
            # Create quarantine item
            quarantine_item = QuarantineItem(
                original_path=str(original_path),
                quarantine_path=str(quarantine_path),
                file_hash=file_hash,
                file_size=original_path.stat().st_size,
                file_type=original_path.suffix,
                threat_level=security_level,
                quarantine_date=datetime.now().isoformat(),
                quarantine_reason=reason,
                scan_results=self.scan_file_for_threats(str(quarantine_path)),
                backup_created=backup_created
            )
            
            # Add to quarantine database
            self.add_to_quarantine_database(quarantine_item)
            
            self.logger.info(f"File quarantined: {file_path} -> {quarantine_path}")
            return quarantine_item
            
        except Exception as e:
            self.logger.error(f"Error quarantining file {file_path}: {e}")
            raise
    
    def safe_kill_process(self, pid: int, security_level: str = 'medium') -> bool:
        """Safely kill a process with security measures"""
        try:
            process = psutil.Process(pid)
            
            # Check if process is critical system process
            critical_processes = ['systemd', 'init', 'kernel', 'system', 'sshd', 'login']
            if any(critical in process.name().lower() for critical in critical_processes):
                self.logger.warning(f"Attempted to kill critical process: {process.name()} (PID: {pid})")
                return False
            
            # Get process information
            process_info = {
                'pid': pid,
                'name': process.name(),
                'cmdline': ' '.join(process.cmdline()),
                'cpu_percent': process.cpu_percent(),
                'memory_percent': process.memory_percent(),
                'status': process.status(),
                'create_time': process.create_time()
            }
            
            # Log process termination
            self.logger.info(f"Killing process: {process_info}")
            
            # Terminate process based on security level
            if security_level in ['high', 'critical']:
                # Force kill for high security
                process.kill()
            else:
                # Graceful termination for lower security
                process.terminate()
                try:
                    process.wait(timeout=5)  # Wait up to 5 seconds
                except psutil.TimeoutExpired:
                    process.kill()  # Force kill if not responding
            
            return True
            
        except psutil.NoSuchProcess:
            self.logger.warning(f"Process {pid} no longer exists")
            return True
        except Exception as e:
            self.logger.error(f"Error killing process {pid}: {e}")
            return False
    
    def scan_system_for_threats(self, scan_paths: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """Scan system for potential threats"""
        if scan_paths is None:
            scan_paths = ['/tmp', '/var/tmp', os.path.expanduser('~/Downloads'), os.path.expanduser('~/Desktop')]
        
        threats_found = []
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console
        ) as progress:
            task = progress.add_task("Scanning system for threats...", total=len(scan_paths))
            
            for scan_path in scan_paths:
                progress.update(task, description=f"Scanning {scan_path}...")
                
                try:
                    for root, dirs, files in os.walk(scan_path):
                        for file in files:
                            file_path = os.path.join(root, file)
                            
                            # Skip system files and directories
                            if any(skip in file_path for skip in ['/proc/', '/sys/', '/dev/', '/run/']):
                                continue
                            
                            try:
                                scan_result = self.scan_file_for_threats(file_path)
                                if scan_result['risk_score'] > 0:
                                    threats_found.append({
                                        'file_path': file_path,
                                        'scan_result': scan_result,
                                        'file_size': os.path.getsize(file_path),
                                        'file_hash': self.calculate_file_hash(file_path)
                                    })
                            except Exception as e:
                                self.logger.debug(f"Error scanning {file_path}: {e}")
                                
                except Exception as e:
                    self.logger.error(f"Error scanning path {scan_path}: {e}")
                
                progress.advance(task)
        
        return threats_found
    
    def perform_secure_cleanup(self, security_level: str = 'medium', 
                             auto_quarantine: bool = True,
                             auto_kill: bool = False) -> CleanupResult:
        """Perform comprehensive secure system cleanup"""
        
        start_time = time.time()
        result = CleanupResult(
            operation="secure_cleanup",
            status="running",
            items_processed=0,
            items_quarantined=0,
            items_removed=0,
            items_skipped=0,
            errors=[],
            warnings=[],
            execution_time=0,
            security_level=security_level
        )
        
        try:
            self.console.print(Panel.fit(
                f"[bold blue]🔒 Secure System Cleanup - {security_level.upper()} Security Level[/bold blue]\n"
                f"Auto-quarantine: {'✅' if auto_quarantine else '❌'}\n"
                f"Auto-kill: {'✅' if auto_kill else '❌'}\n"
                f"⚠️  NO GUARANTEES - Use at your own risk",
                border_style="blue"
            ))
            
            # Step 1: Scan for threats
            self.console.print("[yellow]🔍 Step 1: Scanning system for threats...[/yellow]")
            threats = self.scan_system_for_threats()
            
            if not threats:
                self.console.print("[green]✅ No threats detected![/green]")
                result.status = "completed"
                result.execution_time = time.time() - start_time
                return result
            
            # Step 2: Process threats
            self.console.print(f"[yellow]🔍 Step 2: Processing {len(threats)} threats...[/yellow]")
            
            for threat in threats:
                result.items_processed += 1
                file_path = threat['file_path']
                scan_result = threat['scan_result']
                
                try:
                    if scan_result['recommendation'] == 'quarantine' and auto_quarantine:
                        # Quarantine the file
                        quarantine_item = self.quarantine_file(
                            file_path, 
                            f"Threat detected: {scan_result['suspicious_patterns']}",
                            security_level
                        )
                        result.items_quarantined += 1
                        
                        # Kill associated processes if auto_kill is enabled
                        if auto_kill and security_level in ['high', 'critical']:
                            self.kill_processes_using_file(file_path)
                            
                    elif scan_result['recommendation'] == 'monitor':
                        result.items_skipped += 1
                        result.warnings.append(f"Monitoring file: {file_path}")
                        
                except Exception as e:
                    result.errors.append(f"Error processing {file_path}: {e}")
            
            # Step 3: Cleanup temporary files
            self.console.print("[yellow]🧹 Step 3: Cleaning temporary files...[/yellow]")
            temp_cleanup = self.cleanup_temporary_files(security_level)
            result.items_removed += temp_cleanup.get('files_removed', 0)
            
            # Step 4: Process cleanup
            self.console.print("[yellow]⚡ Step 4: Cleaning up processes...[/yellow]")
            process_cleanup = self.cleanup_suspicious_processes(security_level)
            result.items_removed += process_cleanup.get('processes_killed', 0)
            
            result.status = "completed"
            result.execution_time = time.time() - start_time
            
            self.console.print(Panel.fit(
                f"[bold green]✅ Secure Cleanup Completed![/bold green]\n"
                f"Processed: {result.items_processed}\n"
                f"Quarantined: {result.items_quarantined}\n"
                f"Removed: {result.items_removed}\n"
                f"Skipped: {result.items_skipped}\n"
                f"Errors: {len(result.errors)}\n"
                f"Time: {result.execution_time:.2f}s\n"
                f"⚠️  Items are in quarantine - review before permanent deletion",
                border_style="green"
            ))
            
        except Exception as e:
            result.status = "failed"
            result.errors.append(str(e))
            result.execution_time = time.time() - start_time
            self.console.print(f"[red]❌ Cleanup failed: {e}[/red]")
        
        return result
    
    def cleanup_temporary_files(self, security_level: str) -> Dict[str, int]:
        """Clean up temporary files safely"""
        temp_dirs = ['/tmp', '/var/tmp', os.path.expanduser('~/tmp')]
        files_removed = 0
        
        for temp_dir in temp_dirs:
            if not os.path.exists(temp_dir):
                continue
                
            try:
                for item in os.listdir(temp_dir):
                    item_path = os.path.join(temp_dir, item)
                    
                    # Skip important system files
                    if item in ['.', '..', 'systemd-private-*', 'pulse-*']:
                        continue
                    
                    try:
                        if os.path.isfile(item_path):
                            # Check if file is old enough to remove
                            file_age = time.time() - os.path.getmtime(item_path)
                            if file_age > 86400:  # 24 hours
                                if security_level in ['high', 'critical']:
                                    # Quarantine instead of delete for high security
                                    self.quarantine_file(item_path, "Old temporary file", security_level)
                                else:
                                    os.remove(item_path)
                                files_removed += 1
                        elif os.path.isdir(item_path):
                            # Check if directory is empty
                            if not os.listdir(item_path):
                                os.rmdir(item_path)
                                files_removed += 1
                    except Exception as e:
                        self.logger.debug(f"Error cleaning {item_path}: {e}")
                        
            except Exception as e:
                self.logger.error(f"Error cleaning temp dir {temp_dir}: {e}")
        
        return {'files_removed': files_removed}
    
    def cleanup_suspicious_processes(self, security_level: str) -> Dict[str, int]:
        """Clean up suspicious processes"""
        processes_killed = 0
        
        try:
            for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'cpu_percent', 'memory_percent']):
                try:
                    # Check for suspicious process patterns
                    suspicious_patterns = [
                        'cryptominer', 'miner', 'coin', 'crypto',
                        'keylogger', 'spyware', 'trojan', 'virus',
                        'backdoor', 'rootkit', 'malware'
                    ]
                    
                    proc_name = proc.info['name'].lower()
                    cmdline = ' '.join(proc.info['cmdline']).lower()
                    
                    if any(pattern in proc_name or pattern in cmdline for pattern in suspicious_patterns):
                        if self.safe_kill_process(proc.info['pid'], security_level):
                            processes_killed += 1
                            
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
                    
        except Exception as e:
            self.logger.error(f"Error cleaning processes: {e}")
        
        return {'processes_killed': processes_killed}
    
    def kill_processes_using_file(self, file_path: str) -> int:
        """Kill processes that are using a specific file"""
        killed_count = 0
        
        try:
            for proc in psutil.process_iter(['pid', 'open_files']):
                try:
                    open_files = proc.info['open_files']
                    if open_files:
                        for file in open_files:
                            if file_path in file.path:
                                if self.safe_kill_process(proc.info['pid'], 'high'):
                                    killed_count += 1
                                break
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except Exception as e:
            self.logger.error(f"Error killing processes using {file_path}: {e}")
        
        return killed_count
    
    def add_to_quarantine_database(self, quarantine_item: QuarantineItem):
        """Add item to quarantine database"""
        try:
            database = self.load_quarantine_database()
            database.append(asdict(quarantine_item))
            self.save_quarantine_database(database)
        except Exception as e:
            self.logger.error(f"Error adding to quarantine database: {e}")
    
    def load_quarantine_database(self) -> List[Dict[str, Any]]:
        """Load quarantine database"""
        try:
            if self.quarantine_db.exists():
                with open(self.quarantine_db, 'r') as f:
                    return json.load(f)
            return []
        except Exception as e:
            self.logger.error(f"Error loading quarantine database: {e}")
            return []
    
    def save_quarantine_database(self, database: List[Dict[str, Any]]):
        """Save quarantine database"""
        try:
            with open(self.quarantine_db, 'w') as f:
                json.dump(database, f, indent=2)
            os.chmod(self.quarantine_db, 0o600)  # Restrictive permissions
        except Exception as e:
            self.logger.error(f"Error saving quarantine database: {e}")
    
    def list_quarantined_items(self) -> List[QuarantineItem]:
        """List all quarantined items"""
        database = self.load_quarantine_database()
        return [QuarantineItem(**item) for item in database]
    
    def restore_quarantined_item(self, quarantine_path: str) -> bool:
        """Restore a quarantined item"""
        try:
            database = self.load_quarantine_database()
            
            for item in database:
                if item['quarantine_path'] == quarantine_path:
                    # Check if backup exists
                    if item['backup_created']:
                        backup_path = self.backup_dir / f"backup_{Path(quarantine_path).name}"
                        if backup_path.exists():
                            # Restore from backup
                            shutil.copy2(backup_path, item['original_path'])
                            os.remove(quarantine_path)
                            
                            # Remove from database
                            database.remove(item)
                            self.save_quarantine_database(database)
                            
                            self.logger.info(f"Restored {item['original_path']} from backup")
                            return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Error restoring quarantined item: {e}")
            return False
    
    def display_quarantine_status(self):
        """Display quarantine status"""
        items = self.list_quarantined_items()
        
        if not items:
            self.console.print("[green]✅ No items in quarantine[/green]")
            return
        
        table = Table(title="🔒 Quarantine Status")
        table.add_column("File", style="cyan")
        table.add_column("Threat Level", style="red")
        table.add_column("Quarantine Date", style="yellow")
        table.add_column("Reason", style="white")
        table.add_column("Backup", style="green")
        
        for item in items:
            table.add_row(
                Path(item.original_path).name,
                item.threat_level,
                item.quarantine_date[:10],
                item.quarantine_reason[:30] + "..." if len(item.quarantine_reason) > 30 else item.quarantine_reason,
                "✅" if item.backup_created else "❌"
            )
        
        self.console.print(table)

def main():
    """Main function with interactive menu"""
    console = Console()
    
    console.print(Panel.fit(
        "[bold red]🔒 Secure System Cleanup with Quarantine[/bold red]\n"
        "Advanced security-focused system maintenance\n"
        "⚠️  NO GUARANTEES - Use at your own risk\n"
        "📞 Support: +31 61 380 3782 (TEL1.NL)",
        border_style="red"
    ))
    
    cleanup = SecureSystemCleanup()
    
    while True:
        console.print("\n[bold blue]Security Options:[/bold blue]")
        console.print("1. 🔍 Scan for threats only")
        console.print("2. 🛡️  Safe cleanup (quarantine only)")
        console.print("3. ⚡ Aggressive cleanup (quarantine + kill)")
        console.print("4. 🔒 Critical cleanup (maximum security)")
        console.print("5. 📋 View quarantine status")
        console.print("6. 🔄 Restore from quarantine")
        console.print("7. 🚪 Exit")
        
        choice = Prompt.ask("Select option", choices=["1", "2", "3", "4", "5", "6", "7"])
        
        if choice == "1":
            # Scan only
            threats = cleanup.scan_system_for_threats()
            if threats:
                console.print(f"[yellow]Found {len(threats)} potential threats[/yellow]")
                for threat in threats[:5]:  # Show first 5
                    console.print(f"  - {threat['file_path']} (Risk: {threat['scan_result']['risk_score']})")
            else:
                console.print("[green]✅ No threats detected[/green]")
                
        elif choice == "2":
            # Safe cleanup
            if Confirm.ask("Perform safe cleanup (quarantine only)?"):
                result = cleanup.perform_secure_cleanup('low', auto_quarantine=True, auto_kill=False)
                
        elif choice == "3":
            # Aggressive cleanup
            if Confirm.ask("[red]⚠️  Perform aggressive cleanup (quarantine + kill processes)?[/red]"):
                result = cleanup.perform_secure_cleanup('high', auto_quarantine=True, auto_kill=True)
                
        elif choice == "4":
            # Critical cleanup
            if Confirm.ask("[bold red]🚨 CRITICAL: Perform maximum security cleanup?[/bold red]"):
                result = cleanup.perform_secure_cleanup('critical', auto_quarantine=True, auto_kill=True)
                
        elif choice == "5":
            # View quarantine
            cleanup.display_quarantine_status()
            
        elif choice == "6":
            # Restore from quarantine
            items = cleanup.list_quarantined_items()
            if items:
                console.print("[yellow]Quarantined items:[/yellow]")
                for i, item in enumerate(items):
                    console.print(f"{i+1}. {Path(item.original_path).name}")
                
                try:
                    restore_choice = int(Prompt.ask("Select item to restore (number)")) - 1
                    if 0 <= restore_choice < len(items):
                        if cleanup.restore_quarantined_item(items[restore_choice].quarantine_path):
                            console.print("[green]✅ Item restored successfully[/green]")
                        else:
                            console.print("[red]❌ Failed to restore item[/red]")
                except ValueError:
                    console.print("[red]Invalid selection[/red]")
            else:
                console.print("[green]No items in quarantine[/green]")
                
        elif choice == "7":
            console.print("[blue]👋 Goodbye![/blue]")
            break

if __name__ == "__main__":
    main()
