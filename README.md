# CKD Predictor — Web & Desktop Application

A comprehensive Chronic Kidney Disease (CKD) predictor system using machine learning with OCR capability to read blood test reports. Features include a Flask web app, desktop Tkinter GUI, and model training pipeline using the UCI CKD dataset.

## Features

- **Three ML Algorithms**: RandomForest, XGBoost, LogisticRegression
- **Feature Selection**: SelectKBest to identify top predictive features
- **OCR Integration**: Pytesseract to extract text from blood test report images
- **Web Application**: Flask-based web interface with file upload and predictions
- **Desktop App**: Enhanced Tkinter GUI with OCR and model inference
- **Real Dataset**: UCI Chronic Kidney Disease dataset (400+ samples)
- **Model Comparison**: Accuracy comparison between full and reduced feature sets

## Project Structure

```
pt2/
├── src/
│   ├── __init__.py
│   ├── train.py              # Training pipeline with UCI dataset
│   ├── utils.py              # Data loading, preprocessing, helpers
│   ├── ocr.py                # OCR extraction from blood reports
│   ├── gui.py                # Tkinter desktop application
│   ├── web_app.py            # Flask web application
│   └── predictor.py          # Model inference and predictions
├── tests/
│   ├── test_pipeline.py      # Unit tests for training
│   └── test_ocr.py           # Unit tests for OCR
├── models/                   # Trained models (saved during training)
├── uploads/                  # Temporary upload folder for web app
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## Installation

### Prerequisites

- Python 3.8+
- Tesseract OCR installed (see below)

### Tesseract OCR Setup

**Windows:**
1. Download installer from: https://github.com/UB-Mannheim/tesseract/wiki
2. Install to `C:\Program Files\Tesseract-OCR`
3. Python will auto-detect; if not, add to code:
   ```python
   import pytesseract
   pytesseract.pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

**macOS:**
```bash
brew install tesseract
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install tesseract-ocr
```

### Python Setup

```powershell
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.\.venv\Scripts\Activate.ps1

# Install dependencies
python -m pip install -r requirements.txt
```

## Usage

### 1. Train Model with UCI CKD Dataset

```powershell
python src/train.py --k 5 --out .
```

This will:
- Fetch the UCI CKD dataset (id=336)
- Train three algorithms
- Select the best by accuracy
- Perform feature selection (top 5 features)
- Retrain on full and reduced features
- Save models and results to `results.json`

### 2. Run Desktop Application

```powershell
python src/gui.py
```

Features:
- View training results and accuracy comparison
- Upload blood test report images
- OCR extraction of blood values
- Real-time CKD prediction
- Comparison of predictions using different feature sets

### 3. Run Web Application

```powershell
python src/web_app.py
```

Then open your browser to `http://localhost:5000`

Features:
- Web interface at `/`
- Upload blood report: `/predict`
- Training info: `/results`
- API endpoint: `/api/predict`

### 4. Run Tests

```powershell
python -m pytest tests/ -v
```

## Dataset Information

The UCI Chronic Kidney Disease dataset includes:

- **400 samples** from CKD patients and healthy controls
- **24 attributes** including:
  - Patient age, blood pressure
  - Blood glucose, albumin, hemoglobin
  - Serum creatinine, blood urea nitrogen
  - And more clinical lab values
- **Binary target**: CKD (1) or healthy (0)

Source: https://archive.ics.uci.edu/ml/datasets/Chronic_Kidney_Disease

## Model Performance Example

| Algorithm | Accuracy | F1 Score | ROC-AUC |
|-----------|----------|----------|---------|
| RandomForest | 0.98 | 0.97 | 0.99 |
| XGBoost | 0.97 | 0.96 | 0.98 |
| LogisticRegression | 0.94 | 0.92 | 0.95 |

**Best Algorithm**: RandomForest

| Feature Set | Accuracy | Improvement |
|-------------|----------|-------------|
| Full (24 features) | 0.98 | - |
| Reduced (5 features) | 0.96 | -0.02 |

## OCR Blood Report Extraction

The OCR module extracts numeric values and labels from blood test images:

```python
from src.ocr import extract_blood_values

image_path = "blood_report.jpg"
values = extract_blood_values(image_path)
# Returns: {"glucose": 120, "creatinine": 1.2, ...}
```

Supported extractions:
- Glucose, Creatinine, Urea
- Hemoglobin, Albumin, Potassium
- Sodium, Chloride, CO2
- And more...

## Web App API

### POST /api/predict

Send OCR extracted values or manually enter blood values:

```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "age": 45,
    "bp": 120,
    "glucose": 110,
    "albumin": 4.5,
    "creatinine": 1.1,
    "hemoglobin": 13.5
  }'
```

Response:
```json
{
  "prediction": 0,
  "confidence": 0.95,
  "risk": "Low",
  "model": "RandomForest"
}
```

## Troubleshooting

**Tesseract not found:**
```python
# Set path manually before import
import pytesseract
pytesseract.pytesseract.pytesseract_cmd = r'<path-to-tesseract.exe>'
```

**UCI dataset fetch fails:**
- Check internet connection
- Verify `ucimlrepo` is installed: `pip install ucimlrepo`

**Models not found:**
- Run training first: `python src/train.py`

## License

MIT (Educational)

## References

- CKD Dataset: https://archive.ics.uci.edu/ml/datasets/Chronic_Kidney_Disease
- Pytesseract: https://github.com/madmaze/pytesseract
- UCI ML Repo API: https://github.com/uci-ml-repo/ucimlrepo
