# Botnet Detection & Network Traffic Monitoring - Project Skeleton

## What is included
This repository contains a starter skeleton for a real-time network traffic capture and botnet attack detection system:
- `capture.py` - captures live packets using scapy and logs them to an SQLite DB.
- `database.py` - initializes an SQLite database and inserts packet records.
- `analyze.py` - simple threshold-based analyzer that triggers alerts.
- `alert.py` - desktop popup (tkinter) alert or fallback to console output.
- `block.py` - manual IP blocking helper using iptables (Linux).
- `dashboard.py` - Streamlit dashboard to view recent logs and top IPs.
- `main.py` - runs capture and analyzer in separate threads.
- `requirements.txt` - Python dependencies.

## Quick start
1. (Optional) Create a Python virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate   # Windows
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Start the monitoring system (requires privileges for packet sniffing):
   ```bash
   sudo python main.py
   ```

4. In another terminal, run the dashboard:
   ```bash
   streamlit run dashboard.py
   ```

## Notes & Security
- Packet sniffing usually requires root/admin privileges.
- `block.py` uses `iptables` and requires root privileges on Linux.
- Use caution when testing—do this only in a controlled environment or on test networks.
- For headless servers, modify `alert.py` to use logging or dashboard notifications instead of tkinter popups.

## Next steps ideas
- Add ML-based anomaly detection (IsolationForest).
- Add persistent attack history and admin comments.
- Implement role-based authentication for the dashboard.
