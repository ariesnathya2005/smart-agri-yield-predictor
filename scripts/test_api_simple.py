"""
Simple API test with connection retry
"""
import requests
import pandas as pd
import time
import sys

API_URL = "http://127.0.0.1:8000"
MAX_RETRIES = 10

def wait_for_server():
    """Wait for server to be ready"""
    print("⏳ Waiting for server to start...")
    for i in range(MAX_RETRIES):
        try:
            response = requests.get(f"{API_URL}/health", timeout=2)
            if response.status_code == 200:
                print("✓ Server is ready!")
                return True
        except:
            pass
        time.sleep(2)
        print(f"  Attempt {i+1}/{MAX_RETRIES}...")
    
    print("❌ Server did not start in time")
    return False

def test_prediction():
    """Test prediction with real feature values"""
    print("\n🔮 Testing prediction endpoint...")
    
    # Load training data
    df = pd.read_parquet("data/processed/train_table.parquet")
    sample = df.iloc[100]
    
    # Create feature dictionary
    exclude_cols = ['yield_kg_per_ha', 'farm_id', 'plot_id', 'date']
    features = {
        col: float(sample[col]) 
        for col in df.columns 
        if col not in exclude_cols and pd.api.types.is_numeric_dtype(df[col])
    }
    
    print(f"✓ Using {len(features)} features")
    print(f"  Actual yield: {sample['yield_kg_per_ha']:.2f} kg/ha")
    
    # Send request
    payload = {
        "features": features,
        "farm_id": str(sample['farm_id']),
        "plot_id": str(sample['plot_id'])
    }
    
    response = requests.post(f"{API_URL}/api/v1/predict", json=payload)
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✅ Prediction successful!")
        print(f"  Predicted yield: {result['predicted_yield']} kg/ha")
        print(f"  Confidence: [{result['confidence_interval']['lower']}, {result['confidence_interval']['upper']}]")
        
        actual = sample['yield_kg_per_ha']
        error = abs(actual - result['predicted_yield'])
        print(f"  Error: {error:.2f} kg/ha ({error/actual*100:.1f}%)")
    else:
        print(f"❌ Error {response.status_code}: {response.text}")

if __name__ == "__main__":
    print("🚀 Smart Agriculture API Test\n")
    
    if wait_for_server():
        test_prediction()
    else:
        sys.exit(1)
