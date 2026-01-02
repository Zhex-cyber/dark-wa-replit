#!/usr/bin/env python3
# main.py - Dark-WA Replit Deployment

import os
import sys
import time
import threading
import subprocess
from flask import Flask, render_template, jsonify
import socket
import requests

app = Flask(__name__)

# ========================
# CONFIGURATION
# ========================
REPLIT_USER = os.getenv("REPL_OWNER", "user")
RDP_PASSWORD = "DarkWA123!"
RDP_PORT = 3389
VNC_PORT = 5901
WEB_PORT = 8080
NOVNC_PORT = 6080

# ========================
# START SERVICES
# ========================
def start_services():
    print("🚀 Starting Dark-WA Services...")
    
    # 1. Create user and set password
    subprocess.run(["useradd", "-m", "-s", "/bin/bash", REPLIT_USER], check=False)
    subprocess.run(f"echo '{REPLIT_USER}:{RDP_PASSWORD}' | chpasswd", shell=True)
    
    # 2. Setup XFCE desktop
    os.makedirs(f"/home/{REPLIT_USER}/.config/xfce4", exist_ok=True)
    with open(f"/home/{REPLIT_USER}/.xsession", "w") as f:
        f.write("xfce4-session")
    subprocess.run(["chown", "-R", f"{REPLIT_USER}:{REPLIT_USER}", f"/home/{REPLIT_USER}"])
    
    # 3. Start XRDP (RDP Server)
    print("Starting XRDP server...")
    xrdp_config = f"""[globals]
bitmap_cache=yes
bitmap_compression=yes
port={RDP_PORT}
crypt_level=low
max_bpp=24
allow_channels=yes
allow_multimon=yes

[xrdp1]
name=Dark-WA-RDP
lib=libxup.so
username=ask
password=ask
ip=127.0.0.1
port=-1
"""
    with open("/tmp/xrdp.ini", "w") as f:
        f.write(xrdp_config)
    
    xrdp_thread = threading.Thread(target=lambda: subprocess.run([
        "xrdp", "/tmp/xrdp.ini"
    ]))
    xrdp_thread.daemon = True
    xrdp_thread.start()
    
    # 4. Start VNC Server (for NoVNC)
    print("Starting VNC server...")
    os.makedirs(f"/home/{REPLIT_USER}/.vnc", exist_ok=True)
    
    # Set VNC password
    vnc_passwd_cmd = f"echo -e '{RDP_PASSWORD}\\n{RDP_PASSWORD}' | vncpasswd -f > /home/{REPLIT_USER}/.vnc/passwd"
    subprocess.run(vnc_passwd_cmd, shell=True)
    subprocess.run(["chmod", "600", f"/home/{REPLIT_USER}/.vnc/passwd"])
    
    # Create xstartup
    xstartup = """#!/bin/bash
export DISPLAY=:99
xrdb $HOME/.Xresources
startxfce4 &
"""
    with open(f"/home/{REPLIT_USER}/.vnc/xstartup", "w") as f:
        f.write(xstartup)
    subprocess.run(["chmod", "+x", f"/home/{REPLIT_USER}/.vnc/xstartup"])
    
    # Start VNC
    vnc_thread = threading.Thread(target=lambda: subprocess.run([
        "su", REPLIT_USER, "-c", 
        f"vncserver :99 -geometry 1280x720 -depth 24 -localhost no"
    ]))
    vnc_thread.daemon = True
    vnc_thread.start()
    
    # 5. Start NoVNC (Web-based VNC)
    print("Starting NoVNC...")
    novnc_thread = threading.Thread(target=lambda: subprocess.run([
        "websockify", f"{NOVNC_PORT}", "localhost:5901",
        "--web", "/usr/share/novnc"
    ]))
    novnc_thread.daemon = True
    novnc_thread.start()
    
    # 6. Start Dark-WA Panel (Node.js)
    print("Starting Dark-WA Panel...")
    
    # Simple web server if no Node.js app
    web_thread = threading.Thread(target=simple_web_server)
    web_thread.daemon = True
    web_thread.start()
    
    print("✅ All services started!")
    return True

def simple_web_server():
    """Simple web server for Dark-WA Panel"""
    from http.server import HTTPServer, SimpleHTTPRequestHandler
    import socketserver
    
    os.chdir("public")
    
    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/":
                self.path = "/index.html"
            return SimpleHTTPRequestHandler.do_GET(self)
    
    with socketserver.TCPServer(("0.0.0.0", WEB_PORT), Handler) as httpd:
        print(f"🌐 Web server running on port {WEB_PORT}")
        httpd.serve_forever()

# ========================
# FLASK ROUTES
# ========================
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/status')
def status():
    services = {
        "rdp": check_port_open("localhost", RDP_PORT),
        "vnc": check_port_open("localhost", 5901),
        "novnc": check_port_open("localhost", NOVNC_PORT),
        "web": check_port_open("localhost", WEB_PORT)
    }
    return jsonify({
        "status": "online",
        "services": services,
        "rdp_info": {
            "address": f"{get_replit_url()}:{RDP_PORT}",
            "username": REPLIT_USER,
            "password": RDP_PASSWORD
        },
        "vnc_info": {
            "web_url": f"{get_replit_url()}/{NOVNC_PORT}/vnc.html",
            "password": RDP_PASSWORD
        }
    })

@app.route('/keep-alive')
def keep_alive():
    return jsonify({"status": "alive", "timestamp": time.time()})

# ========================
# UTILITY FUNCTIONS
# ========================
def check_port_open(host, port):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except:
        return False

def get_replit_url():
    repl_slug = os.getenv("REPL_SLUG", "")
    repl_owner = os.getenv("REPL_OWNER", "")
    repl_id = os.getenv("REPL_ID", "")
    
    if repl_slug and repl_owner:
        return f"https://{repl_slug}.{repl_owner}.repl.co"
    else:
        return f"https://{repl_id}.repl.co"

# ========================
# KEEP-ALIVE SYSTEM
# ========================
def keep_alive_pinger():
    """Ping our own server to keep Replit awake"""
    while True:
        try:
            time.sleep(300)  # Ping every 5 minutes
            requests.get(f"{get_replit_url()}/keep-alive", timeout=10)
            print("🔄 Keep-alive ping sent")
        except Exception as e:
            print(f"⚠️ Keep-alive error: {e}")

# ========================
# MAIN
# ========================
if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════╗
║        DARK-WA REPLIT DEPLOYMENT            ║
║        100% FREE - 24/7 UPTIME              ║
╚══════════════════════════════════════════════╝
    """)
    
    # Start all services
    start_services()
    
    # Start keep-alive pinger
    pinger_thread = threading.Thread(target=keep_alive_pinger)
    pinger_thread.daemon = True
    pinger_thread.start()
    
    # Display connection info
    print("\n" + "="*60)
    print("✅ DARK-WA DEPLOYED SUCCESSFULLY!")
    print("="*60)
    print(f"🌐 REPLIT URL: {get_replit_url()}")
    print(f"🖥️ RDP ACCESS: {get_replit_url()}:{RDP_PORT}")
    print(f"👤 USERNAME: {REPLIT_USER}")
    print(f"🔐 PASSWORD: {RDP_PASSWORD}")
    print(f"🌐 VNC IN BROWSER: {get_replit_url()}/{NOVNC_PORT}/vnc.html")
    print("="*60)
    print("📌 IMPORTANT: This Replit will stay online 24/7")
    print("   with UptimeRobot ping (setup required)")
    print("="*60)
    
    # Start Flask app
    app.run(host='0.0.0.0', port=5000)