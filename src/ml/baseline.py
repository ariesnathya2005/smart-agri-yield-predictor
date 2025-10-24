"""
Baseline Model: LightGBM for Crop Yield Prediction
"""
import pandas as pd
import numpy as np
from pathlib import Path
import argparse
import joblib
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import lightgbm as lgb

def prepare_features(df):
    """Prepare features for training"""
    # Select numeric features
    numeric_features = [
        'temperature_c', 'rainfall_mm', 'humidity_pct', 'ndvi',
        'soil_moisture', 'soil_ph', 'latitude', 'longitude',
        'temp_roll_7d', 'temp_roll_14d', 'temp_roll_30d',
        'rain_sum_7d', 'rain_sum_14d', 'rain_sum_30d',
        'ndvi_roll_7d', 'ndvi_roll_14d', 'ndvi_roll_30d',
        'gdd', 'gdd_cumulative',
        'ndvi_peak', 'ndvi_slope',
        'soil_moisture_avg'
    ]
    
    # Handle categorical
    df_encoded = df.copy()
    if 'soil_ph_bucket' in df.columns:
        df_encoded = pd.get_dummies(df_encoded, columns=['soil_ph_bucket'], drop_first=True)
        # Add dummy columns to feature list
        dummy_cols = [col for col in df_encoded.columns if col.startswith('soil_ph_bucket')]
        numeric_features.extend(dummy_cols)
    
    # Filter available features
    available_features = [f for f in numeric_features if f in df_encoded.columns]
    
    X = df_encoded[available_features]
    y = df_encoded['yield_tons_per_ha']
    
    return X, y, available_features

def train_baseline_model(input_path, output_dir):
    """Train LightGBM baseline model"""
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n📥 Loading training data from {input_path}")
    df = pd.read_parquet(input_path)
    print(f"✓ Loaded {len(df)} records")
    
    # Prepare features
    print("\n🔧 Preparing features...")
    X, y, feature_names = prepare_features(df)
    print(f"✓ Features: {len(feature_names)}")
    print(f"✓ Target range: [{y.min():.2f}, {y.max():.2f}]")
    
    # Split by time or farm (holdout validation)
    # For now, random split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    print(f"✓ Train: {len(X_train)}, Test: {len(X_test)}")
    
    # Train LightGBM
    print("\n🚀 Training LightGBM model...")
    params = {
        'objective': 'regression',
        'metric': 'rmse',
        'num_leaves': 31,
        'learning_rate': 0.05,
        'feature_fraction': 0.9,
        'bagging_fraction': 0.8,
        'bagging_freq': 5,
        'verbose': -1
    }
    
    train_data = lgb.Dataset(X_train, label=y_train)
    val_data = lgb.Dataset(X_test, label=y_test, reference=train_data)
    
    model = lgb.train(
        params,
        train_data,
        num_boost_round=500,
        valid_sets=[train_data, val_data],
        valid_names=['train', 'valid'],
        callbacks=[
            lgb.early_stopping(stopping_rounds=50, verbose=False),
            lgb.log_evaluation(period=100)
        ]
    )
    
    # Evaluate
    print("\n📊 Evaluating model...")
    y_pred_train = model.predict(X_train, num_iteration=model.best_iteration)
    y_pred_test = model.predict(X_test, num_iteration=model.best_iteration)
    
    metrics = {
        'train': {
            'MAE': mean_absolute_error(y_train, y_pred_train),
            'RMSE': np.sqrt(mean_squared_error(y_train, y_pred_train)),
            'R²': r2_score(y_train, y_pred_train)
        },
        'test': {
            'MAE': mean_absolute_error(y_test, y_pred_test),
            'RMSE': np.sqrt(mean_squared_error(y_test, y_pred_test)),
            'R²': r2_score(y_test, y_pred_test)
        }
    }
    
    print("\n" + "="*60)
    print("BASELINE MODEL RESULTS")
    print("="*60)
    for split, vals in metrics.items():
        print(f"\n{split.upper()}:")
        for metric, value in vals.items():
            print(f"  {metric}: {value:.4f}")
    
    # Feature importance
    importance = pd.DataFrame({
        'feature': feature_names,
        'importance': model.feature_importance(importance_type='gain')
    }).sort_values('importance', ascending=False)
    
    print("\n🔝 Top 10 Features:")
    print(importance.head(10).to_string(index=False))
    
    # Save model
    model_path = output_dir / "baseline_model.pkl"
    joblib.dump({
        'model': model,
        'feature_names': feature_names,
        'metrics': metrics
    }, model_path)
    print(f"\n✓ Model saved to {model_path}")
    
    # Save metrics
    metrics_path = output_dir / "baseline_metrics.txt"
    with open(metrics_path, 'w') as f:
        f.write("BASELINE MODEL METRICS\n")
        f.write("="*60 + "\n\n")
        for split, vals in metrics.items():
            f.write(f"{split.upper()}:\n")
            for metric, value in vals.items():
                f.write(f"  {metric}: {value:.4f}\n")
            f.write("\n")
        f.write("\nTOP FEATURES:\n")
        f.write(importance.head(10).to_string(index=False))
    print(f"✓ Metrics saved to {metrics_path}")
    
    return model, metrics

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train baseline LightGBM model")
    parser.add_argument("--input", default="data/processed/train_table.parquet",
                        help="Input training table")
    parser.add_argument("--output", default="src/ml/artifacts",
                        help="Output directory for model artifacts")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Baseline Model Training")
    print("=" * 60)
    
    # Install lightgbm if needed
    try:
        import lightgbm
    except ImportError:
        print("Installing lightgbm...")
        import subprocess
        subprocess.check_call(['pip', 'install', 'lightgbm'])
        import lightgbm as lgb
    
    model, metrics = train_baseline_model(args.input, args.output)
    
    print("\n✅ Baseline model training complete!")
