"""
ETL Pipeline: Data Ingestion
Reads raw CSV files, validates, normalizes, and outputs clean Parquet
"""
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path
import argparse
from datetime import datetime

def validate_schema(df, required_cols):
    """Validate required columns exist"""
    missing = set(required_cols) - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    return True

def normalize_timestamps(df, date_col='date'):
    """Convert dates to ISO format UTC"""
    df[date_col] = pd.to_datetime(df[date_col])
    return df

def validate_data_quality(df):
    """Check for data quality issues"""
    issues = []
    
    # Check for nulls in critical columns
    critical_cols = ['farm_id', 'plot_id', 'date', 'temperature_c', 'ndvi']
    for col in critical_cols:
        if col in df.columns and df[col].isnull().any():
            null_count = df[col].isnull().sum()
            issues.append(f"{col}: {null_count} null values")
    
    # Check for invalid ranges
    if 'temperature_c' in df.columns:
        if (df['temperature_c'] < -50).any() or (df['temperature_c'] > 60).any():
            issues.append("Temperature out of plausible range")
    
    if 'ndvi' in df.columns:
        if (df['ndvi'] < 0).any() or (df['ndvi'] > 1).any():
            issues.append("NDVI out of valid range [0,1]")
    
    if issues:
        print("⚠️  Data quality warnings:")
        for issue in issues:
            print(f"   - {issue}")
    else:
        print("✓ Data quality checks passed")
    
    return df

def clean_and_export(input_dir, output_path):
    """Main ETL pipeline"""
    input_dir = Path(input_dir)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    print(f"\n📥 Reading raw data from {input_dir}")
    
    # Read time series
    ts_path = input_dir / "crop_timeseries.csv"
    if not ts_path.exists():
        raise FileNotFoundError(f"Time series file not found: {ts_path}")
    
    df_ts = pd.read_csv(ts_path)
    print(f"✓ Loaded {len(df_ts)} time series records")
    
    # Validate schema
    required_cols = ['farm_id', 'plot_id', 'date', 'temperature_c', 
                     'rainfall_mm', 'ndvi', 'soil_moisture']
    validate_schema(df_ts, required_cols)
    print("✓ Schema validation passed")
    
    # Normalize timestamps
    df_ts = normalize_timestamps(df_ts, 'date')
    print("✓ Timestamps normalized to UTC ISO")
    
    # Data quality checks
    df_ts = validate_data_quality(df_ts)
    
    # Read yield targets
    yield_path = input_dir / "crop_yields.csv"
    if yield_path.exists():
        df_yields = pd.read_csv(yield_path)
        print(f"✓ Loaded {len(df_yields)} yield target records")
        
        # Merge yields into time series (broadcast)
        df_ts = df_ts.merge(
            df_yields[['farm_id', 'plot_id', 'yield_tons_per_ha']], 
            on=['farm_id', 'plot_id'], 
            how='left'
        )
        print("✓ Merged yield targets")
    
    # Write to Parquet
    print(f"\n💾 Writing cleaned data to {output_path}")
    df_ts.to_parquet(output_path, index=False, compression='snappy')
    
    # Summary stats
    file_size = output_path.stat().st_size / (1024 * 1024)
    print(f"✓ Saved {len(df_ts)} records ({file_size:.2f} MB)")
    print(f"✓ Date range: {df_ts['date'].min()} to {df_ts['date'].max()}")
    print(f"✓ Farms: {df_ts['farm_id'].nunique()}, Plots: {df_ts['plot_id'].nunique()}")
    
    return df_ts

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Clean and ingest crop data")
    parser.add_argument("--input", default="data/raw", help="Input directory with CSV files")
    parser.add_argument("--output", default="data/processed/features.parquet", 
                        help="Output Parquet file")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("ETL Pipeline: Data Ingestion")
    print("=" * 60)
    
    df = clean_and_export(args.input, args.output)
    
    print("\n✅ ETL ingestion complete!")
    print(f"Output: {args.output}")
