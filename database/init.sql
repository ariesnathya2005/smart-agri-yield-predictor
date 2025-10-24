-- Smart Agriculture Yield Predictor - Database Schema
-- PostgreSQL with TimescaleDB extension

-- Enable TimescaleDB
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- Farms table
CREATE TABLE farms (
    farm_id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    latitude DECIMAL(9, 6) NOT NULL,
    longitude DECIMAL(9, 6) NOT NULL,
    area_hectares DECIMAL(10, 2),
    location_description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Plots table (sub-divisions of farms)
CREATE TABLE plots (
    plot_id VARCHAR(50) PRIMARY KEY,
    farm_id VARCHAR(50) REFERENCES farms(farm_id) ON DELETE CASCADE,
    plot_number INTEGER NOT NULL,
    area_hectares DECIMAL(10, 2),
    soil_type VARCHAR(100),
    crop_type VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sensor data (time-series)
CREATE TABLE sensor_data (
    time TIMESTAMPTZ NOT NULL,
    farm_id VARCHAR(50) REFERENCES farms(farm_id) ON DELETE CASCADE,
    plot_id VARCHAR(50) REFERENCES plots(plot_id) ON DELETE CASCADE,
    temperature DECIMAL(5, 2),
    rainfall DECIMAL(6, 2),
    humidity DECIMAL(5, 2),
    soil_moisture DECIMAL(5, 2),
    soil_ph DECIMAL(4, 2),
    ndvi DECIMAL(4, 3),
    PRIMARY KEY (time, farm_id, plot_id)
);

-- Convert to hypertable for time-series optimization
SELECT create_hypertable('sensor_data', 'time');

-- Create index for faster queries
CREATE INDEX idx_sensor_data_farm ON sensor_data(farm_id, time DESC);
CREATE INDEX idx_sensor_data_plot ON sensor_data(plot_id, time DESC);

-- Predictions table
CREATE TABLE predictions (
    prediction_id SERIAL PRIMARY KEY,
    farm_id VARCHAR(50) REFERENCES farms(farm_id) ON DELETE CASCADE,
    plot_id VARCHAR(50) REFERENCES plots(plot_id) ON DELETE CASCADE,
    predicted_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    predicted_yield DECIMAL(10, 2) NOT NULL,
    confidence_lower DECIMAL(10, 2),
    confidence_upper DECIMAL(10, 2),
    model_version VARCHAR(50),
    features JSONB,
    actual_yield DECIMAL(10, 2),
    error DECIMAL(10, 2)
);

-- Indexes for predictions
CREATE INDEX idx_predictions_farm ON predictions(farm_id, predicted_at DESC);
CREATE INDEX idx_predictions_plot ON predictions(plot_id, predicted_at DESC);
CREATE INDEX idx_predictions_date ON predictions(predicted_at DESC);

-- Model metadata table
CREATE TABLE models (
    model_id SERIAL PRIMARY KEY,
    model_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(50) NOT NULL,
    model_type VARCHAR(50),
    trained_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    metrics JSONB,
    hyperparameters JSONB,
    feature_names JSONB,
    file_path VARCHAR(500),
    is_active BOOLEAN DEFAULT FALSE,
    UNIQUE(model_name, model_version)
);

-- Actual yields table
CREATE TABLE actual_yields (
    yield_id SERIAL PRIMARY KEY,
    farm_id VARCHAR(50) REFERENCES farms(farm_id) ON DELETE CASCADE,
    plot_id VARCHAR(50) REFERENCES plots(plot_id) ON DELETE CASCADE,
    harvest_date DATE NOT NULL,
    yield_kg_per_ha DECIMAL(10, 2) NOT NULL,
    total_yield_kg DECIMAL(12, 2),
    crop_type VARCHAR(100),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index for actual yields
CREATE INDEX idx_actual_yields_farm ON actual_yields(farm_id, harvest_date DESC);
CREATE INDEX idx_actual_yields_plot ON actual_yields(plot_id, harvest_date DESC);

-- Insert sample farms
INSERT INTO farms (farm_id, name, latitude, longitude, area_hectares) VALUES
('FARM_001', 'Green Valley Farm', 41.8781, -87.6298, 250.5),
('FARM_002', 'Sunrise Acres', 42.3314, -83.0458, 180.3),
('FARM_003', 'Golden Harvest', 40.7128, -74.0060, 320.8),
('FARM_004', 'Prairie View', 39.7392, -104.9903, 195.2),
('FARM_005', 'River Bend Farm', 44.9778, -93.2650, 275.6);

-- Insert sample plots
INSERT INTO plots (plot_id, farm_id, plot_number, area_hectares, soil_type, crop_type) VALUES
('PLOT_01', 'FARM_001', 1, 50.1, 'Loam', 'Corn'),
('PLOT_02', 'FARM_001', 2, 50.1, 'Clay Loam', 'Corn'),
('PLOT_03', 'FARM_001', 3, 50.1, 'Silty Loam', 'Soybeans'),
('PLOT_04', 'FARM_001', 4, 50.1, 'Loam', 'Wheat'),
('PLOT_05', 'FARM_001', 5, 50.1, 'Clay', 'Corn'),
('PLOT_01', 'FARM_002', 1, 36.0, 'Sandy Loam', 'Corn'),
('PLOT_02', 'FARM_002', 2, 36.0, 'Loam', 'Soybeans'),
('PLOT_03', 'FARM_002', 3, 36.0, 'Clay Loam', 'Wheat'),
('PLOT_04', 'FARM_002', 4, 36.0, 'Silty Loam', 'Corn'),
('PLOT_05', 'FARM_002', 5, 36.0, 'Loam', 'Corn');

-- Create view for latest predictions
CREATE VIEW latest_predictions AS
SELECT DISTINCT ON (farm_id, plot_id)
    prediction_id,
    farm_id,
    plot_id,
    predicted_at,
    predicted_yield,
    confidence_lower,
    confidence_upper,
    model_version
FROM predictions
ORDER BY farm_id, plot_id, predicted_at DESC;

-- Create materialized view for aggregated statistics
CREATE MATERIALIZED VIEW farm_statistics AS
SELECT 
    f.farm_id,
    f.name,
    COUNT(DISTINCT p.plot_id) as total_plots,
    AVG(pred.predicted_yield) as avg_predicted_yield,
    AVG(ay.yield_kg_per_ha) as avg_actual_yield,
    COUNT(pred.prediction_id) as total_predictions
FROM farms f
LEFT JOIN plots p ON f.farm_id = p.farm_id
LEFT JOIN predictions pred ON f.farm_id = pred.farm_id
LEFT JOIN actual_yields ay ON f.farm_id = ay.farm_id
GROUP BY f.farm_id, f.name;

-- Index for materialized view
CREATE INDEX idx_farm_stats_farm ON farm_statistics(farm_id);

-- Function to refresh farm statistics
CREATE OR REPLACE FUNCTION refresh_farm_statistics()
RETURNS TRIGGER AS $$
BEGIN
    REFRESH MATERIALIZED VIEW CONCURRENTLY farm_statistics;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

-- Trigger to auto-refresh statistics
CREATE TRIGGER trigger_refresh_farm_stats
AFTER INSERT OR UPDATE OR DELETE ON predictions
FOR EACH STATEMENT
EXECUTE FUNCTION refresh_farm_statistics();

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO agri_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO agri_user;

-- Success message
DO $$
BEGIN
    RAISE NOTICE 'Smart Agriculture database initialized successfully!';
END $$;
