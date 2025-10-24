"""
Prometheus metrics for monitoring
"""
from prometheus_client import Counter, Histogram, Gauge, Info
import time
from functools import wraps


# API Metrics
api_requests_total = Counter(
    'api_requests_total',
    'Total API requests',
    ['method', 'endpoint', 'status']
)

api_request_duration_seconds = Histogram(
    'api_request_duration_seconds',
    'API request duration in seconds',
    ['method', 'endpoint']
)

api_errors_total = Counter(
    'api_errors_total',
    'Total API errors',
    ['endpoint', 'error_type']
)

# Model Metrics
model_predictions_total = Counter(
    'model_predictions_total',
    'Total model predictions',
    ['model_version']
)

model_prediction_duration_seconds = Histogram(
    'model_prediction_duration_seconds',
    'Model prediction duration in seconds',
    ['model_version']
)

model_prediction_value = Histogram(
    'model_prediction_value',
    'Distribution of predicted values',
    buckets=[0, 2, 4, 6, 8, 10, 15, 20, 30, 50, 100]
)

# System Metrics
active_requests = Gauge(
    'active_requests',
    'Number of active requests'
)

model_loaded = Gauge(
    'model_loaded',
    'Whether model is loaded (1) or not (0)'
)

app_info = Info(
    'app_info',
    'Application information'
)

# Data Metrics
data_points_processed = Counter(
    'data_points_processed',
    'Total data points processed',
    ['pipeline_stage']
)

data_quality_score = Gauge(
    'data_quality_score',
    'Data quality score (0-1)',
    ['dataset']
)


def track_api_request(method, endpoint):
    """Decorator to track API request metrics"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            active_requests.inc()
            start_time = time.time()
            status = 500
            
            try:
                result = await func(*args, **kwargs)
                status = 200
                return result
            except Exception as e:
                api_errors_total.labels(
                    endpoint=endpoint,
                    error_type=type(e).__name__
                ).inc()
                raise
            finally:
                duration = time.time() - start_time
                api_requests_total.labels(
                    method=method,
                    endpoint=endpoint,
                    status=status
                ).inc()
                api_request_duration_seconds.labels(
                    method=method,
                    endpoint=endpoint
                ).observe(duration)
                active_requests.dec()
        
        return wrapper
    return decorator


def track_prediction(model_version="v1"):
    """Decorator to track model prediction metrics"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            
            try:
                result = func(*args, **kwargs)
                
                # Track prediction
                model_predictions_total.labels(
                    model_version=model_version
                ).inc()
                
                # Track duration
                duration = time.time() - start_time
                model_prediction_duration_seconds.labels(
                    model_version=model_version
                ).observe(duration)
                
                # Track prediction value
                if isinstance(result, (int, float)):
                    model_prediction_value.observe(result)
                elif isinstance(result, dict) and 'predicted_yield' in result:
                    model_prediction_value.observe(result['predicted_yield'])
                
                return result
            except Exception as e:
                api_errors_total.labels(
                    endpoint='predict',
                    error_type=type(e).__name__
                ).inc()
                raise
        
        return wrapper
    return decorator


def set_app_info(version, python_version, environment):
    """Set application information"""
    app_info.info({
        'version': version,
        'python_version': python_version,
        'environment': environment
    })


def record_data_processing(stage, count):
    """Record data processing metrics"""
    data_points_processed.labels(pipeline_stage=stage).inc(count)


def update_data_quality(dataset, score):
    """Update data quality score"""
    data_quality_score.labels(dataset=dataset).set(score)
