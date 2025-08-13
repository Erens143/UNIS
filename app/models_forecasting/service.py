from sqlalchemy.orm import Session
from fastapi import HTTPException
import pandas as pd
import time
import os
from typing import Dict, Any, List, Optional
import pickle

from app.models.database_models import ForecastingModel, Forecast
from app.models.database_models import UploadedData
from app.data_ingestion.utils import read_data_file
from app.models_forecasting.arima_model import ARIMAModel
from app.models_forecasting.xgboost_model import XGBoostModel

class ForecastingService:
    
    def __init__(self, db: Session):
        self.db = db
        self.models_dir = "saved_models"
        os.makedirs(self.models_dir, exist_ok=True)
    
    def train_model(self, upload_id: int, model_type: str, parameters: Dict[str, Any] = None) -> Dict[str, Any]:
        """Huấn luyện model dự báo"""
        
        # Kiểm tra upload tồn tại
        upload = self.db.query(UploadedData).filter(UploadedData.id == upload_id).first()
        if not upload:
            raise HTTPException(status_code=404, detail="Upload not found")
        
        # Đọc dữ liệu
        df = read_data_file(upload.file_path, upload.file_type)
        
        # Chuẩn bị dữ liệu time series
        if len(df.columns) < 2:
            raise HTTPException(status_code=400, detail="Data must have at least 2 columns (date and value)")
        
        # Giả sử cột đầu tiên là date, cột thứ hai là value
        date_col = df.columns[0]
        value_col = df.columns[1]
        
        # Convert date column
        df[date_col] = pd.to_datetime(df[date_col])
        df = df.set_index(date_col)
        time_series = df[value_col]
        
        # Tạo model record
        model_name = f"{model_type}_{upload.filename}_{int(time.time())}"
        db_model = ForecastingModel(
            name=model_name,
            model_type=model_type,
            parameters=parameters or {},
            upload_id=upload_id,
            status="training"
        )
        
        self.db.add(db_model)
        self.db.commit()
        self.db.refresh(db_model)
        
        try:
            # Huấn luyện model
            start_time = time.time()
            
            if model_type.upper() == "ARIMA":
                model = ARIMAModel(**(parameters or {}))
                result = model.fit(time_series)
                
            elif model_type.upper() == "XGBOOST":
                model = XGBoostModel(**(parameters or {}))
                result = model.fit(time_series)
                
            else:
                raise HTTPException(status_code=400, detail=f"Unsupported model type: {model_type}")
            
            training_time = time.time() - start_time
            
            if result["success"]:
                # Lưu model
                model_path = os.path.join(self.models_dir, f"{model_name}.pkl")
                with open(model_path, 'wb') as f:
                    pickle.dump(model, f)
                
                # Cập nhật database
                db_model.status = "trained"
                db_model.model_path = model_path
                db_model.training_time = training_time
                self.db.commit()
                
                return {
                    "model_id": db_model.id,
                    "model_name": db_model.name,
                    "model_type": db_model.model_type,
                    "training_time": training_time,
                    "parameters": result.get("parameters", {}),
                    "status": "success"
                }
            else:
                db_model.status = "failed"
                self.db.commit()
                raise HTTPException(status_code=500, detail=f"Training failed: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            db_model.status = "failed"
            self.db.commit()
            raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")
    
    def make_forecast(self, model_id: int, periods: int = 12) -> Dict[str, Any]:
        """Thực hiện dự báo"""
        
        # Lấy model từ database
        db_model = self.db.query(ForecastingModel).filter(ForecastingModel.id == model_id).first()
        if not db_model:
            raise HTTPException(status_code=404, detail="Model not found")
        
        if db_model.status != "trained":
            raise HTTPException(status_code=400, detail="Model is not trained")
        
        try:
            # Load model
            with open(db_model.model_path, 'rb') as f:
                model = pickle.load(f)
            
            # Đọc dữ liệu
            upload = self.db.query(UploadedData).filter(UploadedData.id == db_model.upload_id).first()
            df = read_data_file(upload.file_path, upload.file_type)
            
            # Chuẩn bị time series
            date_col = df.columns[0]
            value_col = df.columns[1]
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.set_index(date_col)
            time_series = df[value_col]
            
            # Thực hiện dự báo
            forecast_result = model.forecast(time_series, periods)
            
            if forecast_result.get("success") is False:
                raise HTTPException(status_code=500, detail=f"Forecast failed: {forecast_result.get('error', 'Unknown error')}")
            
            # Lưu forecast vào database
            db_forecast = Forecast(
                model_id=model_id,
                periods=periods,
                forecast_data=forecast_result["forecast"],
                confidence_intervals=forecast_result.get("confidence_intervals"),
                status="completed"
            )
            
            self.db.add(db_forecast)
            self.db.commit()
            self.db.refresh(db_forecast)
            
            return {
                "forecast_id": db_forecast.id,
                "model_id": model_id,
                "model_name": db_model.name,
                "forecast_data": forecast_result["forecast"],
                "confidence_intervals": forecast_result.get("confidence_intervals"),
                "periods": periods
            }
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Forecast failed: {str(e)}")
    
    def get_all_models(self) -> List[Dict[str, Any]]:
        """Lấy danh sách tất cả models"""
        models = self.db.query(ForecastingModel).order_by(ForecastingModel.created_date.desc()).all()
        
        return [
            {
                "id": model.id,
                "name": model.name,
                "model_type": model.model_type,
                "parameters": model.parameters,
                "upload_id": model.upload_id,
                "created_date": model.created_date,
                "status": model.status,
                "training_time": model.training_time,
                "description": model.description
            }
            for model in models
        ]
    
    def get_model_by_id(self, model_id: int) -> Dict[str, Any]:
        """Lấy thông tin model theo ID"""
        model = self.db.query(ForecastingModel).filter(ForecastingModel.id == model_id).first()
        
        if not model:
            raise HTTPException(status_code=404, detail="Model not found")
        
        # Lấy forecasts của model
        forecasts = self.db.query(Forecast).filter(Forecast.model_id == model_id).all()
        
        return {
            "id": model.id,
            "name": model.name,
            "model_type": model.model_type,
            "parameters": model.parameters,
            "upload_id": model.upload_id,
            "created_date": model.created_date,
            "status": model.status,
            "training_time": model.training_time,
            "description": model.description,
            "forecasts_count": len(forecasts)
        }
    
    def delete_model(self, model_id: int) -> bool:
        """Xóa model"""
        model = self.db.query(ForecastingModel).filter(ForecastingModel.id == model_id).first()
        
        if not model:
            raise HTTPException(status_code=404, detail="Model not found")
        
        try:
            # Xóa file model
            if model.model_path and os.path.exists(model.model_path):
                os.remove(model.model_path)
            
            # Xóa forecasts liên quan
            self.db.query(Forecast).filter(Forecast.model_id == model_id).delete()
            
            # Xóa model
            self.db.delete(model)
            self.db.commit()
            
            return True
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Delete failed: {str(e)}")
