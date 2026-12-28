#!/usr/bin/env python3
"""
port-checker.py - List open ports on your OWN computer (localhost only).

Usage:
    python3 port-checker.py
        Checks a list of common ports on 127.0.0.1.

    python3 port-checker.py --ports "80,443,8080"
        Checks only the ports you list.

This tool ONLY ever connects to 127.0.0.1 (your own computer).
It never accepts a host argument and never scans any other computer.
"""

import argparse
import socket
import sys

# Common ports and the service that usually runs on them.
COMMON_PORTS = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP (email sending)",
    53: "DNS",
    80: "HTTP (web)",
    110: "POP3 (email)",
    143: "IMAP (email)",
    443: "HTTPS (secure web)",
    445: "SMB (Windows file sharing)",
    3306: "MySQL (database)",
    5432: "PostgreSQL (database)",
    8000: "HTTP alternate (dev server)",
    8080: "HTTP alternate (proxy/dev server)",
    8443: "HTTPS alternate",
}

HOST = "127.0.0.1"
TIMEOUT = 0.5


def is_open(port):
    """Try to connect to a port on localhost. True if something answers."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(TIMEOUT)
    try:
        return sock.connect_ex((HOST, port)) == 0
    finally:
        sock.close()


def parse_ports(text):
    """Parse a comma-separated port list like '80,443,8080'."""
    ports = []
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            port = int(part)
        except ValueError:
            raise ValueError(f"'{part}' is not a valid port number.")
        if not 1 <= port <= 65535:
            raise ValueError(f"Port {port} is out of range (1-65535).")
        if port not in ports:
            ports.append(port)
    if not ports:
        raise ValueError("No valid ports given.")
    return sorted(ports)


def main():
    parser = argparse.ArgumentParser(
        description="Check which ports are open on your OWN computer (127.0.0.1 only)."
    )
    parser.add_argument(
        "--ports",
        help='Ports to check, e.g. "80,443,8080". Default: common ports.',
    )
    args = parser.parse_args()

    if args.ports:
        try:
            ports = parse_ports(args.ports)
        except ValueError as exc:
            print(f"Error: {exc}")
            return 1
    else:
        ports = sorted(COMMON_PORTS)

    print(f"Checking ports on {HOST} (your own computer only)...")
    print()

    open_ports = []
    closed_ports = []
    for port in ports:
        if is_open(port):
            open_ports.append(port)
        else:
            closed_ports.append(port)

    if open_ports:
        print("OPEN ports:")
        for port in open_ports:
            service = COMMON_PORTS.get(port, "unknown service")
            print(f"  {port}  OPEN   - {service}")
    else:
        print("No open ports found.")

    if closed_ports:
        print()
        print(f"Closed ports: {', '.join(str(p) for p in closed_ports)}")

    print()
    print(f"Checked {len(ports)} port(s) on {HOST} only. No other computer was contacted.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
