from sqlalchemy.orm import Session
from typing import Dict, Any, Optional
import psutil
import platform
import os
from datetime import datetime

from app.models.database_models import UploadedData
from app.models.database_models import ForecastingModel, Forecast

class SystemService:
    
    def __init__(self, db: Optional[Session] = None):
        self.db = db
    
    def get_system_health(self) -> Dict[str, Any]:
        """Kiểm tra sức khỏe hệ thống"""
        
        health_status = {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "checks": {}
        }
        
        # Kiểm tra database
        if self.db:
            try:
                # Test database connection
                self.db.execute("SELECT 1")
                health_status["checks"]["database"] = {
                    "status": "healthy",
                    "message": "Database connection successful"
                }
            except Exception as e:
                health_status["checks"]["database"] = {
                    "status": "unhealthy",
                    "message": f"Database connection failed: {str(e)}"
                }
                health_status["status"] = "unhealthy"
        
        # Kiểm tra disk space
        try:
            disk_usage = psutil.disk_usage('/')
            disk_percent = disk_usage.percent
            health_status["checks"]["disk"] = {
                "status": "healthy" if disk_percent < 90 else "warning",
                "message": f"Disk usage: {disk_percent:.1f}%",
                "free_gb": disk_usage.free / (1024**3)
            }
            if disk_percent > 90:
                health_status["status"] = "warning"
        except Exception as e:
            health_status["checks"]["disk"] = {
                "status": "unhealthy",
                "message": f"Disk check failed: {str(e)}"
            }
            health_status["status"] = "unhealthy"
        
        # Kiểm tra memory
        try:
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            health_status["checks"]["memory"] = {
                "status": "healthy" if memory_percent < 90 else "warning",
                "message": f"Memory usage: {memory_percent:.1f}%",
                "available_gb": memory.available / (1024**3)
            }
            if memory_percent > 90:
                health_status["status"] = "warning"
        except Exception as e:
            health_status["checks"]["memory"] = {
                "status": "unhealthy",
                "message": f"Memory check failed: {str(e)}"
            }
            health_status["status"] = "unhealthy"
        
        return health_status
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Lấy thống kê hệ thống"""
        
        if not self.db:
            return {"error": "Database not available"}
        
        try:
            # Thống kê uploads
            total_uploads = self.db.query(UploadedData).count()
            recent_uploads = self.db.query(UploadedData).filter(
                UploadedData.upload_date >= datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            ).count()
            
            # Thống kê models
            total_models = self.db.query(ForecastingModel).count()
            trained_models = self.db.query(ForecastingModel).filter(
                ForecastingModel.status == "trained"
            ).count()
            failed_models = self.db.query(ForecastingModel).filter(
                ForecastingModel.status == "failed"
            ).count()
            
            # Thống kê forecasts
            total_forecasts = self.db.query(Forecast).count()
            recent_forecasts = self.db.query(Forecast).filter(
                Forecast.forecast_date >= datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            ).count()
            
            # Thống kê theo model type
            model_types = self.db.query(ForecastingModel.model_type).distinct().all()
            model_type_stats = {}
            for model_type in model_types:
                count = self.db.query(ForecastingModel).filter(
                    ForecastingModel.model_type == model_type[0]
                ).count()
                model_type_stats[model_type[0]] = count
            
            return {
                "uploads": {
                    "total": total_uploads,
                    "today": recent_uploads
                },
                "models": {
                    "total": total_models,
                    "trained": trained_models,
                    "failed": failed_models,
                    "by_type": model_type_stats
                },
                "forecasts": {
                    "total": total_forecasts,
                    "today": recent_forecasts
                }
            }
            
        except Exception as e:
            return {"error": f"Failed to get statistics: {str(e)}"}
    
    def get_system_info(self) -> Dict[str, Any]:
        """Lấy thông tin hệ thống"""
        
        return {
            "platform": {
                "system": platform.system(),
                "release": platform.release(),
                "version": platform.version(),
                "machine": platform.machine(),
                "processor": platform.processor()
            },
            "python": {
                "version": platform.python_version(),
                "implementation": platform.python_implementation()
            },
            "directories": {
                "current_working_dir": os.getcwd(),
                "uploads_dir": "uploads",
                "models_dir": "saved_models"
            },
            "timestamp": datetime.now().isoformat()
        }

    def get_system_config(self) -> Dict[str, Any]:
        """Lấy config hệ thống"""
        from app.config.settings import settings
        
        return {
            "api": {
                "version": settings.API_V1_STR,
                "project_name": settings.PROJECT_NAME
            },
            "database": {
                "url": settings.DATABASE_URL,
                "type": "SQLite"
            },
            "cors": {
                "allowed_origins": settings.BACKEND_CORS_ORIGINS
            },
            "file_upload": {
                "upload_dir": settings.UPLOAD_DIR,
                "max_file_size_mb": settings.MAX_FILE_SIZE / (1024 * 1024),
                "allowed_extensions": settings.ALLOWED_EXTENSIONS
            },
            "forecasting": {
                "default_periods": settings.DEFAULT_FORECAST_PERIODS,
                "min_data_points": settings.MIN_DATA_POINTS,
                "evaluation_metrics": settings.METRICS
            },
            "timestamp": datetime.now().isoformat()
        }
