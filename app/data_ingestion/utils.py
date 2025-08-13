import pandas as pd
import os
from typing import Tuple, Optional
from fastapi import UploadFile, HTTPException
from app.config.settings import settings

def validate_file_extension(filename: str) -> bool:
    """Kiểm tra extension file có hợp lệ không"""
    file_ext = os.path.splitext(filename)[1].lower()
    return file_ext in settings.ALLOWED_EXTENSIONS

def validate_file_size(file_size: int) -> bool:
    """Kiểm tra kích thước file"""
    return file_size <= settings.MAX_FILE_SIZE

def read_data_file(file_path: str, file_type: str) -> pd.DataFrame:
    """Đọc file dữ liệu và trả về DataFrame"""
    try:
        if file_type == "csv":
            df = pd.read_csv(file_path)
        elif file_type in ["xlsx", "xls"]:
            df = pd.read_excel(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
        
        return df
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")

def analyze_dataframe(df: pd.DataFrame) -> dict:
    """Phân tích DataFrame và trả về thông tin cơ bản"""
    return {
        "rows_count": len(df),
        "columns_count": len(df.columns),
        "columns": df.columns.tolist(),
        "data_types": df.dtypes.to_dict(),
        "missing_values": df.isnull().sum().to_dict(),
        "sample_data": df.head(5).to_dict('records')
    }

def save_uploaded_file(upload_file: UploadFile, upload_dir: str) -> Tuple[str, str]:
    """Lưu file upload và trả về đường dẫn"""
    # Tạo thư mục upload nếu chưa tồn tại
    os.makedirs(upload_dir, exist_ok=True)
    
    # Tạo tên file unique
    file_ext = os.path.splitext(upload_file.filename)[1]
    unique_filename = f"{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}_{upload_file.filename}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    # Lưu file
    with open(file_path, "wb") as buffer:
        content = upload_file.file.read()
        buffer.write(content)
    
    return file_path, unique_filename

def read_data_file_from_upload(upload_file: UploadFile, file_type: str) -> pd.DataFrame:
    """Đọc file dữ liệu từ upload và trả về DataFrame"""
    try:
        # Reset file pointer
        upload_file.file.seek(0)
        
        if file_type == "csv":
            df = pd.read_csv(upload_file.file)
        elif file_type in ["xlsx", "xls"]:
            df = pd.read_excel(upload_file.file)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
        
        return df
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")
