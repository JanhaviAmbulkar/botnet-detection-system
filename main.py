# main.py
import threading
from database import init_db
from capture import start_capture
from analyze import analyze_traffic

def run_system():
    print("🚀 Starting Botnet Detection System")
    init_db()

    capture_thread = threading.Thread(target=start_capture, daemon=True)
    analyze_thread = threading.Thread(target=analyze_traffic, daemon=True)

    capture_thread.start()
    analyze_thread.start()

    capture_thread.join()
    analyze_thread.join()

if __name__ == "__main__":
    run_system()
