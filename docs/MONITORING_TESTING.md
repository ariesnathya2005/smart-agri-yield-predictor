# 🔍 Monitoring & Testing Guide

## 📊 Monitoring Stack

### Prometheus Metrics

The application exposes Prometheus metrics at `/metrics` endpoint.

**Available Metrics:**

1. **API Metrics**
   - `api_requests_total` - Total API requests by method, endpoint, status
   - `api_request_duration_seconds` - Request duration histogram
   - `api_errors_total` - Total errors by endpoint and error type
   - `active_requests` - Current number of active requests

2. **Model Metrics**
   - `model_predictions_total` - Total predictions by model version
   - `model_prediction_duration_seconds` - Prediction latency
   - `model_prediction_value` - Distribution of predicted values
   - `model_loaded` - Whether model is loaded (1) or not (0)

3. **Data Metrics**
   - `data_points_processed` - Total data points by pipeline stage
   - `data_quality_score` - Data quality score (0-1)

### Setup Monitoring

#### Option 1: Docker Compose (Recommended)

```bash
# Start full stack with monitoring
docker-compose up -d

# Access dashboards
# Prometheus: http://localhost:9090
# Grafana: http://localhost:3000 (admin/admin)
```

#### Option 2: Manual Setup

**1. Start Prometheus**
```bash
# Download Prometheus
# Edit monitoring/prometheus.yml
prometheus --config.file=monitoring/prometheus.yml
```

**2. Start Grafana**
```bash
# Download Grafana
# Start Grafana server
# Navigate to http://localhost:3000
# Add Prometheus data source
```

### Viewing Metrics

**Query Examples:**

```promql
# Request rate per second
rate(api_requests_total[5m])

# 95th percentile latency
histogram_quantile(0.95, rate(api_request_duration_seconds_bucket[5m]))

# Error rate
rate(api_errors_total[5m])

# Model prediction throughput
rate(model_predictions_total[1m])
```

---

## 🧪 Testing

### Running Tests

**All Tests:**
```bash
pytest tests/ -v
```

**With Coverage:**
```bash
pytest tests/ -v --cov=src --cov-report=html
# View coverage: open htmlcov/index.html
```

**Specific Test Files:**
```bash
# ETL tests
pytest tests/test_etl.py -v

# Model tests
pytest tests/test_models.py -v

# API tests (requires running server)
pytest tests/test_api.py -v
```

**By Test Markers:**
```bash
# Unit tests only
pytest -m unit

# Integration tests only
pytest -m integration

# Skip slow tests
pytest -m "not slow"
```

### Test Categories

#### 1. Unit Tests (`test_etl.py`, `test_models.py`)
- Data validation
- Feature engineering
- Model loading and inference
- Scaler transformations

#### 2. Integration Tests (`test_api.py`)
- API endpoint functionality
- Request/response validation
- Error handling
- Performance benchmarks

**Prerequisites for API Tests:**
```bash
# Terminal 1: Start API server
uvicorn src.backend.main:app --reload

# Terminal 2: Run tests
pytest tests/test_api.py -v
```

### Test Coverage

**Current Coverage:**
- ETL Pipeline: ~80%
- ML Models: ~85%
- API Endpoints: ~90%

**Generate Report:**
```bash
pytest --cov=src --cov-report=term --cov-report=html
```

---

## 🚨 Alerting

### Alert Rules

Configured in `monitoring/alerts.yml`:

1. **High Error Rate** - Triggers if error rate > 5%
2. **Slow API Response** - 95th percentile > 1 second
3. **Model Prediction Errors** - Prediction failures > 1%
4. **High CPU Usage** - CPU > 80% for 10 minutes
5. **High Memory Usage** - Memory > 85% for 10 minutes
6. **Disk Space Low** - Available space < 15%
7. **Model Not Loaded** - Model fails to load
8. **Unusual Predictions** - Predictions outside expected range

### Setting Up Alerts

**1. Alertmanager Configuration**

Create `monitoring/alertmanager.yml`:
```yaml
global:
  smtp_smarthost: 'smtp.gmail.com:587'
  smtp_from: 'alerts@yourapp.com'
  smtp_auth_username: 'your-email@gmail.com'
  smtp_auth_password: 'your-app-password'

route:
  receiver: 'team-email'
  group_by: ['alertname', 'severity']
  group_wait: 10s
  group_interval: 10s
  repeat_interval: 12h

receivers:
  - name: 'team-email'
    email_configs:
      - to: 'team@yourcompany.com'
```

**2. Start Alertmanager**
```bash
alertmanager --config.file=monitoring/alertmanager.yml
```

---

## 📈 Grafana Dashboards

### Import Pre-built Dashboards

**1. API Performance Dashboard**
- Request rate, latency, error rate
- Response time distribution
- Endpoint breakdown

**2. Model Monitoring Dashboard**
- Prediction throughput
- Prediction latency
- Prediction value distribution
- Model health status

**3. System Resources Dashboard**
- CPU, Memory, Disk usage
- Network I/O
- Container statistics

### Create Custom Dashboard

```json
{
  "dashboard": {
    "title": "Smart Agri Overview",
    "panels": [
      {
        "title": "API Request Rate",
        "targets": [{
          "expr": "rate(api_requests_total[5m])"
        }]
      },
      {
        "title": "Model Predictions",
        "targets": [{
          "expr": "rate(model_predictions_total[5m])"
        }]
      }
    ]
  }
}
```

---

## 🔍 Logging

### Log Configuration

**Structured JSON Logging:**
```python
from src.utils.logging_config import setup_logging

# Initialize logging
logger = setup_logging(
    log_level=logging.INFO,
    log_dir="logs",
    json_format=True
)

# Use logger
logger.info("Prediction completed", extra={
    "farm_id": "FARM_001",
    "predicted_yield": 4.25,
    "duration_ms": 45
})
```

### Log Aggregation

**Using ELK Stack:**

1. **Elasticsearch** - Store logs
2. **Logstash** - Process logs
3. **Kibana** - Visualize logs

**Example Filebeat Configuration:**
```yaml
filebeat.inputs:
  - type: log
    enabled: true
    paths:
      - /app/logs/*.log
    json.keys_under_root: true

output.elasticsearch:
  hosts: ["elasticsearch:9200"]

setup.kibana:
  host: "kibana:5601"
```

---

## 🎯 Performance Testing

### Load Testing with Locust

Create `tests/load_test.py`:
```python
from locust import HttpUser, task, between

class APIUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def predict(self):
        payload = {
            "features": {...},  # Your features
            "farm_id": "FARM_001"
        }
        self.client.post("/api/v1/predict", json=payload)
```

**Run Load Test:**
```bash
locust -f tests/load_test.py --host=http://localhost:8000
# Open http://localhost:8089
```

### Benchmarking

```bash
# Apache Bench
ab -n 1000 -c 10 -T application/json -p payload.json http://localhost:8000/api/v1/predict

# wrk
wrk -t 4 -c 100 -d 30s --latency http://localhost:8000/health
```

---

## 📊 Metrics Dashboard Examples

### Prometheus Queries

**API Performance:**
```promql
# Requests per second
sum(rate(api_requests_total[5m])) by (endpoint)

# Error percentage
sum(rate(api_errors_total[5m])) / sum(rate(api_requests_total[5m])) * 100

# Average latency
avg(rate(api_request_duration_seconds_sum[5m]) / rate(api_request_duration_seconds_count[5m]))
```

**Model Performance:**
```promql
# Predictions per minute
sum(rate(model_predictions_total[1m])) * 60

# Average prediction value
avg(rate(model_prediction_value_sum[5m]) / rate(model_prediction_value_count[5m]))

# Prediction latency percentiles
histogram_quantile(0.50, rate(model_prediction_duration_seconds_bucket[5m]))
histogram_quantile(0.95, rate(model_prediction_duration_seconds_bucket[5m]))
histogram_quantile(0.99, rate(model_prediction_duration_seconds_bucket[5m]))
```

---

## 🔧 Troubleshooting

### Common Issues

**1. Metrics Not Appearing**
```bash
# Check if metrics endpoint is accessible
curl http://localhost:8000/metrics

# Verify Prometheus is scraping
# Check Prometheus targets: http://localhost:9090/targets
```

**2. Tests Failing**
```bash
# Ensure model artifacts exist
ls src/ml/artifacts/

# Check Python dependencies
pip install -r tests/requirements.txt

# Verify API is running (for integration tests)
curl http://localhost:8000/health
```

**3. High Memory Usage**
```bash
# Check container stats
docker stats

# Restart services
docker-compose restart backend
```

---

## ✅ Monitoring Checklist

- [ ] Prometheus collecting metrics
- [ ] Grafana dashboards configured
- [ ] Alert rules defined
- [ ] Alertmanager sending notifications
- [ ] Logs being collected
- [ ] Tests passing
- [ ] Coverage > 80%
- [ ] Load testing completed
- [ ] Performance benchmarks documented

---

## 📚 Additional Resources

- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Tutorials](https://grafana.com/tutorials/)
- [pytest Documentation](https://docs.pytest.org/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)

---

**🎉 Your monitoring and testing infrastructure is complete!**
