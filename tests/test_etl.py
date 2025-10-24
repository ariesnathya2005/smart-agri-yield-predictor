"""
Unit tests for ETL pipeline
"""
import pytest
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.etl.ingest import validate_schema, normalize_timestamps, validate_data_quality
from src.etl.features import add_rolling_features, calculate_gdd, add_ndvi_metrics


class TestDataIngestion:
    """Test data ingestion pipeline"""
    
    @pytest.fixture
    def sample_timeseries_df(self):
        """Create sample time-series data"""
        return pd.DataFrame({
            'farm_id': ['FARM_001'] * 10,
            'plot_id': ['PLOT_01'] * 10,
            'date': pd.date_range('2024-01-01', periods=10),
            'temperature': np.random.uniform(20, 30, 10),
            'rainfall': np.random.uniform(0, 50, 10),
            'humidity': np.random.uniform(40, 80, 10),
            'ndvi': np.random.uniform(0.5, 0.9, 10),
            'soil_moisture': np.random.uniform(20, 50, 10),
            'soil_ph': np.random.uniform(6, 7.5, 10),
            'latitude': [40.7128] * 10,
            'longitude': [-74.0060] * 10
        })
    
    def test_schema_validation(self, sample_timeseries_df):
        """Test schema validation"""
        required_cols = ['farm_id', 'plot_id', 'date', 'temperature', 'rainfall']
        result = validate_schema(sample_timeseries_df, required_cols)
        assert result is True
        
        # Test missing column
        df_missing = sample_timeseries_df.drop(columns=['temperature'])
        with pytest.raises(ValueError):
            validate_schema(df_missing, required_cols)
    
    def test_normalize_timestamps(self, sample_timeseries_df):
        """Test timestamp normalization"""
        df_normalized = normalize_timestamps(sample_timeseries_df, 'date')
        assert pd.api.types.is_datetime64_any_dtype(df_normalized['date'])
        assert df_normalized['date'].dt.tz is not None  # Has timezone
    
    def test_data_quality_validation(self, sample_timeseries_df):
        """Test data quality checks"""
        issues = validate_data_quality(sample_timeseries_df)
        assert isinstance(issues, dict)
        assert 'null_counts' in issues
        assert 'duplicate_rows' in issues
        
        # Test with nulls
        df_with_nulls = sample_timeseries_df.copy()
        df_with_nulls.loc[0, 'temperature'] = None
        issues = validate_data_quality(df_with_nulls)
        assert issues['null_counts']['temperature'] > 0


class TestFeatureEngineering:
    """Test feature engineering"""
    
    @pytest.fixture
    def sample_features_df(self):
        """Create sample data for feature engineering"""
        dates = pd.date_range('2024-01-01', periods=50)
        return pd.DataFrame({
            'farm_id': ['FARM_001'] * 50,
            'plot_id': ['PLOT_01'] * 50,
            'date': dates,
            'temperature': np.random.uniform(20, 30, 50),
            'rainfall': np.random.uniform(0, 50, 50),
            'ndvi': np.random.uniform(0.5, 0.9, 50),
            'soil_moisture': np.random.uniform(20, 50, 50),
            'soil_ph': np.random.uniform(6, 7.5, 50)
        })
    
    def test_rolling_features(self, sample_features_df):
        """Test rolling window features"""
        df_with_rolling = add_rolling_features(sample_features_df, ['temperature', 'rainfall'], [7, 14])
        
        assert 'temperature_roll_7d' in df_with_rolling.columns
        assert 'temperature_roll_14d' in df_with_rolling.columns
        assert 'rainfall_roll_7d' in df_with_rolling.columns
        
        # Check no NaN in rolling features after warmup period
        assert df_with_rolling['temperature_roll_7d'].isna().sum() <= 7
    
    def test_gdd_calculation(self, sample_features_df):
        """Test Growing Degree Days calculation"""
        df_with_gdd = calculate_gdd(sample_features_df, base_temp=10)
        
        assert 'gdd' in df_with_gdd.columns
        assert (df_with_gdd['gdd'] >= 0).all()  # GDD should be non-negative
        
        # GDD should be cumulative
        assert df_with_gdd['gdd'].is_monotonic_increasing
    
    def test_ndvi_metrics(self, sample_features_df):
        """Test NDVI-derived metrics"""
        df_with_ndvi = add_ndvi_metrics(sample_features_df)
        
        assert 'ndvi_peak' in df_with_ndvi.columns
        assert 'ndvi_slope' in df_with_ndvi.columns
        
        # NDVI peak should be within valid range
        assert (df_with_ndvi['ndvi_peak'] >= 0).all()
        assert (df_with_ndvi['ndvi_peak'] <= 1).all()


class TestDataTypes:
    """Test data type consistency"""
    
    def test_numeric_columns(self):
        """Test that numeric columns are proper dtype"""
        df = pd.DataFrame({
            'temperature': [25.5, 26.0, 24.8],
            'rainfall': [10.2, 15.5, 8.3]
        })
        
        assert pd.api.types.is_numeric_dtype(df['temperature'])
        assert pd.api.types.is_numeric_dtype(df['rainfall'])
    
    def test_categorical_columns(self):
        """Test categorical column handling"""
        df = pd.DataFrame({
            'farm_id': ['FARM_001', 'FARM_002', 'FARM_001'],
            'plot_id': ['PLOT_01', 'PLOT_01', 'PLOT_02']
        })
        
        assert df['farm_id'].dtype == 'object'
        assert len(df['farm_id'].unique()) == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
