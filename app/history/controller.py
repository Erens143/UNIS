from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional

from app.config.database import get_db
from app.history.service import HistoryService

router = APIRouter(prefix="/history", tags=["Forecast History"])

@router.get("/forecasts")
async def get_forecast_history(
    limit: int = 50,
    offset: int = 0,
    model_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Lấy lịch sử dự báo
    """
    service = HistoryService(db)
    history = service.get_forecast_history(limit, offset, model_type)
    return {
        "message": "Forecast history retrieved successfully",
        "data": history
    }

@router.get("/forecasts/{forecast_id}")
async def get_forecast_details(forecast_id: int, db: Session = Depends(get_db)):
    """
    Lấy chi tiết một forecast
    """
    service = HistoryService(db)
    details = service.get_forecast_details(forecast_id)
    return {
        "message": "Forecast details retrieved successfully",
        "data": details
    }

@router.get("/models")
async def get_model_history(
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    Lấy lịch sử models
    """
    service = HistoryService(db)
    history = service.get_model_history(limit, offset)
    return {
        "message": "Model history retrieved successfully",
        "data": history
    }

@router.delete("/forecasts/{forecast_id}")
async def delete_forecast(forecast_id: int, db: Session = Depends(get_db)):
    """
    Xóa forecast
    """
    service = HistoryService(db)
    success = service.delete_forecast(forecast_id)
    return {
        "message": "Forecast deleted successfully",
        "success": success
    }

