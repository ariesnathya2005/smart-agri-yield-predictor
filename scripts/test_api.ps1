# Test Prediction Request
# Copy and paste this in a PowerShell terminal while the server is running

$headers = @{
    "Content-Type" = "application/json"
}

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

# Test health endpoint
Write-Host "`n📊 Testing /health endpoint..." -ForegroundColor Cyan
try {
    $response = Invoke-RestMethod -Uri "http://127.0.0.1:8000/health" -Method GET
    $response | ConvertTo-Json
} catch {
    Write-Host "❌ Health check failed: $_" -ForegroundColor Red
}

# Test prediction endpoint
Write-Host "`n🔮 Testing /api/v1/predict endpoint..." -ForegroundColor Cyan
try {
    $response = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/predict" -Method POST -Headers $headers -Body $body
    Write-Host "✅ Prediction successful!" -ForegroundColor Green
    $response | ConvertTo-Json
} catch {
    Write-Host "❌ Prediction failed: $_" -ForegroundColor Red
}
