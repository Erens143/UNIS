import pandas as pd
import numpy as np
import joblib
import math
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from typing import Dict, Any, List, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

from .data_preprocessing import create_features, FEATURES, prepare_data_for_training

class XGBoostModel:
    """XGBoost Model cho demand forecasting - Sử dụng code tối ưu"""
    
    def __init__(self, **params):
        self.params = {
            'n_estimators': 100,
            'learning_rate': 0.1,
            'random_state': 42,
            **params
        }
        self.model = None
        self.is_fitted = False
        self.feature_names = FEATURES
        
    def train_xgb(self, df_prod: pd.DataFrame, save_path: str = None, test_ratio: float = 0.3) -> Tuple[Optional[XGBRegressor], Optional[pd.DataFrame]]:
        """
        Train XGBoost model theo code tối ưu
        
        Args:
            df_prod: DataFrame với cột 'Week' và 'TotalQuantity'
            save_path: Đường dẫn lưu model (optional)
            test_ratio: Tỷ lệ dữ liệu test
        
        Returns:
            Tuple (model, test_df) hoặc (None, None) nếu không đủ dữ liệu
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
        split_idx = math.ceil(len(df) * (1 - test_ratio))
        train_df = df.iloc[:split_idx]
        test_df = df.iloc[split_idx:]

        if train_df.shape[0] < 5 or test_df.shape[0] < 2:
            return None, None

        # Train model
        self.model = XGBRegressor(**self.params)
        self.model.fit(train_df[FEATURES], train_df['y'])
        self.is_fitted = True

        # Lưu model nếu có đường dẫn
        if save_path:
            joblib.dump(self.model, save_path)

        return self.model, test_df

    def forecast_xgb(self, model_path: str, df_input: pd.DataFrame) -> pd.DataFrame:
        """
        Forecast sử dụng model đã train
        
        Args:
            model_path: Đường dẫn đến model đã lưu
            df_input: DataFrame input cho forecasting
        
        Returns:
            DataFrame với cột 'yhat' chứa predictions
        """
        if self.model is None:
            self.model = joblib.load(model_path)
        
        # Tạo features
        df_input = create_features(df_input)
        
        # Fill missing values cho lag features bằng 0 hoặc giá trị trung bình
        lag_features = ['lag_1', 'lag_2', 'lag_4']
        for feature in lag_features:
            if feature in df_input.columns:
                df_input[feature] = df_input[feature].fillna(0)
        
        # Fill missing values cho rolling features
        rolling_features = ['rolling_mean_3', 'rolling_std_3', 'rolling_max_3', 'rolling_min_3']
        for feature in rolling_features:
            if feature in df_input.columns:
                df_input[feature] = df_input[feature].fillna(0)
        
        # Fill missing values cho pct_change features
        pct_features = ['pct_change_1', 'pct_change_4']
        for feature in pct_features:
            if feature in df_input.columns:
                df_input[feature] = df_input[feature].fillna(0)
        
        # Đảm bảo tất cả features có sẵn
        for feature in FEATURES:
            if feature not in df_input.columns:
                df_input[feature] = 0
        
        # Thực hiện dự báo
        y_pred = self.model.predict(df_input[FEATURES])
        df_input['yhat'] = y_pred
        return df_input
    
    def fit(self, data: pd.Series, test_size: float = 0.2) -> Dict[str, Any]:
        """Train model - Tương thích với API cũ"""
        try:
            # Chuyển đổi dữ liệu sang format mới
            df_prod = pd.DataFrame({
                'Week': data.index,
                'TotalQuantity': data.values
            })
            
            # Sử dụng phương thức train mới
            model, test_df = self.train_xgb(df_prod, test_ratio=test_size)
            
            if model is None:
                return {"error": "Không đủ dữ liệu để train"}
            
            # Tính metrics trên test set
            if test_df is not None and len(test_df) > 0:
                y_pred = model.predict(test_df[FEATURES])
                y_true = test_df['y']
                mae = mean_absolute_error(y_true, y_pred)
                rmse = np.sqrt(mean_squared_error(y_true, y_pred))
            else:
                mae = rmse = 0
            
            return {
                "status": "success",
                "train_samples": len(data) - len(test_df) if test_df is not None else len(data),
                "test_samples": len(test_df) if test_df is not None else 0,
                "mae": mae,
                "rmse": rmse,
                "feature_names": self.feature_names
            }
            
        except Exception as e:
            return {"error": f"Lỗi training: {str(e)}"}
    
    def forecast(self, data: pd.Series, periods: int = 12) -> Dict[str, Any]:
        """Thực hiện dự báo - Tương thích với API cũ"""
        if not self.is_fitted and self.model is None:
            return {"error": "Model chưa được train"}
        
        try:
            # Tạo dữ liệu cho forecasting
            last_date = data.index[-1]
            future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=periods, freq='D')
            
            # Tạo DataFrame cho forecasting
            df_input = pd.DataFrame({
                'ds': future_dates,
                'y': [np.nan] * periods
            })
            
            # Thực hiện dự báo
            result_df = self.forecast_xgb("", df_input)  # Không cần model_path vì đã có model
            
            # Tạo kết quả
            forecast_data = []
            for i, (_, row) in enumerate(result_df.iterrows()):
                forecast_data.append({
                    "date": row['ds'].strftime("%Y-%m-%d"),
                    "prediction": float(row['yhat']),
                    "period": i + 1
                })
            
            return {
                "status": "success",
                "forecast_data": forecast_data,
                "periods": periods,
                "model_type": "XGBoost"
            }
            
        except Exception as e:
            return {"error": f"Lỗi forecasting: {str(e)}"}
    
    def get_model_info(self) -> Dict[str, Any]:
        """Lấy thông tin model"""
        return {
            "model_type": "XGBoost",
            "is_fitted": self.is_fitted,
            "parameters": self.params,
            "feature_names": self.feature_names
        }
