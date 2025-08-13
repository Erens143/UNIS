import pandas as pd
import numpy as np
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller
from typing import Dict, Any, Tuple
import warnings
warnings.filterwarnings('ignore')

class ARIMAModel:
    """ARIMA Model cho demand forecasting"""
    
    def __init__(self, p: int = 1, d: int = 1, q: int = 1):
        self.p = p
        self.d = d
        self.q = q
        self.model = None
        self.fitted_model = None
        
    def check_stationarity(self, data: pd.Series) -> Dict[str, Any]:
        """Kiểm tra tính dừng của dữ liệu"""
        result = adfuller(data.dropna())
        
        return {
            "adf_statistic": result[0],
            "p_value": result[1],
            "critical_values": result[4],
            "is_stationary": result[1] < 0.05
        }
    
    def auto_arima(self, data: pd.Series, max_p: int = 3, max_d: int = 2, max_q: int = 3) -> Tuple[int, int, int]:
        """Tự động tìm tham số ARIMA tối ưu"""
        best_aic = float('inf')
        best_params = (1, 1, 1)
        
        for p in range(max_p + 1):
            for d in range(max_d + 1):
                for q in range(max_q + 1):
                    try:
                        model = ARIMA(data, order=(p, d, q))
                        fitted_model = model.fit()
                        
                        if fitted_model.aic < best_aic:
                            best_aic = fitted_model.aic
                            best_params = (p, d, q)
                    except:
                        continue
        
        return best_params
    
    def fit(self, data: pd.Series, auto_optimize: bool = True) -> Dict[str, Any]:
        """Huấn luyện model ARIMA"""
        if auto_optimize:
            self.p, self.d, self.q = self.auto_arima(data)
        
        try:
            self.model = ARIMA(data, order=(self.p, self.d, self.q))
            self.fitted_model = self.model.fit()
            
            return {
                "success": True,
                "parameters": {"p": self.p, "d": self.d, "q": self.q},
                "aic": self.fitted_model.aic,
                "bic": self.fitted_model.bic,
                "summary": str(self.fitted_model.summary())
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def forecast(self, periods: int = 12) -> Dict[str, Any]:
        """Dự báo với ARIMA model"""
        if self.fitted_model is None:
            raise ValueError("Model chưa được huấn luyện")
        
        try:
            forecast_result = self.fitted_model.forecast(steps=periods)
            conf_int = self.fitted_model.get_forecast(steps=periods).conf_int()
            
            return {
                "forecast": forecast_result.tolist(),
                "confidence_intervals": {
                    "lower": conf_int.iloc[:, 0].tolist(),
                    "upper": conf_int.iloc[:, 1].tolist()
                },
                "parameters": {"p": self.p, "d": self.d, "q": self.q}
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_model_info(self) -> Dict[str, Any]:
        """Lấy thông tin model"""
        if self.fitted_model is None:
            return {"status": "not_fitted"}
        
        return {
            "model_type": "ARIMA",
            "parameters": {"p": self.p, "d": self.d, "q": self.q},
            "aic": self.fitted_model.aic,
            "bic": self.fitted_model.bic,
            "status": "fitted"
        }

