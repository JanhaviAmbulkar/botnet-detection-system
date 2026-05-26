"""
attack_simulator.py — Generates balanced traffic for ML:
- 6 attacker IPs → class = "Attacked"
- 6 normal IPs → class = "Normal"
- Total packets ~ configurable
"""

import requests
import time
import random
import argparse
from database import insert_packet, ATTACKER_IPS

DST_IP =  "http://localhost:5000/api/books"
URL = "http://localhost:5000/api/books"

def random_ip(private=True):
    if private:
        ranges = [
            lambda: f"192.168.1.{random.randint(2,254)}",
            lambda: f"10.0.{random.randint(0,255)}.{random.randint(2,254)}",
            lambda: f"172.16.{random.randint(0,31)}.{random.randint(2,254)}"
        ]
        return random.choice(ranges)()
    else:
        return f"{random.randint(1,223)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(2,254)}"

# ------------------------------
# Generate Normal Traffic
# ------------------------------
def generate_normal_traffic(duration, rate, normal_ips):
    proto_choices = ["TCP", "UDP", "ICMP"]
    end = time.time() + duration
    interval = 0.1  # slower traffic
    while time.time() < end:
        src = random.choice(normal_ips)
        proto = random.choice(proto_choices)
        length = random.randint(60, 1400)
        insert_packet(src, DST_IP, proto, length)
        time.sleep(interval)

# ------------------------------
# Generate Attacker Traffic
# ------------------------------
def generate_attacker_traffic(duration, rate, attacker_ips):
    proto_choices = ["TCP", "UDP"]
    end = time.time() + duration
    interval = 0.001  # VERY FAST (attack-like)
    while time.time() < end:
        for src in attacker_ips:
            for _ in range(10):  # MULTIPLE packets per cycle
               proto = random.choice(proto_choices)
               length = random.randint(1000, 1500)  # larger packets
               insert_packet(src, DST_IP, proto, length)
        
        if random.random() < 0.3:  # 30% chance
          for _ in range(50):  # burst spike
             insert_packet(src, DST_IP, "TCP", random.randint(1200, 1500))

try:
    requests.get(URL)
except:
    pass

# ------------------------------
# Main
# ------------------------------
def main():
    parser = argparse.ArgumentParser(description="Balanced Traffic Simulator for ML")
    parser.add_argument("--duration", type=int, default=30, help="Simulation duration in seconds")
    parser.add_argument("--rate", type=int, default=50, help="Packets per second per IP")
    parser.add_argument("--normal_ips", type=int, default=6, help="Number of normal traffic IPs")
    args = parser.parse_args()

    # Generate normal IP list
    normal_ips = [random_ip(private=True) for _ in range(args.normal_ips)]
    print("[simulator] Normal IPs:", normal_ips)
    print("[simulator] Attacker IPs:", ATTACKER_IPS)

    # Run attacker + normal traffic in parallel
    import threading

    t1 = threading.Thread(target=generate_normal_traffic, args=(args.duration, args.rate, normal_ips))
    t2 = threading.Thread(target=generate_attacker_traffic, args=(args.duration, args.rate, ATTACKER_IPS))

    t1.start()
    t2.start()
    t1.join()
    t2.join()

    print("[simulator] Simulation completed.")

if __name__ == "__main__":
    main()
