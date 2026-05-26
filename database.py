# database.py
import sqlite3
from datetime import datetime
import joblib
import os

DB_NAME = r"C:\Users\JANHAVI\Downloads\BE_PROJECT\botnet_detection\traffic_logs.db"
pipeline_path = "rf_pipeline.pkl"

# Pre-defined attacker IPs (optional, can still be used for rule-based labeling)
ATTACKER_IPS = [
    "192.168.1.2",
    "192.168.1.3",
    "192.168.1.4",
    "192.168.1.5",
    "192.168.1.6",
    "192.168.1.7"
]

# --- Load ML pipeline ---
if os.path.exists(pipeline_path):
    pipeline = joblib.load(pipeline_path)
    print("[database] ML pipeline loaded successfully!")
else:
    pipeline = None
    print("[database] ML pipeline not found, prediction will be skipped.")

# --- Initialize Database ---
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Add new "prediction" column
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS traffic(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            src_ip TEXT,
            dst_ip TEXT,
            protocol TEXT,
            length INTEGER,
            class TEXT,
            prediction TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

# --- Convert IP to integer for pipeline features ---
def ip_to_int(ip):
    try:
        parts = ip.split(".")
        return (int(parts[0]) << 24) + (int(parts[1]) << 16) + (int(parts[2]) << 8) + int(parts[3])
    except:
        return -1

# --- Insert Packet ---
def insert_packet(src_ip, dst_ip, protocol, length):
    try:
        pkt_class = "Attacked" if src_ip in ATTACKER_IPS else "Normal"

        # Compute ML prediction
        if pipeline is not None:
            try:
                src_ip_num = ip_to_int(src_ip)
                dst_ip_num = ip_to_int(dst_ip)
                timestamp = datetime.now()
                hour = timestamp.hour
                minute = timestamp.minute
                second = timestamp.second

                # features = [[src_ip_num, dst_ip_num, protocol, length, hour, minute, second]]
                # pred = pipeline.predict(features)[0]
                import pandas as pd

                features = pd.DataFrame([{
                    "src_ip_num": src_ip_num,
                    "dst_ip_num": dst_ip_num,
                    "protocol": str(protocol),
                    "length": length,
                    "hour": hour,
                    "minute": minute,
                    "second": second
                }])

                pred = pipeline.predict(features)[0]
                
                pred_label = "Attacked" if pred == 1 else "Normal"
            except Exception as e:
                print("[database] Prediction error:", e)
                pred_label = "Error"
        else:
            pred_label = "N/A"

        # Insert into DB
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO traffic(src_ip, dst_ip, protocol, length, class, prediction, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (src_ip, dst_ip, protocol, length, pkt_class, pred_label, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        conn.close()
    except Exception as e:
        print("[database] insert error:", e)
