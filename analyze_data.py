import pandas as pd
import numpy as np
from datetime import datetime
import os

def analyze_file(file_path, file_name):
    """Phân tích file CSV và trả về thông tin chi tiết"""
    print(f"\n{'='*60}")
    print(f"PHÂN TÍCH FILE: {file_name}")
    print(f"{'='*60}")
    
    try:
        # Đọc file
        df = pd.read_csv(file_path)
        
        # Thông tin cơ bản
        print(f"Kích thước file: {df.shape[0]} dòng x {df.shape[1]} cột")
        print(f"Kích thước file trên đĩa: {os.path.getsize(file_path) / (1024*1024):.2f} MB")
        
        # Thông tin cột
        print(f"\nCác cột trong file:")
        for i, col in enumerate(df.columns, 1):
            print(f"  {i}. {col}")
        
        # Thông tin dữ liệu
        print(f"\nThông tin dữ liệu:")
        print(f"  - Kiểu dữ liệu:")
        for col in df.columns:
            print(f"    {col}: {df[col].dtype}")
        
        # Thống kê missing values
        missing_data = df.isnull().sum()
        if missing_data.sum() > 0:
            print(f"\nMissing values:")
            for col, missing in missing_data.items():
                if missing > 0:
                    print(f"  {col}: {missing} ({missing/len(df)*100:.2f}%)")
        else:
            print(f"\nKhông có missing values")
        
        # Thống kê cho cột số
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            print(f"\nThống kê cho cột số:")
            for col in numeric_cols:
                print(f"  {col}:")
                print(f"    Min: {df[col].min()}")
                print(f"    Max: {df[col].max()}")
                print(f"    Mean: {df[col].mean():.2f}")
                print(f"    Std: {df[col].std():.2f}")
        
        # Thống kê cho cột ngày tháng
        date_cols = []
        for col in df.columns:
            if 'date' in col.lower() or 'time' in col.lower():
                date_cols.append(col)
        
        if date_cols:
            print(f"\nThống kê cho cột ngày tháng:")
            for col in date_cols:
                try:
                    df[col] = pd.to_datetime(df[col], errors='coerce')
                    valid_dates = df[col].dropna()
                    if len(valid_dates) > 0:
                        print(f"  {col}:")
                        print(f"    Từ: {valid_dates.min()}")
                        print(f"    Đến: {valid_dates.max()}")
                        print(f"    Số ngày: {(valid_dates.max() - valid_dates.min()).days}")
                except:
                    print(f"  {col}: Không thể parse thành datetime")
        
        # Thống kê cho cột categorical
        categorical_cols = df.select_dtypes(include=['object']).columns
        if len(categorical_cols) > 0:
            print(f"\nThống kê cho cột categorical:")
            for col in categorical_cols:
                unique_count = df[col].nunique()
                print(f"  {col}: {unique_count} giá trị unique")
                if unique_count <= 10:
                    print(f"    Các giá trị: {df[col].unique()}")
                else:
                    print(f"    Top 5 giá trị: {df[col].value_counts().head().to_dict()}")
        
        return df
        
    except Exception as e:
        print(f"Lỗi khi đọc file {file_name}: {str(e)}")
        return None

def main():
    """Hàm chính để phân tích tất cả file"""
    files = [
        ("UNIS_ORDER.csv", "UNIS_ORDER (Raw Data)"),
        ("data_cleaned.csv", "Data Cleaned"),
        ("data_model.csv", "Data Model")
    ]
    
    dataframes = {}
    
    for file_path, file_name in files:
        if os.path.exists(file_path):
            df = analyze_file(file_path, file_name)
            if df is not None:
                dataframes[file_name] = df
        else:
            print(f"\nFile {file_path} không tồn tại!")
    
    # So sánh các file
    if len(dataframes) > 1:
        print(f"\n{'='*60}")
        print("SO SÁNH CÁC FILE")
        print(f"{'='*60}")
        
        for name, df in dataframes.items():
            print(f"{name}: {df.shape[0]} dòng x {df.shape[1]} cột")
        
        # Kiểm tra cột chung
        if len(dataframes) >= 2:
            common_cols = set.intersection(*[set(df.columns) for df in dataframes.values()])
            if common_cols:
                print(f"\nCác cột chung: {list(common_cols)}")

if __name__ == "__main__":
    main()

