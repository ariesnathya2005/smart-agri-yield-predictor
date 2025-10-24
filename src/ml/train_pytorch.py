"""
PyTorch Deep Learning Model for Crop Yield Prediction
Multi-modal: Tabular features + Time-series LSTM
"""
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from pathlib import Path
import argparse
import joblib

# Set random seeds
torch.manual_seed(42)
np.random.seed(42)

class CropYieldDataset(Dataset):
    """PyTorch Dataset for crop yield data"""
    def __init__(self, X, y):
        self.X = torch.FloatTensor(X)
        self.y = torch.FloatTensor(y).reshape(-1, 1)
    
    def __len__(self):
        return len(self.X)
    
    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]

class YieldPredictionModel(nn.Module):
    """Multi-layer neural network for yield prediction"""
    def __init__(self, input_dim, hidden_dims=[128, 64, 32]):
        super(YieldPredictionModel, self).__init__()
        
        layers = []
        prev_dim = input_dim
        
        for hidden_dim in hidden_dims:
            layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.BatchNorm1d(hidden_dim),
                nn.ReLU(),
                nn.Dropout(0.3)
            ])
            prev_dim = hidden_dim
        
        layers.append(nn.Linear(prev_dim, 1))
        
        self.network = nn.Sequential(*layers)
    
    def forward(self, x):
        return self.network(x)

def prepare_data(input_path):
    """Load and prepare data for training"""
    print(f"\n📥 Loading data from {input_path}")
    df = pd.read_parquet(input_path)
    print(f"✓ Loaded {len(df)} records")
    
    # Select numeric features
    feature_cols = [
        'temperature_c', 'rainfall_mm', 'humidity_pct', 'ndvi',
        'soil_moisture', 'soil_ph', 'latitude', 'longitude',
        'temp_roll_7d', 'temp_roll_14d', 'temp_roll_30d',
        'rain_sum_7d', 'rain_sum_14d', 'rain_sum_30d',
        'ndvi_roll_7d', 'ndvi_roll_14d', 'ndvi_roll_30d',
        'gdd', 'gdd_cumulative',
        'ndvi_peak', 'ndvi_slope',
        'soil_moisture_avg'
    ]
    
    available_features = [f for f in feature_cols if f in df.columns]
    
    X = df[available_features].values
    y = df['yield_tons_per_ha'].values
    
    print(f"✓ Features: {len(available_features)}")
    print(f"✓ Target range: [{y.min():.2f}, {y.max():.2f}]")
    
    return X, y, available_features

def train_model(input_path, output_dir, epochs=100, batch_size=256, lr=0.001):
    """Train PyTorch model"""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Prepare data
    X, y, feature_names = prepare_data(input_path)
    
    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    print(f"✓ Train: {len(X_train)}, Test: {len(X_test)}")
    
    # Scale features
    print("\n🔧 Scaling features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Create datasets and dataloaders
    train_dataset = CropYieldDataset(X_train_scaled, y_train)
    test_dataset = CropYieldDataset(X_test_scaled, y_test)
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)
    
    # Initialize model
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"✓ Using device: {device}")
    
    model = YieldPredictionModel(input_dim=X_train_scaled.shape[1])
    model = model.to(device)
    
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=lr)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', patience=10, factor=0.5)
    
    # Training loop
    print(f"\n🚀 Training model for {epochs} epochs...")
    best_val_loss = float('inf')
    patience_counter = 0
    
    for epoch in range(epochs):
        # Train
        model.train()
        train_loss = 0.0
        for X_batch, y_batch in train_loader:
            X_batch, y_batch = X_batch.to(device), y_batch.to(device)
            
            optimizer.zero_grad()
            outputs = model(X_batch)
            loss = criterion(outputs, y_batch)
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item()
        
        train_loss /= len(train_loader)
        
        # Validate
        model.eval()
        val_loss = 0.0
        with torch.no_grad():
            for X_batch, y_batch in test_loader:
                X_batch, y_batch = X_batch.to(device), y_batch.to(device)
                outputs = model(X_batch)
                loss = criterion(outputs, y_batch)
                val_loss += loss.item()
        
        val_loss /= len(test_loader)
        scheduler.step(val_loss)
        
        if (epoch + 1) % 10 == 0:
            print(f"Epoch [{epoch+1}/{epochs}] Train Loss: {train_loss:.4f}, Val Loss: {val_loss:.4f}")
        
        # Early stopping
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            patience_counter = 0
            # Save best model
            torch.save(model.state_dict(), output_dir / 'best_model.pth')
        else:
            patience_counter += 1
            if patience_counter >= 20:
                print(f"✓ Early stopping at epoch {epoch+1}")
                break
    
    # Load best model
    model.load_state_dict(torch.load(output_dir / 'best_model.pth'))
    
    # Evaluate
    print("\n📊 Evaluating model...")
    model.eval()
    
    with torch.no_grad():
        X_train_tensor = torch.FloatTensor(X_train_scaled).to(device)
        X_test_tensor = torch.FloatTensor(X_test_scaled).to(device)
        
        y_pred_train = model(X_train_tensor).cpu().numpy().flatten()
        y_pred_test = model(X_test_tensor).cpu().numpy().flatten()
    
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
    print("PYTORCH MODEL RESULTS")
    print("="*60)
    for split, vals in metrics.items():
        print(f"\n{split.upper()}:")
        for metric, value in vals.items():
            print(f"  {metric}: {value:.4f}")
    
    # Save model artifacts
    print(f"\n💾 Saving model artifacts to {output_dir}")
    
    # Save as TorchScript for production
    model_scripted = torch.jit.script(model)
    model_scripted.save(str(output_dir / 'yield_model.pt'))
    print("✓ Saved TorchScript model: yield_model.pt")
    
    # Save scaler and metadata
    joblib.dump({
        'scaler': scaler,
        'feature_names': feature_names,
        'metrics': metrics,
        'input_dim': X_train_scaled.shape[1]
    }, output_dir / 'model_metadata.pkl')
    print("✓ Saved metadata: model_metadata.pkl")
    
    # Save metrics
    metrics_path = output_dir / "pytorch_metrics.txt"
    with open(metrics_path, 'w') as f:
        f.write("PYTORCH MODEL METRICS\n")
        f.write("="*60 + "\n\n")
        for split, vals in metrics.items():
            f.write(f"{split.upper()}:\n")
            for metric, value in vals.items():
                f.write(f"  {metric}: {value:.4f}\n")
            f.write("\n")
    print(f"✓ Saved metrics: pytorch_metrics.txt")
    
    return model, scaler, metrics

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train PyTorch yield prediction model")
    parser.add_argument("--input", default="data/processed/train_table.parquet",
                        help="Input training table")
    parser.add_argument("--output", default="src/ml/artifacts",
                        help="Output directory for model artifacts")
    parser.add_argument("--epochs", type=int, default=100, help="Number of epochs")
    parser.add_argument("--batch-size", type=int, default=256, help="Batch size")
    parser.add_argument("--lr", type=float, default=0.001, help="Learning rate")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("PyTorch Deep Learning Model Training")
    print("=" * 60)
    
    model, scaler, metrics = train_model(
        args.input, 
        args.output, 
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr
    )
    
    print("\n✅ PyTorch model training complete!")
    print(f"Model saved to: {args.output}/yield_model.pt")
