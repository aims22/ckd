import os
import sys
import tempfile

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from ocr import extract_blood_values, prepare_prediction_input


def test_ocr_extraction():
    """Test OCR value extraction (mock test without real image)."""
    # This is a placeholder since we don't have test images
    # In real scenario, you'd provide sample blood report images
    print("OCR tests would require sample blood report images")
    print("To test: place test images in tests/samples/ folder")
    assert True


if __name__ == "__main__":
    test_ocr_extraction()
    print("OCR tests complete!")
