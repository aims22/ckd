#!/usr/bin/env python3
"""
Debug script to test and improve OCR extraction from blood test reports.
Tests OCR output and validates extraction patterns.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from ocr import extract_text_from_image, extract_blood_values
import json

def test_ocr_extraction():
    """Test OCR extraction with a real blood report image."""
    
    # Look for test images in uploads folder
    uploads_folder = os.path.join(os.path.dirname(__file__), 'src', 'uploads')
    if not os.path.exists(uploads_folder):
        print("❌ Uploads folder not found")
        return
    
    images = [f for f in os.listdir(uploads_folder) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    
    if not images:
        print("❌ No images found in uploads folder")
        print(f"   Path: {uploads_folder}")
        return
    
    print(f"✅ Found {len(images)} image(s) to test\n")
    
    for image_file in images:
        image_path = os.path.join(uploads_folder, image_file)
        print(f"📷 Testing: {image_file}")
        print(f"   Path: {image_path}")
        print("-" * 70)
        
        # Step 1: Extract raw text via OCR
        print("\n1️⃣  STEP 1: Extract Raw Text (via pytesseract/Tesseract)")
        print("-" * 70)
        text = extract_text_from_image(image_path)
        
        if not text:
            print("❌ NO TEXT EXTRACTED - OCR Failed or Tesseract not installed")
            print("   Solution: Install pytesseract and Tesseract-OCR")
            print("   pip install pytesseract")
            print("   Download: https://github.com/UB-Mannheim/tesseract/wiki")
            continue
        
        print(f"✅ Extracted {len(text)} characters")
        print("\n📝 Raw Text Output:")
        print("-" * 70)
        print(text[:500] + ("..." if len(text) > 500 else ""))
        
        # Step 2: Extract blood values
        print("\n2️⃣  STEP 2: Extract Blood Values (Pattern Matching)")
        print("-" * 70)
        blood_values = extract_blood_values(image_path)
        
        if not blood_values:
            print("❌ NO VALUES EXTRACTED")
            print("\n⚠️  Debugging Info:")
            print(f"   - Text length: {len(text)} chars")
            print(f"   - Contains 'creatinine': {'creatinine' in text.lower()}")
            print(f"   - Contains 'urea': {'urea' in text.lower()}")
            print(f"   - Contains 'potassium': {'potassium' in text.lower()}")
            print(f"   - Contains 'glucose': {'glucose' in text.lower()}")
            print(f"   - Contains 'blood pressure': {'blood pressure' in text.lower()}")
        else:
            print(f"✅ Extracted {len(blood_values)} values")
            print("\n📊 Extracted Blood Values:")
            for key, value in sorted(blood_values.items()):
                print(f"   • {key:20s}: {value:10.2f}")
        
        print("\n" + "=" * 70 + "\n")

if __name__ == "__main__":
    test_ocr_extraction()
