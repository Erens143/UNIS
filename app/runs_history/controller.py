from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any

from app.config.database import get_db
from app.runs_history.service import RunsHistoryService

router = APIRouter(prefix="/runs", tags=["Forecast Runs History"])

@router.get("/")
async def get_runs(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    model_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Lấy danh sách tất cả forecast_runs
    """
    service = RunsHistoryService(db)
    runs = service.get_runs(limit=limit, offset=offset, model_id=model_id, status=status)
    
    return {
        "message": "Forecast runs retrieved successfully",
        "data": runs,
        "count": len(runs),
        "pagination": {
            "limit": limit,
            "offset": offset
        }
    }

@router.get("/{run_id}")
async def get_run_by_id(
    run_id: int,
    db: Session = Depends(get_db)
):
    """
    Xem chi tiết 1 run
    """
    service = RunsHistoryService(db)
    run = service.get_run_by_id(run_id)
    
    if not run:
        raise HTTPException(status_code=404, detail="Forecast run not found")
    
    return {
        "message": "Forecast run details retrieved successfully",
        "data": run
    }

@router.delete("/{run_id}")
async def delete_run(
    run_id: int,
    db: Session = Depends(get_db)
):
    """
    Xóa 1 run
    """
    service = RunsHistoryService(db)
    success = service.delete_run(run_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Forecast run not found")
    
    return {
        "message": "Forecast run deleted successfully",
        "success": True
    }

