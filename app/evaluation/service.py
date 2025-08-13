from sqlalchemy.orm import Session
from fastapi import HTTPException
from typing import List, Dict, Any
import pandas as pd

from app.evaluation.metrics import EvaluationMetrics
from app.models.database_models import Forecast, ForecastingModel
from app.models.database_models import UploadedData
from app.data_ingestion.utils import read_data_file

class EvaluationService:
    
    def __init__(self, db: Session):
        self.db = db
    
    def compare_models(self, forecast_ids: List[int]) -> Dict[str, Any]:
        """So sánh nhiều models"""
        
        if len(forecast_ids) < 2:
            raise HTTPException(status_code=400, detail="Need at least 2 forecasts to compare")
        
        forecasts = []
        actual_data = []
        
        for forecast_id in forecast_ids:
            forecast = self.db.query(Forecast).filter(Forecast.id == forecast_id).first()
            if not forecast:
                raise HTTPException(status_code=404, detail=f"Forecast {forecast_id} not found")
            
            # Lấy actual data
            model = self.db.query(ForecastingModel).filter(ForecastingModel.id == forecast.model_id).first()
            upload = self.db.query(UploadedData).filter(UploadedData.id == model.upload_id).first()
            
            df = read_data_file(upload.file_path, upload.file_type)
            date_col = df.columns[0]
            value_col = df.columns[1]
            
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.set_index(date_col)
            
            # Lấy actual data cho test period
            test_data = df[value_col].tail(len(forecast.forecast_data))
            
            forecasts.append({
                "forecast_id": forecast_id,
                "model_name": model.name,
                "model_type": model.model_type,
                "predictions": forecast.forecast_data,
                "actual": test_data.tolist()
            })
            
            if not actual_data:
                actual_data = test_data.tolist()
        
        # Tính metrics cho từng model
        comparison_results = {}
        for forecast in forecasts:
            model_name = f"{forecast['model_type']}_{forecast['model_name']}"
            comparison_results[model_name] = EvaluationMetrics.calculate_all_metrics(
                actual_data, forecast['predictions']
            )
        
        # Tìm model tốt nhất cho từng metric
        best_models = {}
        for metric in ["MAE", "RMSE", "MAPE", "R2"]:
            best_models[metric] = EvaluationMetrics.get_best_model(comparison_results, metric)
        
        return {
            "comparison_table": comparison_results,
            "best_models": best_models,
            "forecasts": forecasts
        }
    
    def get_forecast_metrics(self, forecast_id: int) -> Dict[str, Any]:
        """Lấy metrics của một forecast"""
        
        forecast = self.db.query(Forecast).filter(Forecast.id == forecast_id).first()
        if not forecast:
            raise HTTPException(status_code=404, detail="Forecast not found")
        
        # Lấy actual data
        model = self.db.query(ForecastingModel).filter(ForecastingModel.id == forecast.model_id).first()
        upload = self.db.query(UploadedData).filter(UploadedData.id == model.upload_id).first()
        
        df = read_data_file(upload.file_path, upload.file_type)
        date_col = df.columns[0]
        value_col = df.columns[1]
        
        df[date_col] = pd.to_datetime(df[date_col])
        df = df.set_index(date_col)
        
        # Lấy actual data cho test period
        test_data = df[value_col].tail(len(forecast.forecast_data))
        
        # Tính metrics
        metrics = EvaluationMetrics.calculate_all_metrics(
            test_data.tolist(), forecast.forecast_data
        )
        
        return {
            "forecast_id": forecast_id,
            "model_name": model.name,
            "model_type": model.model_type,
            "metrics": metrics,
            "actual_data": test_data.tolist(),
            "forecast_data": forecast.forecast_data
        }
    
    def get_best_model(self, metric: str = "RMSE") -> Dict[str, Any]:
        """Lấy model tốt nhất theo metric"""
        
        # Lấy tất cả forecasts
        forecasts = self.db.query(Forecast).all()
        
        if not forecasts:
            raise HTTPException(status_code=404, detail="No forecasts found")
        
        best_forecast = None
        best_metric_value = float('inf') if metric != "R2" else float('-inf')
        
        for forecast in forecasts:
            # Lấy actual data
            model = self.db.query(ForecastingModel).filter(ForecastingModel.id == forecast.model_id).first()
            upload = self.db.query(UploadedData).filter(UploadedData.id == model.upload_id).first()
            
            df = read_data_file(upload.file_path, upload.file_type)
            date_col = df.columns[0]
            value_col = df.columns[1]
            
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.set_index(date_col)
            
            # Lấy actual data cho test period
            test_data = df[value_col].tail(len(forecast.forecast_data))
            
            # Tính metric
            metrics = EvaluationMetrics.calculate_all_metrics(
                test_data.tolist(), forecast.forecast_data
            )
            
            metric_value = metrics[metric]
            
            # So sánh
            if metric == "R2":
                if metric_value > best_metric_value:
                    best_metric_value = metric_value
                    best_forecast = forecast
            else:
                if metric_value < best_metric_value:
                    best_metric_value = metric_value
                    best_forecast = forecast
        
        if best_forecast:
            model = self.db.query(ForecastingModel).filter(ForecastingModel.id == best_forecast.model_id).first()
            return {
                "forecast_id": best_forecast.id,
                "model_id": model.id,
                "model_name": model.name,
                "model_type": model.model_type,
                "best_metric": metric,
                "metric_value": best_metric_value
            }
        
        return {"message": "No suitable model found"}
