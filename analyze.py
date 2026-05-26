# analyze.py
import sqlite3
import time
from collections import Counter
from alert import trigger_alert
from block import block_ip

DB_NAME = r"C:\Users\JANHAVI\Downloads\BE_PROJECT\botnet_detection\traffic_logs.db"

def analyze_traffic():
    print("[INFO] Starting traffic analysis...")
    while True:
        try:
            time.sleep(5)  # check every 5 seconds
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT src_ip FROM traffic WHERE timestamp >= datetime('now', '-5 seconds')")
            rows = cursor.fetchall()
            conn.close()

            if not rows:
                continue

            ip_counts = Counter([r[0] for r in rows])
            for ip, count in ip_counts.items():
                # if count > 50:  # threshold for suspicious activity
                #     print(f"[ALERT] Suspicious activity detected from {ip} ({count} reqs/5s)")
                #     trigger_alert(ip)
                if count > 50:
                    print(f"[ALERT] Suspicious activity detected from {ip} ({count} reqs/5s)")
                    # trigger_alert(ip)
                    block_ip(ip)   # ✅ NEW LINE
                    print(ip, count)

        except Exception as e:
            print("[analyze] error:", e)