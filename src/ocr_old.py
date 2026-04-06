import re
from pathlib import Path
import cv2
import numpy as np

# Try to import pytesseract; if not available, provide fallback
try:
    import pytesseract
    PYTESSERACT_AVAILABLE = True
except ImportError:
    PYTESSERACT_AVAILABLE = False
    print("⚠️  Warning: pytesseract not installed. OCR extraction may not work.")
    print("   Install: pip install pytesseract")


def extract_text_from_image(image_path: str) -> str:
    """Extract text from blood report image using OCR.
    
    Attempts to use Pytesseract/Tesseract if available,
    otherwise returns empty string with warning.
    """
    if not PYTESSERACT_AVAILABLE:
        print("❌ Pytesseract not available - OCR extraction not possible")
        return ""
    
    try:
        if isinstance(image_path, str):
            image = cv2.imread(image_path)
        else:
            # Handle file-like objects from Flask uploads
            nparr = np.frombuffer(image_path.read(), np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            print(f"❌ Failed to read image: {image_path}")
            return ""
        
        # Preprocess image for better OCR
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        # Apply thresholding
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
        # Denoise
        denoised = cv2.fastNlMeansDenoising(thresh)
        
        # Extract text
        text = pytesseract.image_to_string(denoised)
        
        if not text or len(text.strip()) < 10:
            print(f"⚠️  Warning: OCR extracted very little text ({len(text)} chars)")
        
        return text
    except FileNotFoundError:
        print("❌ Tesseract OCR not installed. Install from: https://github.com/UB-Mannheim/tesseract/wiki")
        return ""
    except Exception as e:
        print(f"❌ OCR Error: {e}")
        return ""


def extract_blood_values(image_path: str) -> dict:
    """
    Extract numeric blood values from report image.
    Handles various report formats (table-based, list-based, etc.)
    """
    text = extract_text_from_image(image_path)
    
    # Comprehensive mapping of lab parameters to standard names
    # Maps various lab terminology to CKD model feature names
    parameter_mappings = {
        # Age
        "age": ["age", "patient age", "age/gender"],
        
        # Blood Pressure
        "bp": ["blood pressure", "bp", "systolic"],
        
        # Glucose
        "glucose": ["glucose", "blood glucose", "bgr", "fasting glucose", "random glucose", "sugar"],
        
        # Kidney Function
        "creatinine": ["creatinine", "serum creatinine", "sc"],
        "urea": ["urea", "blood urea", "bun", "bu", "urea nitrogen"],
        
        # Blood Cells
        "hemoglobin": ["hemoglobin", "hemo", "hgb", "hb", "hct"],
        "rbc": ["rbc", "red blood cell"],
        "wbc": ["wbc", "white blood cell", "leucocyte"],
        
        # Electrolytes
        "sodium": ["sodium", "sod", "na"],
        "potassium": ["potassium", "pot", "k"],
        "chloride": ["chloride", "cl", "chloride"],
        
        # Proteins & Other
        "albumin": ["albumin", "al"],
        "calcium": ["calcium", "ca"],
        "phosphorus": ["phosphorus", "phos"],
        "co2": ["co2", "bicarbonate", "hco3"],
    }
    
    values = {}
    text_lower = text.lower()
    lines = text_lower.split('\n')
    
    # Strategy 1: Line-by-line parsing
    for line in lines:
        line = line.strip()
        if not line or len(line) < 3:
            continue
        
        # Look for parameter name followed by numeric value
        for standard_name, param_aliases in parameter_mappings.items():
            for alias in param_aliases:
                # Pattern 1: "Parameter: value" or "Parameter: value unit"
                pattern1 = rf"\b{re.escape(alias)}\s*[:.\s]+(\d+\.?\d*)"
                match = re.search(pattern1, line)
                if match:
                    try:
                        val = float(match.group(1))
                        if standard_name not in values or val > 0:
                            values[standard_name] = val
                    except (ValueError, IndexError):
                        pass
                
                # Pattern 2: "Parameter value" (space-separated)
                if len(line.split()) >= 2:
                    words = line.split()
                    for i, word in enumerate(words):
                        if alias in word.lower() and i + 1 < len(words):
                            try:
                                val = float(words[i + 1].replace(',', '').strip())
                                if standard_name not in values or val > 0:
                                    values[standard_name] = val
                            except (ValueError, IndexError):
                                pass
    
    # Strategy 2: Table column parsing (for structured reports)
    # Look for "RESULT" columns or values in typical patterns
    result_patterns = [
        r"RESULT\s+([\d\s.,]+)(?:\s+REF|%|g|mg|ml|dl|mmol)",
        r"Result\s+([\d.]+)",
        r":\s+(\d+\.?\d*)\s*(?:g/dL|mg/dL|mEq/L|%|/cumm)",
    ]
    
    for pattern in result_patterns:
        for match in re.finditer(pattern, text):
            try:
                val = float(match.group(1).replace(',', '').strip())
                if val > 0:
                    # Extract context to identify parameter
                    start_pos = max(0, match.start() - 100)
                    context = text[start_pos:match.start()].lower()
                    
                    for standard_name, param_aliases in parameter_mappings.items():
                        for alias in param_aliases:
                            if alias in context:
                                if standard_name not in values:
                                    values[standard_name] = val
                                break
            except (ValueError, IndexError):
                pass
    
    # Strategy 3: Fallback regex patterns for specific formats
    fallback_patterns = {
        "hemoglobin": [
            r"hemoglobin\s+(\d+\.?\d*)",
            r"hb\s+(\d+\.?\d*)",
            r"hgb\s+(\d+\.?\d*)",
        ],
        "creatinine": [
            r"creatinine\s+(\d+\.?\d*)",
            r"sc\s+(\d+\.?\d*)",
        ],
        "glucose": [
            r"glucose\s+(\d+\.?\d*)",
            r"bgr\s+(\d+\.?\d*)",
            r"sugar\s+(\d+\.?\d*)",
        ],
        "sodium": [
            r"sodium\s+(\d+\.?\d*)",
            r"sod\s+(\d+\.?\d*)",
        ],
        "potassium": [
            r"potassium\s+(\d+\.?\d*)",
            r"pot\s+(\d+\.?\d*)",
        ],
        "age": [
            r"age.*?(\d{1,3})(?:\s+years?)?",
            r"(\d{1,3})\s+years?(?:\s+old)?",
        ],
    }
    
    for param_name, patterns in fallback_patterns.items():
        if param_name not in values:
            for pattern in patterns:
                match = re.search(pattern, text_lower)
                if match:
                    try:
                        val = float(match.group(1))
                        if 0 < val < 300:  # Reasonable range filter
                            values[param_name] = val
                            break
                    except (ValueError, IndexError):
                        pass
    
    return values


def prepare_prediction_input(blood_values: dict, feature_names: list) -> np.ndarray:
    """
    Prepare extracted blood values for model prediction.
    Returns a feature vector aligned with model's expected features.
    """
    # Map OCR extracted values to feature names
    feature_mapping = {
        "age": "age",
        "bp_systolic": "bp",
        "glucose": "glucose",
        "albumin": "albumin",
        "creatinine": "creatinine",
        "hemoglobin": "hemoglobin",
        "potassium": "potassium",
        "sodium": "sodium",
        "chloride": "chloride",
        "bun": "bun",
        "urea": "urea",
    }
    
    # Create feature vector
    feature_vector = np.zeros(len(feature_names))
    
    for ocr_key, feature_name in feature_mapping.items():
        if ocr_key in blood_values and feature_name in feature_names:
            idx = feature_names.index(feature_name)
            feature_vector[idx] = blood_values[ocr_key]
    
    return feature_vector.reshape(1, -1)
