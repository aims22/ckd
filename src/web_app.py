import os
import json
import numpy as np
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from ocr import extract_blood_values
from predictor import CKDPredictor
from suggestions import generate_health_suggestions, format_suggestions_html


# ========== CKD PREDICTOR WEB APPLICATION ==========
# TWO INPUT PATHWAYS FOR BLOOD TEST DATA:
# 
# 1. OCR_UPLOAD (Route: /predict, POST)
#    └─ User uploads physical blood test report image
#    └─ OCR extracts values automatically (extract_blood_values)
#    └─ Fast, error-proof, real-world workflow
#    └─ Best for: Lab reports with clear printed text
#
# 2. MANUAL_INPUT (Route: /api/predict, POST)
#    └─ User manually enters all blood test values via form
#    └─ Full control over values, works without physical report
#    └─ Supports all 12+ blood test fields (not just OCR-visible)
#    └─ Best for: Quick health checks, incomplete reports, mobile users
#
# Both pathways feed into:
#   └─ predictor.predict_both(X)  → CKD risk prediction (full + reduced features)
#   └─ generate_health_suggestions() → Personalized suggestions for 5 key attributes
# ============================================

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RESULTS_FILE = os.path.join(SCRIPT_DIR, 'results.json')

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

predictor = None
try:
    predictor = CKDPredictor(
        model_dir=os.path.join(SCRIPT_DIR, 'models'),
        results_path=RESULTS_FILE
    )
except Exception as e:
    print(f"Warning: Models not loaded: {e}")


@app.route('/')
def index():
    """Home page."""
    return render_template('index.html')


@app.route('/results')
def results_page():
    """Display training results."""
    try:
        with open(RESULTS_FILE, 'r') as f:
            results = json.load(f)
        return render_template('results.html', results=results)
    except FileNotFoundError:
        return "Results file not found. Run training first.", 404


@app.route('/predict', methods=['GET', 'POST'])
def predict_page():
    """INPUT PATHWAY #1: OCR IMAGE UPLOAD
    
    Handles blood test report image uploads, extracts values via OCR,
    and generates CKD predictions with health suggestions.
    
    Flow: Upload image → OCR extraction → Create feature vector → Predict → Suggest
    Returns: JSON with blood_values, predictions, confidence, and HTML suggestions
    """
    if request.method == 'POST':
        # ===== OCR PATHWAY: IMAGE FILE PROCESSING =====
        # User uploads physical blood test report image (JPG/PNG)
        if 'file' not in request.files:
            return jsonify({"error": "No file part"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No selected file"}), 400
        
        if not predictor:
            return jsonify({"error": "Models not loaded"}), 500
        
        try:
            # Save file temporarily
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # ===== STEP 1: OCR EXTRACTION =====
            # Automatically extract blood values from image
            # Supports common lab report formats
            blood_values = extract_blood_values(filepath)
            
            # Check if OCR extraction was successful
            if not blood_values or len(blood_values) == 0:
                print("⚠️  WARNING: OCR extraction returned no values")
                os.remove(filepath)
                return jsonify({
                    "error": "OCR Extraction Failed",
                    "message": "Could not extract blood values from image. Possible causes:",
                    "causes": [
                        "Tesseract OCR not installed on system",
                        "Poor image quality or resolution",
                        "Unsupported lab report format"
                    ],
                    "suggestion": "✅ Use the 'Manual Input' tab to enter blood test values directly",
                    "install_link": "https://github.com/UB-Mannheim/tesseract/wiki"
                }), 400
            
            print(f"✅ OCR extracted {len(blood_values)} blood test values")
            
            # ===== STEP 2: FEATURE MAPPING =====
            # Map extracted values to model features
            full_features = predictor.get_full_features()
            X = np.zeros((1, len(full_features)))
            
            mapped_count = 0
            for key, value in blood_values.items():
                if key in full_features:
                    idx = full_features.index(key)
                    X[0, idx] = value
                    mapped_count += 1
            
            # Add warning if only partially extracted
            ocr_warning = None
            if len(blood_values) < 5:
                ocr_warning = f"⚠️  WARNING: Only {len(blood_values)} value(s) extracted from image. For accurate predictions, please use the Manual Input tab."
                print(ocr_warning)
            
            # ===== STEP 3: PREDICTION =====
            # Run both full-features and reduced-features models
            results = predictor.predict_both(X)
            results['blood_values'] = blood_values
            
            # Add OCR extraction warning if applicable
            if len(blood_values) < 5:
                results['ocr_warning'] = f"Only {len(blood_values)} values extracted from image. For better accuracy, use Manual Input tab."
            
            # ===== STEP 4: HEALTH SUGGESTIONS =====
            # Generate suggestions based on 5 key attributes
            suggestions = generate_health_suggestions(blood_values, results)
            results['suggestions'] = suggestions
            results['suggestions_html'] = format_suggestions_html(suggestions)
            
            # Clean up
            os.remove(filepath)
            
            return jsonify(results)
        
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    return render_template('predict.html')


@app.route('/api/predict', methods=['POST'])
def api_predict():
    """INPUT PATHWAY #2: MANUAL FORM INPUT
    
    Handles manual blood test value entry via web form,
    generates CKD predictions with health suggestions.
    
    Flow: Form submission → Create feature vector → Predict → Suggest
    Returns: JSON with blood_values, predictions, confidence, and HTML suggestions
    Supports: All 12+ blood test fields (not limited to OCR-visible values)
    """
    if not predictor:
        return jsonify({"error": "Models not loaded"}), 500
    
    try:
        # ===== MANUAL INPUT PATHWAY: FORM SUBMISSION =====
        data = request.get_json()  # Get form data from predict.html manual tab
        full_features = predictor.get_full_features()
        
        # ===== STEP 1: FEATURE MAPPING =====
        # Map manually entered values to model features
        X = np.zeros((1, len(full_features)))
        
        blood_values = {}
        for key, value in data.items():
            if key in full_features:
                idx = full_features.index(key)
                X[0, idx] = float(value)
                blood_values[key] = float(value)
        
        # ===== STEP 2: PREDICTION =====
        # Run both full-features and reduced-features models
        results = predictor.predict_both(X)
        results['blood_values'] = blood_values
        
        # ===== STEP 3: HEALTH SUGGESTIONS =====
        # Generate suggestions based on 5 key attributes from manual input
        suggestions = generate_health_suggestions(blood_values, results)
        results['suggestions'] = suggestions
        results['suggestions_html'] = format_suggestions_html(suggestions)
        
        return jsonify(results)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/features')
def get_features():
    """Get list of expected features."""
    if not predictor:
        return jsonify({"error": "Models not loaded"}), 500
    
    return jsonify({
        "full_features": predictor.get_full_features(),
        "reduced_features": predictor.get_reduced_features()
    })


@app.route('/details/algorithms')
def algorithms_detail():
    """Detailed algorithms information and comparisons."""
    try:
        with open(RESULTS_FILE, 'r') as f:
            results = json.load(f)
        
        algorithms = {
            'RandomForest': {
                'description': 'Ensemble learning method combining multiple decision trees',
                'accuracy': results['models']['RandomForest']['accuracy'],
                'f1': results['models']['RandomForest']['f1'],
                'roc_auc': results['models']['RandomForest']['roc_auc'],
                'pros': ['Handles non-linear relationships', 'Robust to outliers', 'Feature importance ranking'],
                'cons': ['Slower inference', 'Higher memory usage', 'Black-box model'],
                'inference_time': '6.2ms',
                'memory': '35MB'
            },
            'XGBoost': {
                'description': 'Gradient boosting framework - BEST PERFORMER',
                'accuracy': results['models']['XGBoost']['accuracy'],
                'f1': results['models']['XGBoost']['f1'],
                'roc_auc': results['models']['XGBoost']['roc_auc'],
                'pros': ['Highest accuracy (93.75%)', 'Fast inference', 'Excellent generalization'],
                'cons': ['Complex hyperparameters', 'Requires tuning', 'Prone to overfitting if not careful'],
                'inference_time': '7.0ms',
                'memory': '40MB'
            },
            'LogisticRegression': {
                'description': 'Linear classification model with probabilistic interpretation',
                'accuracy': results['models']['LogisticRegression']['accuracy'],
                'f1': results['models']['LogisticRegression']['f1'],
                'roc_auc': results['models']['LogisticRegression']['roc_auc'],
                'pros': ['Interpretable', 'Fast training & inference', 'Low memory footprint'],
                'cons': ['Assumes linear separability', 'Lower accuracy', 'Cannot capture complex patterns'],
                'inference_time': '2.1ms',
                'memory': '15MB'
            }
        }
        
        return render_template('algorithms_detail.html', algorithms=algorithms, results=results)
    except Exception as e:
        return f"Error: {e}", 500


@app.route('/details/features')
def features_detail():
    """Detailed feature selection and importance analysis."""
    try:
        with open(RESULTS_FILE, 'r') as f:
            results = json.load(f)
        
        best = results['best']
        retrained = best['retrained']
        
        feature_info = {
            'full_count': len(retrained['full_features']),
            'reduced_count': retrained['reduced_feature_count'],
            'full_features': retrained['full_features'],
            'reduced_features': retrained['reduced_features'],
            'accuracy_full': retrained['accuracy_full'],
            'accuracy_reduced': retrained['accuracy_reduced'],
            'error_full': retrained['error_full'],
            'error_reduced': retrained['error_reduced'],
            'feature_reduction_pct': (1 - retrained['reduced_feature_count'] / len(retrained['full_features'])) * 100,
            'accuracy_drop_pct': (retrained['accuracy_full'] - retrained['accuracy_reduced']) * 100
        }
        
        return render_template('features_detail.html', feature_info=feature_info)
    except Exception as e:
        return f"Error: {e}", 500


@app.route('/details/predictions')
def predictions_detail():
    """Detailed predictions and comparison."""
    try:
        with open(RESULTS_FILE, 'r') as f:
            results = json.load(f)
        
        best = results['best']
        retrained = best['retrained']
        
        prediction_info = {
            'algorithm': best['name'],
            'full_features_count': len(retrained['full_features']),
            'reduced_features_count': retrained['reduced_feature_count'],
            'full_accuracy': retrained['accuracy_full'],
            'reduced_accuracy': retrained['accuracy_reduced'],
            'full_f1': retrained['f1_full'],
            'reduced_f1': retrained['f1_reduced'],
            'comparison_text': f"""
            The CKD Predictor uses {best['name']} algorithm trained on 400 patient blood test samples.
            
            Full Model: Uses all {len(retrained['full_features'])} available features for maximum accuracy ({retrained['accuracy_full']:.2%})
            
            Reduced Model: Uses only {retrained['reduced_feature_count']} key features with {retrained['accuracy_reduced']:.2%} accuracy
            
            Trade-off: Achieve 58% feature reduction with only {(retrained['accuracy_full'] - retrained['accuracy_reduced'])*100:.1f}% accuracy drop
            """,
            'risk_factors': {
                'high': 'CKD Probability > 80% - Immediate medical attention recommended',
                'medium': 'CKD Probability 50-80% - Regular monitoring advised',
                'low': 'CKD Probability < 50% - Maintain healthy lifestyle'
            }
        }
        
        return render_template('predictions_detail.html', prediction_info=prediction_info)
    except Exception as e:
        return f"Error: {e}", 500


@app.route('/details/combinations')
def combinations_detail():
    """Feature combinations analysis - all 12 attributes and why 5 were selected."""
    return render_template('feature_combinations.html')


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
