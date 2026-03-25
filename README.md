# Network Scanning Automation — Cybersecurity Assignment

## Overview
Python-based automation tools for network reconnaissance using **Ping**, **ARP**, and **Nmap**.

---

## Tools Included

| File | Description |
|------|-------------|
| `ping_scanner.py` | Ping single/multiple hosts, detect reachability & response time |
| `arp_scanner.py` | Read system ARP table, display IP ↔ MAC mappings |
| `nmap_scanner.py` | Full Nmap wrapper with 5 scan types |

---

## Requirements

- Python 3.6+
- Nmap installed (for `nmap_scanner.py`)

### Install Nmap
| OS | Command |
|----|---------|
| Windows | Download from https://nmap.org/download.html |
| Linux | `sudo apt-get install nmap` |
| macOS | `brew install nmap` |

---

## Usage

### 1. Ping Scanner
```bash
python ping_scanner.py
```
- Choose to scan a single host or multiple hosts (comma-separated)
- Reports reachability and average round-trip time
- Works on Windows, Linux, and macOS

### 2. ARP Scanner
```bash
python arp_scanner.py
```
- Reads the system ARP table
- Displays IP address ↔ MAC address mappings in a table
- Shows total count of entries
- Optionally saves results to a `.txt` file

### 3. Nmap Scanner
```bash
python nmap_scanner.py
# or (for OS detection)
sudo python nmap_scanner.py
```
Available scan types:
1. **Host Discovery** (`-sn`) — Find live hosts without port scanning
2. **Port Scan 1–1000** (`-p 1-1000`) — Scan common ports
3. **Custom Port Scan** (`-p <ports>`) — Specify ports like `22,80,443` or `8000-9000`
4. **Service Detection** (`-sV`) — Identify running services and versions
5. **OS Detection** (`-O`) — Detect operating system (requires root/admin)

---

## Example Targets for Testing

```
localhost / 127.0.0.1   ← Always safe to test
192.168.1.1             ← Your router (own network)
192.168.1.0/24          ← Your local subnet (Nmap only)
```

> ⚠️ **Security & Ethics Notice**: Only scan networks you own or have explicit permission to scan. Unauthorized scanning is illegal.

---

## Screenshots

See the `screenshots/` folder for sample output from each tool.
