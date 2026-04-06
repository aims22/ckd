# 🚀 CKD Predictor — Complete Deployment Guide

Run the CKD Predictor on **any device** (Windows, Mac, Linux, Cloud)

---

## 📋 Prerequisites for All Devices

- **Python 3.8+** ([Download](https://www.python.org/downloads/))
- **Git** (optional, for cloning) ([Download](https://git-scm.com/))
- **Tesseract OCR** (for image-based predictions)
- **Internet** (for initial UCI dataset download)

---

## 🪟 WINDOWS Setup

### Step 1: Install Python
```powershell
# Verify installation
python --version
pip --version
```

### Step 2: Install Tesseract OCR
1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
2. Run installer → Select installation path (default: `C:\Program Files\Tesseract-OCR`)
3. Verify:
```powershell
tesseract --version
```

### Step 3: Clone/Copy Project
```powershell
# Option A: Clone from Git (if available)
git clone <repository-url>
cd pt2

# Option B: Copy folder manually and navigate
cd path\to\pt2
```

### Step 4: Setup Virtual Environment & Install Dependencies
```powershell
# Create virtual environment
python -m venv .venv

# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install dependencies
python -m pip install -r requirements.txt
```

### Step 5: Train Model (One-time)
```powershell
cd src
python train.py --k 5
```

### Step 6: Run Application

**Option A: Desktop GUI (Recommended for local use)**
```powershell
python gui.py
# Window opens automatically
```

**Option B: Web App (Recommended for team use)**
```powershell
python web_app.py
# Open browser: http://localhost:5000
```

---

## 🍎 macOS Setup

### Step 1: Install Homebrew (if not installed)
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### Step 2: Install Python & Tesseract
```bash
brew install python@3.11
brew install tesseract
brew install tesseract-lang  # Optional: for multiple languages
```

### Step 3: Verify Installation
```bash
python3 --version
tesseract --version
```

### Step 4: Clone/Copy Project
```bash
# Option A: Git
git clone <repository-url>
cd pt2

# Option B: Manual copy
cd ~/Downloads/pt2  # or wherever you placed it
```

### Step 5: Setup Virtual Environment
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 6: Train Model
```bash
cd src
python train.py --k 5
```

### Step 7: Run Application

**Desktop GUI:**
```bash
python gui.py
```

**Web App:**
```bash
python web_app.py
# Open: http://localhost:5000
```

---

## 🐧 Linux (Ubuntu/Debian) Setup

### Step 1: Install System Dependencies
```bash
# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Install Python
sudo apt-get install -y python3.11 python3-pip python3-venv

# Install Tesseract
sudo apt-get install -y tesseract-ocr
sudo apt-get install -y libtesseract-dev

# Install Tkinter (for GUI)
sudo apt-get install -y python3-tk
```

### Step 2: Verify Installation
```bash
python3 --version
pip3 --version
tesseract --version
```

### Step 3: Setup Project
```bash
git clone <repository-url>
cd pt2
```

### Step 4: Create Virtual Environment
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 5: Train Model
```bash
cd src
python train.py --k 5
```

### Step 6: Run Application

**Desktop GUI (if X11 display available):**
```bash
python gui.py
```

**Web App (Recommended for headless servers):**
```bash
python web_app.py
# Access: http://localhost:5000
```

---

## 🐳 Docker Deployment (Any Device)

### Step 1: Install Docker
- **Windows/Mac**: [Docker Desktop](https://www.docker.com/products/docker-desktop)
- **Linux**: 
```bash
sudo apt-get install docker.io
sudo usermod -aG docker $USER
```

### Step 2: Create Dockerfile
Create `Dockerfile` in project root:
```dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y tesseract-ocr && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy project
COPY . .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Expose port
EXPOSE 5000

# Train model
RUN cd src && python train.py --k 5

# Run web app
CMD ["python", "src/web_app.py", "--host", "0.0.0.0"]
```

### Step 3: Build Docker Image
```bash
docker build -t ckd-predictor .
```

### Step 4: Run Docker Container
```bash
docker run -p 5000:5000 ckd-predictor
# Access: http://localhost:5000
```

---

## ☁️ Cloud Deployment Options

### Option 1: Heroku (Free tier available)
```bash
# Install Heroku CLI
# Create Procfile in project root:
web: python src/web_app.py --port $PORT

# Deploy
heroku login
heroku create ckd-predictor
git push heroku main
```

### Option 2: AWS (Amazon Web Services)
1. Create EC2 instance with Ubuntu 22.04
2. SSH into instance
3. Follow Linux setup above
4. Use Gunicorn for production:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 src.web_app:app
```

### Option 3: Google Cloud (Recommended)
```bash
# Install Google Cloud SDK
# Deploy using Cloud Run:
gcloud run deploy ckd-predictor --source .

# Or App Engine:
gcloud app deploy
```

### Option 4: Azure (Microsoft)
```bash
# Install Azure CLI
az login

# Deploy to App Service
az appservice plan create -g myResourceGroup -n myAppServicePlan --sku B1 --is-linux
az webapp create -g myResourceGroup -p myAppServicePlan -n ckd-predictor --runtime "PYTHON|3.11"
```

---

## 🔗 Network Access (Team/Remote Use)

### Option A: Localhost Only (Default)
```bash
python web_app.py
# Access: http://localhost:5000
```

### Option B: Network/LAN Access
```bash
python web_app.py --host 0.0.0.0
# Access: http://<your-ip>:5000
```

### Option C: NGrok Tunneling (Share publicly)
```bash
pip install ngrok
# In Python or terminal:
ngrok http 5000
# Share the public URL with others
```

---

## 🧪 Run Tests

### All Platforms
```bash
# Activate virtual environment first
cd pt2

# Run all tests
python -m pytest tests/ -v

# Run specific test
python -m pytest tests/test_pipeline.py -v
```

---

## ⚙️ Custom Configuration

### Train with Different Settings
```bash
# Change feature count (default: 5)
python src/train.py --k 10

# Use custom dataset
python src/train.py --data path/to/data.csv

# Set output directory
python src/train.py --out /path/to/output

# Combine options
python src/train.py --k 8 --data custom_data.csv --out ./results
```

### Run Web App on Different Port
```bash
# Change port (default: 5000)
python src/web_app.py --port 8080
```

---

## 🐛 Troubleshooting

### Issue: Tesseract not found
**Windows:**
```powershell
# Add to ocr.py (line 1):
import pytesseract
pytesseract.pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

**Mac/Linux:**
```bash
# Reinstall Tesseract
brew reinstall tesseract  # Mac
sudo apt-get reinstall tesseract-ocr  # Linux
```

### Issue: ModuleNotFoundError
```bash
# Ensure virtual environment is activated
# Windows:
.\.venv\Scripts\Activate.ps1

# Mac/Linux:
source .venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: Port 5000 already in use
```bash
# Use different port
python src/web_app.py --port 8080

# Or find & kill process:
# Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Mac/Linux:
lsof -i :5000
kill -9 <PID>
```

### Issue: UCI Dataset download fails
```bash
# Use synthetic data
python src/train.py --samples 500
# System will auto-generate synthetic dataset
```

---

## 📊 Expected Results

### Training Output
```
Fetching CKD dataset from UCI ML repository...
CKD dataset loaded: 400 samples, 24 features

Training RandomForest...
RandomForest — accuracy: 0.9812, f1: 0.9756, roc_auc: 0.9944

Training XGBoost...
XGBoost — accuracy: 0.9375, f1: 0.9367, roc_auc: 0.9581

Training LogisticRegression...
LogisticRegression — accuracy: 0.8000, f1: 0.8049, roc_auc: 0.9100

============================================================
Best algorithm by accuracy: RandomForest
============================================================

Training multiple reduced models (k=1 to 12)...
k= 1: Accuracy=0.8125, F1=0.8108, Features=['age']
k= 2: Accuracy=0.8438, F1=0.8421, Features=['age', 'bp']
...
k=12: Accuracy=0.9688, F1=0.9630, Features=[...]

Results saved to results.json
```

---

## 📱 Access Points

Once running:

| Interface | URL | Device | Notes |
|-----------|-----|--------|-------|
| Web App | http://localhost:5000 | Local | Browser-based |
| Desktop GUI | N/A | Local | Full GUI window |
| REST API | http://localhost:5000/api/predict | Network | Programmatic access |
| Public Tunnel | https://xxxx.ngrok.io | Internet | Via NGrok |

---

## 🔒 Security Notes

🚨 **For Production Use:**
1. Use HTTPS/SSL certificate
2. Add authentication (login required)
3. Use production WSGI server (Gunicorn, uWSGI)
4. Never expose model paths
5. Rate limit API endpoints
6. Validate all file uploads

---

## 📞 Support

For issues:
1. Check your Python version: `python --version` (requires 3.8+)
2. Verify Tesseract: `tesseract --version`
3. Check dependencies: `pip list | grep -E "pandas|scikit|flask|xgboost"`
4. Review logs in terminal output

---

**Ready to deploy! 🎉 Choose your platform above and get started!**
