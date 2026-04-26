# Archived Files - Cleanup List

This folder contains files that should be moved here as they are either:
- Documentation files (guides, setup, deployment info)
- Obsolete/Duplicate documentation 
- Test and debug scripts
- Temporary analysis scripts

## Files to Move to ARCHIVE/

### Documentation Files (Setup & Deployment Guides)
- CHECKLIST.md
- COMMANDS.md
- DEPLOYMENT_GUIDE.md
- SETUP_GUIDE.md
- QUICK_START.md
- START_HERE.md

### Obsolete/Duplicate Documentation (OCR/Implementation)
- OCR_FIX_FINAL.md
- OCR_FIX_SUMMARY.md
- OCR_IMPROVEMENTS.md
- OCR_SOLUTION.md
- OCR_STATUS_COMPLETE.md
- IMPLEMENTATION_COMPLETE.md
- IMPLEMENTATION_EXPLANATION.md
- PROJECT_SUMMARY.md

### Index/Reference Files
- INDEX.md
- MOBILE_ACCESS_GUIDE.md

### Test and Debug Scripts
- test_ocr.py
- test_ocr_debug.py

### Temporary Analysis Scripts
- combinations_analysis.py
- demo.py
- download_test_image.py

### Sample Data
- SAMPLE_BLOOD_VALUES.txt
- TEST_CASES.txt

## How to Clean Up

Run these commands in PowerShell to move the files:

```powershell
cd e:\pt2

# Move documentation files
Move-Item CHECKLIST.md ARCHIVE/
Move-Item COMMANDS.md ARCHIVE/
Move-Item DEPLOYMENT_GUIDE.md ARCHIVE/
Move-Item SETUP_GUIDE.md ARCHIVE/
Move-Item QUICK_START.md ARCHIVE/
Move-Item START_HERE.md ARCHIVE/

# Move obsolete documentation
Move-Item OCR_FIX_FINAL.md ARCHIVE/
Move-Item OCR_FIX_SUMMARY.md ARCHIVE/
Move-Item OCR_IMPROVEMENTS.md ARCHIVE/
Move-Item OCR_SOLUTION.md ARCHIVE/
Move-Item OCR_STATUS_COMPLETE.md ARCHIVE/
Move-Item IMPLEMENTATION_COMPLETE.md ARCHIVE/
Move-Item IMPLEMENTATION_EXPLANATION.md ARCHIVE/
Move-Item PROJECT_SUMMARY.md ARCHIVE/

# Move index files
Move-Item INDEX.md ARCHIVE/
Move-Item MOBILE_ACCESS_GUIDE.md ARCHIVE/

# Move test scripts
Move-Item test_ocr.py ARCHIVE/
Move-Item test_ocr_debug.py ARCHIVE/

# Move temporary analysis scripts
Move-Item combinations_analysis.py ARCHIVE/
Move-Item demo.py ARCHIVE/
Move-Item download_test_image.py ARCHIVE/

# Move sample data
Move-Item SAMPLE_BLOOD_VALUES.txt ARCHIVE/
Move-Item TEST_CASES.txt ARCHIVE/
```

## After Cleanup - Root Directory Should Contains

✅ Keep these in root:
- .gitignore
- .git/
- README.md (main documentation)
- requirements.txt (dependencies)
- ckd/ (folder)
- src/ (source code)
- tests/ (test suite)
- uploads/ (uploads folder)
- ARCHIVE/ (this cleanup folder)

This keeps the root directory clean and focused on the actual project structure.
