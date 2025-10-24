"""
Integration tests for API endpoints
"""
import pytest
import requests
import time
from pathlib import Path
import pandas as pd


# API URL
API_URL = "http://127.0.0.1:8000"


@pytest.fixture(scope="module")
def api_is_running():
    """Check if API is running"""
    max_retries = 5
    for i in range(max_retries):
        try:
            response = requests.get(f"{API_URL}/health", timeout=2)
            if response.status_code == 200:
                return True
        except requests.exceptions.ConnectionError:
            if i < max_retries - 1:
                time.sleep(2)
            else:
                pytest.skip("API is not running. Start with: uvicorn src.backend.main:app")
    return False


class TestHealthEndpoint:
    """Test health check endpoint"""
    
    def test_health_check(self, api_is_running):
        """Test /health endpoint"""
        response = requests.get(f"{API_URL}/health")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "status" in data
        assert "model_loaded" in data
        assert data["status"] == "healthy"
    
    def test_health_check_model_loaded(self, api_is_running):
        """Test that model is loaded"""
        response = requests.get(f"{API_URL}/health")
        data = response.json()
        
        assert data["model_loaded"] is True
        assert data["features_count"] > 0


class TestRootEndpoint:
    """Test root endpoint"""
    
    def test_root_endpoint(self, api_is_running):
        """Test / endpoint"""
        response = requests.get(f"{API_URL}/")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "message" in data
        assert "endpoints" in data


class TestPredictionEndpoint:
    """Test prediction endpoint"""
    
    @pytest.fixture
    def sample_features(self):
        """Get sample features for prediction"""
        return {
            "temperature": 25.5,
            "rainfall": 45.2,
            "humidity": 65.0,
            "ndvi": 0.75,
            "soil_moisture": 35.0,
            "soil_ph": 6.5,
            "latitude": 40.7128,
            "longitude": -74.0060,
            "temp_roll_7d": 24.8,
            "temp_roll_14d": 25.1,
            "temp_roll_30d": 24.5,
            "rain_roll_7d": 42.0,
            "rain_roll_14d": 43.5,
            "rain_roll_30d": 44.2,
            "ndvi_roll_7d": 0.73,
            "ndvi_roll_14d": 0.74,
            "ndvi_roll_30d": 0.72,
            "gdd": 1250.5,
            "ndvi_peak": 0.82,
            "ndvi_slope": 0.05,
            "soil_moisture_avg": 34.5,
            "soil_ph_bucket": 6.0
        }
    
    def test_prediction_success(self, api_is_running, sample_features):
        """Test successful prediction"""
        payload = {
            "features": sample_features,
            "farm_id": "FARM_001",
            "plot_id": "PLOT_01"
        }
        
        response = requests.post(f"{API_URL}/api/v1/predict", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "predicted_yield" in data
        assert "confidence_interval" in data
        assert "farm_id" in data
        assert "plot_id" in data
        
        assert isinstance(data["predicted_yield"], (int, float))
        assert data["predicted_yield"] >= 0
    
    def test_prediction_confidence_interval(self, api_is_running, sample_features):
        """Test confidence interval structure"""
        payload = {"features": sample_features}
        response = requests.post(f"{API_URL}/api/v1/predict", json=payload)
        data = response.json()
        
        ci = data["confidence_interval"]
        assert "lower" in ci
        assert "upper" in ci
        assert ci["lower"] < ci["upper"]
    
    def test_prediction_missing_features(self, api_is_running):
        """Test prediction with missing features"""
        payload = {
            "features": {
                "temperature": 25.5,
                "rainfall": 45.2
                # Missing other required features
            }
        }
        
        response = requests.post(f"{API_URL}/api/v1/predict", json=payload)
        assert response.status_code == 400
    
    def test_prediction_invalid_data(self, api_is_running, sample_features):
        """Test prediction with invalid data types"""
        invalid_features = sample_features.copy()
        invalid_features["temperature"] = "invalid"
        
        payload = {"features": invalid_features}
        response = requests.post(f"{API_URL}/api/v1/predict", json=payload)
        
        # Should fail validation
        assert response.status_code in [400, 422]
    
    def test_multiple_predictions(self, api_is_running, sample_features):
        """Test multiple consecutive predictions"""
        predictions = []
        
        for i in range(5):
            payload = {"features": sample_features}
            response = requests.post(f"{API_URL}/api/v1/predict", json=payload)
            
            assert response.status_code == 200
            predictions.append(response.json()["predicted_yield"])
        
        # All predictions should be identical for same input
        assert len(set(predictions)) == 1
    
    def test_prediction_performance(self, api_is_running, sample_features):
        """Test prediction response time"""
        payload = {"features": sample_features}
        
        start_time = time.time()
        response = requests.post(f"{API_URL}/api/v1/predict", json=payload)
        elapsed_time = time.time() - start_time
        
        assert response.status_code == 200
        assert elapsed_time < 1.0  # Should respond in less than 1 second


class TestAPIDocumentation:
    """Test API documentation endpoints"""
    
    def test_swagger_ui(self, api_is_running):
        """Test Swagger UI is accessible"""
        response = requests.get(f"{API_URL}/docs")
        assert response.status_code == 200
        assert "swagger" in response.text.lower() or "openapi" in response.text.lower()
    
    def test_openapi_json(self, api_is_running):
        """Test OpenAPI JSON schema"""
        response = requests.get(f"{API_URL}/openapi.json")
        assert response.status_code == 200
        
        schema = response.json()
        assert "openapi" in schema
        assert "paths" in schema


class TestCORS:
    """Test CORS configuration"""
    
    def test_cors_headers(self, api_is_running):
        """Test CORS headers are present"""
        response = requests.options(
            f"{API_URL}/api/v1/predict",
            headers={"Origin": "http://localhost:3000"}
        )
        
        # CORS headers should be present
        assert "access-control-allow-origin" in response.headers


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
