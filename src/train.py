import argparse
import os
import json
from pprint import pprint

import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.feature_selection import SelectKBest, f_classif

from xgboost import XGBClassifier

from utils import load_csv, generate_synthetic, fetch_uci_ckd_dataset, preprocess_dataframe, save_json


def run_pipeline(data_path: str = None, k_best: int = 5, n_samples: int = 400, out_dir: str = "."):
    """Train three ML models, select best, and retrain on full/reduced features."""
    os.makedirs(out_dir, exist_ok=True)

    # Load data
    if data_path:
        print(f"Loading data from {data_path}")
        df = load_csv(data_path)
    else:
        df = fetch_uci_ckd_dataset()
        if df is None:
            print(f"Generating synthetic dataset with {n_samples} samples")
            df = generate_synthetic(n_samples=n_samples)
    
    try:
        X, y, feature_names = preprocess_dataframe(df)
        # Check if we have both classes
        if len(np.unique(y)) < 2:
            print("Warning: Target has only one class in preprocessed data. Using synthetic data instead.")
            df = generate_synthetic(n_samples=n_samples)
            X, y, feature_names = preprocess_dataframe(df)
    except Exception as e:
        print(f"Error preprocessing data: {e}. Using synthetic data instead.")
        df = generate_synthetic(n_samples=n_samples)
        X, y, feature_names = preprocess_dataframe(df)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    models = {
        "RandomForest": RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
        "XGBoost": XGBClassifier(use_label_encoder=False, eval_metric="logloss", random_state=42, n_jobs=-1),
        "LogisticRegression": LogisticRegression(max_iter=1000, n_jobs=-1)
    }

    results = {"models": {}, "best": None}

    # Train and evaluate each model
    for name, model in models.items():
        print(f"\nTraining {name}...")
        model.fit(X_train, y_train)
        preds = model.predict(X_test)
        acc = float(accuracy_score(y_test, preds))
        f1 = float(f1_score(y_test, preds, zero_division=0))
        try:
            proba = model.predict_proba(X_test)[:, 1]
            roc = float(roc_auc_score(y_test, proba))
        except Exception:
            roc = None

        results["models"][name] = {"accuracy": acc, "f1": f1, "roc_auc": roc}
        print(f"{name} — accuracy: {acc:.4f}, f1: {f1:.4f}, roc_auc: {roc}")

    # Choose best algorithm by highest accuracy
    best_name = max(results["models"].items(), key=lambda kv: kv[1]["accuracy"])[0]
    results["best"] = {"name": best_name, "metrics": results["models"][best_name]}

    print(f"\n{'='*60}")
    print(f"Best algorithm by accuracy: {best_name}")
    print(f"{'='*60}")

    # Feature selection (SelectKBest) on training set
    k = min(k_best, X_train.shape[1])
    selector = SelectKBest(score_func=f_classif, k=k)
    selector.fit(X_train, y_train)
    reduced_idx = selector.get_support(indices=True)
    reduced_feature_names = [feature_names[i] for i in reduced_idx]

    # Retrain best model on full and reduced features
    best_model = models[best_name]
    
    # Full features - create fresh copy
    from copy import deepcopy
    best_model_full = deepcopy(best_model)
    best_model_full.fit(X_train, y_train)
    preds_full = best_model_full.predict(X_test)
    acc_full = float(accuracy_score(y_test, preds_full))
    f1_full = float(f1_score(y_test, preds_full, zero_division=0))
    error_full = 1.0 - acc_full

    # Reduced features with multiple k values (1-12)
    selector = SelectKBest(score_func=f_classif, k=min(k_best, X_train.shape[1]))
    selector.fit(X_train, y_train)
    
    # Generate models for all k values from 1 to min(12, num_features)
    max_k = min(12, X_train.shape[1])
    multi_reduced_results = {}
    
    print(f"\n{'='*60}")
    print(f"Training multiple reduced models (k=1 to {max_k})...")
    print(f"{'='*60}")
    
    for k_val in range(1, max_k + 1):
        selector_k = SelectKBest(score_func=f_classif, k=k_val)
        selector_k.fit(X_train, y_train)
        X_train_reduced_k = selector_k.transform(X_train)
        X_test_reduced_k = selector_k.transform(X_test)
        
        model_k = deepcopy(best_model)
        model_k.fit(X_train_reduced_k, y_train)
        preds_k = model_k.predict(X_test_reduced_k)
        acc_k = float(accuracy_score(y_test, preds_k))
        f1_k = float(f1_score(y_test, preds_k, zero_division=0))
        error_k = 1.0 - acc_k
        
        reduced_idx_k = selector_k.get_support(indices=True)
        reduced_feature_names_k = [feature_names[i] for i in reduced_idx_k]
        
        multi_reduced_results[k_val] = {
            "accuracy": acc_k,
            "error": error_k,
            "f1": f1_k,
            "feature_count": k_val,
            "features": reduced_feature_names_k
        }
        
        print(f"k={k_val:2d}: Accuracy={acc_k:.4f}, F1={f1_k:.4f}, Features={reduced_feature_names_k}")
    
    # Use k_best for default reduced model
    selector_default = SelectKBest(score_func=f_classif, k=min(k_best, X_train.shape[1]))
    selector_default.fit(X_train, y_train)
    X_train_reduced = selector_default.transform(X_train)
    X_test_reduced = selector_default.transform(X_test)
    best_model_reduced = deepcopy(best_model)
    best_model_reduced.fit(X_train_reduced, y_train)
    preds_red = best_model_reduced.predict(X_test_reduced)
    acc_reduced = float(accuracy_score(y_test, preds_red))
    f1_reduced = float(f1_score(y_test, preds_red, zero_division=0))
    error_reduced = 1.0 - acc_reduced
    
    reduced_idx = selector_default.get_support(indices=True)
    reduced_feature_names = [feature_names[i] for i in reduced_idx]

    # Save models
    model_dir = os.path.join(out_dir, "models")
    os.makedirs(model_dir, exist_ok=True)
    full_path = os.path.join(model_dir, f"{best_name}_full.joblib")
    red_path = os.path.join(model_dir, f"{best_name}_reduced.joblib")
    joblib.dump(best_model_full, full_path)
    joblib.dump(best_model_reduced, red_path)
    joblib.dump(selector_default, os.path.join(model_dir, "feature_selector.joblib"))

    results["best"]["retrained"] = {
        "accuracy_full": acc_full,
        "accuracy_reduced": acc_reduced,
        "error_full": error_full,
        "error_reduced": error_reduced,
        "f1_full": f1_full,
        "f1_reduced": f1_reduced,
        "reduced_feature_count": len(reduced_feature_names),
        "reduced_features": reduced_feature_names,
        "full_features": feature_names,
        "model_paths": {"full": full_path, "reduced": red_path},
        "multi_reduced": multi_reduced_results
    }

    results_path = os.path.join(out_dir, "results.json")
    save_json(results_path, results)
    print(f"\nResults saved to {results_path}")
    print("\nSummary:")
    pprint(results)

    return results


def main():
    parser = argparse.ArgumentParser(
        description="Train CKD predictor with 3 algorithms, pick best, compare full vs reduced features."
    )
    parser.add_argument(
        "--data", "-d", 
        help="Path to CSV dataset (must include 'target' column). If omitted, UCI CKD dataset is fetched."
    )
    parser.add_argument("--k", type=int, default=5, help="Number of top features to keep (default 5)")
    parser.add_argument("--samples", type=int, default=400, help="Synthetic samples if no UCI access (default 400)")
    parser.add_argument("--out", default=".", help="Output directory to save models/results")
    args = parser.parse_args()

    run_pipeline(data_path=args.data, k_best=args.k, n_samples=args.samples, out_dir=args.out)


if __name__ == "__main__":
    main()
