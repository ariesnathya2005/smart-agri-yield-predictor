import React from 'react';
import { MapContainer, TileLayer, Marker, Popup, Circle } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import './FarmMap.css';

// Fix for default marker icon
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: require('leaflet/dist/images/marker-icon-2x.png'),
  iconUrl: require('leaflet/dist/images/marker-icon.png'),
  shadowUrl: require('leaflet/dist/images/marker-shadow.png'),
});

function FarmMap({ predictions }) {
  // Default center (US Midwest - corn belt)
  const center = [41.8781, -87.6298]; // Chicago area
  
  // Sample farm locations
  const sampleFarms = [
    { id: 'FARM_001', name: 'Green Valley Farm', lat: 41.8781, lng: -87.6298 },
    { id: 'FARM_002', name: 'Sunrise Acres', lat: 42.3314, lng: -83.0458 },
    { id: 'FARM_003', name: 'Golden Harvest', lat: 40.7128, lng: -74.0060 },
    { id: 'FARM_004', name: 'Prairie View', lat: 39.7392, lng: -104.9903 },
    { id: 'FARM_005', name: 'River Bend Farm', lat: 44.9778, lng: -93.2650 },
  ];

  // Get unique farms from predictions
  const predictionLocations = predictions
    .filter(p => p.farm_id && p.predicted_yield)
    .map(p => {
      const farm = sampleFarms.find(f => f.id === p.farm_id) || sampleFarms[0];
      return {
        ...farm,
        yield: p.predicted_yield,
        confidence: p.confidence_interval
      };
    });

  // Use sample farms if no predictions yet
  const locations = predictionLocations.length > 0 ? predictionLocations : sampleFarms;

  return (
    <div className="farm-map-container">
      <MapContainer 
        center={center} 
        zoom={5} 
        style={{ height: '400px', width: '100%', borderRadius: '8px' }}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        
        {locations.map((farm, idx) => (
          <React.Fragment key={idx}>
            <Marker position={[farm.lat, farm.lng]}>
              <Popup>
                <div className="map-popup">
                  <h3>{farm.name || farm.id}</h3>
                  {farm.yield && (
                    <>
                      <p className="popup-yield">
                        <strong>Predicted Yield:</strong><br/>
                        {farm.yield.toFixed(2)} kg/ha
                      </p>
                      {farm.confidence && (
                        <p className="popup-confidence">
                          <strong>Confidence:</strong><br/>
                          {farm.confidence.lower.toFixed(2)} - {farm.confidence.upper.toFixed(2)} kg/ha
                        </p>
                      )}
                    </>
                  )}
                </div>
              </Popup>
            </Marker>
            
            {farm.yield && (
              <Circle
                center={[farm.lat, farm.lng]}
                radius={farm.yield * 1000}
                pathOptions={{
                  color: '#10b981',
                  fillColor: '#10b981',
                  fillOpacity: 0.2
                }}
              />
            )}
          </React.Fragment>
        ))}
      </MapContainer>
      
      <div className="map-legend">
        <h4>Legend</h4>
        <div className="legend-item">
          <span className="legend-marker"></span>
          <span>Farm Location</span>
        </div>
        <div className="legend-item">
          <span className="legend-circle"></span>
          <span>Yield Coverage (scaled)</span>
        </div>
      </div>
    </div>
  );
}

export default FarmMap;
