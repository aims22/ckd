#!/usr/bin/env python
"""
CKD Predictor - Feature Combinations Analysis
Shows accuracy across different feature combinations
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from utils import generate_synthetic, load_json
import numpy as np
from itertools import combinations
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score
import matplotlib.pyplot as plt

def analyze_feature_combinations():
    """Analyze different feature combinations."""
    
    print("\n" + "="*70)
    print("CKD PREDICTOR - FEATURE COMBINATIONS ANALYSIS")
    print("="*70 + "\n")
    
    # Generate test data
    print("📊 Generating test data...")
    X, y = generate_synthetic(n_samples=200)
    n_features = X.shape[1]
    print(f"   Generated {X.shape[0]} samples with {n_features} features")
    
    # Analyze different feature counts
    for num_features in [2, 3, 5, 7]:
        if num_features > n_features:
            continue
        
        print(f"\n{'='*70}")
        print(f"🔍 Analyzing {num_features}-feature combinations")
        print(f"{'='*70}")
        
        all_combos = list(combinations(range(n_features), num_features))
        
        # Sample if too many
        if len(all_combos) > 20:
            sample_combos = all_combos[::len(all_combos)//20]
        else:
            sample_combos = all_combos
        
        results = []
        
        for i, combo in enumerate(sample_combos):
            X_subset = X[:, combo]
            
            # Evaluate with RandomForest
            model = RandomForestClassifier(n_estimators=50, random_state=42, n_jobs=-1)
            scores = cross_val_score(model, X_subset, y, cv=3, scoring='accuracy')
            mean_score = scores.mean()
            std_score = scores.std()
            
            results.append({
                'combo': combo,
                'accuracy': mean_score,
                'std': std_score,
                'features': list(combo)
            })
        
        # Sort by accuracy
        results.sort(key=lambda x: x['accuracy'], reverse=True)
        
        print(f"\n   Total combinations: {len(all_combos)}")
        print(f"   Analyzed: {len(results)}")
        print(f"\n   🏆 TOP 5 COMBINATIONS:")
        print(f"   {'-'*66}")
        
        for rank, res in enumerate(results[:5], 1):
            features_str = str(res['combo']).replace('(', '[').replace(')', ']')
            acc_pct = res['accuracy'] * 100
            std_pct = res['std'] * 100
            print(f"   {rank}. Features {features_str:20} → Accuracy: {acc_pct:6.2f}% (±{std_pct:.2f}%)")
        
        print(f"\n   📈 ACCURACY STATISTICS:")
        print(f"   {'-'*66}")
        accuracies = [r['accuracy'] for r in results]
        print(f"   Mean:   {np.mean(accuracies)*100:.2f}%")
        print(f"   Median: {np.median(accuracies)*100:.2f}%")
        print(f"   Std:    {np.std(accuracies)*100:.2f}%")
        print(f"   Min:    {np.min(accuracies)*100:.2f}%")
        print(f"   Max:    {np.max(accuracies)*100:.2f}%")
        
        # Distribution
        bins = [0, 0.7, 0.8, 0.9, 1.0]
        hist, _ = np.histogram(accuracies, bins=bins)
        print(f"\n   📊 DISTRIBUTION:")
        print(f"   {'-'*66}")
        print(f"   <70%:      {hist[0]:3d} combinations")
        print(f"   70-80%:    {hist[1]:3d} combinations")
        print(f"   80-90%:    {hist[2]:3d} combinations")
        print(f"   90-100%:   {hist[3]:3d} combinations")
    
    print("\n" + "="*70)
    print("✅ Analysis Complete!")
    print("="*70 + "\n")

if __name__ == "__main__":
    try:
        analyze_feature_combinations()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
