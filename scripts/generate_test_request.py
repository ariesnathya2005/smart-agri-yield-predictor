#!/usr/bin/env python3
"""
Quick API test using sample data from training set
"""
import pandas as pd
import json

# Load sample data
print("Loading training data...")
df = pd.read_parquet("data/processed/train_table.parquet")
sample = df.iloc[100]

# Create feature dictionary
exclude_cols = ['yield_kg_per_ha', 'farm_id', 'plot_id', 'date']
features = {
    col: float(sample[col]) 
    for col in df.columns 
    if col not in exclude_cols and pd.api.types.is_numeric_dtype(df[col])
}

# Create request payload
payload = {
    "features": features,
    "farm_id": str(sample['farm_id']),
    "plot_id": str(sample['plot_id'])
}

# Print curl command
curl_body = json.dumps(payload, indent=2)
print("\n" + "="*60)
print("Copy and paste this curl command:")
print("="*60)
print(f"""
curl -X POST http://127.0.0.1:8000/api/v1/predict \\
  -H "Content-Type: application/json" \\
  -d '{json.dumps(payload)}'
""")

print("\n" + "="*60)
print("Or use PowerShell Invoke-RestMethod:")
print("="*60)
print(f"""
$body = '{json.dumps(payload)}'
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/predict" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body
""")

print("\n" + "="*60)
print(f"Expected actual yield: {sample['yield_kg_per_ha']:.2f} kg/ha")
print("="*60)
