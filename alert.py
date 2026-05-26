# alert.py
# Simple desktop alert using tkinter. On headless servers, replace calls to trigger_alert with logging or dashboard notifications.
import tkinter as tk
from tkinter import messagebox
import threading

def _show(ip):
    try:
        root = tk.Tk()
        root.withdraw()
        messagebox.showwarning("Botnet Alert", f"High traffic detected from IP: {ip}")
        root.destroy()
    except Exception as e:
        # If GUI is not available (headless), fallback to printing
        print("[alert] GUI alert failed, fallback print. IP:", ip, "Error:", e)

def trigger_alert(ip):
    # Run tkinter alert in a separate thread to avoid blocking
    t = threading.Thread(target=_show, args=(ip,), daemon=True)
    t.start()
