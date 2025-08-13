from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from app.config.database import get_db
from app.evaluation.service import EvaluationService

router = APIRouter(prefix="/evaluation", tags=["Model Evaluation"])

@router.post("/compare")
async def compare_models(
    forecast_ids: List[int],
    db: Session = Depends(get_db)
):
    """
    So sánh nhiều models dựa trên metrics
    """
    service = EvaluationService(db)
    result = service.compare_models(forecast_ids)
    return {
        "message": "Model comparison completed",
        "data": result
    }

@router.get("/metrics/{forecast_id}")
async def get_forecast_metrics(forecast_id: int, db: Session = Depends(get_db)):
    """
    Lấy metrics của một forecast
    """
    service = EvaluationService(db)
    metrics = service.get_forecast_metrics(forecast_id)
    return {
        "message": "Metrics retrieved successfully",
        "data": metrics
    }

@router.get("/best-model")
async def get_best_model(
    metric: str = "RMSE",
    db: Session = Depends(get_db)
):
    """
    Lấy model tốt nhất theo metric
    """
    service = EvaluationService(db)
    result = service.get_best_model(metric)
    return {
        "message": f"Best model by {metric}",
        "data": result
    }

