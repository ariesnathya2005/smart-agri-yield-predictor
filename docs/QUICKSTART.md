# 🚀 Quick Start Guide - Smart Agriculture Yield Predictor API

## Start the API Server

Open a PowerShell terminal and run:

```powershell
# Activate virtual environment
. .\.venv\Scripts\Activate.ps1

# Start the FastAPI server
uvicorn src.backend.main:app --reload
```

You should see:
```
✓ Model loaded from src\ml\artifacts\yield_model.pt
✓ Features: 22
INFO:     Uvicorn running on http://127.0.0.1:8000
```

## Test the API

### Option 1: Interactive API Documentation
Open your browser and go to:
- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

You can test the endpoints directly from the browser!

### Option 2: PowerShell Script
Open a **new terminal** and run:
```powershell
. scripts\test_api.ps1
```

### Option 3: Generate Test Request
```powershell
. .\.venv\Scripts\Activate.ps1
python scripts\generate_test_request.py
```
Then copy and paste the generated curl/PowerShell command.

### Option 4: Manual Test
```powershell
# Test health
Invoke-RestMethod -Uri "http://127.0.0.1:8000/health"

# Test prediction
$body = @{
    features = @{
        temperature = 25.5
        rainfall = 45.2
        humidity = 65.0
        ndvi = 0.75
        soil_moisture = 35.0
        soil_ph = 6.5
        latitude = 40.7128
        longitude = -74.0060
        temp_roll_7d = 24.8
        temp_roll_14d = 25.1
        temp_roll_30d = 24.5
        rain_roll_7d = 42.0
        rain_roll_14d = 43.5
        rain_roll_30d = 44.2
        ndvi_roll_7d = 0.73
        ndvi_roll_14d = 0.74
        ndvi_roll_30d = 0.72
        gdd = 1250.5
        ndvi_peak = 0.82
        ndvi_slope = 0.05
        soil_moisture_avg = 34.5
        soil_ph_bucket = 6.0
    }
    farm_id = "FARM_001"
    plot_id = "PLOT_01"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/predict" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body | ConvertTo-Json
```

## Expected Response

```json
{
  "predicted_yield": 4.25,
  "confidence_interval": {
    "lower": 3.83,
    "upper": 4.68
  },
  "farm_id": "FARM_001",
  "plot_id": "PLOT_01"
}
```

## Troubleshooting

### Server won't start
- Make sure virtual environment is activated
- Check if port 8000 is already in use: `Get-NetTCPConnection -LocalPort 8000`
- Verify model files exist: `ls src\ml\artifacts`

### Model not loaded
- Check if training was completed: `ls src\ml\artifacts\yield_model.pt`
- Re-run training if needed: `python src\ml\train_pytorch.py`

### Connection refused
- Make sure server is running in another terminal
- Check the server URL: http://127.0.0.1:8000
- Try accessing http://127.0.0.1:8000/docs in browser

## What's Next?

Now that the API is working, you can:

1. **Build the Frontend Dashboard** (Step 9)
   - React UI with map visualization
   - Charts for yield trends
   - Prediction form
   
2. **Test with Real Data**
   - Load actual farm data
   - Validate predictions
   
3. **Deploy to Production**
   - Dockerize the application
   - Set up CI/CD pipeline
   - Deploy to cloud (AWS/GCP)

---

**Pro Tip**: Keep the API docs open (http://127.0.0.1:8000/docs) - it's the easiest way to test the API interactively!
