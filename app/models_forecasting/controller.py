from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional
import pandas as pd

from app.config.database import get_db
from app.models_forecasting.service import ForecastingService
from app.data_ingestion.utils import read_data_file

router = APIRouter(prefix="/models", tags=["Forecasting Models"])

@router.post("/train")
async def train_model(
    upload_id: int,
    model_type: str,
    parameters: Optional[Dict[str, Any]] = None,
    db: Session = Depends(get_db)
):
    """
    Huấn luyện model dự báo
    """
    service = ForecastingService(db)
    result = service.train_model(upload_id, model_type, parameters)
    return {
        "message": "Model training completed",
        "data": result
    }

@router.post("/forecast")
async def make_forecast(
    model_id: int,
    periods: int = 12,
    db: Session = Depends(get_db)
):
    """
    Thực hiện dự báo với model đã train
    """
    service = ForecastingService(db)
    result = service.make_forecast(model_id, periods)
    return {
        "message": "Forecast completed",
        "data": result
    }

@router.get("/list")
async def list_models(db: Session = Depends(get_db)):
    """
    Lấy danh sách tất cả models
    """
    service = ForecastingService(db)
    models = service.get_all_models()
    return {
        "message": "Models retrieved successfully",
        "data": models,
        "count": len(models)
    }

@router.get("/{model_id}")
async def get_model_details(model_id: int, db: Session = Depends(get_db)):
    """
    Lấy thông tin chi tiết model
    """
    service = ForecastingService(db)
    model = service.get_model_by_id(model_id)
    return {
        "message": "Model details retrieved successfully",
        "data": model
    }

@router.delete("/{model_id}")
async def delete_model(model_id: int, db: Session = Depends(get_db)):
    """
    Xóa model
    """
    service = ForecastingService(db)
    success = service.delete_model(model_id)
    return {
        "message": "Model deleted successfully",
        "success": success
    }

