from sqlalchemy.orm import Session
from fastapi import HTTPException
from typing import List, Dict, Any, Optional

from app.models.database_models import Forecast, ForecastingModel
from app.models.database_models import UploadedData

class HistoryService:
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_forecast_history(self, limit: int = 50, offset: int = 0, model_type: Optional[str] = None) -> Dict[str, Any]:
        """Lấy lịch sử dự báo"""
        
        query = self.db.query(Forecast).join(ForecastingModel)
        
        if model_type:
            query = query.filter(ForecastingModel.model_type == model_type)
        
        total = query.count()
        forecasts = query.order_by(Forecast.forecast_date.desc()).offset(offset).limit(limit).all()
        
        history = []
        for forecast in forecasts:
            model = self.db.query(ForecastingModel).filter(ForecastingModel.id == forecast.model_id).first()
            upload = self.db.query(UploadedData).filter(UploadedData.id == model.upload_id).first()
            
            history.append({
                "forecast_id": forecast.id,
                "model_id": model.id,
                "model_name": model.name,
                "model_type": model.model_type,
                "upload_filename": upload.filename,
                "forecast_date": forecast.forecast_date,
                "periods": forecast.periods,
                "status": forecast.status
            })
        
        return {
            "forecasts": history,
            "total": total,
            "limit": limit,
            "offset": offset
        }
    
    def get_forecast_details(self, forecast_id: int) -> Dict[str, Any]:
        """Lấy chi tiết một forecast"""
        
        forecast = self.db.query(Forecast).filter(Forecast.id == forecast_id).first()
        if not forecast:
            raise HTTPException(status_code=404, detail="Forecast not found")
        
        model = self.db.query(ForecastingModel).filter(ForecastingModel.id == forecast.model_id).first()
        upload = self.db.query(UploadedData).filter(UploadedData.id == model.upload_id).first()
        
        return {
            "forecast_id": forecast.id,
            "model_id": model.id,
            "model_name": model.name,
            "model_type": model.model_type,
            "model_parameters": model.parameters,
            "upload_filename": upload.filename,
            "upload_date": upload.upload_date,
            "forecast_date": forecast.forecast_date,
            "periods": forecast.periods,
            "forecast_data": forecast.forecast_data,
            "confidence_intervals": forecast.confidence_intervals,
            "status": forecast.status
        }
    
    def get_model_history(self, limit: int = 50, offset: int = 0) -> Dict[str, Any]:
        """Lấy lịch sử models"""
        
        total = self.db.query(ForecastingModel).count()
        models = self.db.query(ForecastingModel).order_by(ForecastingModel.created_date.desc()).offset(offset).limit(limit).all()
        
        history = []
        for model in models:
            upload = self.db.query(UploadedData).filter(UploadedData.id == model.upload_id).first()
            forecasts_count = self.db.query(Forecast).filter(Forecast.model_id == model.id).count()
            
            history.append({
                "model_id": model.id,
                "model_name": model.name,
                "model_type": model.model_type,
                "parameters": model.parameters,
                "upload_filename": upload.filename,
                "created_date": model.created_date,
                "status": model.status,
                "training_time": model.training_time,
                "forecasts_count": forecasts_count,
                "description": model.description
            })
        
        return {
            "models": history,
            "total": total,
            "limit": limit,
            "offset": offset
        }
    
    def delete_forecast(self, forecast_id: int) -> bool:
        """Xóa forecast"""
        
        forecast = self.db.query(Forecast).filter(Forecast.id == forecast_id).first()
        if not forecast:
            raise HTTPException(status_code=404, detail="Forecast not found")
        
        try:
            self.db.delete(forecast)
            self.db.commit()
            return True
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Delete failed: {str(e)}")
