"""
Test script to verify OCR extraction on blood report images
"""

import sys
from pathlib import Path
import json

# Add parent directory to path to import OCR module
sys.path.insert(0, str(Path(__file__).parent / "src"))

from ocr import extract_text_from_image, extract_blood_values

def test_ocr_extraction(image_path):
    """Test OCR extraction on a specific image."""
    
    print("=" * 70)
    print(f"🔍 Testing OCR Extraction on: {image_path}")
    print("=" * 70)
    
    if not Path(image_path).exists():
        print(f"❌ Image not found: {image_path}")
        return
    
    # Step 1: Extract raw text
    print("\n📝 Step 1: Extracting raw text from image...")
    print("-" * 70)
    raw_text = extract_text_from_image(image_path)
    
    if raw_text:
        print(f"✅ Raw text extracted ({len(raw_text)} characters)")
        print("\n📄 RAW TEXT PREVIEW:")
        print("-" * 70)
        # Print first 500 characters of extracted text
        print(raw_text[:1000])
        if len(raw_text) > 1000:
            print(f"\n... ({len(raw_text) - 1000} more characters)")
    else:
        print("❌ No text extracted from image!")
        return
    
    # Step 2: Extract blood values
    print("\n\n📊 Step 2: Extracting blood parameter values...")
    print("-" * 70)
    blood_values = extract_blood_values(image_path)
    
    if blood_values:
        print(f"✅ Extracted {len(blood_values)} parameters")
        print("\n🩸 EXTRACTED BLOOD VALUES:")
        print("-" * 70)
        
        # Group by category
        categories = {
            "Kidney Function": ["creatinine", "urea"],
            "Blood Cells": ["hemoglobin", "rbc", "wbc"],
            "Electrolytes": ["sodium", "potassium", "chloride", "calcium"],
            "Others": ["glucose", "albumin", "age", "bp"],
        }
        
        printed = set()
        for category, params in categories.items():
            category_vals = {k: v for k, v in blood_values.items() if k in params}
            if category_vals:
                print(f"\n{category}:")
                for param, value in category_vals.items():
                    print(f"  • {param:20s}: {value:10.2f}")
                    printed.add(param)
        
        # Print any remaining values
        remaining = {k: v for k, v in blood_values.items() if k not in printed}
        if remaining:
            print(f"\nOther Values:")
            for param, value in remaining.items():
                print(f"  • {param:20s}: {value:10.2f}")
    else:
        print("⚠️ No blood values extracted!")
        print("\nPossible reasons:")
        print("  1. OCR didn't recognize text (blurry/low quality image)")
        print("  2. Parameter names don't match expected patterns")
        print("  3. Values are in unexpected format")
    
    # Step 3: Summary
    print("\n\n📈 SUMMARY:")
    print("=" * 70)
    print(f"Image: {image_path}")
    print(f"Raw text length: {len(raw_text)} characters")
    print(f"Parameters extracted: {len(blood_values)}")
    
    if blood_values:
        print(f"Ready for CKD prediction: ✅ YES")
        print("\nNext steps:")
        print("  1. Upload image to web app: http://localhost:5000/predict")
        print("  2. Click 'Extract OCR' to get these values")
        print("  3. Click 'Predict' to get CKD prediction")
    else:
        print(f"Ready for CKD prediction: ⚠️ Limited")
        print("\nTroubleshooting:")
        print("  • Try a clearer, higher resolution image")
        print("  • Ensure blood parameters are clearly visible")
        print("  • Check that text is horizontal (not rotated)")
    
    print("=" * 70)

if __name__ == "__main__":
    # Test with uploaded image
    test_image = Path(__file__).parent / "uploads" / "test_blood_report.jpg"
    
    if len(sys.argv) > 1:
        test_image = Path(sys.argv[1])
    
    test_ocr_extraction(str(test_image))
