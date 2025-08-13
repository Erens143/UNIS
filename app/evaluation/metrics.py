import numpy as np
import pandas as pd
from typing import Dict, Any, List
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

class EvaluationMetrics:
    """Tính toán các metrics đánh giá model"""
    
    @staticmethod
    def mae(y_true: List[float], y_pred: List[float]) -> float:
        """Mean Absolute Error"""
        return mean_absolute_error(y_true, y_pred)
    
    @staticmethod
    def rmse(y_true: List[float], y_pred: List[float]) -> float:
        """Root Mean Square Error"""
        return np.sqrt(mean_squared_error(y_true, y_pred))
    
    @staticmethod
    def mape(y_true: List[float], y_pred: List[float]) -> float:
        """Mean Absolute Percentage Error"""
        y_true = np.array(y_true)
        y_pred = np.array(y_pred)
        
        # Tránh chia cho 0
        mask = y_true != 0
        if not np.any(mask):
            return float('inf')
        
        return np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100
    
    @staticmethod
    def r2(y_true: List[float], y_pred: List[float]) -> float:
        """R-squared Score"""
        return r2_score(y_true, y_pred)
    
    @staticmethod
    def mse(y_true: List[float], y_pred: List[float]) -> float:
        """Mean Square Error"""
        return mean_squared_error(y_true, y_pred)
    
    @staticmethod
    def calculate_all_metrics(y_true: List[float], y_pred: List[float]) -> Dict[str, float]:
        """Tính toán tất cả metrics"""
        return {
            "MAE": EvaluationMetrics.mae(y_true, y_pred),
            "RMSE": EvaluationMetrics.rmse(y_true, y_pred),
            "MAPE": EvaluationMetrics.mape(y_true, y_pred),
            "R2": EvaluationMetrics.r2(y_true, y_pred),
            "MSE": EvaluationMetrics.mse(y_true, y_pred)
        }
    
    @staticmethod
    def compare_models(actual: List[float], predictions: Dict[str, List[float]]) -> Dict[str, Dict[str, float]]:
        """So sánh nhiều models"""
        results = {}
        
        for model_name, pred in predictions.items():
            results[model_name] = EvaluationMetrics.calculate_all_metrics(actual, pred)
        
        return results
    
    @staticmethod
    def get_best_model(comparison_results: Dict[str, Dict[str, float]], metric: str = "RMSE") -> str:
        """Tìm model tốt nhất theo metric"""
        if metric in ["MAE", "RMSE", "MAPE", "MSE"]:
            # Lower is better
            best_model = min(comparison_results.keys(), 
                           key=lambda x: comparison_results[x][metric])
        elif metric == "R2":
            # Higher is better
            best_model = max(comparison_results.keys(), 
                           key=lambda x: comparison_results[x][metric])
        else:
            raise ValueError(f"Unknown metric: {metric}")
        
        return best_model
    
    @staticmethod
    def create_comparison_table(comparison_results: Dict[str, Dict[str, float]]) -> pd.DataFrame:
        """Tạo bảng so sánh models"""
        df = pd.DataFrame(comparison_results).T
        df = df.round(4)
        return df

