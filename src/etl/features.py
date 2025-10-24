"""
Feature Engineering Pipeline
Creates rolling aggregates, GDD, NDVI metrics for ML training
"""
import pandas as pd
import numpy as np
from pathlib import Path
import argparse

def calculate_gdd(temp, base=10, upper=30):
    """Calculate Growing Degree Days"""
    temp_effective = np.clip(temp, base, upper)
    return temp_effective - base

def add_rolling_features(df, windows=[7, 14, 30]):
    """Add rolling window aggregations"""
    df = df.sort_values(['farm_id', 'plot_id', 'date'])
    
    for window in windows:
        # Temperature rolling mean
        df[f'temp_roll_{window}d'] = df.groupby(['farm_id', 'plot_id'])['temperature_c'].transform(
            lambda x: x.rolling(window, min_periods=1).mean()
        )
        
        # Rainfall rolling sum
        df[f'rain_sum_{window}d'] = df.groupby(['farm_id', 'plot_id'])['rainfall_mm'].transform(
            lambda x: x.rolling(window, min_periods=1).sum()
        )
        
        # NDVI rolling mean
        df[f'ndvi_roll_{window}d'] = df.groupby(['farm_id', 'plot_id'])['ndvi'].transform(
            lambda x: x.rolling(window, min_periods=1).mean()
        )
    
    print(f"✓ Added rolling features for windows: {windows}")
    return df

def add_ndvi_metrics(df):
    """Calculate NDVI aggregates per plot"""
    df = df.sort_values(['farm_id', 'plot_id', 'date'])
    
    # Peak NDVI
    df['ndvi_peak'] = df.groupby(['farm_id', 'plot_id'])['ndvi'].transform('max')
    
    # NDVI slope (simple linear trend)
    def calc_slope(series):
        x = np.arange(len(series))
        if len(series) > 1:
            return np.polyfit(x, series, 1)[0]
        return 0
    
    df['ndvi_slope'] = df.groupby(['farm_id', 'plot_id'])['ndvi'].transform(
        lambda x: calc_slope(x.values) if len(x) > 1 else 0
    )
    
    print("✓ Added NDVI metrics (peak, slope)")
    return df

def add_gdd_features(df):
    """Add Growing Degree Days"""
    df['gdd'] = calculate_gdd(df['temperature_c'])
    
    # Cumulative GDD
    df = df.sort_values(['farm_id', 'plot_id', 'date'])
    df['gdd_cumulative'] = df.groupby(['farm_id', 'plot_id'])['gdd'].transform('cumsum')
    
    print("✓ Added GDD features")
    return df

def add_soil_features(df):
    """Aggregate soil metrics"""
    # Average soil moisture per plot
    df['soil_moisture_avg'] = df.groupby(['farm_id', 'plot_id'])['soil_moisture'].transform('mean')
    
    # Soil pH bucket (categorical)
    df['soil_ph_bucket'] = pd.cut(df['soil_ph'], 
                                    bins=[0, 6.0, 6.5, 7.0, 14], 
                                    labels=['acidic', 'slightly_acidic', 'neutral', 'alkaline'])
    
    print("✓ Added soil features")
    return df

def create_training_table(input_path, output_path):
    """Generate final training table"""
    input_path = Path(input_path)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    print(f"\n📥 Loading cleaned data from {input_path}")
    df = pd.read_parquet(input_path)
    print(f"✓ Loaded {len(df)} records")
    
    # Feature engineering steps
    print("\n🔧 Engineering features...")
    df = add_rolling_features(df, windows=[7, 14, 30])
    df = add_gdd_features(df)
    df = add_ndvi_metrics(df)
    df = add_soil_features(df)
    
    # Drop rows with no yield target (for supervised learning)
    df_train = df.dropna(subset=['yield_tons_per_ha'])
    
    # Select final feature set
    feature_cols = [
        'farm_id', 'plot_id', 'date',
        'temperature_c', 'rainfall_mm', 'humidity_pct', 'ndvi', 
        'soil_moisture', 'soil_ph', 'latitude', 'longitude',
        'temp_roll_7d', 'temp_roll_14d', 'temp_roll_30d',
        'rain_sum_7d', 'rain_sum_14d', 'rain_sum_30d',
        'ndvi_roll_7d', 'ndvi_roll_14d', 'ndvi_roll_30d',
        'gdd', 'gdd_cumulative',
        'ndvi_peak', 'ndvi_slope',
        'soil_moisture_avg', 'soil_ph_bucket',
        'yield_tons_per_ha'
    ]
    
    df_final = df_train[feature_cols].copy()
    
    # Check for NaNs
    nan_counts = df_final.isnull().sum()
    if nan_counts.any():
        print("\n⚠️  NaN values found:")
        print(nan_counts[nan_counts > 0])
    
    # Write output
    print(f"\n💾 Writing training table to {output_path}")
    df_final.to_parquet(output_path, index=False, compression='snappy')
    
    file_size = output_path.stat().st_size / (1024 * 1024)
    print(f"✓ Saved {len(df_final)} training records ({file_size:.2f} MB)")
    print(f"✓ Features: {len(feature_cols) - 1}, Target: yield_tons_per_ha")
    
    return df_final

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Feature engineering pipeline")
    parser.add_argument("--input", default="data/processed/features.parquet", 
                        help="Input cleaned Parquet")
    parser.add_argument("--output", default="data/processed/train_table.parquet", 
                        help="Output training table")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Feature Engineering Pipeline")
    print("=" * 60)
    
    df = create_training_table(args.input, args.output)
    
    print("\n✅ Feature engineering complete!")
    print(f"Output: {args.output}")
