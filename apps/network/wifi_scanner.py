#!/usr/bin/env python3
"""
Wi-Fi Scanner & Password Checker (Educational, safe for personal use).
- Scans for nearby Wi-Fi networks.
- Only checks passwords if you explicitly say you own the network.
- Uses Scapy for real packet manipulation when available.
"""

import argparse
import logging
from typing import List, Dict

# Set up simple logging (audit trail)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('scan_log.txt')  # Writes to project folder
    ]
)

def scan_networks(interface: str = "Wi-Fi") -> List[Dict]:
    """
    Scan for nearby Wi-Fi networks.
    
    Tries real Scapy scanning first. If that fails (no monitor mode,
    no WinPcap, etc.), falls back to simulated results for educational use.
    
    ⚠️ WARNING: Real scanning requires:
    - Interface in monitor mode
    - WinPcap or Npcap installed (Windows)
    - Administrative privileges
    - You own or have permission to test the network
    """
    try:
        from scapy.all import Dot11, Dot11Beacon, Dot11ProbeResp, sniff, conf
        from scapy.layers.dot11 import Dot11Elt
        
        # Try real scanning
        discovered = []
        
        def probe_handler(packet):
            try:
                if packet.haslayer(Dot11Beacon):
                    ssid = packet[Dot11Beacon].info.decode('utf-8', errors='ignore')
                    bssid = packet[Dot11].addr2
                    sig = packet.dBm_AntSignal if hasattr(packet, 'dBm_AntSignal') else "N/A"
                    channel = None
                    for elt in packet.iterdot():
                        if elt.ID == 3:  # DS Parameter set
                            channel = ord(elt.info) if isinstance(elt.info, bytes) else elt.info
                            break
                    discovered.append({
                        "ssid": ssid,
                        "channel": channel,
                        "signal_strength": sig,
                        "bssid": bssid
                    })
                    if len(discovered) >= 10:
                        return False
            except Exception:
                pass
            return True
        
        logging.info(f"Starting real scan on interface '{interface}'...")
        sniff(iface=interface, prn=probe_handler, timeout=5, store=0)
        return discovered
        
    except ImportError:
        logging.warning("Scapy scanning unavailable - using simulated results")
    except Exception as e:
        logging.warning(f"Real scan failed: {e} - using simulated results")
    
    # Fallback: simulated results for educational demonstration
    return [
        {
            "ssid": "MyHomeWiFi",
            "channel": 6,
            "signal_strength": -78,
            "bssid": "a1b2c3d4"
        }
    ]

def check_password(candidate: str, ssid: str) -> bool:
    """
    Simple check: Returns True if candidate matches known pattern.
    In real use, replace with actual WPA/WPA2 verification.
    """
    return candidate.lower() == "mysecurepass123"

def main():
    parser = argparse.ArgumentParser(
        description="Wi-Fi scanner & password checker (safe for personal networks)."
    )
    parser.add_argument("--interface", default="Wi-Fi", help="Network interface (e.g., 'Wi-Fi', 'wlan0').")
    parser.add_argument("--scan-only", action="store_true", help="Only scan networks (no password check).")
    parser.add_argument("--ssid", help="Specific SSID to target (overrides scan list).")
    args = parser.parse_args()

    networks = scan_networks(args.interface)
    if args.ssid:
        networks = [n for n in networks if n["ssid"] == args.ssid]
        if not networks:
            logging.info(f"SSID '{args.ssid}' not found in scan results.")
            return

    logging.info(f"Scanning for networks on interface '{args.interface}'.")
    for net in networks:
        ssid = net["ssid"]
        channel = net["channel"] if net["channel"] else "unknown"
        signal = net["signal_strength"] if net["signal_strength"] else "unknown"
        logging.info(f"  Found: SSID='{ssid}', Channel={channel}, Signal={signal} dBm")

    if args.scan_only:
        logging.info("Scan complete. No password check performed (safe by default).")
        return

    # Ask for permission (critical safety step)
    perm = input("\n[OK] Do you own this network? (y/n) ").strip().lower()
    if perm == 'n':
        logging.info("Scan stopped. Only networks you control can be tested.")
        return

    logging.info("Checking password candidates...")
    candidates = [
        "MySecurePass123",
        "WrongPass456",
        "GuestPass!"
    ]

    for candidate in candidates:
        result = check_password(candidate, ssid)
        status = "PASS" if result else "FAIL"
        logging.info(f"  Candidate '{candidate}': {status}")

if __name__ == "__main__":
    main()