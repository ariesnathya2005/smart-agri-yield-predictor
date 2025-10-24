import React, { useState, useEffect } from 'react';
import './Dashboard.css';
import FarmMap from './FarmMap';
import YieldChart from './YieldChart';
import PredictionForm from './PredictionForm';
import StatsCards from './StatsCards';

function Dashboard() {
  const [predictions, setPredictions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [apiStatus, setApiStatus] = useState('checking');

  useEffect(() => {
    checkApiHealth();
  }, []);

  const checkApiHealth = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/health');
      const data = await response.json();
      setApiStatus(data.model_loaded ? 'online' : 'offline');
    } catch (error) {
      setApiStatus('offline');
    }
  };

  const handlePrediction = (newPrediction) => {
    setPredictions([newPrediction, ...predictions].slice(0, 10));
  };

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>🌾 Smart Agriculture Yield Predictor</h1>
        <div className="api-status">
          <span className={`status-indicator ${apiStatus}`}></span>
          <span>API: {apiStatus}</span>
        </div>
      </header>

      <div className="dashboard-grid">
        <div className="stats-section">
          <StatsCards predictions={predictions} />
        </div>

        <div className="map-section">
          <h2>Farm Locations</h2>
          <FarmMap predictions={predictions} />
        </div>

        <div className="prediction-section">
          <h2>Make Prediction</h2>
          <PredictionForm onPrediction={handlePrediction} />
        </div>

        <div className="chart-section">
          <h2>Recent Predictions</h2>
          <YieldChart predictions={predictions} />
        </div>

        <div className="history-section">
          <h2>Prediction History</h2>
          <div className="history-list">
            {predictions.length === 0 ? (
              <p className="no-data">No predictions yet. Make your first prediction!</p>
            ) : (
              predictions.map((pred, idx) => (
                <div key={idx} className="history-item">
                  <div className="history-header">
                    <strong>{pred.farm_id || 'Unknown Farm'}</strong>
                    <span className="timestamp">
                      {new Date(pred.timestamp).toLocaleTimeString()}
                    </span>
                  </div>
                  <div className="history-details">
                    <span className="yield-value">
                      {pred.predicted_yield.toFixed(2)} kg/ha
                    </span>
                    <span className="confidence">
                      ±{((pred.confidence_interval.upper - pred.confidence_interval.lower) / 2).toFixed(2)}
                    </span>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
