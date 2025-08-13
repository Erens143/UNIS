from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, date

class ForecastPoint(BaseModel):
    """Single forecast point"""
    date: date
    value: float
    confidence_lower: Optional[float] = None
    confidence_upper: Optional[float] = None
    
    class Config:
        json_encoders = {
            date: lambda v: v.isoformat()
        }

class ForecastRequest(BaseModel):
    """Request for forecasting"""
    model_id: int
    group_code: str  # Mã sản phẩm để dự báo
    periods: int = Field(12, ge=1, le=100)
    confidence_level: float = Field(0.95, ge=0.5, le=0.99)
    
class ForecastResponse(BaseModel):
    """Response for forecasting"""
    model_id: int
    model_name: str
    forecast_points: List[ForecastPoint]
    metrics: Optional[Dict[str, float]] = None
    execution_time: float
    
    class Config:
        json_encoders = {
            date: lambda v: v.isoformat()
        }

class ModelTrainingRequest(BaseModel):
    """Request for model training"""
    model_type: str = "XGBoost"  # Default to XGBoost
    parameters: Optional[Dict[str, Any]] = None  # Can include group_code
    data_source: str = "model_data"  # Default data source

class ModelTrainingResponse(BaseModel):
    """Response for model training"""
    model_id: int
    model_name: str
    status: str
    training_time: float
    metrics: Optional[Dict[str, float]] = None
