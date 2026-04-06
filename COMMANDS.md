# 🚀 Copy-Paste Commands — CKD Predictor

## Location
```
C:\Users\abuib\OneDrive\Desktop\pt2
```

---

## ⚡ FIRST TIME SETUP (Do this once)

### 1. Create Virtual Environment
```powershell
cd "C:\Users\abuib\OneDrive\Desktop\pt2"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install Dependencies
```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 3. Install Tesseract OCR
Download from: https://github.com/UB-Mannheim/tesseract/wiki

Or via Chocolatey (if installed):
```powershell
choco install tesseract
```

### 4. Verify Installation
```powershell
python --version
tesseract --version
pip list | findstr "pandas\|scikit\|flask\|xgboost"
```

---

## 🎯 TRAIN MODEL (Do this once or when retraining)

### Train with UCI CKD Dataset (Recommended)
```powershell
cd "C:\Users\abuib\OneDrive\Desktop\pt2\src"
python train.py
```

### Train with Different Feature Count
```powershell
python train.py --k 3
# or
python train.py --k 10
```

### Train with Custom Dataset
```powershell
python train.py --data "C:\path\to\your\data.csv"
```

**Expected output:**
```
Fetching CKD dataset from UCI ML repository...
CKD dataset loaded: 400 samples, 24 features
Training RandomForest...
RandomForest — accuracy: 0.98xx, f1: 0.97xx, roc_auc: 0.99xx
...
Best algorithm by accuracy: RandomForest
Results saved to results.json
```

---

## 💻 RUN DESKTOP APPLICATION (OCR + GUI)

```powershell
cd "C:\Users\abuib\OneDrive\Desktop\pt2\src"
python gui.py
```

**What to do in the app:**
1. Click **Results** tab → Click **Load Results**
2. Click **OCR & Predict** tab
3. Click **Load Image** → Select blood report
4. Click **Extract OCR** → See extracted values
5. Click **Predict** → Get CKD prediction

---

## 🌐 RUN WEB APPLICATION (Browser-based)

### Start Server
```powershell
cd "C:\Users\abuib\OneDrive\Desktop\pt2\src"
python web_app.py
```

### Open in Browser
```
http://localhost:5000
```

**Pages:**
- Home: http://localhost:5000/
- Results: http://localhost:5000/results
- Predict: http://localhost:5000/predict

### Stop Server
Press `Ctrl+C` in PowerShell

---

## 🧪 RUN TESTS

### Test Training Pipeline
```powershell
cd "C:\Users\abuib\OneDrive\Desktop\pt2"
python tests/test_pipeline.py
```

### Test OCR Module
```powershell
cd "C:\Users\abuib\OneDrive\Desktop\pt2"
python tests/test_ocr.py
```

### Run All Tests (pytest)
```powershell
cd "C:\Users\abuib\OneDrive\Desktop\pt2"
python -m pytest tests/ -v
```

---

## 📊 VIEW RESULTS

### View results.json in Text Editor
```powershell
notepad "C:\Users\abuib\OneDrive\Desktop\pt2\results.json"
```

### Pretty Print Results
```powershell
cd "C:\Users\abuib\OneDrive\Desktop\pt2\src"
python -c "import json; print(json.dumps(json.load(open('../results.json')), indent=2))"
```

---

## 🔄 COMMON WORKFLOWS

### Workflow 1: Train Once, Then Use GUI
```powershell
# Terminal 1: Train
cd "C:\Users\abuib\OneDrive\Desktop\pt2\src"
python train.py

# Terminal 2: Use GUI
cd "C:\Users\abuib\OneDrive\Desktop\pt2\src"
python gui.py
```

### Workflow 2: Train Once, Then Use Web
```powershell
# Terminal 1: Train
cd "C:\Users\abuib\OneDrive\Desktop\pt2\src"
python train.py

# Terminal 2: Web server
cd "C:\Users\abuib\OneDrive\Desktop\pt2\src"
python web_app.py

# Browser: http://localhost:5000
```

### Workflow 3: Retrain with Different Parameters
```powershell
# Retrain with 3 features instead of 5
cd "C:\Users\abuib\OneDrive\Desktop\pt2\src"
python train.py --k 3
```

---

## 🐛 TROUBLESHOOTING COMMANDS

### Check Python Installation
```powershell
python --version
python -c "import sys; print(sys.executable)"
```

### Check Tesseract
```powershell
tesseract --version
```

### Check Dependencies
```powershell
pip list
```

### Check Virtual Env is Active
```powershell
python -c "import sys; print(sys.prefix)"
# Should show path to .venv
```

### Reinstall Dependencies
```powershell
pip install --upgrade -r requirements.txt
```

### Clear Cache and Reinstall
```powershell
pip cache purge
pip install -r requirements.txt --force-reinstall
```

### Check if Models Exist
```powershell
Get-ChildItem "C:\Users\abuib\OneDrive\Desktop\pt2\models\" -Recurse
```

### Test Import
```powershell
cd "C:\Users\abuib\OneDrive\Desktop\pt2\src"
python -c "from train import run_pipeline; print('OK')"
```

---

## 🔌 API TESTING (if running web_app.py)

### Test Prediction Endpoint
```powershell
$body = @{
    age = 45
    bp = 120
    glucose = 110
    albumin = 4.5
    creatinine = 1.1
    hemoglobin = 13.5
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:5000/api/predict" `
  -Method POST `
  -Body $body `
  -ContentType "application/json" | Select-Object Content
```

### Get Feature List
```powershell
Invoke-WebRequest -Uri "http://localhost:5000/api/features" | Select-Object Content
```

---

## 📁 USEFUL FILE OPERATIONS

### Open Project Folder
```powershell
explorer "C:\Users\abuib\OneDrive\Desktop\pt2"
```

### List All Python Files
```powershell
Get-ChildItem "C:\Users\abuib\OneDrive\Desktop\pt2" -Recurse -Include *.py
```

### View File Sizes
```powershell
Get-ChildItem "C:\Users\abuib\OneDrive\Desktop\pt2\models" -Recurse | Format-Table FullName, @{Name="Size(MB)";Expression={[math]::Round($_.Length/1MB,2)}}
```

### Backup Project
```powershell
Copy-Item "C:\Users\abuib\OneDrive\Desktop\pt2" -Destination "C:\Users\abuib\OneDrive\Desktop\pt2_backup" -Recurse
```

---

## ✅ QUICK CHECKLIST

### Before First Run
- [ ] `python --version` (3.8+)
- [ ] `tesseract --version` (available)
- [ ] Virtual env created: `.\.venv\Scripts\Activate.ps1`
- [ ] Dependencies installed: `pip install -r requirements.txt`

### Before Using App
- [ ] Models trained: `python src/train.py` completed
- [ ] `results.json` exists
- [ ] `models/` folder has `.joblib` files

### Common Sequence
```powershell
# 1. Setup
cd "C:\Users\abuib\OneDrive\Desktop\pt2"
.\.venv\Scripts\Activate.ps1

# 2. Train
cd src
python train.py

# 3. Use GUI
python gui.py

# Or use web
python web_app.py
# Then visit: http://localhost:5000
```

---

## 📖 DOCUMENTATION FILES

Read these for more info:
- **README.md** - Full overview
- **SETUP_GUIDE.md** - Detailed setup
- **QUICK_START.md** - Quick reference
- **PROJECT_SUMMARY.md** - Project overview

---

## 🎯 One-Liner Quick Starts

### Setup & Train
```powershell
cd "C:\Users\abuib\OneDrive\Desktop\pt2"; python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt; cd src; python train.py
```

### Just Run GUI
```powershell
cd "C:\Users\abuib\OneDrive\Desktop\pt2"; .\.venv\Scripts\Activate.ps1; cd src; python gui.py
```

### Just Run Web
```powershell
cd "C:\Users\abuib\OneDrive\Desktop\pt2"; .\.venv\Scripts\Activate.ps1; cd src; python web_app.py
```

### Run Tests
```powershell
cd "C:\Users\abuib\OneDrive\Desktop\pt2"; .\.venv\Scripts\Activate.ps1; python tests/test_pipeline.py
```

---

**Happy using! 🎉**

Copy-paste any command above and you're good to go!
