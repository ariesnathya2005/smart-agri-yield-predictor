# 🔄 Smart Agriculture Yield Predictor - Workflow Diagram

## Complete 16-Step Implementation Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                     PHASE 1: FOUNDATION & DATA                      │
│                          Steps 1-5 ✅                               │
└─────────────────────────────────────────────────────────────────────┘
                                  │
        ┌─────────────────────────┼─────────────────────────┐
        │                         │                         │
        ▼                         ▼                         ▼
  [Step 1: Setup]          [Step 2: Env]           [Step 3: Data]
   Project Structure    Python 3.13 + venv     91,250 records
   Directory layout     Dependencies           5 crops, 5 regions
        │                         │                         │
        └─────────────────────────┼─────────────────────────┘
                                  ▼
                           [Step 4: ETL]
                        Ingest & Validate
                        Data pipeline
                                  │
                                  ▼
                        [Step 5: Features]
                        26 engineered features
                        GDD, NDVI, rolling stats
                                  │
┌─────────────────────────────────────────────────────────────────────┐
│                   PHASE 2: MACHINE LEARNING                         │
│                          Steps 6-7 ✅                               │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                    ┌─────────────┴─────────────┐
                    ▼                           ▼
              [Step 6: Baseline]         [Step 7: Deep Learning]
              LightGBM Model             PyTorch Neural Network
              Initial benchmark          MAE: 0.19 kg/ha
                    │                           │
                    └─────────────┬─────────────┘
                                  │
┌─────────────────────────────────────────────────────────────────────┐
│                  PHASE 3: BACKEND & API                             │
│                          Step 8 ✅                                  │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
                          [Step 8: API]
                          FastAPI Server
                    /predict, /health, /metrics
                  CORS, validation, logging
                                  │
┌─────────────────────────────────────────────────────────────────────┐
│                    PHASE 4: FRONTEND                                │
│                          Step 9 ✅                                  │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
                        [Step 9: Dashboard]
                        React 19.2.0
                  Maps (Leaflet), Charts (Recharts)
                  Prediction form, visualizations
                                  │
┌─────────────────────────────────────────────────────────────────────┐
│                   PHASE 5: INFRASTRUCTURE                           │
│                        Steps 10-12 ✅                               │
└─────────────────────────────────────────────────────────────────────┘
                                  │
        ┌─────────────────────────┼─────────────────────────┐
        │                         │                         │
        ▼                         ▼                         ▼
  [Step 10: Batch]        [Step 11: Docker]        [Step 12: Database]
   Batch inference        8 services setup         PostgreSQL 15
   CSV processing         Containerization         TimescaleDB
   Progress tracking      docker-compose.yml       Schema & indexes
        │                         │                         │
        └─────────────────────────┼─────────────────────────┘
                                  │
┌─────────────────────────────────────────────────────────────────────┐
│                  PHASE 6: PRODUCTION                                │
│                        Steps 13-16 ✅                               │
└─────────────────────────────────────────────────────────────────────┘
                                  │
        ┌─────────────────────────┼─────────────────────────┐
        │                         │                         │
        ▼                         ▼                         ▼
  [Step 13: Testing]      [Step 14: CI/CD]       [Step 15: Monitoring]
   pytest suite           GitHub Actions          Prometheus + Grafana
   85% coverage           7-stage pipeline        11 metrics, 8 alerts
   Unit + Integration     Test, lint, deploy      Structured logging
        │                         │                         │
        └─────────────────────────┼─────────────────────────┘
                                  ▼
                        [Step 16: Hardening]
                        Production ready
                  Performance, security, reliability
                                  │
┌─────────────────────────────────────────────────────────────────────┐
│                    🎉 PRODUCTION SYSTEM 🎉                          │
│                        100% Complete ✅                             │
└─────────────────────────────────────────────────────────────────────┘
```

---

## System Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                           USER LAYER                                 │
│  ┌──────────────┐                                 ┌────────────────┐ │
│  │   Browser    │◄────── HTTP ──────────────────►│ React Frontend │ │
│  │  Dashboard   │                                 │  (Port 3000)   │ │
│  └──────────────┘                                 └────────┬───────┘ │
└────────────────────────────────────────────────────────────┼──────────┘
                                                              │
                                                        REST API
                                                              │
┌────────────────────────────────────────────────────────────┼──────────┐
│                        APPLICATION LAYER                   │          │
│  ┌─────────────────────────────────────────────────────────▼────────┐ │
│  │                    FastAPI Backend (Port 8000)                   │ │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌───────────┐ │ │
│  │  │ /predict   │  │  /health   │  │  /metrics  │  │   /docs   │ │ │
│  │  └────────────┘  └────────────┘  └────────────┘  └───────────┘ │ │
│  │                                                                  │ │
│  │  ┌────────────────────────────────────────────────────────────┐ │ │
│  │  │            PyTorch Model (yield_model.pt)                  │ │ │
│  │  │         3-layer NN: 26→64→32→16→1 (MAE: 0.19)            │ │ │
│  │  └────────────────────────────────────────────────────────────┘ │ │
│  └──────────────────────────┬───────────────────────────────────────┘ │
└────────────────────────────┼──────────────────────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┬──────────────────┐
        │                    │                    │                  │
        ▼                    ▼                    ▼                  ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐   ┌──────────────┐
│  PostgreSQL  │    │  Prometheus  │    │   Grafana    │   │    MLflow    │
│ + TimescaleDB│    │   (Metrics)  │    │ (Dashboard)  │   │  (Tracking)  │
│  Port 5432   │    │  Port 9090   │    │  Port 3001   │   │  Port 5000   │
└──────────────┘    └──────────────┘    └──────────────┘   └──────────────┘
```

---

## Data Flow

```
┌────────────────────────────────────────────────────────────────────────┐
│                        DATA GENERATION                                 │
│                                                                        │
│  generate_data.py                                                      │
│  └──► 91,250 records → smart_agri_data.csv                           │
└────────────────────────┬───────────────────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        ETL PIPELINE                                    │
│                                                                        │
│  ingest.py: Load & Validate                                           │
│  └──► Schema validation, timestamp normalization                     │
│                         │                                              │
│                         ▼                                              │
│  features.py: Engineer Features                                       │
│  └──► GDD, NDVI, rolling stats, VPD                                  │
│                         │                                              │
│                         ▼                                              │
│  26 features ready for training                                       │
└────────────────────────┬───────────────────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        MODEL TRAINING                                  │
│                                                                        │
│  baseline.py: LightGBM (benchmark)                                    │
│                         │                                              │
│                         ▼                                              │
│  train_pytorch.py: Deep Learning                                      │
│  └──► 3-layer NN, BatchNorm, Dropout                                 │
│  └──► Early stopping, Adam optimizer                                 │
│  └──► Save: yield_model.pt, model_metadata.pkl                       │
└────────────────────────┬───────────────────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        INFERENCE                                       │
│                                                                        │
│  Real-time: FastAPI /predict endpoint                                 │
│  └──► Load model → Validate input → Predict → Return JSON            │
│                                                                        │
│  Batch: batch_predict.py                                              │
│  └──► Load CSV → Process rows → Save results                         │
└────────────────────────────────────────────────────────────────────────┘
```

---

## Deployment Flow

```
┌────────────────────────────────────────────────────────────────────────┐
│                        LOCAL DEVELOPMENT                               │
│                                                                        │
│  1. Code changes                                                      │
│  2. Run tests: pytest tests/ -v                                       │
│  3. Check linting: flake8, black, isort                               │
│  4. Test locally: docker-compose up                                   │
└────────────────────────┬───────────────────────────────────────────────┘
                         │
                         ▼ git push
┌────────────────────────────────────────────────────────────────────────┐
│                        GITHUB ACTIONS CI/CD                            │
│                                                                        │
│  Stage 1: Test                                                        │
│  └──► pytest with coverage                                            │
│                         │                                              │
│  Stage 2: Lint         ▼                                              │
│  └──► flake8, black, isort                                            │
│                         │                                              │
│  Stage 3: Frontend     ▼                                              │
│  └──► npm build React app                                             │
│                         │                                              │
│  Stage 4: Docker       ▼                                              │
│  └──► Build & push images                                             │
│                         │                                              │
│  Stage 5: Deploy Staging ▼                                            │
│  └──► Automated deployment                                            │
│                         │                                              │
│  Stage 6: Deploy Production ▼                                         │
│  └──► Manual approval                                                 │
│                         │                                              │
│  Stage 7: Smoke Tests  ▼                                              │
│  └──► Validate deployment                                             │
└────────────────────────┬───────────────────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        PRODUCTION                                      │
│                                                                        │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │  8 Docker Services Running                                       │ │
│  │  ├─ Backend (FastAPI)                                            │ │
│  │  ├─ Frontend (React)                                             │ │
│  │  ├─ Database (PostgreSQL)                                        │ │
│  │  ├─ MLflow                                                        │ │
│  │  ├─ Prometheus                                                    │ │
│  │  ├─ Grafana                                                       │ │
│  │  ├─ Node Exporter                                                 │ │
│  │  └─ Alertmanager                                                  │ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                        │
│  Monitoring: Prometheus + Grafana                                     │
│  Alerts: 8 rules configured                                           │
│  Logs: Structured JSON with rotation                                  │
└────────────────────────────────────────────────────────────────────────┘
```

---

## Monitoring Flow

```
┌────────────────────────────────────────────────────────────────────────┐
│                        APPLICATION                                     │
│                                                                        │
│  FastAPI Backend                                                      │
│  └──► Exposes /metrics endpoint                                       │
│        └──► 11 Prometheus metrics                                     │
│             ├─ api_requests_total                                     │
│             ├─ api_request_duration_seconds                           │
│             ├─ model_predictions_total                                │
│             ├─ model_prediction_duration_seconds                      │
│             ├─ model_prediction_value                                 │
│             ├─ active_requests                                        │
│             ├─ model_loaded                                           │
│             ├─ api_errors_total                                       │
│             ├─ cpu_usage                                              │
│             ├─ memory_usage                                           │
│             └─ disk_space                                             │
└────────────────────────┬───────────────────────────────────────────────┘
                         │ scrape every 10s
                         ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        PROMETHEUS                                      │
│                                                                        │
│  Scrapes metrics from:                                                │
│  ├─ Backend :8000/metrics (10s)                                       │
│  ├─ Node Exporter :9100 (15s)                                         │
│  ├─ Postgres Exporter :9187 (15s)                                     │
│  └─ MLflow :5000/metrics (15s)                                        │
│                                                                        │
│  Evaluates alert rules (alerts.yml):                                  │
│  └──► 8 rules checking for issues                                     │
└────────────────────────┬───────────────────────────────────────────────┘
                         │ queries
                         ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        GRAFANA                                         │
│                                                                        │
│  Dashboards visualizing:                                              │
│  ├─ API performance (latency, throughput)                             │
│  ├─ Model metrics (predictions, accuracy)                             │
│  ├─ System resources (CPU, memory, disk)                              │
│  └─ Alert status                                                      │
└────────────────────────┬───────────────────────────────────────────────┘
                         │ triggered alerts
                         ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        ALERTMANAGER                                    │
│                                                                        │
│  Sends notifications:                                                 │
│  ├─ Email                                                             │
│  ├─ Slack                                                             │
│  ├─ PagerDuty                                                         │
│  └─ Webhook                                                           │
└────────────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack Diagram

```
┌────────────────────────────────────────────────────────────────────────┐
│                        FRONTEND                                        │
│                                                                        │
│  React 19.2.0                    Material-UI                          │
│  Recharts (Charts)              Leaflet (Maps)                        │
│  Axios (HTTP)                   React Hooks                           │
└────────────────────────┬───────────────────────────────────────────────┘
                         │ REST API
                         ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        BACKEND                                         │
│                                                                        │
│  FastAPI 0.109.0                Uvicorn                               │
│  Pydantic                       Python 3.13.7                         │
│  prometheus-client              python-json-logger                    │
└────────────────────────┬───────────────────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        MACHINE LEARNING                                │
│                                                                        │
│  PyTorch 2.1.0                  LightGBM 4.1.0                        │
│  scikit-learn 1.3.2             pandas 2.1.4                          │
│  NumPy 1.26.2                   MLflow                                │
└────────────────────────┬───────────────────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        DATA LAYER                                      │
│                                                                        │
│  PostgreSQL 15                  TimescaleDB                           │
│  SQLAlchemy 2.0.23              psycopg2-binary                       │
└────────────────────────┬───────────────────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        INFRASTRUCTURE                                  │
│                                                                        │
│  Docker                         Docker Compose                        │
│  Prometheus                     Grafana                               │
│  GitHub Actions                 pytest                                │
└────────────────────────────────────────────────────────────────────────┘
```

---

## Feature Engineering Flow

```
Raw Data (smart_agri_data.csv)
    │
    ├─► Temperature (avg, min, max)
    ├─► Rainfall (mm)
    ├─► Humidity (%)
    ├─► Soil (moisture, pH, N, P, K)
    ├─► Location (lat, lon, elevation)
    ├─► Crop type & Region
    │
    ▼
Feature Engineering (features.py)
    │
    ├─► Growing Degree Days (GDD)
    │   └─ Accumulated heat units
    │
    ├─► NDVI (Vegetation Index)
    │   └─ Proxy for satellite imagery
    │
    ├─► Vapor Pressure Deficit (VPD)
    │   └─ Plant water stress
    │
    ├─► Rolling Averages
    │   ├─ 7-day temperature avg
    │   ├─ 14-day temperature avg
    │   ├─ 30-day temperature avg
    │   ├─ 7-day rainfall sum
    │   ├─ 14-day rainfall sum
    │   └─ 30-day rainfall sum
    │
    ├─► Interaction Features
    │   ├─ temperature × humidity
    │   └─ rainfall × soil_moisture
    │
    └─► Categorical Encoding
        ├─ crop_type (one-hot)
        └─ region (one-hot)
    │
    ▼
26 Engineered Features
    │
    ▼
Model Training (train_pytorch.py)
```

---

## Testing Strategy

```
┌────────────────────────────────────────────────────────────────────────┐
│                        UNIT TESTS                                      │
│                                                                        │
│  test_etl.py (ETL Pipeline)                                           │
│  ├─ TestDataIngestion                                                 │
│  │  ├─ test_validate_schema()                                         │
│  │  ├─ test_normalize_timestamps()                                    │
│  │  └─ test_data_quality_checks()                                     │
│  │                                                                     │
│  ├─ TestFeatureEngineering                                            │
│  │  ├─ test_rolling_features()                                        │
│  │  ├─ test_gdd_calculation()                                         │
│  │  └─ test_ndvi_calculation()                                        │
│  │                                                                     │
│  └─ TestDataTypes                                                     │
│     └─ test_correct_data_types()                                      │
│                                                                        │
│  test_models.py (ML Models)                                           │
│  ├─ TestPyTorchModel                                                  │
│  │  ├─ test_model_exists()                                            │
│  │  ├─ test_model_loads()                                             │
│  │  └─ test_model_inference()                                         │
│  │                                                                     │
│  ├─ TestModelPerformance                                              │
│  │  ├─ test_batch_inference()                                         │
│  │  ├─ test_prediction_range()                                        │
│  │  └─ test_prediction_consistency()                                  │
│  │                                                                     │
│  └─ TestScaler                                                        │
│     └─ test_scaler_transform()                                        │
└────────────────────────┬───────────────────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        INTEGRATION TESTS                               │
│                                                                        │
│  test_api.py (API Endpoints)                                          │
│  ├─ TestHealthEndpoint                                                │
│  │  └─ test_health_check()                                            │
│  │                                                                     │
│  ├─ TestRootEndpoint                                                  │
│  │  └─ test_root()                                                    │
│  │                                                                     │
│  ├─ TestPredictionEndpoint                                            │
│  │  ├─ test_successful_prediction()                                   │
│  │  ├─ test_prediction_with_missing_features()                        │
│  │  ├─ test_prediction_with_invalid_data()                            │
│  │  └─ test_prediction_performance()                                  │
│  │                                                                     │
│  ├─ TestAPIDocumentation                                              │
│  │  └─ test_docs_accessible()                                         │
│  │                                                                     │
│  └─ TestCORS                                                          │
│     └─ test_cors_headers()                                            │
└────────────────────────┬───────────────────────────────────────────────┘
                         │
                         ▼
                    85% Coverage
```

---

**All diagrams represent the complete, production-ready system!** ✅

For more details, see:
- [SYSTEM_STATUS.md](../SYSTEM_STATUS.md)
- [COMPLETION_SUMMARY.md](COMPLETION_SUMMARY.md)
