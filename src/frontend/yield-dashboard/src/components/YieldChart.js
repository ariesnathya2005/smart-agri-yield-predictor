import React from 'react';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';
import './YieldChart.css';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

function YieldChart({ predictions }) {
  if (predictions.length === 0) {
    return (
      <div className="chart-empty">
        <p>📈 No prediction data yet</p>
        <p className="chart-empty-subtitle">Make predictions to see the trend</p>
      </div>
    );
  }

  // Reverse to show oldest first
  const sortedPredictions = [...predictions].reverse();

  const data = {
    labels: sortedPredictions.map((_, idx) => `#${idx + 1}`),
    datasets: [
      {
        label: 'Predicted Yield (kg/ha)',
        data: sortedPredictions.map(p => p.predicted_yield),
        borderColor: 'rgb(102, 126, 234)',
        backgroundColor: 'rgba(102, 126, 234, 0.1)',
        tension: 0.4,
        fill: true,
        pointRadius: 5,
        pointHoverRadius: 8,
        pointBackgroundColor: 'rgb(102, 126, 234)',
        pointBorderColor: '#fff',
        pointBorderWidth: 2,
      },
      {
        label: 'Upper Confidence',
        data: sortedPredictions.map(p => p.confidence_interval.upper),
        borderColor: 'rgba(16, 185, 129, 0.5)',
        backgroundColor: 'rgba(16, 185, 129, 0.05)',
        borderDash: [5, 5],
        tension: 0.4,
        fill: false,
        pointRadius: 0,
      },
      {
        label: 'Lower Confidence',
        data: sortedPredictions.map(p => p.confidence_interval.lower),
        borderColor: 'rgba(239, 68, 68, 0.5)',
        backgroundColor: 'rgba(239, 68, 68, 0.05)',
        borderDash: [5, 5],
        tension: 0.4,
        fill: false,
        pointRadius: 0,
      }
    ]
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top',
        labels: {
          usePointStyle: true,
          padding: 15,
          font: {
            size: 12,
            family: '-apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
          }
        }
      },
      title: {
        display: false,
      },
      tooltip: {
        backgroundColor: 'rgba(0, 0, 0, 0.8)',
        padding: 12,
        titleFont: {
          size: 14,
          weight: 'bold'
        },
        bodyFont: {
          size: 13
        },
        callbacks: {
          label: function(context) {
            let label = context.dataset.label || '';
            if (label) {
              label += ': ';
            }
            label += context.parsed.y.toFixed(2) + ' kg/ha';
            return label;
          }
        }
      }
    },
    scales: {
      y: {
        beginAtZero: false,
        grid: {
          color: 'rgba(0, 0, 0, 0.05)',
        },
        ticks: {
          callback: function(value) {
            return value.toFixed(1) + ' kg/ha';
          },
          font: {
            size: 11
          }
        }
      },
      x: {
        grid: {
          display: false,
        },
        ticks: {
          font: {
            size: 11
          }
        }
      }
    },
    interaction: {
      intersect: false,
      mode: 'index'
    }
  };

  return (
    <div className="yield-chart-container">
      <div style={{ height: '300px' }}>
        <Line data={data} options={options} />
      </div>
      
      <div className="chart-stats">
        <div className="stat-item">
          <span className="stat-label">Latest:</span>
          <span className="stat-value">{predictions[0].predicted_yield.toFixed(2)} kg/ha</span>
        </div>
        <div className="stat-item">
          <span className="stat-label">Average:</span>
          <span className="stat-value">
            {(predictions.reduce((sum, p) => sum + p.predicted_yield, 0) / predictions.length).toFixed(2)} kg/ha
          </span>
        </div>
        <div className="stat-item">
          <span className="stat-label">Total:</span>
          <span className="stat-value">{predictions.length} predictions</span>
        </div>
      </div>
    </div>
  );
}

export default YieldChart;
