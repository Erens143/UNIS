"""
Data processing service
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple
from datetime import datetime, timedelta
from app.common.logger import data_logger
from app.common.exceptions import ValidationException, InvalidDataException
from app.data.schemas import DataPoint, DataValidationResponse, DataCleaningResponse, DataTransformResponse


class DataService:
    """Data processing service class"""
    
    @staticmethod
    def validate_data(data: List[DataPoint], min_points: int = 30, max_points: int = 10000) -> DataValidationResponse:
        """
        Validate input data for forecasting
        
        Args:
            data: List of data points
            min_points: Minimum required data points
            max_points: Maximum allowed data points
            
        Returns:
            Validation response with details
        """
        data_logger.info(f"Validating {len(data)} data points")
        
        issues = []
        warnings = []
        suggestions = []
        
        # Check data length
        if len(data) < min_points:
            issues.append(f"Insufficient data points: {len(data)} < {min_points}")
        
        if len(data) > max_points:
            issues.append(f"Too many data points: {len(data)} > {max_points}")
        
        # Convert to DataFrame for analysis
        df = pd.DataFrame([{
            'date': point.date,
            'value': point.value,
            'category': point.category
        } for point in data])
        
        # Sort by date
        df = df.sort_values('date').reset_index(drop=True)
        
        # Check for missing values
        missing_values = df.isnull().sum()
        if missing_values['value'] > 0:
            warnings.append(f"Found {missing_values['value']} missing values")
            suggestions.append("Consider using data cleaning to fill missing values")
        
        # Check for duplicate dates
        duplicate_dates = df['date'].duplicated().sum()
        if duplicate_dates > 0:
            issues.append(f"Found {duplicate_dates} duplicate dates")
        
        # Check date range
        date_range = {
            'start': df['date'].min(),
            'end': df['date'].max()
        }
        
        # Check for gaps in time series
        df_sorted = df.sort_values('date')
        time_diff = df_sorted['date'].diff().dropna()
        if len(time_diff) > 0:
            max_gap = time_diff.max()
            if max_gap > timedelta(days=30):
                warnings.append(f"Large time gap detected: {max_gap.days} days")
                suggestions.append("Consider interpolating missing periods")
        
        # Calculate value statistics
        value_stats = {
            'mean': float(df['value'].mean()),
            'std': float(df['value'].std()),
            'min': float(df['value'].min()),
            'max': float(df['value'].max()),
            'median': float(df['value'].median())
        }
        
        # Check for outliers (using IQR method)
        Q1 = df['value'].quantile(0.25)
        Q3 = df['value'].quantile(0.75)
        IQR = Q3 - Q1
        outlier_count = len(df[(df['value'] < Q1 - 1.5 * IQR) | (df['value'] > Q3 + 1.5 * IQR)])
        
        if outlier_count > 0:
            warnings.append(f"Found {outlier_count} potential outliers")
            suggestions.append("Consider outlier removal for better forecasting")
        
        # Check for negative values
        negative_count = len(df[df['value'] < 0])
        if negative_count > 0:
            warnings.append(f"Found {negative_count} negative values")
            suggestions.append("Some models may not handle negative values well")
        
        # Determine if data is valid
        is_valid = len(issues) == 0
        
        data_logger.info(f"Data validation completed. Valid: {is_valid}, Issues: {len(issues)}")
        
        return DataValidationResponse(
            is_valid=is_valid,
            data_points_count=len(data),
            date_range=date_range,
            value_stats=value_stats,
            issues=issues,
            warnings=warnings,
            suggestions=suggestions
        )
    
    @staticmethod
    def clean_data(data: List[DataPoint], remove_outliers: bool = True, 
                   fill_missing: bool = True, smoothing: bool = False, 
                   smoothing_window: int = 7) -> DataCleaningResponse:
        """
        Clean and preprocess data
        
        Args:
            data: List of data points
            remove_outliers: Whether to remove outliers
            fill_missing: Whether to fill missing values
            smoothing: Whether to apply smoothing
            smoothing_window: Smoothing window size
            
        Returns:
            Cleaning response with cleaned data
        """
        data_logger.info(f"Cleaning {len(data)} data points")
        
        original_count = len(data)
        removed_outliers = 0
        filled_missing = 0
        
        # Convert to DataFrame
        df = pd.DataFrame([{
            'date': point.date,
            'value': point.value,
            'category': point.category
        } for point in data])
        
        # Sort by date
        df = df.sort_values('date').reset_index(drop=True)
        
        # Fill missing values
        if fill_missing:
            missing_before = df['value'].isnull().sum()
            df['value'] = df['value'].interpolate(method='time')
            filled_missing = missing_before - df['value'].isnull().sum()
        
        # Remove outliers
        if remove_outliers:
            Q1 = df['value'].quantile(0.25)
            Q3 = df['value'].quantile(0.75)
            IQR = Q3 - Q1
            outlier_mask = (df['value'] < Q1 - 1.5 * IQR) | (df['value'] > Q3 + 1.5 * IQR)
            removed_outliers = outlier_mask.sum()
            df = df[~outlier_mask].reset_index(drop=True)
        
        # Apply smoothing
        if smoothing and len(df) > smoothing_window:
            df['value'] = df['value'].rolling(window=smoothing_window, center=True).mean()
            df = df.dropna().reset_index(drop=True)
        
        # Convert back to DataPoint objects
        cleaned_data = []
        for _, row in df.iterrows():
            cleaned_data.append(DataPoint(
                date=row['date'],
                value=float(row['value']),
                category=row.get('category'),
                metadata={'cleaned': True}
            ))
        
        data_logger.info(f"Data cleaning completed. Original: {original_count}, Cleaned: {len(cleaned_data)}")
        
        return DataCleaningResponse(
            original_count=original_count,
            cleaned_count=len(cleaned_data),
            removed_outliers=removed_outliers,
            filled_missing=filled_missing,
            smoothed=smoothing,
            data=cleaned_data
        )
    
    @staticmethod
    def transform_data(data: List[DataPoint], transformation_type: str, 
                      parameters: Dict[str, Any] = None) -> DataTransformResponse:
        """
        Transform data using various methods
        
        Args:
            data: List of data points
            transformation_type: Type of transformation
            parameters: Additional parameters for transformation
            
        Returns:
            Transformation response with transformed data
        """
        data_logger.info(f"Transforming data using {transformation_type}")
        
        # Convert to DataFrame
        df = pd.DataFrame([{
            'date': point.date,
            'value': point.value,
            'category': point.category
        } for point in data])
        
        # Calculate original statistics
        original_stats = {
            'mean': float(df['value'].mean()),
            'std': float(df['value'].std()),
            'min': float(df['value'].min()),
            'max': float(df['value'].max())
        }
        
        # Apply transformation
        if transformation_type == 'log':
            # Log transformation (add small constant to avoid log(0))
            epsilon = parameters.get('epsilon', 1e-8) if parameters else 1e-8
            df['value'] = np.log(df['value'] + epsilon)
        
        elif transformation_type == 'sqrt':
            # Square root transformation
            df['value'] = np.sqrt(np.abs(df['value']))
        
        elif transformation_type == 'diff':
            # Difference transformation
            df['value'] = df['value'].diff().fillna(0)
        
        elif transformation_type == 'normalize':
            # Min-max normalization
            min_val = df['value'].min()
            max_val = df['value'].max()
            df['value'] = (df['value'] - min_val) / (max_val - min_val)
        
        elif transformation_type == 'standardize':
            # Z-score standardization
            mean_val = df['value'].mean()
            std_val = df['value'].std()
            df['value'] = (df['value'] - mean_val) / std_val
        
        # Calculate transformed statistics
        transformed_stats = {
            'mean': float(df['value'].mean()),
            'std': float(df['value'].std()),
            'min': float(df['value'].min()),
            'max': float(df['value'].max())
        }
        
        # Convert back to DataPoint objects
        transformed_data = []
        for _, row in df.iterrows():
            transformed_data.append(DataPoint(
                date=row['date'],
                value=float(row['value']),
                category=row.get('category'),
                metadata={'transformed': True, 'transformation_type': transformation_type}
            ))
        
        data_logger.info(f"Data transformation completed using {transformation_type}")
        
        return DataTransformResponse(
            transformation_type=transformation_type,
            parameters=parameters or {},
            data=transformed_data,
            original_stats=original_stats,
            transformed_stats=transformed_stats
        )
    
    @staticmethod
    def prepare_for_forecasting(data: List[DataPoint], model_type: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Prepare data for specific forecasting model
        
        Args:
            data: List of data points
            model_type: Type of forecasting model
            
        Returns:
            Prepared DataFrame and metadata
        """
        data_logger.info(f"Preparing data for {model_type} model")
        
        # Convert to DataFrame
        df = pd.DataFrame([{
            'date': point.date,
            'value': point.value,
            'category': point.category
        } for point in data])
        
        # Sort by date
        df = df.sort_values('date').reset_index(drop=True)
        
        # Model-specific preparation
        metadata = {
            'original_length': len(df),
            'date_range': {
                'start': df['date'].min(),
                'end': df['date'].max()
            },
            'value_stats': {
                'mean': float(df['value'].mean()),
                'std': float(df['value'].std()),
                'min': float(df['value'].min()),
                'max': float(df['value'].max())
            }
        }
        
        if model_type == 'arima':
            # ARIMA requires stationary data
            # Check for stationarity and apply differencing if needed
            pass
        
        elif model_type == 'prophet':
            # Prophet requires 'ds' (date) and 'y' (value) columns
            df = df.rename(columns={'date': 'ds', 'value': 'y'})
        
        elif model_type == 'lstm':
            # LSTM requires normalized data and sequence preparation
            # Normalize data
            mean_val = df['value'].mean()
            std_val = df['value'].std()
            df['value_normalized'] = (df['value'] - mean_val) / std_val
            metadata['normalization_params'] = {'mean': mean_val, 'std': std_val}
        
        elif model_type == 'xgboost':
            # XGBoost requires feature engineering
            # Add time-based features
            df['year'] = df['date'].dt.year
            df['month'] = df['date'].dt.month
            df['day'] = df['date'].dt.day
            df['day_of_week'] = df['date'].dt.dayofweek
        
        data_logger.info(f"Data preparation completed for {model_type}")
        
        return df, metadata
