"""
Generate realistic sample crop yield dataset for prototyping
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)

# Parameters
n_farms = 50
n_plots_per_farm = 5
n_days = 365
start_date = datetime(2023, 1, 1)

data = []

for farm_id in range(1, n_farms + 1):
    for plot_id in range(1, n_plots_per_farm + 1):
        # Generate time series for one growing season
        for day in range(n_days):
            date = start_date + timedelta(days=day)
            
            # Weather features (with seasonal patterns)
            temp_base = 20 + 10 * np.sin(2 * np.pi * day / 365)
            temp = temp_base + np.random.normal(0, 3)
            
            rainfall = max(0, np.random.gamma(2, 2) if np.random.rand() < 0.3 else 0)
            
            humidity = 50 + 20 * np.sin(2 * np.pi * day / 365) + np.random.normal(0, 5)
            humidity = np.clip(humidity, 30, 90)
            
            # NDVI (vegetation index) - peaks mid-season
            ndvi_base = 0.3 + 0.4 * np.exp(-((day - 180) ** 2) / 5000)
            ndvi = np.clip(ndvi_base + np.random.normal(0, 0.05), 0, 1)
            
            # Soil features (relatively stable)
            soil_moisture = 0.3 + 0.1 * np.sin(2 * np.pi * day / 365) + np.random.normal(0, 0.05)
            soil_moisture = np.clip(soil_moisture, 0.1, 0.5)
            
            soil_ph = 6.5 + np.random.normal(0, 0.2)
            
            # Record
            data.append({
                'farm_id': f'FARM_{farm_id:03d}',
                'plot_id': f'PLOT_{plot_id:02d}',
                'date': date.strftime('%Y-%m-%d'),
                'temperature_c': round(temp, 2),
                'rainfall_mm': round(rainfall, 2),
                'humidity_pct': round(humidity, 2),
                'ndvi': round(ndvi, 4),
                'soil_moisture': round(soil_moisture, 3),
                'soil_ph': round(soil_ph, 2),
                'latitude': round(40.0 + farm_id * 0.01 + np.random.normal(0, 0.001), 6),
                'longitude': round(-95.0 + farm_id * 0.01 + np.random.normal(0, 0.001), 6),
            })

# Create DataFrame
df = pd.DataFrame(data)

# Generate yield targets (end of season) - simplified model
# Yield depends on: average temp, total rainfall, peak NDVI, soil quality
df_agg = df.groupby(['farm_id', 'plot_id']).agg({
    'temperature_c': 'mean',
    'rainfall_mm': 'sum',
    'ndvi': 'max',
    'soil_moisture': 'mean',
    'soil_ph': 'mean',
    'latitude': 'first',
    'longitude': 'first'
}).reset_index()

# Yield formula (tons/hectare) - simple linear combination with noise
df_agg['yield_tons_per_ha'] = (
    5.0 +
    0.1 * df_agg['temperature_c'] +
    0.01 * df_agg['rainfall_mm'] +
    3.0 * df_agg['ndvi'] +
    2.0 * df_agg['soil_moisture'] +
    0.5 * (df_agg['soil_ph'] - 6.5) +
    np.random.normal(0, 0.5, len(df_agg))
)
df_agg['yield_tons_per_ha'] = df_agg['yield_tons_per_ha'].clip(3, 12).round(2)

# Save outputs
print(f"Generated {len(df)} daily records for {n_farms} farms, {n_plots_per_farm} plots each")
print(f"Generated {len(df_agg)} plot-level yield targets")

# Save raw time series
df.to_csv('data/raw/crop_timeseries.csv', index=False)
print("✓ Saved: data/raw/crop_timeseries.csv")

# Save yield targets
df_agg.to_csv('data/raw/crop_yields.csv', index=False)
print("✓ Saved: data/raw/crop_yields.csv")

print("\nSample data:")
print(df.head())
print("\nYield targets:")
print(df_agg.head())
