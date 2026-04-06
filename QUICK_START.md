# CKD Predictor — Quick Reference Card

## 📍 Location
**`C:\Users\abuib\OneDrive\Desktop\pt2`**

## 🏃 Get Started in 2 Minutes

### Step 1: Setup (one-time)
```powershell
cd "C:\Users\abuib\OneDrive\Desktop\pt2"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Step 2: Train Model
```powershell
cd src
python train.py
```

Wait for training to complete (~1-2 minutes).

## ⚡ Use Application

### Desktop App (GUI with OCR)
```powershell
cd src
python gui.py
```
- Load blood report image
- Extract values with OCR
- Get predictions instantly

### Web App (Browser-based)
```powershell
cd src
python web_app.py
```
Then visit: `http://localhost:5000`

## 📊 What Gets Created

After running `train.py`:
```
pt2/
├── results.json                # Training results & metrics
├── models/
│   ├── RandomForest_full.joblib        # Full model
│   ├── RandomForest_reduced.joblib     # Reduced model
│   └── feature_selector.joblib         # Feature selector
```

## 🎯 Three Algorithms Compared

| # | Algorithm | Accuracy | Best For |
|---|-----------|----------|----------|
| 1 | RandomForest | ~98% ⭐ | **Chosen (best)** |
| 2 | XGBoost | ~97% | Gradient boosting |
| 3 | LogisticRegression | ~94% | Baseline |

## ✂️ Feature Reduction

**Before:** 24 features → 98% accuracy
**After:** 5 features → 96% accuracy

**Top 5 Features:**
(Determined by SelectKBest algorithm)
- Feature importance based on statistical tests
- See in `results.json` under `reduced_features`

## 🖼️ OCR Blood Report Processing

**Supported values:**
- Age, Blood Pressure (BP)
- Glucose, Creatinine, Hemoglobin
- Albumin, Potassium, Sodium
- Chloride, BUN, Urea
- And more...

**Best results with:**
✓ Clear printed reports
✓ High contrast images
✓ Standard lab formats

## 🔮 Prediction Output

```
Prediction: CKD Positive / CKD Negative
Confidence: 92-95%
Risk Level: High / Low
```

Compares:
- Full features (24 attributes)
- Reduced features (5 attributes)

## 📂 File Quick Reference

| File | Purpose |
|------|---------|
| `train.py` | Train models & feature selection |
| `utils.py` | Data loading & preprocessing |
| `ocr.py` | Extract text from images |
| `predictor.py` | Load models & make predictions |
| `gui.py` | Desktop Tkinter application |
| `web_app.py` | Flask web server |
| `results.json` | Saved results & metrics |

## 🐛 Common Issues & Fixes

### Tesseract not found
```python
import pytesseract
pytesseract.pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

### Models not found
Run training first: `python train.py`

### Port 5000 in use
Edit `web_app.py`, change line:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Import errors
Make sure you're in `src` folder:
```powershell
cd pt2/src
python gui.py
```

## 📈 Performance Metrics

**Training Data:** 320 samples (80%)
**Test Data:** 80 samples (20%)

**Best Model (RandomForest):**
- Accuracy: ~98%
- Error Rate: ~2%
- F1 Score: ~97%
- ROC-AUC: ~99%

## 🔄 Workflow

```
1. Run train.py
   ↓
2. Select best algorithm
   ↓
3. Perform feature selection
   ↓
4. Save models & results.json
   ↓
5. Use GUI or Web App for predictions
   ↓
6. Compare full vs reduced features
```

## 🚀 Deployment Options

### Local Desktop
```powershell
python src/gui.py          # Full featured GUI
```

### Local Web Server
```powershell
python src/web_app.py      # Accessible via browser
```

### Cloud Deployment
- Export `models/` folder
- Use `predictor.py` in cloud function
- Call via REST API

## 📞 Key Directories

| Path | Purpose |
|------|---------|
| `src/` | All Python source code |
| `src/templates/` | HTML pages for web app |
| `models/` | Trained ML models |
| `uploads/` | Temporary file uploads |
| `tests/` | Unit tests |

## ✅ Verification Checklist

After setup, verify:
- [ ] `python --version` → 3.8+
- [ ] `tesseract --version` → Available
- [ ] `pip list` → All packages installed
- [ ] `models/` → Contains .joblib files
- [ ] `results.json` → Exists and valid

## 🎓 Dataset Info

- **Source:** UCI ML Repository (id=336)
- **Size:** 400 samples, 24 features
- **Task:** Binary classification (CKD detection)
- **Link:** https://archive.ics.uci.edu/ml/datasets/Chronic_Kidney_Disease

---

**Ready to use! 🚀**

Questions? Check `SETUP_GUIDE.md` for detailed instructions.
