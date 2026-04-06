# Health Suggestions for CKD Risk Reduction
# ============================================
# MEDICAL RATIONALE FOR 5-ATTRIBUTE SELECTION:
# 
# This module implements personalized health suggestions based on 5 KEY blood attributes
# selected specifically for medium-risk CKD patients. These attributes were chosen because:
#
# 1. BLOOD PRESSURE (BP_SYSTOLIC) - Cardiovascular/HTN Indicator
#    └─ Hypertension is the 2nd leading CKD cause after Diabetes
#    └─ Controls ~90% of kidney damage progression in CKD
#    └─ Actionable: Salt reduction, exercise, medications
#    └─ Monitoring: Monthly for medium-risk patients
#
# 2. BLOOD GLUCOSE (BGR) - Diabetes Risk Indicator
#    └─ Affects ~35% of CKD cases (Diabetic Nephropathy)
#    └─ Creates vicious cycle: high glucose + impaired kidneys
#    └─ Early detection prevents Stage 3-4 progression
#    └─ Actionable: Diet modification, exercise, HbA1c management
#
# 3. SERUM CREATININE (SC) - Direct Kidney Filtration Marker
#    └─ Most reliable protein waste indicator from kidney function
#    └─ Normal: 0.7-1.3 mg/dL | Elevated: >1.5mg/dL indicates decline
#    └─ Non-redundant: Different from urea (measures muscle waste)
#    └─ Clinical: Used to calculate eGFR (glomerular filtration rate)
#
# 4. BLOOD UREA (BU) - Kidney Waste Clearance Indicator
#    └─ Reflects protein metabolism & kidney filtration capacity
#    └─ Normal: 15-45 mg/dL | High: >50mg/dL signals kidney stress
#    └─ Complements creatinine for complete kidney assessment
#    └─ Early warning: Rises before creatinine (earlier detection)
#
# 5. POTASSIUM (POT) - Critical Electrolyte for CKD
#    └─ Normally filtered by kidneys (3.5-5.0 mEq/L normal range)
#    └─ LIFE-THREATENING when elevated: Hyperkalemia causes arrhythmias
#    └─ Impaired kidneys cannot clear potassium → exponential risk
#    └─ Requires urgent dietary intervention (potassium-restricted diet)
#
# Together these 5 represent: CARDIOVASCULAR + METABOLIC + KIDNEY FUNCTION
# ============================================

def generate_health_suggestions(blood_values, prediction_result):
    """Generate personalized health suggestions based on 5 key blood test values and CKD risk.
    
    Args:
        blood_values: Dict containing extracted blood test values (from OCR or manual input)
        prediction_result: Dict with CKD risk predictions from both models
    
    Returns:
        Dict with categorized suggestions: diet, lifestyle, medication, monitoring, warning
    """
    
    suggestions = {
        "diet": [],
        "lifestyle": [],
        "medication": [],
        "monitoring": [],
        "warning": []
    }
    
    # ====== EXTRACT THE 5 KEY BLOOD ATTRIBUTES ======
    # (with fallback aliases for OCR variations)
    bp = blood_values.get('bp_systolic', 0)  # KEY #1: Blood Pressure
    glucose = blood_values.get('glucose', blood_values.get('bgr', 0))  # KEY #2: Blood Glucose
    creatinine = blood_values.get('creatinine', blood_values.get('sc', 0))  # KEY #3: Serum Creatinine
    urea = blood_values.get('urea', blood_values.get('bu', 0))  # KEY #4: Blood Urea
    potassium = blood_values.get('potassium', blood_values.get('pot', 0))  # KEY #5: Potassium
    hemoglobin = blood_values.get('hemoglobin', blood_values.get('hemo', 0))
    
    risk_level = prediction_result.get('full_features', {}).get('risk', 'Low')
    confidence = prediction_result.get('full_features', {}).get('confidence', 0)
    
    # ============ KEY ATTRIBUTE #1: BLOOD PRESSURE ============
    # CLINICAL DECISION: BP > 140 indicates Stage 2 Hypertension
    # RATIONALE: HTN accelerates kidney damage and is 2nd leading CKD cause
    # for k VALUES: Medium-risk patients (130-145) require active management
    if bp > 140:
        suggestions["warning"].append(f"⚠️ High Blood Pressure: {bp} mm/Hg (Normal: <120)")
        suggestions["diet"].append("• Reduce salt intake to <2300mg per day")
        suggestions["lifestyle"].append("• Exercise 30 mins daily (walking, swimming)")
        suggestions["lifestyle"].append("• Manage stress with meditation/yoga")
        suggestions["medication"].append("• Consult doctor about antihypertensive medications")
    elif bp >= 120:
        suggestions["diet"].append("• Monitor salt intake, aim for <2300mg daily")
        suggestions["lifestyle"].append("• Regular exercise (150 mins/week)")
    
    # ============ KEY ATTRIBUTE #2: BLOOD GLUCOSE ============
    # CLINICAL DECISION: Glucose > 126 mg/dL indicates Diabetes threshold (fasting)
    # RATIONALE: Diabetes-related CKD (Diabetic Nephropathy) is leading CKD cause
    # for MEDIUM RISK: Glucose 120-150 requires diabetes prevention interventions
    if glucose > 126:
        suggestions["warning"].append(f"⚠️ High Blood Glucose: {glucose} mg/dL (Fasting Normal: <100)")
        suggestions["diet"].append("• Reduce refined carbohydrates and sugary foods")
        suggestions["diet"].append("• Include whole grains, vegetables, lean proteins")
        suggestions["lifestyle"].append("• Increase physical activity to improve insulin sensitivity")
        suggestions["medication"].append("• Get tested for diabetes; may need antidiabetic medications")
    elif glucose > 100:
        suggestions["diet"].append("• Monitor carbohydrate intake, choose complex carbs")
        suggestions["lifestyle"].append("• Maintain healthy weight through exercise")
    
    # ============ KEY ATTRIBUTE #3: SERUM CREATININE ============
    # CLINICAL DECISION: Creatinine > 1.5 mg/dL indicates moderate kidney dysfunction
    # RATIONALE: Direct marker of kidney filtration capacity, used to calculate eGFR
    # for MEDIUM RISK: Creatinine 1.0-1.5 shows declining kidney function
    # Non-redundant from urea (measures different metabolic waste product)
    if creatinine > 1.5:
        suggestions["warning"].append(f"⚠️ Elevated Creatinine: {creatinine} mg/dL (Normal: 0.7-1.3)")
        suggestions["diet"].append("• Limit protein intake (only lean sources)")
        suggestions["diet"].append("• Reduce phosphorus-rich foods (processed, dairy)")
        suggestions["lifestyle"].append("• Stay well-hydrated (unless advised otherwise)")
        suggestions["medication"].append("• Consult nephrologist urgently for kidney assessment")
        suggestions["monitoring"].append("• Monitor creatinine and GFR levels monthly")
    elif creatinine > 1.2:
        suggestions["diet"].append("• Monitor protein intake, prefer lean sources")
        suggestions["monitoring"].append("• Check kidney function (eGFR) annually")
    
    # ============ KEY ATTRIBUTE #4: BLOOD UREA ============
    # CLINICAL DECISION: Urea > 50 mg/dL indicates significant kidney stress
    # RATIONALE: Rises BEFORE creatinine (earlier detection), reflects protein metabolism
    # for MEDIUM RISK: Urea 35-50 is early warning sign of declining filtration
    # Complements creatinine for comprehensive kidney function assessment
    if urea > 50:
        suggestions["warning"].append(f"⚠️ High Blood Urea: {urea} mg/dL (Normal: 15-45)")
        suggestions["diet"].append("• Reduce protein consumption")
        suggestions["diet"].append("• Avoid processed and red meat")
        suggestions["lifestyle"].append("• Increase fluid intake to help kidney function")
        suggestions["medication"].append("• Discuss kidney function with doctor immediately")
    elif urea > 40:
        suggestions["diet"].append("• Monitor protein intake limit")
        suggestions["monitoring"].append("• Regular urea level checks")
    
    # ============ KEY ATTRIBUTE #5: POTASSIUM (K+) ============
    # CLINICAL DECISION: Potassium > 5.5 mEq/L is LIFE-THREATENING (hyperkalemia)
    # RATIONALE: CKD kidneys cannot filter potassium → cardiac arrhythmia risk
    # for MEDIUM RISK: Potassium 4.5-5.5 requires urgent dietary intervention
    # This is the MOST CRITICAL electrolyte abnormality in CKD progression
    if potassium > 5.5:
        suggestions["warning"].append(f"⚠️ High Potassium: {potassium} mEq/L (Normal: 3.5-5.0)")
        suggestions["diet"].append("• Limit potassium-rich foods (bananas, potatoes, tomatoes)")
        suggestions["diet"].append("• Avoid salt substitutes (contain potassium)")
        suggestions["medication"].append("• Inform doctor about high potassium levels")
    elif potassium < 3.5:
        suggestions["diet"].append("• Include more potassium-rich foods")
    
    # ============ HEMOGLOBIN/ANEMIA ============
    if hemoglobin < 12:
        suggestions["warning"].append(f"⚠️ Low Hemoglobin: {hemoglobin} g/dL (Normal: 12-17)")
        suggestions["diet"].append("• Increase iron intake (spinach, red meat, fortified cereals)")
        suggestions["diet"].append("• Include vitamin C foods to help iron absorption")
        suggestions["medication"].append("• Consult doctor about iron supplements or EPO therapy")
        suggestions["monitoring"].append("• Monitor for fatigue and shortness of breath")
    
    # ============ RISK-BASED SUGGESTIONS ============
    if risk_level == "High":
        suggestions["warning"].insert(0, "🚨 HIGH CKD RISK: Immediate medical consultation required!")
        suggestions["medication"].insert(0, "• Schedule urgent appointment with nephrologist")
        suggestions["monitoring"].insert(0, "• Monthly blood tests and kidney function monitoring")
    elif risk_level == "Medium":
        suggestions["warning"].insert(0, "⚠️ MEDIUM CKD RISK: Close monitoring and lifestyle changes needed")
        suggestions["monitoring"].insert(0, "• Quarterly kidney function tests")
        suggestions["monitoring"].insert(0, "• Regular blood pressure monitoring at home")
    
    return suggestions


def format_suggestions_html(suggestions):
    """Format suggestions into HTML."""
    html = "<div style='background: #f5f5f5; padding: 20px; border-radius: 8px;'>"
    
    if suggestions["warning"]:
        html += "<div style='background: #ffebee; border-left: 4px solid #d32f2f; padding: 15px; margin-bottom: 15px; border-radius: 4px;'>"
        html += "<h3 style='color: #d32f2f; margin-bottom: 10px;'>⚠️ Warnings</h3>"
        for warning in suggestions["warning"]:
            html += f"<p style='margin: 5px 0; color: #c62828;'>{warning}</p>"
        html += "</div>"
    
    if suggestions["diet"]:
        html += "<div style='background: #e8f5e9; border-left: 4px solid #388e3c; padding: 15px; margin-bottom: 15px; border-radius: 4px;'>"
        html += "<h3 style='color: #388e3c; margin-bottom: 10px;'>🥗 Dietary Recommendations</h3>"
        for item in suggestions["diet"]:
            html += f"<p style='margin: 5px 0; color: #2e7d32;'>{item}</p>"
        html += "</div>"
    
    if suggestions["lifestyle"]:
        html += "<div style='background: #e3f2fd; border-left: 4px solid #1976d2; padding: 15px; margin-bottom: 15px; border-radius: 4px;'>"
        html += "<h3 style='color: #1976d2; margin-bottom: 10px;'>🏃 Lifestyle Changes</h3>"
        for item in suggestions["lifestyle"]:
            html += f"<p style='margin: 5px 0; color: #1565c0;'>{item}</p>"
        html += "</div>"
    
    if suggestions["medication"]:
        html += "<div style='background: #f3e5f5; border-left: 4px solid #7b1fa2; padding: 15px; margin-bottom: 15px; border-radius: 4px;'>"
        html += "<h3 style='color: #7b1fa2; margin-bottom: 10px;'>💊 Medical Consultation</h3>"
        for item in suggestions["medication"]:
            html += f"<p style='margin: 5px 0; color: #6a1b9a;'>{item}</p>"
        html += "</div>"
    
    if suggestions["monitoring"]:
        html += "<div style='background: #fff3e0; border-left: 4px solid #f57f17; padding: 15px; margin-bottom: 15px; border-radius: 4px;'>"
        html += "<h3 style='color: #f57f17; margin-bottom: 10px;'>📊 Monitoring Schedule</h3>"
        for item in suggestions["monitoring"]:
            html += f"<p style='margin: 5px 0; color: #e65100;'>{item}</p>"
        html += "</div>"
    
    html += "</div>"
    return html
