#!/usr/bin/env python3
"""
Script để thêm dữ liệu mẫu vào database cho testing
"""

import sys
import os
from datetime import datetime, date, timedelta
import random

# Thêm thư mục gốc vào path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.config.database import get_db, engine
from app.models.database_models import ModelData, Model, Forecast, ForecastRun, EvaluationMetric

def seed_model_data():
    """Thêm dữ liệu mẫu vào bảng model_data"""
    db = next(get_db())
    
    try:
        # Tạo dữ liệu mẫu cho 3 sản phẩm khác nhau
        products = ['SP001', 'SP002', 'SP003']
        
        # Tạo dữ liệu cho 6 tháng gần đây
        start_date = date.today() - timedelta(days=180)
        
        for product in products:
            base_quantity = random.randint(100, 500)
            
            for i in range(180):
                current_date = start_date + timedelta(days=i)
                
                # Thêm biến động ngẫu nhiên
                variation = random.uniform(0.7, 1.3)
                quantity = int(base_quantity * variation)
                
                # Thêm xu hướng tăng dần
                trend = 1 + (i / 180) * 0.2
                quantity = int(quantity * trend)
                
                model_data = ModelData(
                    group_code=product,
                    doc_date=current_date,
                    quantity=quantity
                )
                
                db.add(model_data)
        
        # Không tạo mô hình mới - chỉ sử dụng mô hình XGBoost hiện có
        print("ℹ️  Không tạo mô hình mới - sử dụng mô hình XGBoost hiện có")
        
        db.commit()
        print("✅ Đã thêm dữ liệu mẫu thành công!")
        print(f"   - {len(products)} sản phẩm")
        print(f"   - 180 ngày dữ liệu cho mỗi sản phẩm")
        print(f"   - Sử dụng mô hình XGBoost hiện có")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Lỗi khi thêm dữ liệu: {str(e)}")
        raise
    finally:
        db.close()

def check_existing_data():
    """Kiểm tra dữ liệu hiện có trong database"""
    db = next(get_db())
    
    try:
        # Đếm số lượng records trong các bảng
        model_data_count = db.query(ModelData).count()
        models_count = db.query(Model).count()
        
        print(f"📊 Dữ liệu hiện có:")
        print(f"   - ModelData: {model_data_count} records")
        print(f"   - Models: {models_count} records")
        
        if model_data_count > 0:
            # Hiển thị một số sản phẩm mẫu
            products = db.query(ModelData.group_code).distinct().limit(5).all()
            print(f"   - Sản phẩm có sẵn: {[p[0] for p in products]}")
        
        return model_data_count > 0
        
    except Exception as e:
        print(f"❌ Lỗi khi kiểm tra dữ liệu: {str(e)}")
        return False
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 Bắt đầu thêm dữ liệu mẫu...")
    
    # Kiểm tra dữ liệu hiện có
    has_data = check_existing_data()
    
    if has_data:
        print("⚠️  Database đã có dữ liệu. Bạn có muốn thêm dữ liệu mẫu mới không? (y/N): ", end="")
        response = input().strip().lower()
        if response != 'y':
            print("❌ Hủy thêm dữ liệu.")
            sys.exit(0)
    
    # Thêm dữ liệu mẫu
    seed_model_data()
    
    # Kiểm tra lại sau khi thêm
    print("\n📊 Kiểm tra dữ liệu sau khi thêm:")
    check_existing_data()
    
    print("\n✅ Hoàn thành!")
