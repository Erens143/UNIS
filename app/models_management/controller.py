from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel

from app.config.database import get_db
from app.models_management.service import ModelsManagementService

router = APIRouter(prefix="/models", tags=["Models Management"])

# Pydantic models
class ModelCreate(BaseModel):
    name: str
    description: Optional[str] = None
    params: Optional[str] = None
    model_type: str = "XGBoost"

class ModelUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    params: Optional[str] = None
    model_type: Optional[str] = None
    status: Optional[str] = None

@router.get("/")
async def get_models(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    model_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Lấy danh sách model
    """
    service = ModelsManagementService(db)
    models = service.get_models(limit=limit, offset=offset, model_type=model_type, status=status)
    return {
        "message": "Models retrieved successfully",
        "data": models,
        "count": len(models),
        "pagination": {
            "limit": limit,
            "offset": offset
        }
    }

@router.post("/")
async def create_model(
    model_data: ModelCreate,
    db: Session = Depends(get_db)
):
    """
    Thêm model mới
    """
    service = ModelsManagementService(db)
    model = service.create_model(model_data.dict())
    return {
        "message": "Model created successfully",
        "data": model
    }

@router.get("/{model_id}")
async def get_model_by_id(
    model_id: int,
    db: Session = Depends(get_db)
):
    """
    Lấy thông tin model
    """
    service = ModelsManagementService(db)
    model = service.get_model_by_id(model_id)
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    return {
        "message": "Model retrieved successfully",
        "data": model
    }

@router.put("/{model_id}")
async def update_model(
    model_id: int,
    model_data: ModelUpdate,
    db: Session = Depends(get_db)
):
    """
    Cập nhật model
    """
    service = ModelsManagementService(db)
    model = service.update_model(model_id, model_data.dict(exclude_unset=True))
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    return {
        "message": "Model updated successfully",
        "data": model
    }

@router.delete("/{model_id}")
async def delete_model(
    model_id: int,
    db: Session = Depends(get_db)
):
    """
    Xóa model
    """
    service = ModelsManagementService(db)
    success = service.delete_model(model_id)
    if not success:
        raise HTTPException(status_code=404, detail="Model not found")
    
    return {
        "message": "Model deleted successfully",
        "success": True
    }

