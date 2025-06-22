#!/usr/bin/env python3
"""
🦠 Open Source Virus Scanner
Comprehensive virus detection using multiple open-source techniques
No API keys required - completely self-contained
"""

import os
import sys
import hashlib
import json
import time
import logging
import subprocess
import re
import math
import magic
import yara
import requests
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional, Tuple, Union
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Confirm, Prompt
from rich.align import Align

@dataclass
class VirusSignature:
    """Virus signature data structure"""
    name: str
    pattern: str
    description: str
    severity: str
    category: str
    source: str

@dataclass
class ScanResult:
    """Virus scan result"""
    file_path: str
    file_hash: str
    file_size: int
    file_type: str
    threats_found: List[Dict[str, Any]]
    risk_score: int
    status: str
    scan_time: float
    scan_methods: List[str]

class OpenSourceVirusScanner:
    """Open source virus scanner with multiple detection methods"""
    
    def __init__(self):
        self.console = Console()
        self.logger = self._setup_logging()
        self.signatures = self._load_virus_signatures()
        self.yara_rules = self._compile_yara_rules()
        self.suspicious_patterns = self._load_suspicious_patterns()
        self.malware_hashes = self._load_malware_hashes()
        
    def _setup_logging(self) -> logging.Logger:
        """Setup logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('virus_scanner.log'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def _load_virus_signatures(self) -> List[VirusSignature]:
        """Load virus signatures from built-in database"""
        signatures = [
            # Executable patterns
            VirusSignature(
                name="Suspicious Executable",
                pattern=r"\.(exe|bat|cmd|scr|pif|com|vbs|js)$",
                description="Suspicious executable file extension",
                severity="medium",
                category="executable",
                source="builtin"
            ),
            # PowerShell patterns
            VirusSignature(
                name="PowerShell Script",
                pattern=r"powershell|iex\s*\(|invoke-expression",
                description="PowerShell execution patterns",
                severity="high",
                category="script",
                source="builtin"
            ),
            # Shell patterns
            VirusSignature(
                name="Shell Command",
                pattern=r"bash\s+-c|sh\s+-c|cmd\s+/c",
                description="Shell command execution",
                severity="medium",
                category="script",
                source="builtin"
            ),
            # Network patterns
            VirusSignature(
                name="Network Connection",
                pattern=r"curl\s+http|wget\s+http|nc\s+-l|netcat",
                description="Suspicious network connections",
                severity="high",
                category="network",
                source="builtin"
            ),
            # File system patterns
            VirusSignature(
                name="File System Access",
                pattern=r"rm\s+-rf|del\s+/s|format\s+c:",
                description="Dangerous file system operations",
                severity="critical",
                category="filesystem",
                source="builtin"
            ),
            # Registry patterns
            VirusSignature(
                name="Registry Modification",
                pattern=r"reg\s+add|regedit|registry",
                description="Registry modification attempts",
                severity="high",
                category="registry",
                source="builtin"
            ),
            # Cryptocurrency patterns
            VirusSignature(
                name="Cryptocurrency Miner",
                pattern=r"miner|crypto|coin|bitcoin|ethereum|wallet",
                description="Cryptocurrency mining patterns",
                severity="high",
                category="crypto",
                source="builtin"
            ),
            # Keylogger patterns
            VirusSignature(
                name="Keylogger",
                pattern=r"keylog|keystroke|hook|spy",
                description="Keylogging patterns",
                severity="critical",
                category="spyware",
                source="builtin"
            ),
            # Backdoor patterns
            VirusSignature(
                name="Backdoor",
                pattern=r"backdoor|reverse\s+shell|bind\s+shell",
                description="Backdoor patterns",
                severity="critical",
                category="backdoor",
                source="builtin"
            ),
            # Ransomware patterns
            VirusSignature(
                name="Ransomware",
                pattern=r"encrypt|decrypt|ransom|bitcoin.*address",
                description="Ransomware patterns",
                severity="critical",
                category="ransomware",
                source="builtin"
            )
        ]
        return signatures
    
    def _compile_yara_rules(self) -> List[yara.Rule]:
        """Compile YARA rules for pattern matching"""
        rules = []
        
        # Rule 1: Suspicious strings
        rule1_source = """
        rule SuspiciousStrings {
            strings:
                $s1 = "powershell" nocase
                $s2 = "cmd.exe" nocase
                $s3 = "regedit" nocase
                $s4 = "format" nocase
                $s5 = "del /s" nocase
                $s6 = "rm -rf" nocase
                $s7 = "curl" nocase
                $s8 = "wget" nocase
                $s9 = "nc -l" nocase
                $s10 = "netcat" nocase
            condition:
                any of them
        }
        """
        
        # Rule 2: Executable patterns
        rule2_source = """
        rule ExecutablePatterns {
            strings:
                $mz = { 4D 5A }  // MZ header
                $pe = { 50 45 }  // PE header
            condition:
                $mz at 0 and $pe at 0x3C
        }
        """
        
        # Rule 3: Script patterns
        rule3_source = """
        rule ScriptPatterns {
            strings:
                $s1 = "#!/bin/bash" nocase
                $s2 = "#!/bin/sh" nocase
                $s3 = "#!/usr/bin/python" nocase
                $s4 = "#!/usr/bin/perl" nocase
                $s5 = "eval(" nocase
                $s6 = "exec(" nocase
                $s7 = "system(" nocase
            condition:
                any of them
        }
        """
        
        try:
            rules.append(yara.compile(source=rule1_source))
            rules.append(yara.compile(source=rule2_source))
            rules.append(yara.compile(source=rule3_source))
        except Exception as e:
            self.logger.warning(f"Error compiling YARA rules: {e}")
        
        return rules
    
    def _load_suspicious_patterns(self) -> Dict[str, List[Union[str, bytes]]]:
        """Load suspicious patterns for different file types"""
        return {
            'text': [
                'powershell', 'cmd.exe', 'regedit', 'format', 'del /s', 'rm -rf',
                'curl', 'wget', 'nc -l', 'netcat', 'eval(', 'exec(', 'system(',
                'backdoor', 'reverse shell', 'bind shell', 'keylogger', 'spy',
                'miner', 'crypto', 'bitcoin', 'ethereum', 'encrypt', 'decrypt',
                'ransom', 'malware', 'virus', 'trojan', 'rootkit'
            ],
            'binary': [
                b'MZ', b'PE', b'ELF', b'Mach-O', b'DOS', b'Windows'
            ],
            'script': [
                '#!/bin/bash', '#!/bin/sh', '#!/usr/bin/python', '#!/usr/bin/perl',
                'eval(', 'exec(', 'system(', 'subprocess.call', 'os.system'
            ]
        }
    
    def _load_malware_hashes(self) -> Dict[str, str]:
        """Load known malware hashes (sample database)"""
        # This is a small sample - in a real implementation, you'd have a much larger database
        return {
            # Sample hashes (these are examples, not real malware hashes)
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855": "Empty file",
            "da39a3ee5e6b4b0d3255bfef95601890afd80709": "Empty file (SHA1)",
        }
    
    def calculate_file_hash(self, file_path: str, algorithm: str = 'sha256') -> str:
        """Calculate file hash using specified algorithm"""
        try:
            if algorithm == 'sha256':
                hash_obj = hashlib.sha256()
            elif algorithm == 'sha1':
                hash_obj = hashlib.sha1()
            elif algorithm == 'md5':
                hash_obj = hashlib.md5()
            else:
                hash_obj = hashlib.sha256()
            
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_obj.update(chunk)
            return hash_obj.hexdigest()
        except Exception as e:
            self.logger.error(f"Error calculating hash for {file_path}: {e}")
            return ""
    
    def detect_file_type(self, file_path: str) -> str:
        """Detect file type using magic numbers"""
        try:
            mime = magic.from_file(file_path, mime=True)
            return mime
        except Exception as e:
            self.logger.error(f"Error detecting file type for {file_path}: {e}")
            return "unknown"
    
    def scan_with_signatures(self, file_path: str) -> List[Dict[str, Any]]:
        """Scan file using signature patterns"""
        threats = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                
                for signature in self.signatures:
                    if re.search(signature.pattern, content, re.IGNORECASE):
                        threats.append({
                            'type': 'signature',
                            'name': signature.name,
                            'description': signature.description,
                            'severity': signature.severity,
                            'category': signature.category,
                            'pattern': signature.pattern,
                            'source': signature.source
                        })
        except Exception as e:
            self.logger.debug(f"Error scanning {file_path} with signatures: {e}")
        
        return threats
    
    def scan_with_yara(self, file_path: str) -> List[Dict[str, Any]]:
        """Scan file using YARA rules"""
        threats = []
        
        try:
            with open(file_path, 'rb') as f:
                data = f.read()
                
                for rule in self.yara_rules:
                    matches = rule.match(data=data)
                    for match in matches:
                        threats.append({
                            'type': 'yara',
                            'name': match.rule,
                            'description': f"YARA rule match: {match.rule}",
                            'severity': 'medium',
                            'category': 'pattern',
                            'strings': [str(s) for s in match.strings],
                            'source': 'yara'
                        })
        except Exception as e:
            self.logger.debug(f"Error scanning {file_path} with YARA: {e}")
        
        return threats
    
    def scan_with_hash_check(self, file_path: str) -> List[Dict[str, Any]]:
        """Scan file using hash database"""
        threats = []
        
        try:
            file_hash = self.calculate_file_hash(file_path)
            
            if file_hash in self.malware_hashes:
                threats.append({
                    'type': 'hash',
                    'name': 'Known Malware Hash',
                    'description': f"File hash matches known malware: {self.malware_hashes[file_hash]}",
                    'severity': 'critical',
                    'category': 'hash',
                    'hash': file_hash,
                    'source': 'hash_database'
                })
        except Exception as e:
            self.logger.debug(f"Error scanning {file_path} with hash check: {e}")
        
        return threats
    
    def scan_with_entropy_analysis(self, file_path: str) -> List[Dict[str, Any]]:
        """Analyze file entropy for encryption/packing detection"""
        threats = []
        
        try:
            with open(file_path, 'rb') as f:
                data = f.read()
                
                if len(data) > 1024:  # Only analyze files larger than 1KB
                    # Calculate entropy
                    byte_counts = [0] * 256
                    for byte in data:
                        byte_counts[byte] += 1
                    
                    entropy = 0
                    for count in byte_counts:
                        if count > 0:
                            p = count / len(data)
                            entropy -= p * math.log2(p)
                    
                    # High entropy (>7.5) might indicate encryption or packing
                    if entropy > 7.5:
                        threats.append({
                            'type': 'entropy',
                            'name': 'High Entropy File',
                            'description': f"File has high entropy ({entropy:.2f}), possible encryption or packing",
                            'severity': 'medium',
                            'category': 'entropy',
                            'entropy': entropy,
                            'source': 'entropy_analysis'
                        })
        except Exception as e:
            self.logger.debug(f"Error analyzing entropy for {file_path}: {e}")
        
        return threats
    
    def scan_file(self, file_path: str) -> ScanResult:
        """Comprehensive file scan using multiple methods"""
        start_time = time.time()
        threats = []
        scan_methods = []
        
        try:
            # Get file information
            file_size = os.path.getsize(file_path)
            file_hash = self.calculate_file_hash(file_path)
            file_type = self.detect_file_type(file_path)
            
            # Method 1: Signature scanning
            scan_methods.append('signatures')
            signature_threats = self.scan_with_signatures(file_path)
            threats.extend(signature_threats)
            
            # Method 2: YARA rules
            scan_methods.append('yara')
            yara_threats = self.scan_with_yara(file_path)
            threats.extend(yara_threats)
            
            # Method 3: Hash checking
            scan_methods.append('hash')
            hash_threats = self.scan_with_hash_check(file_path)
            threats.extend(hash_threats)
            
            # Method 4: Entropy analysis
            scan_methods.append('entropy')
            entropy_threats = self.scan_with_entropy_analysis(file_path)
            threats.extend(entropy_threats)
            
            # Calculate risk score
            risk_score = 0
            for threat in threats:
                if threat['severity'] == 'critical':
                    risk_score += 100
                elif threat['severity'] == 'high':
                    risk_score += 50
                elif threat['severity'] == 'medium':
                    risk_score += 25
                elif threat['severity'] == 'low':
                    risk_score += 10
            
            # Determine status
            if risk_score >= 100:
                status = 'malicious'
            elif risk_score >= 50:
                status = 'suspicious'
            elif risk_score >= 25:
                status = 'warning'
            else:
                status = 'clean'
            
            scan_time = time.time() - start_time
            
            return ScanResult(
                file_path=file_path,
                file_hash=file_hash,
                file_size=file_size,
                file_type=file_type,
                threats_found=threats,
                risk_score=risk_score,
                status=status,
                scan_time=scan_time,
                scan_methods=scan_methods
            )
            
        except Exception as e:
            self.logger.error(f"Error scanning file {file_path}: {e}")
            return ScanResult(
                file_path=file_path,
                file_hash="",
                file_size=0,
                file_type="unknown",
                threats_found=[],
                risk_score=0,
                status="error",
                scan_time=time.time() - start_time,
                scan_methods=[]
            )
    
    def scan_directory(self, directory_path: str, recursive: bool = True) -> List[ScanResult]:
        """Scan entire directory for viruses"""
        results = []
        
        try:
            if recursive:
                file_paths = []
                for root, dirs, files in os.walk(directory_path):
                    for file in files:
                        file_paths.append(os.path.join(root, file))
            else:
                file_paths = [os.path.join(directory_path, f) for f in os.listdir(directory_path) 
                            if os.path.isfile(os.path.join(directory_path, f))]
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=self.console
            ) as progress:
                task = progress.add_task("Scanning files...", total=len(file_paths))
                
                for file_path in file_paths:
                    progress.update(task, description=f"Scanning {Path(file_path).name}...")
                    
                    # Skip system files and directories
                    if any(skip in file_path for skip in ['/proc/', '/sys/', '/dev/', '/run/']):
                        progress.advance(task)
                        continue
                    
                    try:
                        result = self.scan_file(file_path)
                        results.append(result)
                    except Exception as e:
                        self.logger.error(f"Error scanning {file_path}: {e}")
                    
                    progress.advance(task)
        
        except Exception as e:
            self.logger.error(f"Error scanning directory {directory_path}: {e}")
        
        return results
    
    def display_scan_results(self, results: List[ScanResult]):
        """Display scan results in a formatted table"""
        if not results:
            self.console.print("[green]✅ No files scanned[/green]")
            return
        
        # Filter results with threats
        threat_results = [r for r in results if r.threats_found]
        
        if not threat_results:
            self.console.print("[green]✅ No threats detected![/green]")
            return
        
        # Create summary table
        summary_table = Table(title="🦠 Virus Scan Summary")
        summary_table.add_column("Status", style="red")
        summary_table.add_column("Count", style="cyan")
        summary_table.add_column("Risk Level", style="yellow")
        
        status_counts = {}
        for result in results:
            status = result.status
            if status not in status_counts:
                status_counts[status] = 0
            status_counts[status] += 1
        
        for status, count in status_counts.items():
            risk_level = "High" if status in ['malicious', 'suspicious'] else "Low"
            summary_table.add_row(status, str(count), risk_level)
        
        self.console.print(summary_table)
        
        # Create detailed threats table
        if threat_results:
            threats_table = Table(title="🚨 Detected Threats")
            threats_table.add_column("File", style="cyan")
            threats_table.add_column("Status", style="red")
            threats_table.add_column("Risk Score", style="yellow")
            threats_table.add_column("Threats", style="white")
            threats_table.add_column("Scan Time", style="green")
            
            for result in threat_results:
                threat_names = [t['name'] for t in result.threats_found[:3]]  # Show first 3 threats
                threat_text = ", ".join(threat_names)
                if len(result.threats_found) > 3:
                    threat_text += f" (+{len(result.threats_found) - 3} more)"
                
                threats_table.add_row(
                    Path(result.file_path).name,
                    result.status,
                    str(result.risk_score),
                    threat_text,
                    f"{result.scan_time:.2f}s"
                )
            
            self.console.print(threats_table)

def main():
    """Main function with interactive menu"""
    console = Console()
    
    console.print(Panel.fit(
        "[bold red]🦠 Open Source Virus Scanner[/bold red]\n"
        "Comprehensive virus detection using multiple open-source techniques\n"
        "No API keys required - completely self-contained\n"
        "📞 Support: +31 61 380 3782 (TEL1.NL)",
        border_style="red"
    ))
    
    scanner = OpenSourceVirusScanner()
    
    while True:
        console.print("\n[bold blue]Virus Scanner Options:[/bold blue]")
        console.print("1. 🔍 Scan single file")
        console.print("2. 📁 Scan directory")
        console.print("3. 🏠 Scan home directory")
        console.print("4. 📋 View scan statistics")
        console.print("5. 🚪 Exit")
        
        choice = Prompt.ask("Select option", choices=["1", "2", "3", "4", "5"])
        
        if choice == "1":
            # Scan single file
            file_path = Prompt.ask("Enter file path to scan")
            if os.path.exists(file_path):
                console.print(f"[yellow]Scanning {file_path}...[/yellow]")
                result = scanner.scan_file(file_path)
                scanner.display_scan_results([result])
            else:
                console.print("[red]File not found![/red]")
                
        elif choice == "2":
            # Scan directory
            dir_path = Prompt.ask("Enter directory path to scan")
            if os.path.exists(dir_path):
                recursive = Confirm.ask("Scan recursively (include subdirectories)?")
                console.print(f"[yellow]Scanning directory {dir_path}...[/yellow]")
                results = scanner.scan_directory(dir_path, recursive=recursive)
                scanner.display_scan_results(results)
            else:
                console.print("[red]Directory not found![/red]")
                
        elif choice == "3":
            # Scan home directory
            home_dir = os.path.expanduser("~")
            if Confirm.ask(f"Scan home directory ({home_dir})?"):
                console.print(f"[yellow]Scanning home directory...[/yellow]")
                results = scanner.scan_directory(home_dir, recursive=True)
                scanner.display_scan_results(results)
                
        elif choice == "4":
            # View statistics
            console.print("[blue]Virus Scanner Statistics:[/blue]")
            console.print(f"Loaded signatures: {len(scanner.signatures)}")
            console.print(f"YARA rules: {len(scanner.yara_rules)}")
            console.print(f"Known malware hashes: {len(scanner.malware_hashes)}")
            console.print(f"Suspicious patterns: {sum(len(patterns) for patterns in scanner.suspicious_patterns.values())}")
                
        elif choice == "5":
            console.print("[blue]👋 Goodbye![/blue]")
            break

if __name__ == "__main__":
    main() 