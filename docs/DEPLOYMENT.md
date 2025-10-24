# 🚀 Deployment Guide - Smart Agriculture Yield Predictor

## Complete Deployment Steps

This guide covers deploying the full stack application with Docker, database, and monitoring.

---

## 📋 Prerequisites

- Docker & Docker Compose installed
- Git repository cloned
- Model artifacts trained (`yield_model.pt`, `model_metadata.pkl`)

---

## 🏗️ Architecture Overview

```
┌─────────────────┐
│   Frontend      │  (React + Nginx on port 80)
│   Dashboard     │
└────────┬────────┘
         │
┌────────▼────────┐
│   Backend API   │  (FastAPI on port 8000)
│   + ML Model    │
└────────┬────────┘
         │
┌────────▼────────┐
│   PostgreSQL    │  (TimescaleDB on port 5432)
│   + MLflow      │  (Tracking on port 5000)
└─────────────────┘
```

---

## 🐳 Docker Deployment

### 1. Build and Start All Services

```bash
# Build and start all containers
docker-compose up -d

# View logs
docker-compose logs -f

# Check status
docker-compose ps
```

### 2. Verify Services

```bash
# Backend API
curl http://localhost:8000/health

# Frontend
curl http://localhost/

# Database
docker exec -it agri-database psql -U agri_user -d smart_agri

# MLflow
curl http://localhost:5000
```

### 3. Stop Services

```bash
# Stop all containers
docker-compose down

# Stop and remove volumes (WARNING: deletes data)
docker-compose down -v
```

---

## 💻 Local Development Setup

### Backend API

```powershell
# Activate virtual environment
. .\.venv\Scripts\Activate.ps1

# Start FastAPI server
uvicorn src.backend.main:app --reload

# API available at: http://127.0.0.1:8000
# Docs at: http://127.0.0.1:8000/docs
```

### Frontend Dashboard

```powershell
# Navigate to frontend
cd src\frontend\yield-dashboard

# Start development server
npm start

# Dashboard at: http://localhost:3000
```

### Testing

```powershell
# Test API endpoints
. scripts\test_api.ps1

# Run batch prediction
python src\etl\batch_predict.py --generate-sample

# Run unit tests (if available)
pytest tests/
```

---

## 🗄️ Database Setup

### Manual Database Initialization

```bash
# Connect to database
docker exec -it agri-database psql -U agri_user -d smart_agri

# Run initialization script
\i /docker-entrypoint-initdb.d/init.sql

# List tables
\dt

# Query farms
SELECT * FROM farms;
```

### Backup Database

```bash
# Create backup
docker exec agri-database pg_dump -U agri_user smart_agri > backup.sql

# Restore backup
docker exec -i agri-database psql -U agri_user smart_agri < backup.sql
```

---

## 📊 MLflow Tracking

### Access MLflow UI

```
http://localhost:5000
```

### Log Experiments

```python
import mlflow

mlflow.set_tracking_uri("http://localhost:5000")
mlflow.set_experiment("yield-prediction")

with mlflow.start_run():
    mlflow.log_param("model_type", "pytorch")
    mlflow.log_metric("mae", 0.19)
    mlflow.pytorch.log_model(model, "model")
```

---

## ☁️ Cloud Deployment (AWS)

### Prerequisites

- AWS CLI configured
- ECR repository created
- ECS cluster set up

### 1. Build and Push Docker Images

```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build backend
docker build -t smart-agri-backend:latest -f src/backend/Dockerfile .

# Tag and push
docker tag smart-agri-backend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/smart-agri-backend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/smart-agri-backend:latest

# Repeat for frontend
docker build -t smart-agri-frontend:latest -f src/frontend/yield-dashboard/Dockerfile src/frontend/yield-dashboard
docker tag smart-agri-frontend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/smart-agri-frontend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/smart-agri-frontend:latest
```

### 2. Set Up RDS Database

```bash
# Create PostgreSQL RDS instance
aws rds create-db-instance \
    --db-instance-identifier smart-agri-db \
    --db-instance-class db.t3.micro \
    --engine postgres \
    --master-username agri_user \
    --master-user-password <strong-password> \
    --allocated-storage 20

# Get connection endpoint
aws rds describe-db-instances --db-instance-identifier smart-agri-db
```

### 3. Deploy to ECS

```bash
# Create task definition
aws ecs register-task-definition --cli-input-json file://ecs-task-definition.json

# Create service
aws ecs create-service \
    --cluster smart-agri-cluster \
    --service-name smart-agri-backend \
    --task-definition smart-agri-backend:1 \
    --desired-count 2 \
    --launch-type FARGATE
```

---

## 🔧 Environment Variables

### Backend (.env)

```bash
DATABASE_URL=postgresql://agri_user:password@localhost:5432/smart_agri
MODEL_PATH=src/ml/artifacts/yield_model.pt
METADATA_PATH=src/ml/artifacts/model_metadata.pkl
MLFLOW_TRACKING_URI=http://localhost:5000
LOG_LEVEL=INFO
```

### Frontend (.env)

```bash
REACT_APP_API_URL=http://localhost:8000
REACT_APP_MAPBOX_TOKEN=<your-mapbox-token>
```

---

## 📈 Monitoring & Logging

### View Logs

```bash
# Backend logs
docker logs -f agri-backend

# Frontend logs
docker logs -f agri-frontend

# Database logs
docker logs -f agri-database

# All logs
docker-compose logs -f
```

### Health Checks

```bash
# Check all services
curl http://localhost:8000/health
curl http://localhost/
curl http://localhost:5000/health
```

---

## 🔐 Security Checklist

- [ ] Change default database passwords
- [ ] Enable SSL/TLS certificates
- [ ] Set up firewall rules
- [ ] Configure CORS properly
- [ ] Enable authentication/authorization
- [ ] Encrypt sensitive environment variables
- [ ] Regular security updates
- [ ] Enable rate limiting
- [ ] Set up VPC/security groups (cloud)
- [ ] Regular backups

---

## 🎯 Performance Optimization

### Backend

```python
# Use Gunicorn for production
gunicorn src.backend.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000
```

### Frontend

```bash
# Production build
npm run build

# Serve with nginx
docker build -f Dockerfile -t smart-agri-frontend:prod .
```

### Database

```sql
-- Create indexes
CREATE INDEX idx_predictions_farm_date ON predictions(farm_id, predicted_at DESC);

-- Analyze tables
ANALYZE predictions;

-- Vacuum tables
VACUUM ANALYZE;
```

---

## 🐛 Troubleshooting

### Backend won't start

```bash
# Check logs
docker logs agri-backend

# Verify model files exist
docker exec agri-backend ls -la src/ml/artifacts/

# Test model loading
docker exec agri-backend python -c "import torch; torch.jit.load('src/ml/artifacts/yield_model.pt')"
```

### Frontend can't connect to backend

```bash
# Check CORS settings in backend
# Verify API_URL in frontend

# Test API from container
docker exec agri-frontend wget -O- http://backend:8000/health
```

### Database connection errors

```bash
# Check database is running
docker ps | grep agri-database

# Test connection
docker exec agri-database pg_isready -U agri_user

# View connection errors
docker logs agri-database
```

---

## 📊 Batch Inference

### Run Batch Predictions

```bash
# Generate sample batch
python src/etl/batch_predict.py --generate-sample

# Process existing file
python src/etl/batch_predict.py \
    --input data/processed/batch_input.csv \
    --output data/processed/batch_predictions.csv

# Docker version
docker exec agri-backend python src/etl/batch_predict.py --generate-sample
```

---

## 🔄 CI/CD Pipeline (GitHub Actions)

See `.github/workflows/deploy.yml` for automated deployment pipeline:

1. Run tests
2. Build Docker images
3. Push to registry
4. Deploy to production
5. Run smoke tests

---

## 📞 Support & Maintenance

### Regular Maintenance

```bash
# Update dependencies
pip install --upgrade -r requirements.txt
npm update

# Clean Docker
docker system prune -a

# Database maintenance
docker exec agri-database psql -U agri_user -d smart_agri -c "VACUUM ANALYZE;"
```

### Monitoring Metrics

- API response times
- Model prediction latency
- Database query performance
- Memory/CPU usage
- Error rates
- User activity

---

## ✅ Deployment Checklist

- [ ] All dependencies installed
- [ ] Environment variables configured
- [ ] Database initialized
- [ ] Model artifacts present
- [ ] Docker images built
- [ ] Services started successfully
- [ ] Health checks passing
- [ ] API responding correctly
- [ ] Frontend loading
- [ ] Database connected
- [ ] Monitoring enabled
- [ ] Backups configured
- [ ] Documentation updated

---

**🎉 Deployment complete! Your Smart Agriculture Yield Predictor is live!**

For issues or questions, check the logs and troubleshooting guide above.
