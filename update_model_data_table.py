import sqlite3
import pandas as pd
import time

def update_model_data_table():
    """Cập nhật bảng model_data - bỏ cột created_at và updated_at"""
    print("🔄 CẬP NHẬT BẢNG MODEL_DATA")
    print("=" * 50)
    
    try:
        # Kết nối database
        conn = sqlite3.connect('demand_forecasting.db')
        cursor = conn.cursor()
        
        print("📊 Kiểm tra cấu trúc hiện tại...")
        cursor.execute("PRAGMA table_info(model_data)")
        columns = cursor.fetchall()
        current_columns = [col[1] for col in columns]
        print(f"   Các cột hiện tại: {current_columns}")
        
        # Kiểm tra xem có cột created_at và updated_at không
        has_created_at = 'created_at' in current_columns
        has_updated_at = 'updated_at' in current_columns
        
        if not has_created_at and not has_updated_at:
            print("✅ Bảng model_data đã không có cột created_at và updated_at")
            return True
        
        print("🔄 Bắt đầu cập nhật bảng...")
        
        # 0. Xóa tất cả views trước
        print("   0. Xóa views cũ...")
        cursor.execute("DROP VIEW IF EXISTS daily_sales_summary")
        cursor.execute("DROP VIEW IF EXISTS top_products")
        cursor.execute("DROP VIEW IF EXISTS forecast_results")
        cursor.execute("DROP VIEW IF EXISTS model_comparison")
        
        # 1. Tạo bảng tạm với cấu trúc mới
        print("   1. Tạo bảng tạm...")
        cursor.execute("DROP TABLE IF EXISTS model_data_new")
        cursor.execute("""
            CREATE TABLE model_data_new (
                id INTEGER PRIMARY KEY,
                group_code TEXT NOT NULL,
                doc_date DATE NOT NULL,
                quantity REAL NOT NULL
            )
        """)
        
        # 2. Copy dữ liệu từ bảng cũ sang bảng mới
        print("   2. Copy dữ liệu...")
        if has_created_at and has_updated_at:
            cursor.execute("""
                INSERT INTO model_data_new (id, group_code, doc_date, quantity)
                SELECT id, group_code, doc_date, quantity FROM model_data
            """)
        elif has_created_at:
            cursor.execute("""
                INSERT INTO model_data_new (id, group_code, doc_date, quantity)
                SELECT id, group_code, doc_date, quantity FROM model_data
            """)
        elif has_updated_at:
            cursor.execute("""
                INSERT INTO model_data_new (id, group_code, doc_date, quantity)
                SELECT id, group_code, doc_date, quantity FROM model_data
            """)
        
        # 3. Xóa bảng cũ
        print("   3. Xóa bảng cũ...")
        cursor.execute("DROP TABLE model_data")
        
        # 4. Đổi tên bảng mới
        print("   4. Đổi tên bảng...")
        cursor.execute("ALTER TABLE model_data_new RENAME TO model_data")
        
        # 5. Tạo lại indexes
        print("   5. Tạo lại indexes...")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_model_data_group_code ON model_data(group_code)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_model_data_doc_date ON model_data(doc_date)")
        
        # 6. Tạo lại các views
        print("   6. Tạo lại views...")
        
        # Tạo lại views
        cursor.execute("""
            CREATE VIEW daily_sales_summary AS
            SELECT 
                doc_date,
                COUNT(DISTINCT group_code) as unique_products,
                SUM(quantity) as total_quantity,
                AVG(quantity) as avg_quantity,
                MIN(quantity) as min_quantity,
                MAX(quantity) as max_quantity
            FROM model_data
            GROUP BY doc_date
            ORDER BY doc_date
        """)
        
        cursor.execute("""
            CREATE VIEW top_products AS
            SELECT 
                group_code,
                SUM(quantity) as total_quantity,
                COUNT(*) as record_count,
                AVG(quantity) as avg_quantity
            FROM model_data
            GROUP BY group_code
            ORDER BY total_quantity DESC
        """)
        
        cursor.execute("""
            CREATE VIEW forecast_results AS
            SELECT 
                f.id,
                f.forecast_date,
                f.target_date,
                f.group_code,
                f.predicted_qty,
                f.confidence_lower,
                f.confidence_upper,
                m.name as model_name,
                m.model_type
            FROM forecasts f
            JOIN models m ON f.model_id = m.id
            ORDER BY f.target_date DESC
        """)
        
        cursor.execute("""
            CREATE VIEW model_comparison AS
            SELECT 
                m.name as model_name,
                m.model_type,
                COUNT(f.id) as forecast_count,
                AVG(f.predicted_qty) as avg_prediction,
                MIN(f.forecast_date) as first_forecast,
                MAX(f.forecast_date) as last_forecast
            FROM models m
            LEFT JOIN forecasts f ON m.id = f.model_id
            GROUP BY m.id, m.name, m.model_type
            ORDER BY forecast_count DESC
        """)
        
        # 7. Commit thay đổi
        conn.commit()
        
        # 8. Kiểm tra kết quả
        print("   7. Kiểm tra kết quả...")
        cursor.execute("PRAGMA table_info(model_data)")
        new_columns = cursor.fetchall()
        new_column_names = [col[1] for col in new_columns]
        print(f"   Các cột mới: {new_column_names}")
        
        cursor.execute("SELECT COUNT(*) FROM model_data")
        count = cursor.fetchone()[0]
        print(f"   Số records: {count:,}")
        
        conn.close()
        print("✅ Hoàn thành cập nhật bảng model_data")
        return True
        
    except Exception as e:
        print(f"❌ Lỗi: {e}")
        return False

def verify_model_data():
    """Kiểm tra bảng model_data sau khi cập nhật"""
    print("\n🔍 KIỂM TRA SAU KHI CẬP NHẬT")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect('demand_forecasting.db')
        cursor = conn.cursor()
        
        # Kiểm tra cấu trúc
        cursor.execute("PRAGMA table_info(model_data)")
        columns = cursor.fetchall()
        print("📋 Cấu trúc bảng model_data:")
        for col in columns:
            print(f"   - {col[1]} ({col[2]})")
        
        # Kiểm tra dữ liệu
        cursor.execute("SELECT COUNT(*) FROM model_data")
        count = cursor.fetchone()[0]
        print(f"\n📊 Số records: {count:,}")
        
        # Kiểm tra 5 records đầu
        cursor.execute("SELECT * FROM model_data LIMIT 5")
        rows = cursor.fetchall()
        print(f"\n📄 5 records đầu tiên:")
        for i, row in enumerate(rows, 1):
            print(f"   {i}. ID: {row[0]}, GroupCode: {row[1]}, DocDate: {row[2]}, Quantity: {row[3]}")
        
        # So sánh với file CSV
        print(f"\n📂 So sánh với file data_model.csv:")
        df = pd.read_csv('data_model.csv')
        print(f"   - File CSV: {len(df):,} dòng")
        print(f"   - Database: {count:,} dòng")
        if len(df) == count:
            print("   ✅ Số lượng records khớp!")
        else:
            print("   ⚠️ Số lượng records không khớp!")
        
        conn.close()
        print(f"\n✅ Hoàn thành kiểm tra")
        
    except Exception as e:
        print(f"❌ Lỗi kiểm tra: {e}")

def main():
    """Hàm chính"""
    print("🚀 BẮT ĐẦU CẬP NHẬT BẢNG MODEL_DATA")
    print("=" * 60)
    
    start_time = time.time()
    
    # 1. Cập nhật bảng
    if update_model_data_table():
        # 2. Kiểm tra kết quả
        verify_model_data()
        
        end_time = time.time()
        duration = end_time - start_time
        
        print("\n" + "=" * 60)
        print("✅ CẬP NHẬT HOÀN THÀNH THÀNH CÔNG!")
        print(f"⏱️  Thời gian thực hiện: {duration:.2f} giây")
        print("🎉 Bảng model_data đã được cập nhật thành công!")
    else:
        print("\n❌ Cập nhật thất bại!")

if __name__ == "__main__":
    main()
