"""
Unit tests for ML models
"""
import pytest
import torch
import numpy as np
import joblib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestPyTorchModel:
    """Test PyTorch model"""
    
    @pytest.fixture
    def model_path(self):
        """Get model path"""
        return Path("src/ml/artifacts/yield_model.pt")
    
    @pytest.fixture
    def metadata_path(self):
        """Get metadata path"""
        return Path("src/ml/artifacts/model_metadata.pkl")
    
    def test_model_exists(self, model_path):
        """Test that model file exists"""
        assert model_path.exists(), f"Model not found at {model_path}"
    
    def test_metadata_exists(self, metadata_path):
        """Test that metadata file exists"""
        assert metadata_path.exists(), f"Metadata not found at {metadata_path}"
    
    def test_model_loads(self, model_path):
        """Test that model can be loaded"""
        try:
            model = torch.jit.load(str(model_path))
            model.eval()
            assert model is not None
        except Exception as e:
            pytest.fail(f"Failed to load model: {e}")
    
    def test_metadata_structure(self, metadata_path):
        """Test metadata structure"""
        metadata = joblib.load(metadata_path)
        
        assert 'scaler' in metadata
        assert 'feature_names' in metadata
        assert isinstance(metadata['feature_names'], list)
        assert len(metadata['feature_names']) > 0
    
    def test_model_inference(self, model_path, metadata_path):
        """Test model inference"""
        model = torch.jit.load(str(model_path))
        model.eval()
        
        metadata = joblib.load(metadata_path)
        n_features = len(metadata['feature_names'])
        
        # Create dummy input
        X = np.random.randn(1, n_features)
        X_scaled = metadata['scaler'].transform(X)
        X_tensor = torch.FloatTensor(X_scaled)
        
        # Run inference
        with torch.no_grad():
            prediction = model(X_tensor)
        
        assert prediction is not None
        assert prediction.shape == (1, 1)
        assert not torch.isnan(prediction).any()
    
    def test_batch_inference(self, model_path, metadata_path):
        """Test batch inference"""
        model = torch.jit.load(str(model_path))
        model.eval()
        
        metadata = joblib.load(metadata_path)
        n_features = len(metadata['feature_names'])
        batch_size = 10
        
        # Create batch input
        X = np.random.randn(batch_size, n_features)
        X_scaled = metadata['scaler'].transform(X)
        X_tensor = torch.FloatTensor(X_scaled)
        
        # Run batch inference
        with torch.no_grad():
            predictions = model(X_tensor)
        
        assert predictions.shape == (batch_size, 1)
        assert not torch.isnan(predictions).any()


class TestModelPerformance:
    """Test model performance metrics"""
    
    def test_prediction_range(self):
        """Test that predictions are in reasonable range"""
        # Load model
        model = torch.jit.load("src/ml/artifacts/yield_model.pt")
        metadata = joblib.load("src/ml/artifacts/model_metadata.pkl")
        
        # Generate test data
        X = np.random.randn(100, len(metadata['feature_names']))
        X_scaled = metadata['scaler'].transform(X)
        X_tensor = torch.FloatTensor(X_scaled)
        
        with torch.no_grad():
            predictions = model(X_tensor).numpy()
        
        # Predictions should be positive (yield can't be negative)
        # Allow small negative values due to model output
        assert (predictions > -10).all(), "Predictions are too negative"
        
        # Predictions should not be unreasonably high
        assert (predictions < 100).all(), "Predictions are unreasonably high"
    
    def test_model_consistency(self):
        """Test that model gives consistent predictions"""
        model = torch.jit.load("src/ml/artifacts/yield_model.pt")
        metadata = joblib.load("src/ml/artifacts/model_metadata.pkl")
        
        # Same input should give same output
        X = np.random.randn(1, len(metadata['feature_names']))
        X_scaled = metadata['scaler'].transform(X)
        X_tensor = torch.FloatTensor(X_scaled)
        
        with torch.no_grad():
            pred1 = model(X_tensor).numpy()
            pred2 = model(X_tensor).numpy()
        
        np.testing.assert_array_almost_equal(pred1, pred2, decimal=6)


class TestScaler:
    """Test data scaler"""
    
    def test_scaler_transform(self):
        """Test scaler transformation"""
        metadata = joblib.load("src/ml/artifacts/model_metadata.pkl")
        scaler = metadata['scaler']
        
        # Create test data
        X = np.random.randn(10, len(metadata['feature_names']))
        X_scaled = scaler.transform(X)
        
        assert X_scaled.shape == X.shape
        assert not np.isnan(X_scaled).any()
        
        # Scaled data should have mean ~0 and std ~1
        assert abs(X_scaled.mean()) < 0.5
        assert abs(X_scaled.std() - 1.0) < 0.5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
