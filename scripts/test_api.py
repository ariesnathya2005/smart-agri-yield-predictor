"""
Test script for Smart Agriculture Yield Predictor API
"""
import requests
import pandas as pd
import json

API_URL = "http://127.0.0.1:8000"

def test_health():
    """Test health endpoint"""
    print("\n📊 Testing health endpoint...")
    response = requests.get(f"{API_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

def test_prediction():
    """Test prediction with real feature values"""
    print("\n🔮 Testing prediction endpoint...")
    
    # Load a sample from training data to get realistic features
    df = pd.read_parquet("data/processed/train_table.parquet")
    sample = df.iloc[100]  # Get a sample row
    
    # Create feature dictionary (exclude target and IDs)
    exclude_cols = ['yield_kg_per_ha', 'farm_id', 'plot_id', 'date']
    features = {
        col: float(sample[col]) 
        for col in df.columns 
        if col not in exclude_cols and pd.api.types.is_numeric_dtype(df[col])
    }
    
    print(f"✓ Using {len(features)} features from sample row 100")
    print(f"  Actual yield: {sample['yield_kg_per_ha']:.2f} kg/ha")
    
    # Prepare request
    payload = {
        "features": features,
        "farm_id": str(sample['farm_id']),
        "plot_id": str(sample['plot_id'])
    }
    
    # Send request
    response = requests.post(f"{API_URL}/api/v1/predict", json=payload)
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✅ Prediction successful!")
        print(f"  Predicted yield: {result['predicted_yield']} kg/ha")
        print(f"  Confidence interval: [{result['confidence_interval']['lower']}, {result['confidence_interval']['upper']}]")
        print(f"  Farm: {result['farm_id']}, Plot: {result['plot_id']}")
        
        # Calculate error
        actual = sample['yield_kg_per_ha']
        predicted = result['predicted_yield']
        error = abs(actual - predicted)
        print(f"\n  Absolute Error: {error:.2f} kg/ha ({error/actual*100:.1f}%)")
    else:
        print(f"❌ Error: {response.status_code}")
        print(f"   {response.text}")

def test_multiple_predictions():
    """Test predictions on multiple samples"""
    print("\n📈 Testing multiple predictions...")
    
    df = pd.read_parquet("data/processed/train_table.parquet")
    exclude_cols = ['yield_kg_per_ha', 'farm_id', 'plot_id', 'date']
    
    errors = []
    
    # Test 10 random samples
    samples = df.sample(10)
    
    for idx, row in samples.iterrows():
        features = {
            col: float(row[col]) 
            for col in df.columns 
            if col not in exclude_cols and pd.api.types.is_numeric_dtype(df[col])
        }
        
        payload = {"features": features}
        response = requests.post(f"{API_URL}/api/v1/predict", json=payload)
        
        if response.status_code == 200:
            predicted = response.json()['predicted_yield']
            actual = row['yield_kg_per_ha']
            error = abs(actual - predicted)
            errors.append(error)
    
    if errors:
        print(f"✓ Tested {len(errors)} predictions")
        print(f"  Mean Absolute Error: {sum(errors)/len(errors):.2f} kg/ha")
        print(f"  Min Error: {min(errors):.2f} kg/ha")
        print(f"  Max Error: {max(errors):.2f} kg/ha")

if __name__ == "__main__":
    print("🚀 Smart Agriculture Yield Predictor - API Testing")
    print("=" * 60)
    
    try:
        test_health()
        test_prediction()
        test_multiple_predictions()
        
        print("\n" + "=" * 60)
        print("✅ All tests completed!")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Cannot connect to API")
        print("   Make sure the server is running: uvicorn src.backend.main:app --reload")
    except Exception as e:
        print(f"\n❌ Error: {e}")
