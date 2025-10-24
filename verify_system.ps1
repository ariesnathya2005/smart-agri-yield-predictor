# System Verification Script
# Run this to verify all components are working

Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host " Smart Agriculture Yield Predictor - System Verification" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

$results = @()

# Function to test endpoint
function Test-Endpoint {
    param($Name, $Url, $Method = "GET", $Body = $null)
    
    Write-Host "Testing: $Name" -ForegroundColor Yellow
    try {
        if ($Method -eq "POST") {
            $response = Invoke-RestMethod -Uri $Url -Method $Method -Body $Body -ContentType "application/json" -TimeoutSec 5
        } else {
            $response = Invoke-RestMethod -Uri $Url -Method $Method -TimeoutSec 5
        }
        Write-Host "  ✅ PASS" -ForegroundColor Green
        return @{Test = $Name; Status = "PASS"; Response = $response}
    }
    catch {
        Write-Host "  ❌ FAIL: $($_.Exception.Message)" -ForegroundColor Red
        return @{Test = $Name; Status = "FAIL"; Error = $_.Exception.Message}
    }
}

# Function to test Docker service
function Test-DockerService {
    param($ServiceName)
    
    Write-Host "Testing: Docker service '$ServiceName'" -ForegroundColor Yellow
    try {
        $status = docker-compose ps $ServiceName 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  ✅ PASS" -ForegroundColor Green
            return @{Test = "Docker: $ServiceName"; Status = "PASS"}
        } else {
            Write-Host "  ❌ FAIL: Service not running" -ForegroundColor Red
            return @{Test = "Docker: $ServiceName"; Status = "FAIL"}
        }
    }
    catch {
        Write-Host "  ❌ FAIL: $($_.Exception.Message)" -ForegroundColor Red
        return @{Test = "Docker: $ServiceName"; Status = "FAIL"}
    }
}

Write-Host "`n[1/6] Checking Docker Services..." -ForegroundColor Cyan
Write-Host "-" * 70

$services = @("backend", "database", "mlflow", "prometheus", "grafana", "node-exporter")
foreach ($service in $services) {
    $results += Test-DockerService $service
}

Write-Host "`n[2/6] Testing Backend Endpoints..." -ForegroundColor Cyan
Write-Host "-" * 70

# Test health endpoint
$results += Test-Endpoint "Backend Health Check" "http://localhost:8000/health"

# Test root endpoint
$results += Test-Endpoint "Backend Root" "http://localhost:8000/"

# Test metrics endpoint
$results += Test-Endpoint "Prometheus Metrics" "http://localhost:8000/metrics"

Write-Host "`n[3/6] Testing Prediction API..." -ForegroundColor Cyan
Write-Host "-" * 70

$predictionBody = @{
    temperature_avg = 25.0
    rainfall_mm = 120.0
    soil_moisture = 0.45
    crop_type = "corn"
    region = "north"
    humidity = 65.0
    ndvi = 0.75
    soil_ph = 6.5
    gdd = 2000.0
} | ConvertTo-Json

$results += Test-Endpoint "Make Prediction" "http://localhost:8000/api/v1/predict" -Method "POST" -Body $predictionBody

Write-Host "`n[4/6] Testing Monitoring Services..." -ForegroundColor Cyan
Write-Host "-" * 70

$results += Test-Endpoint "Prometheus UI" "http://localhost:9090"
$results += Test-Endpoint "Grafana UI" "http://localhost:3001"

Write-Host "`n[5/6] Testing Frontend..." -ForegroundColor Cyan
Write-Host "-" * 70

try {
    $response = Invoke-WebRequest -Uri "http://localhost:3000" -TimeoutSec 5 -UseBasicParsing
    if ($response.StatusCode -eq 200) {
        Write-Host "Testing: Frontend Dashboard" -ForegroundColor Yellow
        Write-Host "  ✅ PASS" -ForegroundColor Green
        $results += @{Test = "Frontend Dashboard"; Status = "PASS"}
    }
}
catch {
    Write-Host "Testing: Frontend Dashboard" -ForegroundColor Yellow
    Write-Host "  ⚠️  SKIP: Not running (run 'npm start' in frontend directory)" -ForegroundColor DarkYellow
    $results += @{Test = "Frontend Dashboard"; Status = "SKIP"}
}

Write-Host "`n[6/6] Checking File System..." -ForegroundColor Cyan
Write-Host "-" * 70

$files = @(
    "src\ml\artifacts\yield_model.pt",
    "src\ml\artifacts\model_metadata.pkl",
    "data\smart_agri_data.csv",
    "docker-compose.yml",
    ".github\workflows\ci-cd.yml",
    "tests\test_api.py",
    "monitoring\prometheus.yml"
)

foreach ($file in $files) {
    Write-Host "Checking: $file" -ForegroundColor Yellow
    if (Test-Path $file) {
        Write-Host "  ✅ EXISTS" -ForegroundColor Green
        $results += @{Test = "File: $file"; Status = "EXISTS"}
    } else {
        Write-Host "  ❌ MISSING" -ForegroundColor Red
        $results += @{Test = "File: $file"; Status = "MISSING"}
    }
}

# Summary
Write-Host "`n" + ("=" * 70) -ForegroundColor Cyan
Write-Host " VERIFICATION SUMMARY" -ForegroundColor Cyan
Write-Host ("=" * 70) -ForegroundColor Cyan

$passed = ($results | Where-Object { $_.Status -eq "PASS" -or $_.Status -eq "EXISTS" }).Count
$failed = ($results | Where-Object { $_.Status -eq "FAIL" -or $_.Status -eq "MISSING" }).Count
$skipped = ($results | Where-Object { $_.Status -eq "SKIP" }).Count
$total = $results.Count

Write-Host "`nTotal Tests: $total" -ForegroundColor White
Write-Host "Passed:      $passed" -ForegroundColor Green
Write-Host "Failed:      $failed" -ForegroundColor Red
Write-Host "Skipped:     $skipped" -ForegroundColor DarkYellow

$successRate = [math]::Round(($passed / ($total - $skipped)) * 100, 2)
Write-Host "`nSuccess Rate: $successRate%" -ForegroundColor $(if ($successRate -gt 90) { "Green" } elseif ($successRate -gt 70) { "Yellow" } else { "Red" })

if ($failed -eq 0) {
    Write-Host "`n🎉 ALL TESTS PASSED! System is fully operational." -ForegroundColor Green
} elseif ($failed -le 3) {
    Write-Host "`n⚠️  Some tests failed. Please check the output above." -ForegroundColor Yellow
} else {
    Write-Host "`n❌ Multiple tests failed. Please review the system setup." -ForegroundColor Red
}

Write-Host "`n" + ("=" * 70) -ForegroundColor Cyan
Write-Host " NEXT STEPS" -ForegroundColor Cyan
Write-Host ("=" * 70) -ForegroundColor Cyan

Write-Host "`n1. If frontend is skipped, start it with:" -ForegroundColor White
Write-Host "   cd src\frontend\yield-dashboard" -ForegroundColor DarkGray
Write-Host "   npm start" -ForegroundColor DarkGray

Write-Host "`n2. Access the application:" -ForegroundColor White
Write-Host "   Frontend:    http://localhost:3000" -ForegroundColor DarkGray
Write-Host "   Backend:     http://localhost:8000" -ForegroundColor DarkGray
Write-Host "   API Docs:    http://localhost:8000/docs" -ForegroundColor DarkGray
Write-Host "   Prometheus:  http://localhost:9090" -ForegroundColor DarkGray
Write-Host "   Grafana:     http://localhost:3001 (admin/admin)" -ForegroundColor DarkGray

Write-Host "`n3. Run the test suite:" -ForegroundColor White
Write-Host "   pytest tests/ -v --cov=src" -ForegroundColor DarkGray

Write-Host "`n4. View documentation:" -ForegroundColor White
Write-Host "   - SYSTEM_STATUS.md (Complete system overview)" -ForegroundColor DarkGray
Write-Host "   - docs/QUICKSTART_COMPLETE.md (Quick start guide)" -ForegroundColor DarkGray
Write-Host "   - docs/MONITORING_TESTING.md (Monitoring & testing)" -ForegroundColor DarkGray

Write-Host "`n" + ("=" * 70) -ForegroundColor Cyan
Write-Host ""
