"""
Batch Inference Pipeline for Yield Predictions
Processes multiple farms/plots and saves results to CSV
"""
import pandas as pd
import torch
import joblib
import numpy as np
from pathlib import Path
from datetime import datetime
import argparse
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BatchPredictor:
    """Batch prediction handler"""
    
    def __init__(self, model_path, metadata_path):
        """Initialize with model and metadata"""
        self.model_path = Path(model_path)
        self.metadata_path = Path(metadata_path)
        self.model = None
        self.scaler = None
        self.feature_names = None
        
        self.load_model()
    
    def load_model(self):
        """Load PyTorch model and scaler"""
        try:
            logger.info(f"Loading model from {self.model_path}")
            self.model = torch.jit.load(str(self.model_path))
            self.model.eval()
            
            logger.info(f"Loading metadata from {self.metadata_path}")
            metadata = joblib.load(self.metadata_path)
            self.scaler = metadata['scaler']
            self.feature_names = metadata['feature_names']
            
            logger.info(f"✓ Model loaded successfully ({len(self.feature_names)} features)")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def predict_batch(self, features_df):
        """
        Predict yields for a batch of features
        
        Args:
            features_df: DataFrame with feature columns
            
        Returns:
            DataFrame with predictions and confidence intervals
        """
        logger.info(f"Processing batch of {len(features_df)} samples...")
        
        # Validate features
        missing_features = set(self.feature_names) - set(features_df.columns)
        if missing_features:
            raise ValueError(f"Missing features: {missing_features}")
        
        # Extract and order features
        X = features_df[self.feature_names].values
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Convert to tensor
        X_tensor = torch.FloatTensor(X_scaled)
        
        # Predict
        with torch.no_grad():
            predictions = self.model(X_tensor).numpy().flatten()
        
        # Calculate confidence intervals (±10% for demo)
        conf_lower = predictions * 0.9
        conf_upper = predictions * 1.1
        
        # Create results DataFrame
        results = features_df.copy()
        results['predicted_yield_kg_per_ha'] = predictions
        results['confidence_lower'] = conf_lower
        results['confidence_upper'] = conf_upper
        results['prediction_timestamp'] = datetime.now().isoformat()
        
        logger.info(f"✓ Batch prediction complete")
        logger.info(f"  Mean predicted yield: {predictions.mean():.2f} kg/ha")
        logger.info(f"  Min: {predictions.min():.2f}, Max: {predictions.max():.2f}")
        
        return results
    
    def predict_from_file(self, input_path, output_path):
        """
        Load data from file, predict, and save results
        
        Args:
            input_path: Path to input CSV/Parquet file
            output_path: Path to save predictions
        """
        input_path = Path(input_path)
        output_path = Path(output_path)
        
        logger.info(f"Loading data from {input_path}")
        
        # Load input data
        if input_path.suffix == '.csv':
            df = pd.read_csv(input_path)
        elif input_path.suffix == '.parquet':
            df = pd.read_parquet(input_path)
        else:
            raise ValueError(f"Unsupported file format: {input_path.suffix}")
        
        logger.info(f"✓ Loaded {len(df)} rows")
        
        # Store metadata columns if present
        metadata_cols = ['farm_id', 'plot_id', 'date']
        metadata = df[metadata_cols].copy() if all(c in df.columns for c in metadata_cols) else None
        
        # Make predictions
        results = self.predict_batch(df)
        
        # Save results
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        if output_path.suffix == '.csv':
            results.to_csv(output_path, index=False)
        else:
            results.to_parquet(output_path, index=False)
        
        logger.info(f"✓ Predictions saved to {output_path}")
        
        return results


def generate_sample_batch():
    """Generate sample batch data for testing"""
    logger.info("Generating sample batch data...")
    
    # Load existing training data
    train_path = Path("data/processed/train_table.parquet")
    if not train_path.exists():
        raise FileNotFoundError(f"Training data not found: {train_path}")
    
    df = pd.read_parquet(train_path)
    
    # Sample 100 rows
    sample = df.sample(100, random_state=42)
    
    # Save as input batch
    batch_path = Path("data/processed/batch_input.csv")
    sample.to_csv(batch_path, index=False)
    
    logger.info(f"✓ Sample batch saved to {batch_path}")
    return batch_path


def main():
    parser = argparse.ArgumentParser(description='Batch Yield Prediction')
    parser.add_argument('--input', type=str, help='Input CSV/Parquet file')
    parser.add_argument('--output', type=str, help='Output CSV/Parquet file')
    parser.add_argument('--model', type=str, default='src/ml/artifacts/yield_model.pt',
                       help='Path to model file')
    parser.add_argument('--metadata', type=str, default='src/ml/artifacts/model_metadata.pkl',
                       help='Path to metadata file')
    parser.add_argument('--generate-sample', action='store_true',
                       help='Generate sample batch data')
    
    args = parser.parse_args()
    
    # Generate sample if requested
    if args.generate_sample:
        batch_path = generate_sample_batch()
        if not args.input:
            args.input = str(batch_path)
        if not args.output:
            args.output = 'data/processed/batch_predictions.csv'
    
    # Validate arguments
    if not args.input or not args.output:
        parser.error("--input and --output are required (or use --generate-sample)")
    
    # Initialize predictor
    predictor = BatchPredictor(args.model, args.metadata)
    
    # Run batch prediction
    results = predictor.predict_from_file(args.input, args.output)
    
    # Print summary
    print("\n" + "="*60)
    print("📊 BATCH PREDICTION SUMMARY")
    print("="*60)
    print(f"Input:  {args.input}")
    print(f"Output: {args.output}")
    print(f"Samples: {len(results)}")
    print(f"\nPredicted Yield Statistics:")
    print(f"  Mean:   {results['predicted_yield_kg_per_ha'].mean():.2f} kg/ha")
    print(f"  Median: {results['predicted_yield_kg_per_ha'].median():.2f} kg/ha")
    print(f"  Std:    {results['predicted_yield_kg_per_ha'].std():.2f} kg/ha")
    print(f"  Min:    {results['predicted_yield_kg_per_ha'].min():.2f} kg/ha")
    print(f"  Max:    {results['predicted_yield_kg_per_ha'].max():.2f} kg/ha")
    print("="*60)
    print("\n✅ Batch inference complete!")


if __name__ == "__main__":
    main()
