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

try:
    pytesseract.image_to_string(np.zeros((1, 1, 3), dtype=np.uint8))
    TESSERACT_INSTALLED = True
except:
    TESSERACT_INSTALLED = False


def extract_text_from_image(image_path: str) -> str:
    """Extract text from blood report image using OCR.
    
    Attempts to use Pytesseract/Tesseract if available.
    Returns empty string if not available with clear error message.
    """
    if not PYTESSERACT_AVAILABLE or not TESSERACT_INSTALLED:
        print("\n" + "="*70)
        print("❌ TESSERACT OCR NOT AVAILABLE")
        print("="*70)
        print("Tesseract-OCR binary is not installed on this system.")
        print("\n📦 To install Tesseract:")
        print("   Windows: https://github.com/UB-Mannheim/tesseract/wiki")
        print("   Linux:   sudo apt-get install tesseract-ocr")
        print("   macOS:   brew install tesseract")
        print("\n✅ ALTERNATIVE: Use the 'Manual Input' tab instead")
        print("   No Tesseract needed - enter values directly!")
        print("="*70 + "\n")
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
        
        print(f"📷 Image loaded: {image.shape}")
        
        # Preprocess image for better OCR
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        # Apply thresholding
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
        # Denoise
        denoised = cv2.fastNlMeansDenoising(thresh)
        
        # Extract text
        print("🔄 Running Tesseract OCR...")
        text = pytesseract.image_to_string(denoised)
        
        if not text or len(text.strip()) < 10:
            print(f"⚠️  OCR extracted very little text ({len(text.strip())} chars)")
            return ""
        else:
            print(f"✅ OCR extracted {len(text)} characters")
        
        return text
        
    except FileNotFoundError:
        print("❌ Tesseract-OCR not found in PATH")
        print("   Please install from: https://github.com/UB-Mannheim/tesseract/wiki")
        return ""
    except Exception as e:
        print(f"❌ OCR Error: {e}")
        print("   Try using the Manual Input tab instead")
        return ""


def extract_blood_values(image_path: str) -> dict:
    """
    Extract numeric blood values from report image.
    Falls back gracefully if Tesseract not available.
    """
    print("\n" + "="*70)
    print("🔍 ATTEMPTING OCR EXTRACTION")
    print("="*70)
    
    # Try OCR extraction
    text = extract_text_from_image(image_path)
    
    if not text or len(text.strip()) < 10:
        print("\n⚠️  OCR extraction failed or returned no text")
        print("\n💡 RECOMMENDED ACTION:")
        print("   Use the 'Manual Input' tab instead")
        print("   • Faster and more reliable")
        print("   • No dependencies needed")
        print("   • Full control over values")
        print("="*70 + "\n")
        return {}
    
    print("\n🔄 Parsing extracted text...")
    
    # FEATURE NAME MAPPING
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
    
    extracted_count = 0
    
    # ===== STRATEGY 1: Line-by-line parsing =====
    for line_num, line in enumerate(lines):
        line = line.strip()
        if not line or len(line) < 2:
            continue
        
        line_clean = re.sub(r'^[\s\|•\-]*', '', line)
        line_clean = re.sub(r'[\s\|]*$', '', line_clean)
        
        for std_name, aliases in parameter_mappings.items():
            if std_name in values:
                continue
            
            for alias in aliases:
                pattern1 = rf'\b{re.escape(alias)}\s*[:=]\s*(\d+\.?\d*)'
                match = re.search(pattern1, line_clean, re.IGNORECASE)
                if match:
                    try:
                        val = float(match.group(1))
                        if 0 < val < 1000:
                            values[std_name] = val
                            extracted_count += 1
                            print(f"   ✅ {std_name:15s} = {val:8.2f}")
                            break
                    except (ValueError, IndexError):
                        pass
                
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
    
    # ===== STRATEGY 2: Aggressive pattern matching =====
    aggressive_patterns = {
        "bu": [r'b\.?\s*u\.?.*?(\d+\.?\d*)', r'urea.*?(\d+\.?\d*)'],
        "sc": [r's\.?\s*c\.?.*?(\d+\.?\d*)', r'creatinine.*?(\d+\.?\d*)'],
        "bgr": [r'glucose.*?(\d+\.?\d*)', r'blood.*?glucose.*?(\d+\.?\d*)'],
        "pot": [r'potassium.*?(\d+\.?\d*)', r'pot.*?(\d+\.?\d*)'],
    }
    
    for param_name, patterns in aggressive_patterns.items():
        if param_name not in values:
            for pattern in patterns:
                match = re.search(pattern, text_lower, re.IGNORECASE)
                if match:
                    try:
                        val = float(match.group(1))
                        if 0 < val < 1000:
                            values[param_name] = val
                            extracted_count += 1
                            print(f"   ✅ {param_name:15s} = {val:8.2f} (pattern)")
                            break
                    except (ValueError, IndexError):
                        pass
    
    print(f"\n📊 Extracted {extracted_count} value(s)")
    
    if extracted_count == 0:
        print("\n⚠️  Could not extract any values from OCR output")
        print("   Possible causes:")
        print("   • Lab report format not recognized")
        print("   • Image quality too poor")
        print("   • Text regions not legible")
        print("\n💡 Solution: Use Manual Input tab")
    elif extracted_count < 5:
        print(f"\n⚠️  Only {extracted_count} value(s) extracted (minimum recommended: 5)")
        print("   For complete prediction, use Manual Input tab")
    
    print("="*70 + "\n")
    return values


def prepare_prediction_input(blood_values: dict, feature_names: list) -> np.ndarray:
    """Prepare extracted blood values for model prediction."""
    feature_mapping = {
        "age": "age",
        "bp_systolic": "bp",
        "sg": "sg",
        "al": "al",
        "su": "su",
        "rbc": "rbc",
        "pc": "pc",
        "pcc": "pcc",
        "ba": "ba",
        "bgr": "bgr",
        "bu": "bu",
        "sc": "sc",
        "sod": "sod",
        "pot": "pot",
        "hemo": "hemo",
    }
    
    X = np.zeros(len(feature_names))
    
    for ocr_key, value in blood_values.items():
        if ocr_key in feature_mapping:
            model_key = feature_mapping[ocr_key]
            if model_key in feature_names:
                idx = feature_names.index(model_key)
                X[idx] = value
    
    return X
