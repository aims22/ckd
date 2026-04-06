import os
import joblib
import json
import numpy as np
from utils import load_json


class CKDPredictor:
    """Load trained models and make predictions."""
    
    def __init__(self, model_dir: str = "models", results_path: str = "results.json"):
        self.model_dir = model_dir
        self.results_path = results_path
        self.best_model_full = None
        self.best_model_reduced = None
        self.selector = None
        self.results = None
        self.best_algorithm = None
        
        self.load_models()
    
    def load_models(self):
        """Load trained models and selector."""
        if not os.path.exists(self.results_path):
            raise FileNotFoundError(f"Results file not found: {self.results_path}")
        
        self.results = load_json(self.results_path)
        self.best_algorithm = self.results["best"]["name"]
        
        # Get model filenames from results
        full_filename = os.path.basename(self.results["best"]["retrained"]["model_paths"]["full"])
        reduced_filename = os.path.basename(self.results["best"]["retrained"]["model_paths"]["reduced"])
        
        # Resolve paths relative to model_dir
        full_path = os.path.join(self.model_dir, full_filename)
        reduced_path = os.path.join(self.model_dir, reduced_filename)
        selector_path = os.path.join(self.model_dir, "feature_selector.joblib")
        
        if not os.path.exists(full_path):
            raise FileNotFoundError(f"Full model not found: {full_path}")
        if not os.path.exists(reduced_path):
            raise FileNotFoundError(f"Reduced model not found: {reduced_path}")
        if not os.path.exists(selector_path):
            raise FileNotFoundError(f"Selector not found: {selector_path}")
        
        self.best_model_full = joblib.load(full_path)
        self.best_model_reduced = joblib.load(reduced_path)
        self.selector = joblib.load(selector_path)
        
        print(f"Loaded models: {self.best_algorithm}")
    
    def predict_full(self, X):
        """Predict using full feature set."""
        if self.best_model_full is None:
            raise ValueError("Models not loaded")
        
        prediction = self.best_model_full.predict(X)
        try:
            confidence = np.max(self.best_model_full.predict_proba(X))
        except AttributeError:
            confidence = None
        
        return int(prediction[0]), float(confidence) if confidence else None
    
    def predict_reduced(self, X):
        """Predict using reduced feature set."""
        if self.best_model_reduced is None or self.selector is None:
            raise ValueError("Models not loaded")
        
        X_reduced = self.selector.transform(X)
        prediction = self.best_model_reduced.predict(X_reduced)
        try:
            confidence = np.max(self.best_model_reduced.predict_proba(X_reduced))
        except AttributeError:
            confidence = None
        
        return int(prediction[0]), float(confidence) if confidence else None
    
    def predict_both(self, X):
        """Get predictions from both models."""
        pred_full, conf_full = self.predict_full(X)
        pred_reduced, conf_reduced = self.predict_reduced(X)
        
        return {
            "algorithm": self.best_algorithm,
            "full_features": {
                "prediction": pred_full,
                "confidence": conf_full,
                "risk": "High" if pred_full == 1 else "Low"
            },
            "reduced_features": {
                "prediction": pred_reduced,
                "confidence": conf_reduced,
                "risk": "High" if pred_reduced == 1 else "Low"
            },
            "accuracy_full": self.results["best"]["retrained"]["accuracy_full"],
            "accuracy_reduced": self.results["best"]["retrained"]["accuracy_reduced"],
        }
    
    def get_reduced_features(self):
        """Get names of reduced features."""
        return self.results["best"]["retrained"]["reduced_features"]
    
    def get_full_features(self):
        """Get names of full features."""
        return self.results["best"]["retrained"]["full_features"]
