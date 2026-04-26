import urllib.request
from pathlib import Path
import sys

def download_test_image():
    """Download blood test report image from online resource for testing."""
    
    # Create uploads folder if it doesn't exist
    uploads_dir = Path(__file__).parent / "uploads"
    uploads_dir.mkdir(exist_ok=True)
    
    # List of public blood test report images to try
    urls = [
        # Wikimedia Commons - Blood test samples
        "https://upload.wikimedia.org/wikipedia/commons/thumb/e/eb/Sample_blood_report.png/1200px-Sample_blood_report.png",
        # Alternative sources with realistic blood reports
        "https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?w=800",  # Lab work
        "https://images.unsplash.com/photo-1530836369250-ef72a3f26da8?w=800",  # Medical report
    ]
    
    print("🔍 Downloading blood test report image for testing...")
    
    for url in urls:
        try:
            print(f"Trying: {url}")
            headers = {'User-Agent': 'Mozilla/5.0'}
            req = urllib.request.Request(url, headers=headers)
            response = urllib.request.urlopen(req, timeout=10)
            
            # Determine filename based on URL
            filename = "test_blood_report.png" if ".png" in url else "test_blood_report.jpg"
            filepath = uploads_dir / filename
            
            with open(filepath, 'wb') as f:
                f.write(response.read())
            
            print(f"✅ Downloaded successfully!")
            print(f"📁 Saved to: {filepath}")
            
            return str(filepath)
        except Exception as e:
            print(f"❌ Failed: {e}")
            continue
    
    print("\n⚠️ Could not download from online sources.")
    print("Creating a test image locally instead...")
    
    # Fallback: Create a simple test image using PIL
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # Create a blank image (white background)
        img = Image.new('RGB', (800, 600), color='white')
        draw = ImageDraw.Draw(img)
        
        # Add test blood report text
        report_text = """
CLINICAL LABORATORY REPORT
Date: 04/04/2026

BLOOD TEST VALUES:
Age: 55 years
Blood Pressure: 160 mm Hg
Glucose (BGR): 180 mgs/dl
Creatinine (SC): 2.1 mg/dL
Hemoglobin (HEMO): 11.5 gms
Albumin (AL): 5.0 g/dL
BUN (Blood Urea): 65 mg/dL
Potassium (POT): 5.5 mEq/L
Sodium (SOD): 135 mEq/L

PATIENT STATUS: REQUIRES EVALUATION FOR CKD
        """
        
        draw.text((50, 50), report_text, fill='black')
        
        filepath = uploads_dir / "test_blood_report_generated.png"
        img.save(filepath)
        
        print(f"✅ Generated test image")
        print(f"📁 Saved to: {filepath}")
        print(f"📊 Image size: 800x600 pixels")
        
        return str(filepath)
        
    except Exception as e:
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    filepath = download_test_image()
    if filepath:
        print(f"\n🎯 Ready to test!")
        print(f"Upload this file to the web app: http://localhost:5000/predict")
        sys.exit(0)
    else:
        sys.exit(1)
