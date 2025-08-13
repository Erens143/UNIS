from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import pandas as pd

from app.config.database import get_db
from app.data_ingestion.service import DataIngestionService

router = APIRouter(prefix="/data", tags=["Data Ingestion"])

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    description: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Upload file dữ liệu (CSV, Excel)
    """
    service = DataIngestionService(db)
    result = service.upload_file(file, description)
    return {
        "message": "File uploaded successfully",
        "data": result
    }

@router.get("/uploads")
async def get_all_uploads(db: Session = Depends(get_db)):
    """
    Lấy danh sách tất cả file đã upload
    """
    service = DataIngestionService(db)
    uploads = service.get_all_uploads()
    return {
        "message": "Uploads retrieved successfully",
        "data": uploads,
        "count": len(uploads)
    }

@router.get("/uploads/{upload_id}")
async def get_upload_by_id(upload_id: int, db: Session = Depends(get_db)):
    """
    Lấy thông tin chi tiết file upload theo ID
    """
    service = DataIngestionService(db)
    upload = service.get_upload_by_id(upload_id)
    return {
        "message": "Upload details retrieved successfully",
        "data": upload
    }

@router.delete("/uploads/{upload_id}")
async def delete_upload(upload_id: int, db: Session = Depends(get_db)):
    """
    Xóa file upload
    """
    service = DataIngestionService(db)
    success = service.delete_upload(upload_id)
    return {
        "message": "Upload deleted successfully",
        "success": success
    }

# =====================================================
# API MỚI THEO THIẾT KẾ
# =====================================================

@router.post("/upload/raw")
async def upload_raw_data(
    file: UploadFile = File(...),
    description: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Upload dữ liệu gốc (sales_data)
    """
    service = DataIngestionService(db)
    result = service.upload_raw_data(file, description)
    return {
        "message": "Raw data uploaded successfully",
        "records_saved": result.get("records_saved", 0),
        "data": result
    }

@router.post("/upload/cleaned")
async def upload_cleaned_data(
    file: UploadFile = File(...),
    description: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Upload dữ liệu đã xử lý (cleaned_data)
    """
    service = DataIngestionService(db)
    result = service.upload_cleaned_data(file, description)
    return {
        "message": "Cleaned data uploaded successfully",
        "records_saved": result.get("records_saved", 0),
        "data": result
    }

@router.post("/upload/model")
async def upload_model_data(
    file: UploadFile = File(...),
    description: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Upload dữ liệu cho model (model_data)
    """
    service = DataIngestionService(db)
    result = service.upload_model_data(file, description)
    return {
        "message": "Model data uploaded successfully",
        "records_saved": result.get("records_saved", 0),
        "data": result
    }

@router.get("/clean")
async def run_cleaning_pipeline(db: Session = Depends(get_db)):
    """
    Chạy pipeline cleaning từ sales_data → cleaned_data
    """
    service = DataIngestionService(db)
    result = service.run_cleaning_pipeline()
    return {
        "message": "Cleaning pipeline completed",
        "data": result
    }

@router.get("/preview/{table_name}")
async def preview_data(
    table_name: str,
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Xem trước dữ liệu bất kỳ bảng
    """
    if table_name not in ["sales_data", "cleaned_data", "model_data"]:
        raise HTTPException(status_code=400, detail="Invalid table name")
    
    service = DataIngestionService(db)
    result = service.preview_table_data(table_name, limit)
    return {
        "message": f"Preview data from {table_name}",
        "table_name": table_name,
        "limit": limit,
        "data": result
    }
