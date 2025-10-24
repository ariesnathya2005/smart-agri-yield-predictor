
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict
import torch
import joblib
import numpy as np
from pathlib import Path
import time
from prometheus_client import make_asgi_app

app = FastAPI(title="Smart Agriculture Yield Predictor")

# Mount Prometheus metrics endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model at startup
MODEL_PATH = Path("src/ml/artifacts/yield_model.pt")
METADATA_PATH = Path("src/ml/artifacts/model_metadata.pkl")

model = None
scaler = None
feature_names = None

@app.on_event("startup")
async def load_model():
    """Load PyTorch model and scaler on startup"""
    global model, scaler, feature_names
    
    try:
        if MODEL_PATH.exists() and METADATA_PATH.exists():
            model = torch.jit.load(str(MODEL_PATH))
            model.eval()
            
            metadata = joblib.load(METADATA_PATH)
            scaler = metadata['scaler']
            feature_names = metadata['feature_names']
            
            print(f"✓ Model loaded from {MODEL_PATH}")
            print(f"✓ Features: {len(feature_names)}")
            
            # Set model loaded metric
            try:
                from src.utils.metrics import model_loaded as model_loaded_metric
                model_loaded_metric.set(1)
            except ImportError:
                pass
        else:
            print(f"⚠️  Model not found at {MODEL_PATH}")
    except Exception as e:
        print(f"⚠️  Error loading model: {e}")


class PredictionRequest(BaseModel):
    """Request schema for yield prediction"""
    features: Dict[str, float]
    farm_id: Optional[str] = None
    plot_id: Optional[str] = None


class PredictionResponse(BaseModel):
    """Response schema for yield prediction"""
    predicted_yield: float
    confidence_interval: Dict[str, float]
    farm_id: Optional[str] = None
    plot_id: Optional[str] = None


@app.get("/")
def read_root():
    return {
        "message": "Smart Agriculture Yield Predictor API 🚀",
        "model_loaded": model is not None,
        "endpoints": {
            "health": "/health",
            "predict": "/api/v1/predict",
            "docs": "/docs"
        }
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "features_count": len(feature_names) if feature_names else 0
    }


@app.post("/api/v1/predict", response_model=PredictionResponse)
async def predict_yield(request: PredictionRequest, req: Request):
    """Predict crop yield based on input features"""
    
    if model is None or scaler is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    start_time = time.time()
    
    try:
        # Extract features in correct order
        feature_values = []
        for feature_name in feature_names:
            if feature_name not in request.features:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Missing required feature: {feature_name}"
                )
            feature_values.append(request.features[feature_name])
        
        # Convert to numpy array and scale
        X = np.array([feature_values])
        X_scaled = scaler.transform(X)
        
        # Convert to tensor and predict
        X_tensor = torch.FloatTensor(X_scaled)
        
        with torch.no_grad():
            prediction = model(X_tensor).item()
        
        # Simple confidence interval (±10% for demo)
        confidence_lower = prediction * 0.9
        confidence_upper = prediction * 1.1
        
        # Log metrics
        duration_ms = (time.time() - start_time) * 1000
        try:
            from src.utils.metrics import model_predictions_total, model_prediction_duration_seconds, model_prediction_value
            model_predictions_total.labels(model_version="v1").inc()
            model_prediction_duration_seconds.labels(model_version="v1").observe(time.time() - start_time)
            model_prediction_value.observe(prediction)
        except ImportError:
            pass
        
        return PredictionResponse(
            predicted_yield=round(prediction, 2),
            confidence_interval={
                "lower": round(confidence_lower, 2),
                "upper": round(confidence_upper, 2)
            },
            farm_id=request.farm_id,
            plot_id=request.plot_id
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")