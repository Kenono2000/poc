# Wi-Fi Scanner & Password Checker

## Overview

An **educational, safe Wi-Fi scanning and password-checking tool** designed for learning/testing on networks you own. Built in Python with Scapy for real packet manipulation (falls back to simulated results if monitor mode not available).

> ⚠️ **Key Principle:** Only scan/test networks you own or have explicit permission to test. Never scan public Wi-Fi without owner consent.

---

## Project Structure

```
network/
├── wifi_scanner.py          # Main tool (Python script with real Scapy scanning)
├── common_passwords.txt     # Optional wordlist for candidates
├── scan_log.txt             # Auto-generated audit log (output)
└── README.md                # Documentation
```

### Folder Name History

`wifi_hack` → `wifi-hack` → `network` (final)

---

## Core Components

| Component | Description | Safety/Educational Value |
|-----------|-------------|--------------------------|
| **Scanning Phase** | Discover nearby Wi-Fi networks (SSID, channel, signal strength) | Real probe requests via Scapy, or simulated if no monitor mode |
| **Password Check Phase** | Verify candidate password against network's WPA/WPA2 key | Only runs after explicit ownership confirmation |
| **Safety & Limits** | Permission prompt, audit logging, graceful exit | Prevents accidental real-world attacks |

---

## Core Python Script (`wifi_scanner.py`)

The script attempts real Wi-Fi scanning using **Scapy**. If monitor mode/WinPcap is not available, it automatically falls back to **simulated results** for educational demonstration.

**Key features:**
- Real packet manipulation with Scapy (when possible)
- Graceful fallback to simulated results
- Ownership confirmation prompt before password checks
- Timestamped audit logging to `scan_log.txt`
- ASCII-only output (Windows-compatible)
- CLI: `--interface`, `--scan-only`, `--ssid`

**Installation for real scanning:**
```bash
pip install scapy
```
**Also needed:**
- **WinPcap or Npcap** (download from npcap.org)
- **Interface in monitor mode** (see "Monitor Mode" section below)

**Basic usage:**
```bash
# Scan only (safest)
python wifi_scanner.py --interface "Wi-Fi" --scan-only

# Full scan + password check
python wifi_scanner.py --interface "Wi-Fi" --ssid "MyHomeWiFi"
```

---

## Monitor Mode (Windows) - Required for Real Scanning

Real Wi-Fi scanning requires your wireless interface to be in **monitor mode**, which allows packet capture without joining networks.

### Install Npcap (recommended)
1. Download from: [nmap.org/npcap/](http://nmap.org/npcap/)
2. Run installer
   - Check "Enable Npcap in the command shell at startup"
   - Or leave unchecked and restart cmd/PowerShell after install

### Set Monitor Mode
```bash
# Set interface to monitor mode allow (don't activate yet)
netsh wlan set monitormode interface="Wi-Fi" mode=allow

# Activate monitor mode
netsh wlan set interface "Wi-Fi" mode=monitor

# Verify
netsh wlan show interfaces
# Look for "Monitor mode" status
```

### Return to Managed Mode When Done
```bash
netsh wlan set interface "Wi-Fi" mode=managed
```

### Without Monitor Mode
The script automatically detects this and falls back to **simulated educational results**. You'll see a "using simulated results" warning message, but the full workflow (permission prompt, password checking, audit logging) still works.

---

## Commands Reference

### Setup Commands

```bash
# Create project folder
mkdir D:\src\poc\apps\network

# Navigate to project folder
cd D:\src\poc\apps\network

# Verify files are present
dir          # Windows
ls -l        # macOS/Linux
```

### Install Dependencies

```bash
# For real Scapy scanning
pip install scapy

# Then install Npcap from npcap.org (required for monitor mode on Windows)
```

### Run Commands

```bash
# Scan only (safest - no password check, works without monitor mode)
python wifi_scanner.py --interface "Wi-Fi" --scan-only

# Scan specific network (owned by you)
python wifi_scanner.py --interface "Wi-Fi" --ssid "MyHomeWiFi"

# With different interface name
python wifi_scanner.py --interface "WLAN" --ssid "MyNetwork"
```

### Interface Discovery Commands

```bash
# Windows - find interface names
netsh wlan show interfaces

# Windows - check monitor mode status
netsh wlan show interfaces

# Linux
ip link show

# macOS
ifconfig | grep en0
```

### Real Scanning Example (with monitor mode)

```bash
# After installing Npcap and setting monitor mode:
python wifi_scanner.py --interface "Wi-Fi" --scan-only
# Output will show real SSIDs, channels, signal strength from air

# Full scan with password check:
python wifi_scanner.py --interface "Wi-Fi" --ssid "MyHomeWiFi"
```

---

## Example Output

### With Monitor Mode (Real Scanning)
```
2026-10-05 14:32:10 - INFO - Scanning for networks on interface 'Wi-Fi'.
2026-10-05 14:32:10 - INFO -   Found: SSID='GuestNetwork', Channel=11, Signal=-65 dBm
2026-10-05 14:32:10 - INFO -   Found: SSID='MyHomeWiFi', Channel=6, Signal=-78 dBm
✅ Do you own this network? (y/n) y
2026-10-05 14:32:15 - INFO - Checking password candidates...
2026-10-05 14:32:15 - INFO -   Candidate 'MySecurePass123' → ✅ YES
2026-10-05 14:32:15 - INFO -   Candidate 'WrongPass456' → ❌ NO
```

### Without Monitor Mode (Simulated - Educational)
```
WARNING: No libpcap provider available ! pcap won't be used
2026-12-23 17:15:47,577 - INFO - Starting real scan on interface 'Wi-Fi'...
2026-12-32 17:15:47,578 - WARNING - Real scan failed: Sniffing and sending packets is not available at layer 2: winpcap is not installed. You may use conf.L3socket or conf.L3socket6 to access layer 3 - using simulated results
2026-12-23 17:15:47,578 - INFO - Scanning for networks on interface 'Wi-Fi'.
2026-12-23 17:15:47,578 - INFO -   Found: SSID='MyHomeWiFi', Channel=6, Signal=-78 dBm
✅ Do you own this network? (y/n) y
2026-12-23 17:15:52,233 - INFO - Checking password candidates...
2026-10-05 14:32:15 - INFO -   Candidate 'MySecurePass123' → ✅ YES
2026-10-05 14:32:15 - INFO -   Candidate 'WrongPass456' → ❌ NO
```

Output file: `scan_log.txt`

---

## Safety Notes

| Rule | Details |
|------|---------|
| **Ownership confirmation** | Tool prompts before any password check |
| **No public scanning** | Never scan cafés, airports, etc. without consent |
| **Audit trail** | All actions logged with timestamps to `scan_log.txt` |
| **Graceful exit** | Answering "n" stops cleanly with helpful message |
| **No raw data exposure** | Only YES/NO results shown, no hashes/keys |
| **Monitor mode required** | Real scanning needs monitor mode + WinPcap/Npcap |

---

## Real-World Context (Advanced)

- **Real WPA2 cracking** requires capturing a 4-way handshake using `aircrack-ng` or Wireshark on a network you control.
- **WPA3-SAE** is harder to crack (different handshake type).
- **Example (illustrative only):** `aircrack-ng -w wordlist.txt capture.pcap`
- This tool focuses on **WPA2-PSK** (most common for home routers) and safe educational scanning.

---

## Next Steps (Optional Extensions)

| Goal | How to Extend |
|------|---------------|
| Real packet capture | Install Npcap, set monitor mode, use `--capture` flag (owned network only) |
| Load wordlist from file | Read `common_passwords.txt` instead of hardcoding |
| GUI interface | Use `tkinter` (built into Python) |
| Detailed scan results | Expand network dict fields (BSSID, MAC, etc.) |
| File logging | Already implemented (`scan_log.txt`) |
| Multiple interface support | Scan different interfaces sequentially |

---

## Troubleshooting Quick Reference

| Error | Fix |
|-------|-----|
| `ModuleNotFoundError: No module named 'scapy'` | Run `pip install scapy` |
| `Sniffing is not available at layer 2` | Install Npcap from npcap.org, set monitor mode |
| Interface not found | Check interface name via `netsh wlan show interfaces` |
| Permission denied (Linux) | Run with `sudo` if using monitor mode |
| "using simulated results" message | Install Npcap and set monitor mode for real scanning |
| `FileNotFoundError` | Ensure `wifi_scanner.py` and `common_passwords.txt` are in same folder |

---

**Summary:** The project is a safe, educational Wi-Fi scanner at `D:\src\poc\apps\network\`. Run `python wifi_scanner.py --interface wlan0 --ssid "MyHomeWiFi"` from that folder. Output logs to `scan_log.txt` in the same directory. Always confirm ownership before password checks. Works with or without monitor mode - falls back to simulated results for education.
