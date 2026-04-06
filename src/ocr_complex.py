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
    print("⚠️  Warning: pytesseract not installed. OCR extraction may be limited.")
    print("   Install: pip install pytesseract")
    print("   Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")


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
        else:
            print(f"✅ OCR extracted {len(text)} characters of text")
        
        return text
    except FileNotFoundError:
        print("❌ Tesseract OCR not installed.")
        print("   Download: https://github.com/UB-Mannheim/tesseract/wiki")
        return ""
    except Exception as e:
        print(f"❌ OCR Error: {e}")
        return ""


def extract_blood_values(image_path: str) -> dict:
    """
    Extract numeric blood values from report image.
    Handles various report formats (table-based, list-based, etc.)
    Specifically optimized for Labsmart, Pathlab, and common lab report formats.
    """
    text = extract_text_from_image(image_path)
    
    if not text or len(text.strip()) < 10:
        print("⚠️  No text extracted - OCR may have failed")
        return {}
    
    # FEATURE NAME MAPPING: Map various lab parameter names to standard feature names
    # Used by the CKD prediction model
    parameter_mappings = {
        "age": ["age", "yrs", "years old"],
        "bp_systolic": ["bp", "blood pressure", "systolic"],
        "sg": ["specific gravity", "sg"],
        "al": ["albumin", "al"],
        "su": ["sugar", "su"],
        "rbc": ["red blood cells", "rbc"],
        "pc": ["pus cell", "pc"],
        "pcc": ["pus cell clumps", "pcc"],
        "ba": ["bacteria", "ba"],
        "bgr": ["blood glucose", "glucose", "bgr", "random glucose"],
        "bu": ["blood urea", "urea", "bun", "bu", "urea nitrogen"],
        "sc": ["serum creatinine", "creatinine", "sc"],
        "sod": ["sodium", "sod", "na"],
        "pot": ["potassium", "pot", "k", "k+"],
        "hemo": ["hemoglobin", "hemo", "hgb"],
        "pcv": ["packed cell volume", "pcv"],
        "wc": ["white blood cells", "wbc", "wc"],
        "rc": ["red blood cell count", "rc"],
    }
    
    values = {}
    text_lower = text.lower()
    lines = text_lower.split('\n')
    
    print(f"\n🔍 Extracting blood values from {len(lines)} lines...")
    extracted_count = 0
    
    # ===== STRATEGY 1: Line-by-line parsing =====
    for line_num, line in enumerate(lines):
        line = line.strip()
        if not line or len(line) < 2:
            continue
        
        # Remove common prefixes/suffixes
        line_clean = re.sub(r'^[\s\|•\-]*', '', line)
        line_clean = re.sub(r'[\s\|]*$', '', line_clean)
        
        # Look for each parameter
        for std_name, aliases in parameter_mappings.items():
            if std_name in values:
                continue  # Already found this parameter
            
            for alias in aliases:
                # Pattern 1: "ParamName : VALUE" or "ParamName = VALUE"
                pattern1 = rf'\b{re.escape(alias)}\s*[:=]\s*(\d+\.?\d*)'
                match = re.search(pattern1, line_clean, re.IGNORECASE)
                if match:
                    try:
                        val = float(match.group(1))
                        if 0 < val < 1000:
                            values[std_name] = val
                            extracted_count += 1
                            print(f"   ✅ {std_name:15s} = {val:8.2f} (from: {alias})")
                            break
                    except (ValueError, IndexError):
                        pass
                
                # Pattern 2: "ParamName    VALUE" (multiple spaces)
                pattern2 = rf'\b{re.escape(alias)}\s{{2,}}(\d+\.?\d*)'
                match = re.search(pattern2, line_clean, re.IGNORECASE)
                if match and std_name not in values:
                    try:
                        val = float(match.group(1))
                        if 0 < val < 1000:
                            values[std_name] = val
                            extracted_count += 1
                            break
                    except (ValueError, IndexError):
                        pass
            
            if std_name in values:
                break
    
    # ===== STRATEGY 2: Aggressive pattern matching for specific parameters =====
    print("\n🔍 Using aggressive pattern matching for key parameters...")
    
    aggressive_patterns = {
        "bu": [
            r'b\.?\s*u\.?.*?(\d+\.?\d*)',
            r'urea.*?(\d+\.?\d*)',
            r'blood\s+urea.*?(\d+\.?\d*)',
        ],
        "sc": [
            r's\.?\s*c\.?.*?(\d+\.?\d*)',
            r'creatinine.*?(\d+\.?\d*)',
            r'serum.*?creatinine.*?(\d+\.?\d*)',
        ],
        "bgr": [
            r'glucose.*?(\d+\.?\d*)',
            r'blood.*?glucose.*?(\d+\.?\d*)',
            r'b\.?\s*g\.?\s*r\.?.*?(\d+\.?\d*)',
        ],
        "pot": [
            r'potassium.*?(\d+\.?\d*)',
            r'pot.*?(\d+\.?\d*)',
            r'k\+.*?(\d+\.?\d*)',
        ],
        "sod": [
            r'sodium.*?(\d+\.?\d*)',
            r'sod.*?(\d+\.?\d*)',
        ],
        "hemo": [
            r'hemoglobin.*?(\d+\.?\d*)',
            r'hemo.*?(\d+\.?\d*)',
        ],
    }
    
    for param_name, patterns in aggressive_patterns.items():
        if param_name in values:
            continue  # Already extracted
        
        for pattern in patterns:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                try:
                    val = float(match.group(1))
                    if 0 < val < 1000:
                        values[param_name] = val
                        extracted_count += 1
                        print(f"   ✅ {param_name:15s} = {val:8.2f} (pattern match)")
                        break
                except (ValueError, IndexError):
                    pass
            
            if param_name in values:
                break
    
    # ===== STRATEGY 3: Context-based extraction =====
    # Look for numbers that appear near known keywords and extract them
    print("\n🔍 Using context-based extraction...")
    
    context_patterns = {
        "bu": r'(?:blood\s+)?urea|bun(?:\s+[-/\|]|\s+.*?[-/\|]|\s+)(\d+\.?\d*)',
        "sc": r'creatinine(?:\s+[-/\|]|\s+.*?[-/\|]|\s+)(\d+\.?\d*)',
        "bgr": r'glucose(?:\s+[-/\|]|\s+.*?[-/\|]|\s+)(\d+\.?\d*)',
        "pot": r'potassium(?:\s+[-/\|]|\s+.*?[-/\|]|\s+)(\d+\.?\d*)',
    }
    
    for param, pattern in context_patterns.items():
        if param not in values:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    val = float(match.group(1))
                    if 0 < val < 1000:
                        values[param] = val
                        extracted_count += 1
                except (ValueError, IndexError):
                    pass
    
    print(f"\n✅ Total values extracted: {extracted_count}")
    if extracted_count == 0:
        print("\n⚠️  EXTRACTION FAILED - Possible causes:")
        print("   1. Tesseract OCR not installed or not in PATH")
        print("   2. Image quality too poor for OCR")
        print("   3. Lab report format not recognized")
        print("\n💡 SOLUTION: Use Manual Input tab instead of OCR")
    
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
    }
    
    # Create feature vector
    X = np.zeros(len(feature_names))
    
    for ocr_key, value in blood_values.items():
        if ocr_key in feature_mapping:
            model_key = feature_mapping[ocr_key]
            if model_key in feature_names:
                idx = feature_names.index(model_key)
                X[idx] = value
    
    return X
