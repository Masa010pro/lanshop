# 📡 Masa Enterprise — Network Access Guide

This guide explains exactly how to start Masa Enterprise and let every device on your local network access the shop.

---

## ⚡ Quick Start

```bash
# 1. Install dependencies (first time only)
pip install -r requirements.txt

# 2. Start the server
python run.py
```

When it starts, the terminal will show your **Network URL** like:
```
http://192.168.1.42:5000
```

Give that URL to anyone on the same network — they can open it in any browser.

---

## 🌐 How Other Devices Connect

### Step 1 — Start the server on the host machine
Run `python run.py` on the computer that will host Masa Enterprise. Leave that terminal window open.

### Step 2 — Find the Network URL
The startup output prints it:
```
Network (other devices on your LAN):
  http://192.168.1.42:5000
```
If you missed it, find your LAN IP manually:

| OS | Command |
|----|---------|
| Windows | `ipconfig` → look for IPv4 Address |
| macOS | `ipconfig getifaddr en0` (WiFi) or `en1` (Ethernet) |
| Linux | `ip addr show` or `hostname -I` |

The URL is always `http://<HOST_IP>:5000`.

### Step 3 — Connect from another device
1. Make sure the other device is on the **same WiFi or Ethernet network** as the host.
2. Open any browser (Chrome, Firefox, Safari, Edge…).
3. Type `http://192.168.1.42:5000` (use your actual IP).
4. Press Enter — the shop loads instantly.

Works on **phones, tablets, laptops, and any browser** — no app install needed.

---

## 🔥 Windows Firewall Fix

If Windows blocks other devices from connecting:

1. Press `Win + R`, type `firewall.cpl`, press Enter.
2. Click **"Allow an app or feature through Windows Defender Firewall"**.
3. Click **"Change settings"**, then **"Allow another app…"**.
4. Browse to your Python executable (e.g. `C:\Python312\python.exe`).
5. Check both **Private** and **Public** boxes.
6. Click OK.

**Or use PowerShell (run as Administrator):**
```powershell
New-NetFirewallRule -DisplayName "Masa Enterprise" -Direction Inbound -Protocol TCP -LocalPort 5000 -Action Allow
```

---

## 🍎 macOS Firewall Fix

If macOS prompts "Do you want the application to accept incoming connections?", click **Allow**.

To check manually:
- System Settings → Network → Firewall → turn off for local networks, or add Python to allowed apps.

---

## 🐧 Linux (iptables / ufw)

```bash
# Ubuntu/Debian with ufw:
sudo ufw allow 5000/tcp
sudo ufw reload

# Or with iptables:
sudo iptables -A INPUT -p tcp --dport 5000 -j ACCEPT
```

---

## 🔒 Keeping It on LAN Only

Masa Enterprise binds to `host='0.0.0.0'`, which means it listens on all network interfaces but **only devices on your local network can reach it** — as long as you don't forward port 5000 on your router.

Do **not** forward port 5000 in your router's port-forwarding settings if you want to keep it LAN-only.

---

## 🛠️ Changing the Port

Edit `run.py`, last line:
```python
app.run(host='0.0.0.0', port=5000, debug=False)
#                               ^^^^
#                        change this number
```

Then use the new port in the URL, e.g. `http://192.168.1.42:8080`.

---

## 🔁 Running as a Background Service (always on)

### Windows — using NSSM
```bat
nssm install Masa Enterprise "C:\Python312\python.exe" "C:\path\to\masa-enterprise\run.py"
nssm start Masa Enterprise
```

### Linux — using systemd
Create `/etc/systemd/system/masa-enterprise.service`:
```ini
[Unit]
Description=Masa Enterprise Local Marketplace
After=network.target

[Service]
User=youruser
WorkingDirectory=/path/to/masa-enterprise
ExecStart=/usr/bin/python3 /path/to/masa-enterprise/run.py
Restart=always

[Install]
WantedBy=multi-user.target
```
Then:
```bash
sudo systemctl enable masa-enterprise
sudo systemctl start masa-enterprise
```

### macOS — using launchd
Create `~/Library/LaunchAgents/com.masa-enterprise.plist` (see Apple docs for plist format) or simply run it in a Terminal session.

---

## 📋 Troubleshooting

| Problem | Fix |
|---------|-----|
| "Connection refused" | The server isn't running — check the terminal. |
| "Site can't be reached" | Wrong IP, or firewall is blocking port 5000. |
| "Only works on this computer" | Server bound to 127.0.0.1 — make sure you run `python run.py` (not a custom command that binds locally). |
| Port already in use | Another app uses 5000. Change the port in `run.py`. |
| Images don't load on other devices | Images use relative URLs — they should work automatically. |

---

## 🎯 Demo Accounts

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `admin123` |
| Seller | `seller1` | `seller123` |
| Buyer | `buyer1` | `buyer123` |

Anyone who connects can also register their own account from the Register page.

---

*Masa Enterprise — your local offline marketplace. No internet required.*
