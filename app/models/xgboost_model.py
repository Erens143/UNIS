# -*- coding: utf-8 -*-
"""
XGBoost Model for Demand Forecasting
"""

import joblib
import xgboost as xgb
import numpy as np
import pandas as pd
import math
import os
from sklearn.metrics import mean_absolute_error, mean_squared_error
from typing import Tuple, Optional, Dict, Any
import logging

# Setup logging
logger = logging.getLogger(__name__)

FEATURES = ['week_num', 'month', 'quarter', 'year', 'lag_1', 'rolling_mean_3', 'rolling_std_3']

def create_features(df: pd.DataFrame) -> pd.DataFrame:
    """Tạo features cho mô hình"""
    df = df.copy()
    
    # Convert date to datetime if needed
    if not pd.api.types.is_datetime64_any_dtype(df['ds']):
        df['ds'] = pd.to_datetime(df['ds'])
    
    # Time-based features
    df['week_num'] = df['ds'].dt.isocalendar().week
    df['month'] = df['ds'].dt.month
    df['quarter'] = df['ds'].dt.quarter
    df['year'] = df['ds'].dt.year
    
    # Lag features
    df['lag_1'] = df['y'].shift(1)
    
    # Rolling features
    df['rolling_mean_3'] = df['y'].rolling(window=3, min_periods=1).mean()
    df['rolling_std_3'] = df['y'].rolling(window=3, min_periods=1).std()
    
    return df

def train_xgb(df_prod: pd.DataFrame, save_path: str, test_ratio: float = 0.3) -> Tuple[Optional[xgb.XGBRegressor], Optional[pd.DataFrame]]:
    """
    Huấn luyện mô hình XGBoost
    
    Args:
        df_prod: DataFrame với cột 'Week' và 'TotalQuantity'
        save_path: Đường dẫn lưu model
        test_ratio: Tỷ lệ dữ liệu test
    
    Returns:
        Tuple[model, test_df] hoặc Tuple[None, None] nếu lỗi
    """
    try:
        if df_prod['TotalQuantity'].count() < 6:
            logger.warning("Insufficient data for training (less than 6 records)")
            return None, None

        # Chuẩn bị dữ liệu
        df = df_prod[['Week', 'TotalQuantity']].copy()
        df.columns = ['ds', 'y']
        df['ds'] = pd.to_datetime(df['ds'])
        df = df.sort_values('ds').reset_index(drop=True)

        # Tạo features
        df = create_features(df).dropna().reset_index(drop=True)

        # Split train/test
        split_idx = math.ceil(len(df) * (1 - test_ratio))
        train_df = df.iloc[:split_idx]
        test_df = df.iloc[split_idx:]

        if train_df.shape[0] < 5 or test_df.shape[0] < 2:
            logger.warning("Insufficient data after split")
            return None, None

        # Huấn luyện model
        model = xgb.XGBRegressor(
            n_estimators=100, 
            learning_rate=0.1,
            max_depth=6,
            random_state=42
        )
        model.fit(train_df[FEATURES], train_df['y'])

        # Tạo thư mục nếu chưa tồn tại
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        
        # Lưu model
        joblib.dump(model, save_path)
        logger.info(f"Model saved to {save_path}")

        return model, test_df
        
    except Exception as e:
        logger.error(f"Error training XGBoost model: {str(e)}")
        return None, None

def forecast_xgb(model_path: str, df_input: pd.DataFrame) -> Optional[pd.DataFrame]:
    """
    Dự báo sử dụng mô hình XGBoost đã train
    
    Args:
        model_path: Đường dẫn đến model đã lưu
        df_input: DataFrame input cho dự báo
    
    Returns:
        DataFrame với cột 'yhat' chứa dự báo
    """
    try:
        # Load model
        model = joblib.load(model_path)
        
        # Chuẩn bị dữ liệu input
        if 'ds' not in df_input.columns or 'y' not in df_input.columns:
            logger.error("Input DataFrame must have 'ds' and 'y' columns")
            return None
            
        df_input = create_features(df_input).dropna()
        
        if df_input.empty:
            logger.error("No valid data after feature creation")
            return None
        
        # Dự báo
        y_pred = model.predict(df_input[FEATURES])
        df_input['yhat'] = y_pred
        
        return df_input
        
    except Exception as e:
        logger.error(f"Error forecasting with XGBoost: {str(e)}")
        return None

def evaluate_model(model: xgb.XGBRegressor, test_df: pd.DataFrame) -> Dict[str, float]:
    """
    Đánh giá mô hình
    
    Args:
        model: Mô hình XGBoost đã train
        test_df: DataFrame test data
    
    Returns:
        Dictionary chứa các metrics
    """
    try:
        if test_df.empty:
            return {"mae": 0.0, "rmse": 0.0, "mape": 0.0}
        
        # Dự báo trên test set
        y_pred = model.predict(test_df[FEATURES])
        y_true = test_df['y'].values
        
        # Tính metrics
        mae = mean_absolute_error(y_true, y_pred)
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        
        # Tính MAPE
        mape = np.mean(np.abs((y_true - y_pred) / np.where(y_true != 0, y_true, 1))) * 100
        
        return {
            "mae": float(mae),
            "rmse": float(rmse),
            "mape": float(mape)
        }
        
    except Exception as e:
        logger.error(f"Error evaluating model: {str(e)}")
        return {"mae": 0.0, "rmse": 0.0, "mape": 0.0}

def prepare_data_for_training(group_code: str, db_session) -> Optional[pd.DataFrame]:
    """
    Chuẩn bị dữ liệu từ database cho training
    
    Args:
        group_code: Mã sản phẩm
        db_session: Database session
    
    Returns:
        DataFrame với cột 'Week' và 'TotalQuantity'
    """
    try:
        from app.models.database_models import ModelData
        
        # Lấy dữ liệu từ database
        data = db_session.query(ModelData)\
            .filter(ModelData.group_code == group_code)\
            .order_by(ModelData.doc_date)\
            .all()
        
        if not data:
            logger.warning(f"No data found for group_code: {group_code}")
            return None
        
        # Chuyển đổi thành DataFrame
        df = pd.DataFrame([
            {
                'Week': item.doc_date,
                'TotalQuantity': item.quantity
            }
            for item in data
        ])
        
        return df
        
    except Exception as e:
        logger.error(f"Error preparing data for training: {str(e)}")
        return None
