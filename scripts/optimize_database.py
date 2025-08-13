#!/usr/bin/env python3
"""
Script để tối ưu hóa database với indexes cho performance
"""

import sys
import os

# Thêm thư mục gốc vào path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.config.database import engine

def create_indexes():
    """Tạo các indexes để tối ưu hóa performance"""
    
    # Danh sách các indexes cần tạo
    indexes = [
        # Index cho bảng model_data
        "CREATE INDEX IF NOT EXISTS idx_model_data_group_code ON model_data(group_code)",
        "CREATE INDEX IF NOT EXISTS idx_model_data_doc_date ON model_data(doc_date)",
        "CREATE INDEX IF NOT EXISTS idx_model_data_group_date ON model_data(group_code, doc_date)",
        
        # Index cho bảng models
        "CREATE INDEX IF NOT EXISTS idx_models_type_status ON models(model_type, status)",
        "CREATE INDEX IF NOT EXISTS idx_models_status ON models(status)",
        
        # Index cho bảng forecasts
        "CREATE INDEX IF NOT EXISTS idx_forecasts_model_id ON forecasts(model_id)",
        "CREATE INDEX IF NOT EXISTS idx_forecasts_group_code ON forecasts(group_code)",
        "CREATE INDEX IF NOT EXISTS idx_forecasts_target_date ON forecasts(target_date)",
        
        # Index cho bảng forecast_runs
        "CREATE INDEX IF NOT EXISTS idx_forecast_runs_model_id ON forecast_runs(model_id)",
        "CREATE INDEX IF NOT EXISTS idx_forecast_runs_status ON forecast_runs(status)",
        "CREATE INDEX IF NOT EXISTS idx_forecast_runs_run_time ON forecast_runs(run_time)",
    ]
    
    try:
        with engine.connect() as conn:
            print("🔧 Bắt đầu tạo indexes...")
            
            for i, index_sql in enumerate(indexes, 1):
                try:
                    conn.execute(text(index_sql))
                    conn.commit()
                    print(f"✅ Index {i}/{len(indexes)}: Đã tạo thành công")
                except Exception as e:
                    print(f"⚠️  Index {i}/{len(indexes)}: {str(e)}")
            
            print("✅ Hoàn thành tạo indexes!")
            
    except Exception as e:
        print(f"❌ Lỗi khi tạo indexes: {str(e)}")
        raise

def analyze_tables():
    """Phân tích tables để tối ưu hóa query planner"""
    
    analyze_queries = [
        "ANALYZE model_data",
        "ANALYZE models", 
        "ANALYZE forecasts",
        "ANALYZE forecast_runs"
    ]
    
    try:
        with engine.connect() as conn:
            print("📊 Bắt đầu phân tích tables...")
            
            for query in analyze_queries:
                try:
                    conn.execute(text(query))
                    conn.commit()
                    print(f"✅ {query}: Hoàn thành")
                except Exception as e:
                    print(f"⚠️  {query}: {str(e)}")
            
            print("✅ Hoàn thành phân tích tables!")
            
    except Exception as e:
        print(f"❌ Lỗi khi phân tích tables: {str(e)}")
        raise

def check_performance():
    """Kiểm tra performance của các queries chính"""
    
    test_queries = [
        {
            "name": "Lấy danh sách sản phẩm",
            "sql": """
            SELECT group_code, MAX(doc_date) as latest_date, SUM(quantity) as recent_quantity
            FROM model_data 
            WHERE group_code IS NOT NULL AND doc_date >= DATE('now', '-30 days')
            GROUP BY group_code 
            ORDER BY MAX(doc_date) DESC 
            LIMIT 50
            """
        },
        {
            "name": "Lấy mô hình XGBoost",
            "sql": """
            SELECT id, name, model_type, status 
            FROM models 
            WHERE model_type = 'XGBoost' AND status = 'active'
            """
        },
        {
            "name": "Lấy dữ liệu lịch sử sản phẩm",
            "sql": """
            SELECT doc_date, quantity 
            FROM model_data 
            WHERE group_code = '00.L1.8080.P87625N' 
            ORDER BY doc_date DESC 
            LIMIT 20
            """
        }
    ]
    
    try:
        with engine.connect() as conn:
            print("⚡ Kiểm tra performance queries...")
            
            for test in test_queries:
                try:
                    import time
                    start_time = time.time()
                    
                    result = conn.execute(text(test["sql"]))
                    rows = result.fetchall()
                    
                    end_time = time.time()
                    execution_time = (end_time - start_time) * 1000  # Convert to milliseconds
                    
                    print(f"✅ {test['name']}: {len(rows)} rows, {execution_time:.2f}ms")
                    
                except Exception as e:
                    print(f"❌ {test['name']}: {str(e)}")
            
            print("✅ Hoàn thành kiểm tra performance!")
            
    except Exception as e:
        print(f"❌ Lỗi khi kiểm tra performance: {str(e)}")
        raise

if __name__ == "__main__":
    print("🚀 Bắt đầu tối ưu hóa database...")
    
    # Tạo indexes
    create_indexes()
    
    # Phân tích tables
    analyze_tables()
    
    # Kiểm tra performance
    check_performance()
    
    print("\n✅ Hoàn thành tối ưu hóa database!")
    print("💡 Các cải tiến đã được áp dụng:")
    print("   - Indexes cho các cột thường query")
    print("   - Composite indexes cho queries phức tạp")
    print("   - Phân tích tables để tối ưu query planner")
    print("   - Kiểm tra performance của các queries chính")

