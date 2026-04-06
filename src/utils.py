import os
import json
import pandas as pd
import numpy as np
from sklearn.datasets import make_classification


def load_csv(path: str) -> pd.DataFrame:
    """Load CSV dataset."""
    df = pd.read_csv(path)
    return df


def fetch_uci_ckd_dataset():
    """Fetch CKD dataset from UCI ML repository."""
    try:
        from ucimlrepo import fetch_ucirepo
        print("Fetching CKD dataset from UCI ML repository...")
        ckd = fetch_ucirepo(id=336)
        X = ckd.data.features
        y = ckd.data.targets
        
        # Combine features and target
        df = X.copy()
        df['target'] = y.values.flatten()
        
        print(f"CKD dataset loaded: {df.shape[0]} samples, {df.shape[1]-1} features")
        return df
    except Exception as e:
        print(f"Warning: Could not fetch UCI dataset ({e}). Using synthetic data instead.")
        return None


def generate_synthetic(n_samples: int = 400, n_features: int = 12, random_state: int = 42):
    """Generate synthetic CKD dataset."""
    X, y = make_classification(
        n_samples=n_samples, 
        n_features=n_features, 
        n_informative=6, 
        n_redundant=2, 
        n_repeated=0, 
        random_state=random_state
    )
    # UCI CKD dataset attribute names
    all_features = ['age', 'bp', 'sg', 'al', 'su', 'rbc', 'pc', 'pcc', 'ba', 'bgr', 'bu', 'sc', 'sod', 'pot', 'hemo', 'pcv', 'wc', 'rc', 'htn', 'dm', 'cad', 'appet', 'pe', 'ane']
    cols = all_features[:X.shape[1]]
    df = pd.DataFrame(X, columns=cols)
    df["target"] = y
    return df


def preprocess_dataframe(df: pd.DataFrame):
    """Preprocess dataframe: handle NaNs, encode categoricals."""
    df = df.copy()
    df = df.dropna(axis=1, how="all")
    
    if "target" not in df.columns:
        raise ValueError("DataFrame must contain 'target' column with binary labels")

    # Handle target column - convert to binary
    target_col = df["target"].fillna(0)
    if target_col.dtype == 'object':
        # Remove whitespace, lowercase, handle special cases
        target_col_str = target_col.astype(str).str.strip().str.lower()
        # Map to binary (anything with 'ckd' -> 1, 'notckd'/'no' -> 0)
        y = target_col_str.str.contains('ckd(?!.*not)', regex=True).astype(int)
        # If all same class, use the original binary encoding
        if len(np.unique(y)) == 1:
            y = ((target_col_str.str.contains('ckd', regex=True)) | 
                 (target_col_str == '1') | (target_col_str == '1.0')).astype(int)
    else:
        y = (target_col != 0).astype(int)
    
    X = df.drop(columns=["target"])

    # Drop columns with too many missing values (>80%)
    missing_threshold = 0.8
    X = X.dropna(axis=1, thresh=len(X) * (1 - missing_threshold))

    # Convert to numeric, coercing errors to NaN
    for col in X.columns:
        try:
            X[col] = pd.to_numeric(X[col], errors='coerce')
        except:
            pass

    # Fill numeric missing values with median
    numeric_cols = X.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        med = X[col].median()
        if pd.isna(med):
            med = 0
        X[col] = X[col].fillna(med)

    # Drop any remaining non-numeric columns
    X = X.select_dtypes(include=[np.number])

    feature_names = list(X.columns)
    return X.values, y.values, feature_names


def save_json(path: str, obj):
    """Save object to JSON file."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)


def load_json(path: str):
    """Load JSON file."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
