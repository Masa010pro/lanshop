# Masa Enterprise — Local Marketplace Platform

A full-featured local area network (LAN) marketplace built with Flask.
Buy, sell, and message — all on your local network, no internet required.

---

## Quick Start

```bash
# 1. Install dependencies (first time only)
pip install -r requirements.txt

# 2. Start the platform
python run.py
```

The terminal will print a **Network URL** like `http://192.168.1.42:5000`.
Share that URL with anyone on the same WiFi to access the platform.

---

## Login Credentials (Demo Accounts)

| Role   | Username  | Password    | Access                          |
|--------|-----------|-------------|---------------------------------|
| Admin  | `admin`   | `admin123`  | Full platform control           |
| Seller | `seller1` | `seller123` | List products, manage orders    |
| Buyer  | `buyer1`  | `buyer123`  | Browse, cart, checkout, reviews |

> **Change these passwords** after first login for security.

---

## LAN Access — Step by Step

1. Run `python run.py` on the host machine.
2. Check the printed **Network URL** (e.g. `http://192.168.1.42:5000`).
3. On any other device on the same WiFi, open a browser and go to that URL.
4. Done — the platform loads instantly, no install needed on the other device.

### Windows Firewall Fix
If other devices can't connect, run this once in PowerShell (as Administrator):
```powershell
New-NetFirewallRule -DisplayName "Masa Enterprise" -Direction Inbound -Protocol TCP -LocalPort 5000 -Action Allow
```

### Linux (ufw)
```bash
sudo ufw allow 5000/tcp
```

---

## Currency

All prices are in **Uganda Shillings (UGX)**.

---

## Project Structure

```
masa-enterprise/
├── app.py              Main application, models, config
├── run.py              Startup script
├── requirements.txt    Python dependencies
├── routes/             URL handlers (auth, shop, cart, orders, etc.)
├── templates/          Jinja2 HTML templates
├── static/
│   ├── css/style.css   All styling
│   ├── js/main.js      Client-side behaviour
│   └── images/uploads/ Uploaded product/avatar images
└── README.md           This file
```

---

## Default Port

The platform runs on port **5000**. To change it, edit the last line of `run.py`:
```python
app.run(host='0.0.0.0', port=5000, debug=False)
#                               ^^^^  change this
```
