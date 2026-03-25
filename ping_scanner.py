"""
ping_scanner.py
---------------
Cross-platform Ping Scanner using subprocess.
Supports single host and multiple host scanning.
"""

import subprocess
import platform
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed


def get_ping_command(host: str, count: int = 4) -> list:
    """Return the correct ping command for the current OS."""
    os_name = platform.system().lower()
    if os_name == "windows":
        return ["ping", "-n", str(count), host]
    else:  # Linux / macOS
        return ["ping", "-c", str(count), host]


def parse_avg_rtt(output: str) -> str:
    """Extract average round-trip time from ping output."""
    # Linux/macOS: rtt min/avg/max/mdev = 0.123/0.456/0.789/0.012 ms
    match = re.search(r"[\d.]+/([\d.]+)/[\d.]+/[\d.]+ ms", output)
    if match:
        return f"{match.group(1)} ms"
    # Windows: Average = 45ms
    match = re.search(r"Average\s*=\s*([\d.]+ms)", output, re.IGNORECASE)
    if match:
        return match.group(1)
    return "N/A"


def ping_host(host: str, count: int = 4) -> dict:
    """
    Ping a single host and return a result dictionary.

    Returns:
        dict with keys: host, reachable, avg_rtt, raw_output
    """
    cmd = get_ping_command(host, count)
    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=10
        )
        output = result.stdout.decode(errors="replace")
        reachable = result.returncode == 0
        avg_rtt = parse_avg_rtt(output) if reachable else "N/A"
        return {
            "host": host,
            "reachable": reachable,
            "avg_rtt": avg_rtt,
            "raw_output": output
        }
    except subprocess.TimeoutExpired:
        return {"host": host, "reachable": False, "avg_rtt": "Timeout", "raw_output": ""}
    except Exception as e:
        return {"host": host, "reachable": False, "avg_rtt": "Error", "raw_output": str(e)}


def print_result(res: dict):
    """Print a single ping result in a formatted way."""
    status = "✔  REACHABLE" if res["reachable"] else "✘  UNREACHABLE"
    print(f"  Host      : {res['host']}")
    print(f"  Status    : {status}")
    print(f"  Avg RTT   : {res['avg_rtt']}")
    print("-" * 40)


def scan_single(host: str):
    """Scan a single host."""
    print(f"\n[*] Pinging {host} ...")
    print("-" * 40)
    res = ping_host(host)
    print_result(res)


def scan_multiple(hosts: list):
    """Scan multiple hosts concurrently."""
    print(f"\n[*] Scanning {len(hosts)} host(s) ...\n")
    print("-" * 40)
    results = []
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(ping_host, h): h for h in hosts}
        for future in as_completed(futures):
            res = future.result()
            results.append(res)
            print_result(res)

    reachable = [r for r in results if r["reachable"]]
    print(f"\n[Summary] {len(reachable)}/{len(hosts)} hosts reachable.")


def main():
    print("=" * 40)
    print("     PING SCANNER - Network Recon Tool")
    print("=" * 40)
    print("Options:")
    print("  1. Scan a single host")
    print("  2. Scan multiple hosts")

    choice = input("\nEnter choice (1 or 2): ").strip()

    if choice == "1":
        host = input("Enter hostname or IP address: ").strip()
        if not host:
            print("[!] No host provided.")
            sys.exit(1)
        scan_single(host)

    elif choice == "2":
        raw = input("Enter hostnames/IPs separated by commas: ").strip()
        hosts = [h.strip() for h in raw.split(",") if h.strip()]
        if not hosts:
            print("[!] No hosts provided.")
            sys.exit(1)
        scan_multiple(hosts)

    else:
        print("[!] Invalid choice.")
        sys.exit(1)


if __name__ == "__main__":
    main()
