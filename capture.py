# capture.py — Clean version (NO ML, only capture + store)

from scapy.all import sniff, IP, TCP, UDP, ICMP, get_if_list
from database import insert_packet
from datetime import datetime

# -------------------------------
# Packet processing
# -------------------------------
def process_packet(packet):
    try:
        if IP in packet:
            src_ip = packet[IP].src
            dst_ip = packet[IP].dst

            # Detect protocol
            if TCP in packet:
                protocol = "TCP"
            elif UDP in packet:
                protocol = "UDP"
            elif ICMP in packet:
                protocol = "ICMP"
            else:
                protocol = "OTHER"

            length = len(packet)

            # Store packet in DB
            insert_packet(src_ip, dst_ip, protocol, length)

            # Print log (for debugging only)
            print(f"[capture] {src_ip:<15} → {dst_ip:<15} {protocol:<5} {length:5} bytes")

    except Exception as e:
        print("[capture] Error:", e)

# -------------------------------
# Start sniffing
# -------------------------------
def start_capture():
    print("[capture] Available interfaces:")
    interfaces = get_if_list()

    for iface in interfaces:
        print("  -", iface)

    # Auto-select interface (safe default)
    iface = None   # let Scapy choose best

    print(f"[capture] Sniffing on interface: {iface}")
    print("[capture] Sniffing started... Press CTRL+C to stop.")

    sniff(
        iface=iface,
        prn=process_packet,
        store=False,
        filter="ip"
    )

# -------------------------------
# Run
# -------------------------------
if __name__ == "__main__":
    start_capture()