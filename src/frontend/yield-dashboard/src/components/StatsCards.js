import React from 'react';
import './StatsCards.css';

function StatsCards({ predictions }) {
  const stats = {
    totalPredictions: predictions.length,
    avgYield: predictions.length > 0 
      ? (predictions.reduce((sum, p) => sum + p.predicted_yield, 0) / predictions.length).toFixed(2)
      : 0,
    maxYield: predictions.length > 0
      ? Math.max(...predictions.map(p => p.predicted_yield)).toFixed(2)
      : 0,
    minYield: predictions.length > 0
      ? Math.min(...predictions.map(p => p.predicted_yield)).toFixed(2)
      : 0
  };

  const cards = [
    {
      title: 'Total Predictions',
      value: stats.totalPredictions,
      icon: '📊',
      color: '#667eea',
      unit: ''
    },
    {
      title: 'Average Yield',
      value: stats.avgYield,
      icon: '📈',
      color: '#10b981',
      unit: 'kg/ha'
    },
    {
      title: 'Highest Yield',
      value: stats.maxYield,
      icon: '🏆',
      color: '#f59e0b',
      unit: 'kg/ha'
    },
    {
      title: 'Lowest Yield',
      value: stats.minYield,
      icon: '📉',
      color: '#ef4444',
      unit: 'kg/ha'
    }
  ];

  return (
    <div className="stats-cards">
      {cards.map((card, idx) => (
        <div key={idx} className="stat-card" style={{ borderTopColor: card.color }}>
          <div className="stat-card-header">
            <span className="stat-icon">{card.icon}</span>
            <h3 className="stat-title">{card.title}</h3>
          </div>
          <div className="stat-value-container">
            <span className="stat-value" style={{ color: card.color }}>
              {card.value}
            </span>
            {card.unit && <span className="stat-unit">{card.unit}</span>}
          </div>
        </div>
      ))}
    </div>
  );
}

export default StatsCards;
