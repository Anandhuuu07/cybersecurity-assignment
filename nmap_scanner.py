"""
nmap_scanner.py
---------------
Nmap Scanner wrapper in Python.
Supports host discovery, port scans, service detection, and OS detection.
"""

import subprocess
import shutil
import sys
import re
from datetime import datetime


def check_nmap_installed() -> bool:
    """Check if nmap is available in PATH."""
    return shutil.which("nmap") is not None


def run_nmap(args: list, timeout: int = 120) -> str:
    """Run nmap with given arguments and return output."""
    cmd = ["nmap"] + args
    print(f"\n[*] Running: {' '.join(cmd)}\n")
    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout
        )
        output = result.stdout.decode(errors="replace")
        err = result.stderr.decode(errors="replace")
        if err.strip():
            print(f"[!] Nmap stderr: {err.strip()}")
        return output
    except subprocess.TimeoutExpired:
        print("[!] Scan timed out.")
        return ""
    except Exception as e:
        print(f"[!] Error running nmap: {e}")
        return ""


def display_output(output: str):
    """Print nmap output to console."""
    print("=" * 55)
    print(output if output else "[!] No output received.")
    print("=" * 55)


def save_output(output: str, scan_type: str):
    """Optionally save output to a timestamped file."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"nmap_{scan_type}_{timestamp}.txt"
    with open(filename, "w") as f:
        f.write(f"Nmap Scan ({scan_type}) - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 55 + "\n")
        f.write(output)
    print(f"[+] Results saved to: {filename}")


def host_discovery(target: str) -> str:
    """Scan 1: Host Discovery (-sn, no port scan)."""
    return run_nmap(["-sn", target])


def port_scan_default(target: str) -> str:
    """Scan 2: Port scan on ports 1-1000."""
    return run_nmap(["-p", "1-1000", target])


def port_scan_custom(target: str, ports: str) -> str:
    """Scan 3: Custom port scan."""
    return run_nmap(["-p", ports, target])


def service_detection(target: str) -> str:
    """Scan 4: Service/version detection (-sV)."""
    return run_nmap(["-sV", target])


def os_detection(target: str) -> str:
    """Scan 5: OS detection (-O). Requires root/admin privileges."""
    return run_nmap(["-O", target], timeout=180)


def print_menu():
    print("\n" + "=" * 45)
    print("     NMAP SCANNER - Network Recon Tool")
    print("=" * 45)
    print("  Scan Types:")
    print("  1. Host Discovery          (-sn)")
    print("  2. Port Scan (1-1000)      (-p 1-1000)")
    print("  3. Custom Port Scan        (-p <ports>)")
    print("  4. Service Detection       (-sV)")
    print("  5. OS Detection            (-O)  [needs root]")
    print("  6. Exit")
    print("=" * 45)


def main():
    # Check nmap is installed
    if not check_nmap_installed():
        print("[!] Nmap is not installed or not in PATH.")
        print("    Install it:")
        print("      Windows : https://nmap.org/download.html")
        print("      Linux   : sudo apt-get install nmap")
        print("      macOS   : brew install nmap")
        sys.exit(1)

    print("[✔] Nmap found:", shutil.which("nmap"))

    while True:
        print_menu()
        choice = input("Select scan type (1-6): ").strip()

        if choice == "6":
            print("[*] Exiting. Goodbye!")
            break

        if choice not in {"1", "2", "3", "4", "5"}:
            print("[!] Invalid choice. Try again.")
            continue

        target = input("Enter target IP / hostname / range (e.g. 192.168.1.1 or 192.168.1.0/24): ").strip()
        if not target:
            print("[!] No target provided.")
            continue

        # Warn about OS detection privilege requirement
        if choice == "5":
            print("[!] OS detection (-O) requires admin/root privileges.")
            print("    Run this script with 'sudo' on Linux/macOS or as Administrator on Windows.")

        output = ""
        scan_label = ""

        if choice == "1":
            output = host_discovery(target)
            scan_label = "host_discovery"
        elif choice == "2":
            output = port_scan_default(target)
            scan_label = "port_scan_1_1000"
        elif choice == "3":
            ports = input("Enter port(s) to scan (e.g. 22,80,443 or 8000-9000): ").strip()
            if not ports:
                print("[!] No ports specified.")
                continue
            output = port_scan_custom(target, ports)
            scan_label = "custom_port_scan"
        elif choice == "4":
            output = service_detection(target)
            scan_label = "service_detection"
        elif choice == "5":
            output = os_detection(target)
            scan_label = "os_detection"

        display_output(output)

        if output:
            save_choice = input("\nSave results to file? (y/n): ").strip().lower()
            if save_choice == "y":
                save_output(output, scan_label)


if __name__ == "__main__":
    main()
