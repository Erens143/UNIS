import pandas as pd
import numpy as np
from typing import List

# Danh sách features được sử dụng
FEATURES = [
    'week_num', 'month', 'quarter', 'year', 'day_of_week',
    'week_sin', 'week_cos', 'month_sin', 'month_cos',
    'lag_1', 'lag_2', 'lag_4',
    'rolling_mean_3', 'rolling_std_3', 'rolling_max_3', 'rolling_min_3',
    'pct_change_1', 'pct_change_4'
]

def create_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Tạo features cho time series forecasting
    
    Args:
        df: DataFrame với cột 'ds' (datetime) và 'y' (target)
    
    Returns:
        DataFrame với các features đã được tạo
    """
    df = df.copy()
    
    # Đảm bảo cột ds là datetime
    df['ds'] = pd.to_datetime(df['ds'])
    df = df.sort_values('ds').reset_index(drop=True)
    
    # Time-based features
    df['week_num'] = df['ds'].dt.isocalendar().week
    df['month'] = df['ds'].dt.month
    df['quarter'] = df['ds'].dt.quarter
    df['year'] = df['ds'].dt.year
    df['day_of_week'] = df['ds'].dt.dayofweek
    
    # Sinusoidal features cho seasonality
    df['week_sin'] = np.sin(2 * np.pi * df['week_num'] / 52)
    df['week_cos'] = np.cos(2 * np.pi * df['week_num'] / 52)
    df['month_sin'] = np.sin(2 * np.pi * df['month'] / 12)
    df['month_cos'] = np.cos(2 * np.pi * df['month'] / 12)
    
    # Lag features
    df['lag_1'] = df['y'].shift(1)
    df['lag_2'] = df['y'].shift(2)
    df['lag_4'] = df['y'].shift(4)
    
    # Rolling statistics
    df['rolling_mean_3'] = df['y'].rolling(window=3).mean()
    df['rolling_std_3'] = df['y'].rolling(window=3).std()
    df['rolling_max_3'] = df['y'].rolling(window=3).max()
    df['rolling_min_3'] = df['y'].rolling(window=3).min()
    
    # Percentage change features
    df['pct_change_1'] = df['y'].pct_change(1)
    df['pct_change_4'] = df['y'].pct_change(4)
    
    return df

def prepare_data_for_training(df_prod: pd.DataFrame, test_ratio: float = 0.3) -> tuple:
    """
    Chuẩn bị dữ liệu cho training
    
    Args:
        df_prod: DataFrame với cột 'Week' và 'TotalQuantity'
        test_ratio: Tỷ lệ dữ liệu test
    
    Returns:
        Tuple (train_df, test_df) hoặc (None, None) nếu không đủ dữ liệu
    """
    if df_prod['TotalQuantity'].count() < 6:
        return None, None
    
    # Chuẩn bị dữ liệu
    df = df_prod[['Week', 'TotalQuantity']].copy()
    df.columns = ['ds', 'y']
    df['ds'] = pd.to_datetime(df['ds'])
    df = df.sort_values('ds').reset_index(drop=True)
    
    # Tạo features
    df = create_features(df).dropna().reset_index(drop=True)
    
    # Split train/test
    split_idx = int(len(df) * (1 - test_ratio))
    train_df = df.iloc[:split_idx]
    test_df = df.iloc[split_idx:]
    
    if train_df.shape[0] < 5 or test_df.shape[0] < 2:
        return None, None
    
    return train_df, test_df

