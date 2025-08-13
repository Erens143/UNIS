from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.config.database import get_db
from app.forecasting.service import ForecastingService
from app.forecasting.schemas import ForecastRequest, ForecastResponse, ModelTrainingRequest, ModelTrainingResponse
from app.common.logger import forecasting_logger

router = APIRouter(prefix="/forecasting", tags=["forecasting"])

@router.post("/forecast", response_model=ForecastResponse)
async def create_forecast(
    request: ForecastRequest,
    db: Session = Depends(get_db)
):
    """Tạo dự báo nhu cầu cho sản phẩm"""
    try:
        forecasting_logger.info(f"Creating forecast for model {request.model_id}")
        service = ForecastingService(db)
        result = await service.create_forecast(request)
        return result
    except Exception as e:
        forecasting_logger.error(f"Error creating forecast: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/products")
async def get_products(db: Session = Depends(get_db)):
    """Lấy danh sách sản phẩm có sẵn"""
    try:
        service = ForecastingService(db)
        products = service.get_available_products()
        return {"products": products}
    except Exception as e:
        forecasting_logger.error(f"Error getting products: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/models")
async def get_models(db: Session = Depends(get_db)):
    """Lấy danh sách mô hình có sẵn"""
    try:
        service = ForecastingService(db)
        models = service.get_available_models()
        return {"models": models}
    except Exception as e:
        forecasting_logger.error(f"Error getting models: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/train", response_model=ModelTrainingResponse)
async def train_model(
    request: ModelTrainingRequest,
    db: Session = Depends(get_db)
):
    """Huấn luyện mô hình mới"""
    try:
        forecasting_logger.info(f"Training new model: {request.model_type}")
        service = ForecastingService(db)
        result = await service.train_model(request)
        return result
    except Exception as e:
        forecasting_logger.error(f"Error training model: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history/{product_id}")
async def get_forecast_history(
    product_id: str,
    db: Session = Depends(get_db)
):
    """Lấy lịch sử dự báo cho sản phẩm"""
    try:
        service = ForecastingService(db)
        history = service.get_forecast_history(product_id)
        return {"history": history}
    except Exception as e:
        forecasting_logger.error(f"Error getting forecast history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/historical-data/{product_id}")
async def get_historical_data(
    product_id: str,
    db: Session = Depends(get_db)
):
    """Lấy dữ liệu lịch sử thực tế cho sản phẩm từ database"""
    try:
        service = ForecastingService(db)
        historical_data = service.get_product_historical_data(product_id)
        return {"historical_data": historical_data}
    except Exception as e:
        forecasting_logger.error(f"Error getting historical data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
