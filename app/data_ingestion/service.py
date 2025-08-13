from sqlalchemy.orm import Session
from fastapi import UploadFile, HTTPException
import pandas as pd
import os
import sqlite3
from typing import List, Dict, Any
from datetime import datetime

from app.models.database_models import UploadedData
from app.data_ingestion.utils import (
    validate_file_extension, 
    validate_file_size, 
    read_data_file,
    read_data_file_from_upload,
    analyze_dataframe,
    save_uploaded_file
)
from app.config.settings import settings

class DataIngestionService:
    
    def __init__(self, db: Session):
        self.db = db
    
    def upload_file(self, upload_file: UploadFile, description: str = None) -> Dict[str, Any]:
        """Upload và xử lý file dữ liệu"""
        
        # Validate file
        if not validate_file_extension(upload_file.filename):
            raise HTTPException(
                status_code=400, 
                detail=f"File type not allowed. Allowed types: {settings.ALLOWED_EXTENSIONS}"
            )
        
        # Đọc file size
        upload_file.file.seek(0, 2)  # Seek to end
        file_size = upload_file.file.tell()
        upload_file.file.seek(0)  # Reset to beginning
        
        if not validate_file_size(file_size):
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Max size: {settings.MAX_FILE_SIZE / (1024*1024)}MB"
            )
        
        try:
            # Lưu file
            file_path, unique_filename = save_uploaded_file(upload_file, settings.UPLOAD_DIR)
            
            # Đọc và phân tích dữ liệu
            file_type = os.path.splitext(upload_file.filename)[1][1:]  # Remove dot
            df = read_data_file(file_path, file_type)
            analysis = analyze_dataframe(df)
            
            # Lưu vào database
            db_data = UploadedData(
                filename=unique_filename,
                file_path=file_path,
                file_size=file_size,
                file_type=file_type,
                rows_count=analysis["rows_count"],
                columns_count=analysis["columns_count"],
                description=description,
                status="uploaded"
            )
            
            self.db.add(db_data)
            self.db.commit()
            self.db.refresh(db_data)
            
            return {
                "id": db_data.id,
                "filename": db_data.filename,
                "file_size": db_data.file_size,
                "file_type": db_data.file_type,
                "upload_date": db_data.upload_date,
                "status": db_data.status,
                "analysis": analysis
            }
            
        except Exception as e:
            # Xóa file nếu có lỗi
            if 'file_path' in locals():
                try:
                    os.remove(file_path)
                except:
                    pass
            raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
    
    def get_all_uploads(self) -> List[Dict[str, Any]]:
        """Lấy danh sách tất cả file đã upload"""
        uploads = self.db.query(UploadedData).order_by(UploadedData.upload_date.desc()).all()
        
        return [
            {
                "id": upload.id,
                "filename": upload.filename,
                "file_size": upload.file_size,
                "file_type": upload.file_type,
                "upload_date": upload.upload_date,
                "status": upload.status,
                "rows_count": upload.rows_count,
                "columns_count": upload.columns_count,
                "description": upload.description
            }
            for upload in uploads
        ]
    
    def get_upload_by_id(self, upload_id: int) -> Dict[str, Any]:
        """Lấy thông tin file upload theo ID"""
        upload = self.db.query(UploadedData).filter(UploadedData.id == upload_id).first()
        
        if not upload:
            raise HTTPException(status_code=404, detail="Upload not found")
        
        # Đọc dữ liệu từ file
        df = read_data_file(upload.file_path, upload.file_type)
        analysis = analyze_dataframe(df)
        
        return {
            "id": upload.id,
            "filename": upload.filename,
            "file_size": upload.file_size,
            "file_type": upload.file_type,
            "upload_date": upload.upload_date,
            "status": upload.status,
            "rows_count": upload.rows_count,
            "columns_count": upload.columns_count,
            "description": upload.description,
            "data": df.to_dict('records'),
            "analysis": analysis
        }
    
    def delete_upload(self, upload_id: int) -> bool:
        """Xóa file upload"""
        upload = self.db.query(UploadedData).filter(UploadedData.id == upload_id).first()
        
        if not upload:
            raise HTTPException(status_code=404, detail="Upload not found")
        
        try:
            # Xóa file từ disk
            if os.path.exists(upload.file_path):
                os.remove(upload.file_path)
            
            # Xóa record từ database
            self.db.delete(upload)
            self.db.commit()
            
            return True
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Delete failed: {str(e)}")

    # =====================================================
    # PHƯƠNG THỨC MỚI THEO THIẾT KẾ API
    # =====================================================

    def upload_raw_data(self, upload_file: UploadFile, description: str = None) -> Dict[str, Any]:
        """Upload dữ liệu gốc (sales_data)"""
        try:
            # Đọc file
            file_type = os.path.splitext(upload_file.filename)[1][1:]
            df = read_data_file_from_upload(upload_file, file_type)
            
            # Validate columns
            required_columns = ['doc_date', 'branch_code', 'branch_name', 'customer_code', 
                              'group_code', 'group_name', 'quantity', 'unit']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                raise HTTPException(status_code=400, detail=f"Missing columns: {missing_columns}")
            
            # Lưu vào database
            records_saved = self._save_to_sales_data(df)
            
            return {
                "records_saved": records_saved,
                "file_info": {
                    "filename": upload_file.filename,
                    "rows": len(df),
                    "columns": len(df.columns)
                }
            }
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Upload raw data failed: {str(e)}")

    def upload_cleaned_data(self, upload_file: UploadFile, description: str = None) -> Dict[str, Any]:
        """Upload dữ liệu đã xử lý (cleaned_data)"""
        try:
            # Đọc file
            file_type = os.path.splitext(upload_file.filename)[1][1:]
            df = read_data_file_from_upload(upload_file, file_type)
            
            # Validate columns
            required_columns = ['doc_date', 'group_code', 'group_name', 'branch_name', 
                              'customer_code', 'unit', 'quantity']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                raise HTTPException(status_code=400, detail=f"Missing columns: {missing_columns}")
            
            # Lưu vào database
            records_saved = self._save_to_cleaned_data(df)
            
            return {
                "records_saved": records_saved,
                "file_info": {
                    "filename": upload_file.filename,
                    "rows": len(df),
                    "columns": len(df.columns)
                }
            }
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Upload cleaned data failed: {str(e)}")

    def upload_model_data(self, upload_file: UploadFile, description: str = None) -> Dict[str, Any]:
        """Upload dữ liệu cho model (model_data)"""
        try:
            # Đọc file
            file_type = os.path.splitext(upload_file.filename)[1][1:]
            df = read_data_file_from_upload(upload_file, file_type)
            
            # Validate columns
            required_columns = ['group_code', 'doc_date', 'quantity']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                raise HTTPException(status_code=400, detail=f"Missing columns: {missing_columns}")
            
            # Lưu vào database
            records_saved = self._save_to_model_data(df)
            
            return {
                "records_saved": records_saved,
                "file_info": {
                    "filename": upload_file.filename,
                    "rows": len(df),
                    "columns": len(df.columns)
                }
            }
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Upload model data failed: {str(e)}")

    def run_cleaning_pipeline(self) -> Dict[str, Any]:
        """Chạy pipeline cleaning từ sales_data → cleaned_data"""
        try:
            # Kết nối SQLite trực tiếp
            conn = sqlite3.connect('demand_forecasting.db')
            
            # Đọc dữ liệu từ sales_data
            df_sales = pd.read_sql_query("SELECT * FROM sales_data", conn)
            
            if len(df_sales) == 0:
                return {"message": "No data to clean", "records_processed": 0}
            
            # Thực hiện cleaning
            df_cleaned = self._clean_sales_data(df_sales)
            
            # Xóa dữ liệu cũ trong cleaned_data
            conn.execute("DELETE FROM cleaned_data")
            
            # Lưu dữ liệu đã clean
            df_cleaned.to_sql('cleaned_data', conn, if_exists='append', index=False)
            
            conn.commit()
            conn.close()
            
            return {
                "message": "Cleaning pipeline completed successfully",
                "records_processed": len(df_sales),
                "records_cleaned": len(df_cleaned),
                "cleaning_rules_applied": [
                    "Removed duplicates",
                    "Standardized product names",
                    "Validated quantities",
                    "Normalized dates"
                ]
            }
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Cleaning pipeline failed: {str(e)}")

    def preview_table_data(self, table_name: str, limit: int = 10) -> Dict[str, Any]:
        """Xem trước dữ liệu bất kỳ bảng"""
        try:
            conn = sqlite3.connect('demand_forecasting.db')
            
            # Kiểm tra bảng tồn tại
            cursor = conn.cursor()
            cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}'")
            if not cursor.fetchone():
                raise HTTPException(status_code=404, detail=f"Table {table_name} not found")
            
            # Lấy dữ liệu
            df = pd.read_sql_query(f"SELECT * FROM {table_name} LIMIT {limit}", conn)
            conn.close()
            
            return {
                "table_name": table_name,
                "total_records": len(df),
                "columns": df.columns.tolist(),
                "data": df.to_dict('records')
            }
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Preview failed: {str(e)}")

    def _save_to_sales_data(self, df: pd.DataFrame) -> int:
        """Lưu dữ liệu vào bảng sales_data"""
        conn = sqlite3.connect('demand_forecasting.db')
        
        # Xóa dữ liệu cũ
        conn.execute("DELETE FROM sales_data")
        
        # Lưu dữ liệu mới
        df.to_sql('sales_data', conn, if_exists='append', index=False)
        
        conn.commit()
        conn.close()
        
        return len(df)

    def _save_to_cleaned_data(self, df: pd.DataFrame) -> int:
        """Lưu dữ liệu vào bảng cleaned_data"""
        conn = sqlite3.connect('demand_forecasting.db')
        
        # Xóa dữ liệu cũ
        conn.execute("DELETE FROM cleaned_data")
        
        # Lưu dữ liệu mới
        df.to_sql('cleaned_data', conn, if_exists='append', index=False)
        
        conn.commit()
        conn.close()
        
        return len(df)

    def _save_to_model_data(self, df: pd.DataFrame) -> int:
        """Lưu dữ liệu vào bảng model_data"""
        conn = sqlite3.connect('demand_forecasting.db')
        
        # Xóa dữ liệu cũ
        conn.execute("DELETE FROM model_data")
        
        # Lưu dữ liệu mới
        df.to_sql('model_data', conn, if_exists='append', index=False)
        
        conn.commit()
        conn.close()
        
        return len(df)

    def _clean_sales_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thực hiện cleaning dữ liệu sales"""
        df_cleaned = df.copy()
        
        # 1. Xóa duplicates
        df_cleaned = df_cleaned.drop_duplicates()
        
        # 2. Xử lý missing values
        df_cleaned = df_cleaned.dropna(subset=['doc_date', 'group_code', 'quantity'])
        
        # 3. Validate quantities
        df_cleaned = df_cleaned[df_cleaned['quantity'] > 0]
        
        # 4. Standardize dates
        df_cleaned['doc_date'] = pd.to_datetime(df_cleaned['doc_date'])
        
        # 5. Standardize product names (loại bỏ khoảng trắng thừa)
        if 'group_name' in df_cleaned.columns:
            df_cleaned['group_name'] = df_cleaned['group_name'].str.strip()
        
        return df_cleaned
