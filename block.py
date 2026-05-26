# block.py
# WARNING: This uses iptables commands and requires root privileges.
# Use with caution. On non-Linux systems, this will not work.
import os
import platform
import subprocess

import os
import platform

def block_ip(ip):
    system = platform.system()
    print(f"[ACTION] Blocking IP: {ip}")

    if system == "Windows":
        os.system(f'netsh advfirewall firewall add rule name="Block {ip}" dir=in action=block remoteip={ip}')
    elif system == "Linux":
        os.system(f"sudo iptables -A INPUT -s {ip} -j DROP")
    else:
        print("[block] Unsupported OS")

# def block_ip(ip):
#     system = platform.system()
#     print(f"[ACTION] Blocking IP: {ip} on {system}")
#     try:
#         if system == "Linux":
#             cmd = ["sudo", "iptables", "-A", "INPUT", "-s", ip, "-j", "DROP"]
#             subprocess.run(cmd, check=True)
#         else:
#             print("[block] Blocking not implemented for this platform. Please implement firewall rules manually.")
#     except Exception as e:
#         print("[block] error while blocking ip:", e)
