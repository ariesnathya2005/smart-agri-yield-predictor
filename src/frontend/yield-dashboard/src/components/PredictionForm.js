import React, { useState } from 'react';
import axios from 'axios';
import './PredictionForm.css';

const API_URL = 'http://127.0.0.1:8000';

// Sample feature presets for quick testing
const PRESETS = {
  optimal: {
    temperature: 25.5,
    rainfall: 45.2,
    humidity: 65.0,
    ndvi: 0.82,
    soil_moisture: 38.0,
    soil_ph: 6.8,
    latitude: 41.8781,
    longitude: -87.6298,
    temp_roll_7d: 24.8,
    temp_roll_14d: 25.1,
    temp_roll_30d: 24.5,
    rain_roll_7d: 42.0,
    rain_roll_14d: 43.5,
    rain_roll_30d: 44.2,
    ndvi_roll_7d: 0.80,
    ndvi_roll_14d: 0.81,
    ndvi_roll_30d: 0.78,
    gdd: 1450.5,
    ndvi_peak: 0.85,
    ndvi_slope: 0.08,
    soil_moisture_avg: 37.5,
    soil_ph_bucket: 6.5
  },
  drought: {
    temperature: 32.0,
    rainfall: 15.0,
    humidity: 35.0,
    ndvi: 0.45,
    soil_moisture: 18.0,
    soil_ph: 6.5,
    latitude: 40.7128,
    longitude: -74.0060,
    temp_roll_7d: 31.5,
    temp_roll_14d: 30.8,
    temp_roll_30d: 29.5,
    rain_roll_7d: 12.0,
    rain_roll_14d: 14.5,
    rain_roll_30d: 16.2,
    ndvi_roll_7d: 0.42,
    ndvi_roll_14d: 0.48,
    ndvi_roll_30d: 0.52,
    gdd: 1800.5,
    ndvi_peak: 0.60,
    ndvi_slope: -0.05,
    soil_moisture_avg: 19.5,
    soil_ph_bucket: 6.5
  },
  flood: {
    temperature: 20.0,
    rainfall: 95.0,
    humidity: 88.0,
    ndvi: 0.55,
    soil_moisture: 55.0,
    soil_ph: 6.2,
    latitude: 39.7392,
    longitude: -104.9903,
    temp_roll_7d: 19.5,
    temp_roll_14d: 20.2,
    temp_roll_30d: 21.0,
    rain_roll_7d: 92.0,
    rain_roll_14d: 88.5,
    rain_roll_30d: 85.0,
    ndvi_roll_7d: 0.52,
    ndvi_roll_14d: 0.58,
    ndvi_roll_30d: 0.62,
    gdd: 980.5,
    ndvi_peak: 0.65,
    ndvi_slope: 0.02,
    soil_moisture_avg: 54.5,
    soil_ph_bucket: 6.0
  }
};

function PredictionForm({ onPrediction }) {
  const [formData, setFormData] = useState({
    farm_id: 'FARM_001',
    plot_id: 'PLOT_01',
    ...PRESETS.optimal
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  const handlePresetChange = (e) => {
    const preset = PRESETS[e.target.value];
    if (preset) {
      setFormData({
        ...formData,
        ...preset
      });
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData({
      ...formData,
      [name]: parseFloat(value) || value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const { farm_id, plot_id, ...features } = formData;
      
      const response = await axios.post(`${API_URL}/api/v1/predict`, {
        features,
        farm_id,
        plot_id
      });

      const predictionResult = {
        ...response.data,
        timestamp: new Date().toISOString()
      };

      setResult(predictionResult);
      onPrediction(predictionResult);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Prediction failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="prediction-form-container">
      <form onSubmit={handleSubmit} className="prediction-form">
        <div className="form-group">
          <label>Quick Preset</label>
          <select onChange={handlePresetChange} className="form-control">
            <option value="optimal">🌟 Optimal Conditions</option>
            <option value="drought">☀️ Drought Conditions</option>
            <option value="flood">🌧️ Flood Conditions</option>
          </select>
        </div>

        <div className="form-row">
          <div className="form-group">
            <label>Farm ID</label>
            <input
              type="text"
              name="farm_id"
              value={formData.farm_id}
              onChange={handleInputChange}
              className="form-control"
            />
          </div>
          <div className="form-group">
            <label>Plot ID</label>
            <input
              type="text"
              name="plot_id"
              value={formData.plot_id}
              onChange={handleInputChange}
              className="form-control"
            />
          </div>
        </div>

        <div className="form-section">
          <h4>🌡️ Weather</h4>
          <div className="form-row">
            <div className="form-group">
              <label>Temperature (°C)</label>
              <input
                type="number"
                step="0.1"
                name="temperature"
                value={formData.temperature}
                onChange={handleInputChange}
                className="form-control"
              />
            </div>
            <div className="form-group">
              <label>Rainfall (mm)</label>
              <input
                type="number"
                step="0.1"
                name="rainfall"
                value={formData.rainfall}
                onChange={handleInputChange}
                className="form-control"
              />
            </div>
          </div>
          <div className="form-group">
            <label>Humidity (%)</label>
            <input
              type="number"
              step="0.1"
              name="humidity"
              value={formData.humidity}
              onChange={handleInputChange}
              className="form-control"
            />
          </div>
        </div>

        <div className="form-section">
          <h4>🌱 Vegetation</h4>
          <div className="form-group">
            <label>NDVI</label>
            <input
              type="number"
              step="0.01"
              name="ndvi"
              value={formData.ndvi}
              onChange={handleInputChange}
              className="form-control"
            />
          </div>
        </div>

        <div className="form-section">
          <h4>🌍 Soil</h4>
          <div className="form-row">
            <div className="form-group">
              <label>Moisture (%)</label>
              <input
                type="number"
                step="0.1"
                name="soil_moisture"
                value={formData.soil_moisture}
                onChange={handleInputChange}
                className="form-control"
              />
            </div>
            <div className="form-group">
              <label>pH</label>
              <input
                type="number"
                step="0.1"
                name="soil_ph"
                value={formData.soil_ph}
                onChange={handleInputChange}
                className="form-control"
              />
            </div>
          </div>
        </div>

        <button 
          type="submit" 
          className="btn-predict" 
          disabled={loading}
        >
          {loading ? '🔄 Predicting...' : '🔮 Predict Yield'}
        </button>
      </form>

      {error && (
        <div className="alert alert-error">
          <strong>Error:</strong> {error}
        </div>
      )}

      {result && (
        <div className="prediction-result">
          <h3>📊 Prediction Result</h3>
          <div className="result-value">
            {result.predicted_yield.toFixed(2)} <span className="unit">kg/ha</span>
          </div>
          <div className="result-confidence">
            <strong>Confidence Interval:</strong><br/>
            {result.confidence_interval.lower.toFixed(2)} - {result.confidence_interval.upper.toFixed(2)} kg/ha
          </div>
        </div>
      )}
    </div>
  );
}

export default PredictionForm;
