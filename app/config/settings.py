import os
from typing import List

class Settings:
    # API Settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Demand Forecasting API"
    
    # Database
    DATABASE_URL: str = "sqlite:///./demand_forecasting.db"
    
    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",  # React frontend
        "http://localhost:8080",
    ]
    
    # File upload settings
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS: List[str] = [".csv", ".xlsx", ".xls"]
    
    # Model settings
    DEFAULT_FORECAST_PERIODS: int = 12
    MIN_DATA_POINTS: int = 30
    
    # Evaluation metrics
    METRICS: List[str] = ["MAE", "RMSE", "MAPE", "R2"]

settings = Settings()

