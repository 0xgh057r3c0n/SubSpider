#!/usr/bin/env python3
"""
subspider.py - Recursive subdomain enumeration toolkit
Usage: python3 subspider.py google.com
"""

import dns.resolver
import dns.exception
import json
import time
import argparse
import sys
from collections import deque
import threading
from datetime import datetime
from pathlib import Path
import os
import subprocess
import tempfile
import shutil
import signal
from concurrent.futures import ThreadPoolExecutor, as_completed

# Color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'
    DIM = '\033[2m'
    
    # Background colors
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'
    BG_MAGENTA = '\033[45m'
    BG_CYAN = '\033[46m'

# ASCII Art Banner
BANNER = r'''
  _________    ___.     _________      .__    .___            
 /   _____/__ _\_ |__  /   _____/_____ |__| __| _/___________ 
 \_____  \|  |  \ __ \ \_____  \\____ \|  |/ __ |/ __ \_  __ \
 /        \  |  / \_\ \/        \  |_> >  / /_/ \  ___/|  | \/
/_______  /____/|___  /_______  /   __/|__\____ |\___  >__|   
        \/          \/        \/|__|           \/    \/       
'''

def print_banner():
    """Print the tool banner with colors"""
    print("\n" + Colors.RED + Colors.BOLD + BANNER + Colors.END)
    print(f"{Colors.RED}{Colors.BOLD}╔══════════════════════════════════════════════════════════════════════════════╗{Colors.END}")
    print(f"{Colors.RED}{Colors.BOLD}║{Colors.END} {Colors.GREEN}{Colors.BOLD}🔍 Recursive Subdomain Enumeration Toolkit{Colors.END}                              {Colors.RED}{Colors.BOLD}║{Colors.END}")
    print(f"{Colors.RED}{Colors.BOLD}║{Colors.END} {Colors.YELLOW}👤 Author: 0xgh057r3c0n{Colors.END}                                                {Colors.RED}{Colors.BOLD}║{Colors.END}")
    print(f"{Colors.RED}{Colors.BOLD}║{Colors.END} {Colors.CYAN}📌 Version: 2.0.0{Colors.END}                                                     {Colors.RED}{Colors.BOLD}║{Colors.END}")
    print(f"{Colors.RED}{Colors.BOLD}║{Colors.END} {Colors.DIM}⚡ Powered by Subfinder{Colors.END}                                                 {Colors.RED}{Colors.BOLD}║{Colors.END}")
    print(f"{Colors.RED}{Colors.BOLD}╚══════════════════════════════════════════════════════════════════════════════╝{Colors.END}\n")

def colorize(text, color, style=None):
    """Apply color and style to text"""
    if style:
        return f"{style}{color}{text}{Colors.END}"
    return f"{color}{text}{Colors.END}"

def print_header(text, color=Colors.CYAN):
    """Print a colored header"""
    print(f"\n{color}{Colors.BOLD}{'=' * 70}{Colors.END}")
    print(f"{color}{Colors.BOLD}{text}{Colors.END}")
    print(f"{color}{Colors.BOLD}{'=' * 70}{Colors.END}")

def print_success(text):
    """Print success message in green"""
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")

def print_error(text):
    """Print error message in red"""
    print(f"{Colors.RED}✗ {text}{Colors.END}")

def print_warning(text):
    """Print warning message in yellow"""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.END}")

def print_info(text):
    """Print info message in blue"""
    print(f"{Colors.BLUE}ℹ {text}{Colors.END}")

def print_progress(text):
    """Print progress message in cyan"""
    print(f"{Colors.CYAN}→ {text}{Colors.END}")

class SubdomainEnumerator:
    def __init__(self, domain, max_depth=3, timeout=30, 
                 subfinder_path=None, dns_timeout=5,
                 rate_limit=0, threads=10, silent=True,
                 retry_count=2, retry_delay=3,
                 output_file=None, save_interval=10,
                 no_color=False, show_banner=True):
        self.domain = domain.lower().strip()
        self.max_depth = max_depth
        self.timeout = timeout
        self.dns_timeout = dns_timeout
        self.visited = set()
        self.queue = deque()
        self.results = {}
        self.wildcard_ips = set()
        self.wildcard_detected = False
        self.lock = threading.Lock()
        self.request_count = 0
        self.subfinder_path = subfinder_path or self.find_subfinder()
        self.subfinder_available = False
        self.rate_limit = rate_limit
        self.threads = threads
        self.silent = silent
        self.retry_count = retry_count
        self.retry_delay = retry_delay
        self.all_subdomains = set()
        self.output_file = output_file
        self.save_interval = save_interval
        self.last_save_time = time.time()
        self.no_color = no_color
        self.show_banner = show_banner
        self.scan_stats = {
            'total_scans': 0,
            'successful_scans': 0,
            'failed_scans': 0,
            'total_subdomains_found': 0,
            'last_save_count': 0
        }
        
        # Disable colors if no_color is True
        if self.no_color:
            for attr in dir(Colors):
                if not attr.startswith('__'):
                    setattr(Colors, attr, '')
        
        # Show banner
        if self.show_banner:
            print_banner()
        
        # Initialize DNS resolver
        self.resolver = dns.resolver.Resolver()
        self.resolver.timeout = dns_timeout
        self.resolver.lifetime = dns_timeout
        
        # Generate default output filename if not provided
        if not self.output_file:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            self.output_file = f"{domain}_subdomains_{timestamp}.txt"
        
        print_info(f"Results will be saved to: {colorize(self.output_file, Colors.YELLOW, Colors.BOLD)}")
        
        # Check if Subfinder is available
        print_info(f"Looking for Subfinder at: {self.subfinder_path}")
        self.subfinder_available = self.check_subfinder()
        if not self.subfinder_available:
            print_error("Subfinder not found. Please provide the correct path:")
            print(f"    python3 subspider.py {domain} --subfinder-path /path/to/subfinder")
            print("    Or install: go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest")
            sys.exit(1)
    
    def find_subfinder(self):
        """Find Subfinder in common locations"""
        # Check current directory
        if os.path.exists('./subfinder'):
            return os.path.abspath('./subfinder')
        
        # Check home directory
        home_subfinder = os.path.expanduser('~/subfinder')
        if os.path.exists(home_subfinder):
            return home_subfinder
        
        # Check if it's in PATH
        which_subfinder = shutil.which('subfinder')
        if which_subfinder:
            return which_subfinder
        
        # Check common installation paths
        common_paths = [
            '/usr/local/bin/subfinder',
            '/usr/bin/subfinder',
            '/home/gaurav/go/bin/subfinder',
            os.path.expanduser('~/go/bin/subfinder'),
            os.path.expanduser('~/.local/bin/subfinder'),
        ]
        
        for path in common_paths:
            if os.path.exists(path):
                return path
        
        return 'subfinder'
    
    def check_subfinder(self):
        """Check if Subfinder is installed and accessible"""
        try:
            if os.path.exists(self.subfinder_path):
                if not os.access(self.subfinder_path, os.X_OK):
                    print_error(f"Subfinder found but not executable: {self.subfinder_path}")
                    return False
            else:
                which_subfinder = shutil.which(self.subfinder_path)
                if which_subfinder:
                    self.subfinder_path = which_subfinder
                else:
                    print_error(f"Subfinder not found at: {self.subfinder_path}")
                    return False
            
            result = subprocess.run(
                [self.subfinder_path, '-version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                version = result.stdout.strip() or result.stderr.strip()
                print_success(f"Subfinder found: {colorize(version, Colors.GREEN)}")
                print_info(f"Subfinder path: {self.subfinder_path}")
                return True
        except (subprocess.SubprocessError, FileNotFoundError) as e:
            print_error(f"Error running Subfinder: {e}")
            return False
        return False
    
    def save_subdomains(self, force=False):
        """Save all discovered subdomains to file"""
        current_time = time.time()
        
        if not force and (current_time - self.last_save_time) < self.save_interval:
            return
        
        try:
            all_subs = set()
            for depth, subdomains in self.results.items():
                if depth != 0:
                    all_subs.update(subdomains)
            
            if len(all_subs) == self.scan_stats['last_save_count'] and not force:
                return
            
            with open(self.output_file, 'w') as f:
                f.write(f"# Subdomain enumeration results for: {self.domain}\n")
                f.write(f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"# Total subdomains: {len(all_subs)}\n")
                f.write("# " + "=" * 60 + "\n\n")
                
                for depth in sorted(self.results.keys()):
                    if depth == 0:
                        continue
                    subdomains = self.results[depth]
                    if subdomains:
                        f.write(f"# Depth {depth} ({len(subdomains)} subdomains)\n")
                        for sub in sorted(subdomains):
                            f.write(f"{sub}\n")
                        f.write("\n")
                
                f.write("# " + "=" * 60 + "\n")
                f.write(f"# Total unique subdomains: {len(all_subs)}\n")
                f.write(f"# Max depth reached: {self.max_depth}\n")
                f.write(f"# Scan completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            
            self.scan_stats['last_save_count'] = len(all_subs)
            self.last_save_time = current_time
            
            if not self.silent:
                print_success(f"Auto-saved {colorize(str(len(all_subs)), Colors.YELLOW, Colors.BOLD)} subdomains to: {colorize(self.output_file, Colors.CYAN)}")
                
        except Exception as e:
            print_error(f"Error saving subdomains: {e}")
    
    def run_subfinder(self, domain, depth):
        """Run Subfinder to enumerate subdomains"""
        self.scan_stats['total_scans'] += 1
        print_progress(f"Subfinder scanning: {colorize(domain, Colors.YELLOW, Colors.BOLD)} (depth {colorize(str(depth), Colors.CYAN)}/{self.max_depth})")
        
        for attempt in range(self.retry_count + 1):
            tmp_path = None
            try:
                with tempfile.NamedTemporaryFile(mode='w+', suffix='.txt', delete=False) as tmp:
                    tmp_path = tmp.name
                
                cmd = [
                    self.subfinder_path,
                    '-d', domain,
                    '-o', tmp_path,
                    '-timeout', str(self.timeout),
                ]
                
                if self.silent:
                    cmd.append('-silent')
                
                if self.threads > 0:
                    cmd.extend(['-t', str(self.threads)])
                
                if self.rate_limit > 0:
                    cmd.extend(['-r', str(self.rate_limit)])
                
                start_time = time.time()
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout + 5
                )
                elapsed = time.time() - start_time
                
                subdomains = set()
                if os.path.exists(tmp_path) and os.path.getsize(tmp_path) > 0:
                    with open(tmp_path, 'r') as f:
                        for line in f:
                            sub = line.strip().lower()
                            if sub and sub.endswith(f'.{domain}') and sub != domain:
                                subdomains.add(sub)
                    os.unlink(tmp_path)
                    tmp_path = None
                
                if not subdomains and result.stdout:
                    for line in result.stdout.splitlines():
                        # Skip Subfinder info lines
                        if '[INF]' in line or '[ERR]' in line or '[' in line:
                            continue
                        sub = line.strip().lower()
                        if sub and sub.endswith(f'.{domain}') and sub != domain:
                            subdomains.add(sub)
                
                if subdomains:
                    print_success(f"Found {colorize(str(len(subdomains)), Colors.YELLOW, Colors.BOLD)} subdomains in {colorize(f'{elapsed:.1f}s', Colors.CYAN)}")
                    self.scan_stats['successful_scans'] += 1
                    self.scan_stats['total_subdomains_found'] += len(subdomains)
                    return subdomains
                else:
                    print_info(f"No subdomains found for {domain}")
                    self.scan_stats['successful_scans'] += 1
                    return set()
                
            except subprocess.TimeoutExpired:
                print_warning(f"Subfinder timed out (attempt {attempt + 1}/{self.retry_count + 1})")
                if attempt < self.retry_count:
                    print_progress(f"Retrying in {self.retry_delay}s...")
                    time.sleep(self.retry_delay)
                else:
                    print_error(f"Subfinder failed after {self.retry_count + 1} attempts")
                    self.scan_stats['failed_scans'] += 1
                    if tmp_path and os.path.exists(tmp_path):
                        os.unlink(tmp_path)
                    return set()
                    
            except Exception as e:
                print_error(f"Subfinder error: {e}")
                self.scan_stats['failed_scans'] += 1
                if tmp_path and os.path.exists(tmp_path):
                    os.unlink(tmp_path)
                return set()
        
        return set()
    
    def validate_dns(self, subdomain):
        """Validate if a subdomain resolves to an actual IP"""
        try:
            answers = self.resolver.resolve(subdomain, 'A')
            if answers:
                return True
        except:
            pass
        
        try:
            answers = self.resolver.resolve(subdomain, 'AAAA')
            if answers:
                return True
        except:
            pass
        
        return False
    
    def validate_subdomains_batch(self, subdomains):
        """Validate multiple subdomains using threading"""
        if not subdomains:
            return set()
        
        valid_subdomains = set()
        print_progress(f"Validating {colorize(str(len(subdomains)), Colors.YELLOW)} subdomains with DNS...")
        
        with ThreadPoolExecutor(max_workers=min(20, len(subdomains))) as executor:
            future_to_sub = {executor.submit(self.validate_dns, sub): sub for sub in subdomains}
            
            for future in as_completed(future_to_sub):
                sub = future_to_sub[future]
                try:
                    if future.result(timeout=3):
                        valid_subdomains.add(sub)
                except:
                    pass
        
        if valid_subdomains:
            print_success(f"{colorize(str(len(valid_subdomains)), Colors.GREEN, Colors.BOLD)} subdomains validated")
        else:
            print_info("No subdomains passed DNS validation")
        
        return valid_subdomains
    
    def enumerate_subdomains(self, domain, depth):
        """Enumerate subdomains for a given domain at a specific depth"""
        if depth > self.max_depth:
            return set()
        
        subdomains = self.run_subfinder(domain, depth)
        
        if not subdomains:
            return set()
        
        valid_subdomains = self.validate_subdomains_batch(subdomains)
        return valid_subdomains
    
    def run(self):
        """Main enumeration loop"""
        print_header(f"🚀 RECURSIVE SUBDOMAIN ENUMERATION")
        print_info(f"Target: {colorize(self.domain, Colors.YELLOW, Colors.BOLD)}")
        print_info(f"Max depth: {colorize(str(self.max_depth), Colors.CYAN)}")
        print_info(f"Subfinder timeout: {colorize(str(self.timeout) + 's', Colors.CYAN)}")
        print_info(f"Subfinder threads: {colorize(str(self.threads), Colors.CYAN)}")
        print_info(f"DNS timeout: {colorize(str(self.dns_timeout) + 's', Colors.CYAN)}")
        print_info(f"Retry attempts: {colorize(str(self.retry_count), Colors.CYAN)}")
        print_info(f"Auto-save interval: {colorize(str(self.save_interval) + 's', Colors.CYAN)}")
        if self.rate_limit > 0:
            print_info(f"Rate limit: {colorize(str(self.rate_limit) + ' req/s', Colors.CYAN)}")
        print("-" * 60)
        
        # Start with the root domain
        self.queue.append((self.domain, 0))
        self.results[0] = [self.domain]
        self.visited.add(self.domain)
        self.all_subdomains.add(self.domain)
        
        # Initial save
        self.save_subdomains(force=True)
        
        while self.queue:
            domain, depth = self.queue.popleft()
            
            if depth >= self.max_depth:
                continue
            
            subdomains = self.enumerate_subdomains(domain, depth + 1)
            
            new_subs = []
            for sub in subdomains:
                if sub not in self.visited:
                    self.visited.add(sub)
                    self.all_subdomains.add(sub)
                    new_subs.append(sub)
                    self.queue.append((sub, depth + 1))
            
            if new_subs:
                if depth + 1 not in self.results:
                    self.results[depth + 1] = []
                self.results[depth + 1].extend(new_subs)
                print_success(f"Added {colorize(str(len(new_subs)), Colors.GREEN, Colors.BOLD)} new subdomains to queue")
            
            # Auto-save after processing each domain
            self.save_subdomains()
            
            total_found = sum(len(subs) for subs in self.results.values())
            queue_size = len(self.queue)
            print(f"\n{Colors.CYAN}[*] Progress: Depth {colorize(str(depth+1), Colors.YELLOW)}/{self.max_depth} | Queue: {colorize(str(queue_size), Colors.YELLOW)} | Total found: {colorize(str(total_found), Colors.GREEN, Colors.BOLD)}{Colors.END}")
            print("-" * 60)
        
        # Final save
        self.save_subdomains(force=True)
        
        return self.results
    
    def print_results(self):
        """Print organized results"""
        print_header("📊 ENUMERATION RESULTS")
        
        total = 0
        for depth, subdomains in sorted(self.results.items()):
            if depth == 0:
                continue
            
            print(f"\n{Colors.BOLD}📁 Depth {depth}: {colorize(str(len(subdomains)), Colors.YELLOW, Colors.BOLD)} subdomains{Colors.END}")
            display_count = min(30, len(subdomains))
            for sub in sorted(subdomains)[:display_count]:
                print(f"  {Colors.GREEN}├─{Colors.END} {sub}")
            if len(subdomains) > 30:
                print(f"  {Colors.YELLOW}└─ ... and {len(subdomains) - 30} more{Colors.END}")
            total += len(subdomains)
        
        print_header("📊 STATISTICS")
        print(f"  {Colors.CYAN}•{Colors.END} Total unique subdomains found: {colorize(str(total), Colors.GREEN, Colors.BOLD)}")
        print(f"  {Colors.CYAN}•{Colors.END} Total subdomains scanned: {colorize(str(len(self.visited) - 1), Colors.YELLOW)}")
        print(f"  {Colors.CYAN}•{Colors.END} Total Subfinder scans: {colorize(str(self.scan_stats['total_scans']), Colors.YELLOW)}")
        print(f"  {Colors.CYAN}•{Colors.END} Successful scans: {colorize(str(self.scan_stats['successful_scans']), Colors.GREEN)}")
        print(f"  {Colors.CYAN}•{Colors.END} Failed scans: {colorize(str(self.scan_stats['failed_scans']), Colors.RED)}")
        print(f"  {Colors.CYAN}•{Colors.END} Raw subdomains found: {colorize(str(self.scan_stats['total_subdomains_found']), Colors.YELLOW)}")
        print(f"\n{Colors.GREEN}💾 All subdomains saved to: {colorize(self.output_file, Colors.YELLOW, Colors.BOLD)}{Colors.END}")
        
        # Tool footer with author info
        print(f"\n{Colors.RED}{Colors.BOLD}╔══════════════════════════════════════════════════════════════════════════════╗{Colors.END}")
        print(f"{Colors.RED}{Colors.BOLD}║{Colors.END} {Colors.GREEN}✨ Scan Complete - Powered by SPIDER{Colors.END}                                     {Colors.RED}{Colors.BOLD}║{Colors.END}")
        print(f"{Colors.RED}{Colors.BOLD}║{Colors.END} {Colors.YELLOW}👤 Author: 0xgh057r3c0n{Colors.END}                                                {Colors.RED}{Colors.BOLD}║{Colors.END}")
        print(f"{Colors.RED}{Colors.BOLD}║{Colors.END} {Colors.CYAN}📅 Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.END}                                   {Colors.RED}{Colors.BOLD}║{Colors.END}")
        print(f"{Colors.RED}{Colors.BOLD}╚══════════════════════════════════════════════════════════════════════════════╝{Colors.END}\n")
    
    def export_json(self, filename):
        """Export results to JSON"""
        all_subs = set()
        for depth, subdomains in self.results.items():
            if depth != 0:
                all_subs.update(subdomains)
        
        output = {
            'domain': self.domain,
            'timestamp': datetime.now().isoformat(),
            'max_depth': self.max_depth,
            'output_file': self.output_file,
            'statistics': {
                'total_unique_subdomains': len(all_subs),
                'total_scanned': len(self.visited) - 1,
                'total_subfinder_scans': self.scan_stats['total_scans'],
                'successful_scans': self.scan_stats['successful_scans'],
                'failed_scans': self.scan_stats['failed_scans'],
                'raw_subdomains_found': self.scan_stats['total_subdomains_found']
            },
            'subdomains_by_depth': {str(k): v for k, v in self.results.items() if k != 0},
            'all_subdomains': sorted(list(all_subs))
        }
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)
        print_success(f"Results exported to JSON: {colorize(filename, Colors.CYAN)}")
        
        if filename != self.output_file:
            simple_file = filename.replace('.json', '_list.txt')
            with open(simple_file, 'w') as f:
                for sub in sorted(all_subs):
                    f.write(f"{sub}\n")
            print_success(f"Subdomain list exported to: {colorize(simple_file, Colors.CYAN)}")
    
    def export_simple(self, filename):
        """Export just the list of subdomains"""
        all_subs = set()
        for depth, subdomains in self.results.items():
            if depth != 0:
                all_subs.update(subdomains)
        
        with open(filename, 'w') as f:
            f.write(f"# Subdomains for: {self.domain}\n")
            f.write(f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"# Total: {len(all_subs)}\n")
            f.write("# " + "=" * 60 + "\n\n")
            for sub in sorted(all_subs):
                f.write(f"{sub}\n")
        print_success(f"Subdomain list exported to: {colorize(filename, Colors.CYAN)}")

def main():
    parser = argparse.ArgumentParser(
        description='SPIDER - Recursive Subdomain Enumeration Toolkit',
        epilog='Example: python3 subspider.py google.com --output results.txt'
    )
    parser.add_argument('domain', help='Target domain (e.g., google.com)')
    parser.add_argument('--depth', '-d', type=int, default=3, 
                       help='Maximum recursion depth (default: 3)')
    parser.add_argument('--timeout', '-t', type=int, default=30, 
                       help='Subfinder timeout in seconds (default: 30)')
    parser.add_argument('--dns-timeout', type=int, default=5, 
                       help='DNS resolution timeout in seconds (default: 5)')
    parser.add_argument('--subfinder-path', '-s', default=None,
                       help='Path to Subfinder binary')
    parser.add_argument('--output', '-o', default=None,
                       help='Output file for subdomains (default: auto-generated)')
    parser.add_argument('--output-json', '-j', help='Export results to JSON file')
    parser.add_argument('--output-list', '-l', help='Export subdomain list (one per line)')
    parser.add_argument('--no-dns-validate', action='store_true', 
                       help='Skip DNS validation (faster, may include false positives)')
    parser.add_argument('--threads', type=int, default=10,
                       help='Number of Subfinder threads (default: 10)')
    parser.add_argument('--rate-limit', type=int, default=0,
                       help='Rate limit for Subfinder (default: 0 = unlimited)')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Verbose output')
    parser.add_argument('--retry', type=int, default=2,
                       help='Retry attempts on timeout (default: 2)')
    parser.add_argument('--retry-delay', type=int, default=3,
                       help='Retry delay in seconds (default: 3)')
    parser.add_argument('--save-interval', type=int, default=10,
                       help='Auto-save interval in seconds (default: 10)')
    parser.add_argument('--no-color', action='store_true',
                       help='Disable colored output')
    parser.add_argument('--no-banner', action='store_true',
                       help='Disable banner')
    
    args = parser.parse_args()
    
    # Initialize enumerator
    enumerator = SubdomainEnumerator(
        domain=args.domain,
        max_depth=args.depth,
        timeout=args.timeout,
        subfinder_path=args.subfinder_path,
        dns_timeout=args.dns_timeout,
        rate_limit=args.rate_limit,
        threads=args.threads,
        silent=not args.verbose,
        retry_count=args.retry,
        retry_delay=args.retry_delay,
        output_file=args.output,
        save_interval=args.save_interval,
        no_color=args.no_color,
        show_banner=not args.no_banner
    )
    
    if args.no_dns_validate:
        print_warning("DNS validation disabled - results may include false positives")
        enumerator.validate_subdomains_batch = lambda subs: subs
    
    try:
        results = enumerator.run()
        enumerator.print_results()
        
        if args.output_json:
            enumerator.export_json(args.output_json)
        
        if args.output_list:
            enumerator.export_simple(args.output_list)
            
    except KeyboardInterrupt:
        print("\n\n" + Colors.YELLOW + "[!] Interrupted by user" + Colors.END)
        enumerator.save_subdomains(force=True)
        print_success(f"Results saved to: {enumerator.output_file}")
        enumerator.print_results()
        sys.exit(1)
    except Exception as e:
        print_error(f"Error: {e}")
        enumerator.save_subdomains(force=True)
        print_success(f"Results saved to: {enumerator.output_file}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
