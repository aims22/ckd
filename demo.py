#!/usr/bin/env python
"""
CKD Predictor Demo Script
Shows training results and model predictions
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from utils import load_json
from predictor import CKDPredictor
import numpy as np

def main():
    print("\n" + "="*60)
    print("CKD PREDICTOR - TRAINING COMPLETE")
    print("="*60 + "\n")
    
    # Load and display results
    try:
        results = load_json('src/results.json')
        
        print("📊 ALGORITHM PERFORMANCE:")
        print("-" * 60)
        for algo, metrics in results['models'].items():
            print(f"  {algo:20} | Accuracy: {metrics['accuracy']:.2%} | F1: {metrics['f1']:.4f} | ROC-AUC: {metrics['roc_auc']:.4f}")
        
        print("\n🏆 BEST ALGORITHM:")
        print("-" * 60)
        best = results['best']['name']
        best_acc = results['best']['metrics']['accuracy']
        print(f"  {best} with {best_acc:.2%} accuracy\n")
        
        print("📈 FEATURE SELECTION IMPACT:")
        print("-" * 60)
        full_features = len(results['best']['retrained']['full_features'])
        reduced_features = results['best']['retrained']['reduced_feature_count']
        full_acc = results['best']['retrained']['accuracy_full']
        reduced_acc = results['best']['retrained']['accuracy_reduced']
        print(f"  Full model ({full_features} features): {full_acc:.2%} accuracy")
        print(f"  Reduced model ({reduced_features} features): {reduced_acc:.2%} accuracy")
        print(f"  Accuracy drop: {abs(full_acc - reduced_acc):.2%}")
        print(f"  Feature reduction: {(1 - reduced_features/full_features):.1%}\n")
        
        print("💾 SAVED MODELS:")
        print("-" * 60)
        print(f"  Full: {results['best']['retrained']['model_paths']['full']}")
        print(f"  Reduced: {results['best']['retrained']['model_paths']['reduced']}\n")
        
        # Test predictions
        print("🔮 SAMPLE PREDICTIONS:")
        print("-" * 60)
        try:
            predictor = CKDPredictor()
            # Create sample with correct number of features (12 from synthetic data)
            sample = np.random.rand(12)
            full_pred, full_prob = predictor.predict_full(sample)
            reduced_pred, reduced_prob = predictor.predict_reduced(sample)
            
            pred_label = "CKD" if full_pred == 1 else "No CKD"
            print(f"  Sample input: 12 blood parameters (random)")
            print(f"  Full model prediction: {pred_label} (confidence: {full_prob:.2%})")
            
            pred_label_reduced = "CKD" if reduced_pred == 1 else "No CKD"
            print(f"  Reduced model prediction: {pred_label_reduced} (confidence: {reduced_prob:.2%})\n")
        except Exception as e:
            print(f"  Could not load models: {e}\n")
        
        print("="*60)
        print("✅ Training pipeline completed successfully!")
        print("="*60 + "\n")
        
    except FileNotFoundError:
        print("❌ results.json not found. Run train.py first.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
