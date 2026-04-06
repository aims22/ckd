# 📱 CKD Predictor — Mobile Access Guide

Host on your PC/System and access from any mobile device (iPhone, Android, Tablet)

---

## 🎯 Quick Start (5 Minutes)

### Step 1: Start Web App on Your PC
```powershell
cd C:\Users\abuib\OneDrive\Desktop\pt2
.\.venv\Scripts\Activate.ps1
cd src
python web_app.py
```

**Output you'll see:**
```
Running on all addresses (0.0.0.0)
Running on http://127.0.0.1:5000
Running on http://192.168.x.x:5000  ← Use this from mobile!
Press CTRL+C to quit
```

### Step 2: Find Your PC's IP Address

**Windows (Fastest)**
```powershell
# Run this command in PowerShell:
ipconfig

# Look for "IPv4 Address:", you'll see something like:
# 192.168.1.100  or  10.0.0.50
```

**Alternative (if above doesn't work)**
- Press `Win + I` → Settings
- Network & Internet → WiFi → Properties
- Look for "IPv4 address"

### Step 3: Access from Mobile

Open your **mobile browser** and go to:
```
http://<YOUR_IP>:5000
```

**Examples:**
- `http://192.168.1.100:5000`
- `http://10.0.0.50:5000`

---

## 🔧 Detailed Setup by Operating System

### WINDOWS Setup for Mobile Access

#### Step 1: Verify Network Connection
```powershell
# Check if WiFi is enabled
netsh wlan show interfaces

# You should see:
# - SSID: Your WiFi name
# - State: Connected
```

#### Step 2: Find Your IP Address
```powershell
# Method 1: Get detailed network info
ipconfig /all

# Look for section with your WiFi name, and find "IPv4 Address"

# Method 2: One-liner
(Get-NetIPAddress -AddressFamily IPv4 -InterfaceAlias "Wi-Fi").IPAddress

# Method 3: Using hostname
hostname
nslookup <hostname>
```

#### Step 3: Allow Firewall Access
```powershell
# Temporarily disable firewall (if using Windows Firewall)
# Or add exception:

netsh advfirewall firewall add rule name="CKD Predictor" dir=in action=allow protocol=tcp localport=5000
```

#### Step 4: Start Web App (Open to Network)
```powershell
cd C:\Users\abuib\OneDrive\Desktop\pt2
.\.venv\Scripts\Activate.ps1
cd src
python web_app.py
```

#### Step 5: Connect from Mobile
1. Open browser on phone
2. Enter: `http://<your-windows-pc-ip>:5000`
3. Done! 🎉

---

### 🍎 macOS Setup for Mobile Access

#### Step 1: Find System IP Address
```bash
# Method 1: Simple
ifconfig | grep inet

# Method 2: Just WiFi IP
ipconfig getifaddr en0

# Method 3: More detailed
networksetup -listallnetworkservices
```

#### Step 2: Allow Firewall
```bash
# Check firewall status
sudo pfctl -s all

# Allow port 5000
sudo pfctl -e
```

#### Step 3: Start Web App
```bash
cd ~/path/to/pt2
source .venv/bin/activate
cd src
python web_app.py
```

#### Step 4: Connect from Mobile
1. Make sure phone is on same WiFi network
2. Open Safari/Chrome
3. Go to: `http://<your-mac-ip>:5000`

---

### 🐧 Linux Setup for Mobile Access

#### Step 1: Get Your IP
```bash
# Easiest method
hostname -I

# Or more detailed
ip addr show | grep "inet " | grep -v 127.0.0.1
```

#### Step 2: Open Port in Firewall
```bash
# If using UFW
sudo ufw allow 5000/tcp

# If using iptables
sudo iptables -A INPUT -p tcp --dport 5000 -j ACCEPT
```

#### Step 3: Start Web App
```bash
cd ~/pt2
source .venv/bin/activate
cd src
python web_app.py
```

#### Step 4: Access from Mobile
1. Get phone on same network
2. Browser: `http://<your-linux-ip>:5000`

---

## 📋 Complete Checklist

Before accessing from mobile, verify:

- [ ] **Both devices on same WiFi network**
  ```powershell
  # On PC: ipconfig
  # Look for "WiFi Network Connection" with IPv4 Address
  
  # On phone: Settings → WiFi → Connected network name
  # Must match PC's WiFi network
  ```

- [ ] **Web app running on PC**
  ```powershell
  # You should see "Running on http://xxx.xxx.xxx.xxx:5000"
  ```

- [ ] **Firewall not blocking port 5000**
  ```powershell
  # Test port is open
  netstat -ano | findstr :5000
  # Should show: TCP 0.0.0.0:5000 LISTENING
  ```

- [ ] **Correct IP address entered on mobile**
  - Copy exact IP from terminal output
  - Don't use `localhost` or `127.0.0.1` (these only work on same device)

---

## 📱 How to Use from Mobile

### Access the Web App
```
http://<YOUR_IP>:5000
```

### Features Available
1. **Home Page** - Overview of features
2. **Predict** - Upload blood report images or enter values manually
3. **Results** - View model accuracy and comparisons
4. **API** - For programmatic access

### Upload Blood Report from Mobile
1. Click "Predict" tab
2. Click "Choose File" → Select image from phone camera roll
3. Wait for OCR extraction
4. Get instant CKD prediction with confidence

---

## 🌐 Advanced: Access from Internet (Not Just Local Network)

### Option 1: NGrok (Easiest - Temporary)

**Setup:**
```powershell
pip install ngrok
```

**In Python terminal:**
```python
from pyngrok import ngrok
ngrok.connect(5000)
# Output:
# ngrok tunnel established at: https://xxxx-xx-xx-xxx-xx.ngrok.io
```

**Or command line:**
```bash
ngrok http 5000
# Share this URL: https://xxxx-xx.ngrok.io
```

**Access from anywhere:**
```
https://xxxx-xxxxx.ngrok.io
```

### Option 2: Port Forwarding (Permanent - Advanced)

**Requirements:**
- Access to WiFi router settings
- Knowledge of port forwarding

**Steps:**
1. Find router IP: `ipconfig` → Default Gateway
2. Log into router (usually `192.168.1.1`)
3. Find "Port Forwarding" section
4. Forward external port 5000 → internal port 5000 to your PC's IP
5. Find your public IP: https://www.whatismyipaddress.com
6. Access: `http://<your-public-ip>:5000`

**⚠️ Security Warning:**
- This exposes your system to internet
- Use HTTPS, not HTTP
- Add authentication/login
- Consider firewall rules

### Option 3: Cloud Hosting (Recommended for Production)

Deploy to cloud instead:
- **Heroku**: Free option available
- **AWS**: 1-year free tier
- **Google Cloud**: $300 free credits
- **Azure**: Free tier available

See `DEPLOYMENT_GUIDE.md` for cloud setup.

---

## 🔒 Security Best Practices

### For Local Network (Safe)
✅ HTTP is fine (localhost/LAN only)
✅ No authentication needed
✅ Port forwarding not needed

### For Internet Access (Required)
⚠️ **DO NOT use HTTP over internet**
✅ Must use HTTPS with certificate
✅ Add username/password authentication
✅ Use production server (Gunicorn)
✅ Consider rate limiting

---

## 🐛 Troubleshooting Mobile Access

### Cannot Connect to Web App

**Problem:** Phone can't reach `http://192.168.x.x:5000`

**Solutions:**
1. **Check both on same WiFi**
   ```powershell
   # On PC:
   ipconfig
   # Note the WiFi network name
   
   # On phone: Settings → WiFi
   # Connect to EXACT same network name
   ```

2. **Verify web app is running**
   ```powershell
   # Terminal should show:
   # Running on http://xxx.xxx.xxx.xxx:5000
   
   # If not, restart:
   .\.venv\Scripts\Activate.ps1
   cd src
   python web_app.py
   ```

3. **Check firewall**
   ```powershell
   # Allow port 5000:
   netsh advfirewall firewall add rule name="CKD Predictor" dir=in action=allow protocol=tcp localport=5000
   ```

4. **Use correct IP**
   - ❌ Don't use: `localhost:5000` or `127.0.0.1:5000`
   - ✅ Use: `http://192.168.1.100:5000` (your actual IP)

### Images Not Uploading

**Solution:**
```powershell
# Create uploads folder if missing
mkdir src\uploads

# Restart web app
python web_app.py
```

### Orange Tesseract Error ("tesseract not installed")

**Solution (Windows):**
1. Download Tesseract: https://github.com/UB-Mannheim/tesseract/wiki
2. Install to: `C:\Program Files\Tesseract-OCR`
3. Restart web app

---

## 📊 Access Methods Comparison

| Method | Local WiFi | Internet | Speed | Setup |
|--------|-----------|----------|-------|-------|
| Direct IP | ✅ | ❌ | Fast | 5 min |
| NGrok | ✅ | ✅ | Medium | 10 min |
| Port Forward | ✅ | ✅ ⚠️ | Fast | 20 min |
| Cloud Host | ✅ | ✅ ✅ | Medium | 30 min |

---

## 📝 Example URLs

### Local Network
```
http://192.168.1.100:5000          (Windows)
http://192.168.0.50:5000           (Different router)
http://10.0.0.25:5000              (Different network)
```

### Internet (NGrok)
```
https://abc123-xx-xx-xxx-xx.ngrok.io
```

### Internet (Port Forward)
```
http://203.0.113.45:5000           (Your public IP)
```

---

## 🎯 Quick Command Reference

| Task | Command |
|------|---------|
| Get PC IP | `ipconfig` (Windows) or `ifconfig` (Mac/Linux) |
| Start web app | `python web_app.py` |
| Check firewall | `netstat -ano \| findstr :5000` |
| Allow firewall | `netsh advfirewall firewall add rule name="CKD Predictor" dir=in action=allow protocol=tcp localport=5000` |
| Setup NGrok tunnel | `ngrok http 5000` |
| Stop web app | `Ctrl+C` in terminal |

---

## 📞 Still Having Issues?

Verify step-by-step:

1. **PC Connection:**
   ```powershell
   # Open another terminal on same PC:
   curl http://localhost:5000
   # Should show HTML response
   ```

2. **Network Connection:**
   ```powershell
   # Ping test from mobile terminal emulator:
   ping <your-pc-ip>
   # Should get response
   ```

3. **Port Test:**
   ```powershell
   # Check port is open:
   netstat -ano | findstr :5000
   # Should show LISTENING
   ```

4. **Browser:**
   - Try different browser (Chrome, Safari, Firefox)
   - Clear cache: Ctrl+Shift+Delete
   - Try incognito/private mode

---

## ✅ You're Ready!

Once setup:
- 📱 Open phone browser
- 🔗 Navigate to `http://<YOUR_IP>:5000`
- 📸 Upload blood report images
- 🔮 Get instant CKD predictions
- 📊 View accuracy comparisons

**Happy predicting! 🎉**
