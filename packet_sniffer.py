import argparse
import datetime
import sys

try:
    from scapy.all import sniff, Ether, IP, IPv6, TCP, UDP, ICMP, Raw
except ImportError:
    print("This tool requires scapy. Install it with:\n    pip install scapy")
    sys.exit(1)


def get_protocol_name(pkt):
    """Return a human-readable protocol name for the packet."""
    if pkt.haslayer(TCP):
        return "TCP"
    elif pkt.haslayer(UDP):
        return "UDP"
    elif pkt.haslayer(ICMP):
        return "ICMP"
    elif pkt.haslayer(IP):
        return f"IP proto {pkt[IP].proto}"
    else:
        return "OTHER"


def format_payload(pkt, max_len=64):
    """Return a safe, truncated, printable preview of the payload."""
    if not pkt.haslayer(Raw):
        return ""
    raw_bytes = bytes(pkt[Raw].load)
    snippet = raw_bytes[:max_len]
    printable = "".join(
        chr(b) if 32 <= b <= 126 else "." for b in snippet
    )
    suffix = "..." if len(raw_bytes) > max_len else ""
    return printable + suffix


def process_packet(pkt, verbose=False):
    timestamp = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]

    if pkt.haslayer(IP):
        src_ip = pkt[IP].src
        dst_ip = pkt[IP].dst
    elif pkt.haslayer(IPv6):
        src_ip = pkt[IPv6].src
        dst_ip = pkt[IPv6].dst
    else:
        # Non-IP traffic (e.g. ARP) - show at Ethernet level only
        if pkt.haslayer(Ether):
            print(f"[{timestamp}] Non-IP frame: {pkt[Ether].src} -> {pkt[Ether].dst} "
                  f"(type=0x{pkt[Ether].type:04x})")
        return

    proto = get_protocol_name(pkt)
    length = len(pkt)

    src_port = dst_port = None
    if pkt.haslayer(TCP):
        src_port = pkt[TCP].sport
        dst_port = pkt[TCP].dport
    elif pkt.haslayer(UDP):
        src_port = pkt[UDP].sport
        dst_port = pkt[UDP].dport

    line = f"[{timestamp}] {proto:<10} {src_ip}"
    if src_port is not None:
        line += f":{src_port}"
    line += "  ->  " + dst_ip
    if dst_port is not None:
        line += f":{dst_port}"
    line += f"  | len={length}"

    print(line)

    if verbose:
        payload_preview = format_payload(pkt)
        if payload_preview:
            print(f"    payload: {payload_preview}")


def main():
    parser = argparse.ArgumentParser(
        description="Educational network packet sniffer/analyzer (built on scapy)."
    )
    parser.add_argument("-i", "--interface", default=None,
                         help="Network interface to sniff on (default: scapy's default)")
    parser.add_argument("-c", "--count", type=int, default=0,
                         help="Number of packets to capture (0 = infinite, stop with Ctrl+C)")
    parser.add_argument("-f", "--filter", default="",
                         help="BPF filter string, e.g. 'tcp', 'udp port 53', 'host 192.168.1.5'")
    parser.add_argument("-v", "--verbose", action="store_true",
                         help="Show a printable preview of packet payload data")
    args = parser.parse_args()

    print("=" * 70)
    print(" Network Packet Analyzer — Educational Use Only")
    print(" Only monitor networks/devices you own or have permission to test.")
    print("=" * 70)
    print(f"Interface : {args.interface or 'default'}")
    print(f"Filter    : {args.filter or 'none'}")
    print(f"Count     : {'unlimited (Ctrl+C to stop)' if args.count == 0 else args.count}")
    print("-" * 70)

    try:
        sniff(
            iface=args.interface,
            filter=args.filter if args.filter else None,
            prn=lambda pkt: process_packet(pkt, verbose=args.verbose),
            count=args.count,
            store=False,
        )
    except PermissionError:
        print("\nPermission denied. Try running with sudo/administrator privileges.")
    except KeyboardInterrupt:
        print("\nCapture stopped by user.")


if __name__ == "_main_":
    main()