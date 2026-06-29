#!/usr/bin/env python3
"""
Masa Enterprise — Startup Script
Run this file to start the platform.
"""
import os
import sys
import socket

def get_lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return '127.0.0.1'

def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from app import app, db, seed_data

    with app.app_context():
        db.create_all()
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        seed_data()

    local_ip = get_lan_ip()

    print(f"""
╔══════════════════════════════════════════════════════╗
║          ✅  Masa Enterprise is Running!             ║
╠══════════════════════════════════════════════════════╣
║  This machine:   http://127.0.0.1:5000               ║
║  Network URL:    http://{local_ip:<30}║
╠══════════════════════════════════════════════════════╣
║  Share the Network URL with other devices            ║
║  on the same WiFi / LAN to access the platform.      ║
╠══════════════════════════════════════════════════════╣
║  See README.md for login credentials & setup guide.  ║
║  Press Ctrl+C to stop.                               ║
╚══════════════════════════════════════════════════════╝
""")
    app.run(host='0.0.0.0', port=5000, debug=False)

if __name__ == '__main__':
    main()
