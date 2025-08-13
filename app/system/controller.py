from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any

from app.config.database import get_db
from app.system.service import SystemService

router = APIRouter(prefix="/system", tags=["System"])

@router.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """
    Kiểm tra sức khỏe hệ thống
    """
    service = SystemService(db)
    health = service.get_system_health()
    return health

@router.get("/stats")
async def get_system_stats(db: Session = Depends(get_db)):
    """
    Lấy thống kê hệ thống
    """
    service = SystemService(db)
    stats = service.get_system_stats()
    return {
        "message": "System statistics retrieved successfully",
        "data": stats
    }

@router.get("/info")
async def get_system_info():
    """
    Lấy thông tin hệ thống
    """
    service = SystemService()
    info = service.get_system_info()
    return {
        "message": "System information retrieved successfully",
        "data": info
    }

@router.get("/config")
async def get_system_config():
    """
    Lấy config hệ thống
    """
    service = SystemService()
    config = service.get_system_config()
    return {
        "message": "System configuration retrieved successfully",
        "data": config
    }
