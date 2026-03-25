"""
arp_scanner.py
--------------
Cross-platform ARP Table Scanner.
Retrieves the system ARP table and displays IP <-> MAC mappings.
Optionally saves results to a file.
"""

import subprocess
import platform
import re
import sys
from datetime import datetime


def get_arp_output() -> str:
    """Run the system ARP command and return its output."""
    os_name = platform.system().lower()
    try:
        if os_name == "windows":
            result = subprocess.run(["arp", "-a"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
        else:  # Linux / macOS
            result = subprocess.run(["arp", "-n"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
        return result.stdout.decode(errors="replace")
    except FileNotFoundError:
        # Fallback for Linux systems where 'arp' may not be installed
        try:
            result = subprocess.run(["ip", "neigh"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
            return result.stdout.decode(errors="replace")
        except Exception as e:
            print(f"[!] Error running ARP command: {e}")
            sys.exit(1)
    except Exception as e:
        print(f"[!] Error: {e}")
        sys.exit(1)


def parse_arp_windows(output: str) -> list:
    """Parse ARP output on Windows."""
    entries = []
    # Windows format: 192.168.1.1       00-11-22-33-44-55     dynamic
    pattern = re.compile(r"(\d{1,3}(?:\.\d{1,3}){3})\s+([\w-]{17})\s+(\w+)")
    for match in pattern.finditer(output):
        ip, mac, arp_type = match.groups()
        entries.append({"ip": ip, "mac": mac.upper(), "type": arp_type})
    return entries


def parse_arp_linux(output: str) -> list:
    """Parse ARP output on Linux/macOS (arp -n or ip neigh)."""
    entries = []
    # arp -n format: 192.168.1.1  ether  00:11:22:33:44:55  C  eth0
    pattern_arp = re.compile(
        r"(\d{1,3}(?:\.\d{1,3}){3})\s+\w+\s+([\w:]{17})\s+(\w+)"
    )
    # ip neigh format: 192.168.1.1 dev eth0 lladdr 00:11:22:33:44:55 REACHABLE
    pattern_ip = re.compile(
        r"(\d{1,3}(?:\.\d{1,3}){3}).*lladdr\s+([\w:]{17})\s+(\w+)"
    )
    for match in pattern_arp.finditer(output):
        ip, mac, flag = match.groups()
        entries.append({"ip": ip, "mac": mac.upper(), "type": flag})
    if not entries:
        for match in pattern_ip.finditer(output):
            ip, mac, state = match.groups()
            entries.append({"ip": ip, "mac": mac.upper(), "type": state})
    return entries


def parse_arp_table(output: str) -> list:
    """Detect OS and parse ARP output accordingly."""
    os_name = platform.system().lower()
    if os_name == "windows":
        return parse_arp_windows(output)
    else:
        return parse_arp_linux(output)


def display_table(entries: list):
    """Print ARP entries as a formatted table."""
    if not entries:
        print("\n[!] No ARP entries found.")
        return

    col_ip  = max(len(e["ip"])  for e in entries) + 2
    col_mac = max(len(e["mac"]) for e in entries) + 2
    col_type = max(len(e["type"]) for e in entries) + 2
    col_ip  = max(col_ip,  18)
    col_mac = max(col_mac, 20)
    col_type = max(col_type, 12)

    header = f"{'IP Address':<{col_ip}}{'MAC Address':<{col_mac}}{'Type':<{col_type}}"
    separator = "-" * (col_ip + col_mac + col_type)

    print("\n" + separator)
    print(header)
    print(separator)
    for e in entries:
        print(f"{e['ip']:<{col_ip}}{e['mac']:<{col_mac}}{e['type']:<{col_type}}")
    print(separator)
    print(f"\nTotal entries: {len(entries)}")


def save_to_file(entries: list, filename: str = None):
    """Save ARP table results to a text file."""
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"arp_results_{timestamp}.txt"

    with open(filename, "w") as f:
        f.write(f"ARP Scan Results - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 50 + "\n")
        f.write(f"{'IP Address':<20}{'MAC Address':<22}{'Type':<15}\n")
        f.write("-" * 50 + "\n")
        for e in entries:
            f.write(f"{e['ip']:<20}{e['mac']:<22}{e['type']:<15}\n")
        f.write("-" * 50 + "\n")
        f.write(f"Total entries: {len(entries)}\n")

    print(f"\n[+] Results saved to: {filename}")


def main():
    print("=" * 45)
    print("     ARP SCANNER - IP <-> MAC Mapping Tool")
    print("=" * 45)

    print("\n[*] Retrieving ARP table from system...")
    raw_output = get_arp_output()
    entries = parse_arp_table(raw_output)
    display_table(entries)

    if entries:
        save_choice = input("\nSave results to file? (y/n): ").strip().lower()
        if save_choice == "y":
            save_to_file(entries)


if __name__ == "__main__":
    main()
