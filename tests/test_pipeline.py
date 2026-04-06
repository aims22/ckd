import os
import sys
import tempfile
import pytest

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from train import run_pipeline


def test_run_pipeline_synthetic():
    """Test training pipeline with synthetic data."""
    with tempfile.TemporaryDirectory() as tmp:
        results = run_pipeline(data_path=None, k_best=3, n_samples=200, out_dir=tmp)
        
        # Check structure
        assert "best" in results
        assert "retrained" in results["best"]
        assert "models" in results
        
        # Check models key
        best_name = results["best"]["name"]
        assert best_name in results["models"]
        
        # Check accuracy values
        acc_full = results["best"]["retrained"]["accuracy_full"]
        acc_reduced = results["best"]["retrained"]["accuracy_reduced"]
        assert 0.0 <= acc_full <= 1.0
        assert 0.0 <= acc_reduced <= 1.0
        
        # Check error rates
        err_full = results["best"]["retrained"]["error_full"]
        err_reduced = results["best"]["retrained"]["error_reduced"]
        assert 0.0 <= err_full <= 1.0
        assert 0.0 <= err_reduced <= 1.0
        assert abs(err_full + acc_full - 1.0) < 0.01
        
        # Check models saved
        paths = results["best"]["retrained"]["model_paths"]
        assert os.path.exists(paths["full"]) and os.path.exists(paths["reduced"])
        
        # Check feature info
        assert "reduced_features" in results["best"]["retrained"]
        assert "full_features" in results["best"]["retrained"]
        assert len(results["best"]["retrained"]["reduced_features"]) <= 3


if __name__ == "__main__":
    test_run_pipeline_synthetic()
    print("All tests passed!")
