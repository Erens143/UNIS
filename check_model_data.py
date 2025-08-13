import sqlite3
import pandas as pd

def check_model_data():
    """Kiểm tra dữ liệu trong bảng model_data"""
    print("🔍 KIỂM TRA BẢNG MODEL_DATA")
    print("=" * 50)
    
    try:
        # Kết nối database
        conn = sqlite3.connect('demand_forecasting.db')
        cursor = conn.cursor()
        
        # 1. Đếm tổng số records
        cursor.execute("SELECT COUNT(*) FROM model_data")
        total_count = cursor.fetchone()[0]
        print(f"📊 Tổng số records: {total_count:,}")
        
        # 2. Xem cấu trúc bảng
        cursor.execute("PRAGMA table_info(model_data)")
        columns = cursor.fetchall()
        print(f"\n📋 Cấu trúc bảng:")
        for col in columns:
            print(f"   - {col[1]} ({col[2]})")
        
        # 3. Xem 5 records đầu tiên
        print(f"\n📄 5 records đầu tiên:")
        cursor.execute("SELECT * FROM model_data LIMIT 5")
        rows = cursor.fetchall()
        for i, row in enumerate(rows, 1):
            print(f"   {i}. ID: {row[0]}, GroupCode: {row[1]}, DocDate: {row[2]}, Quantity: {row[3]}")
        
        # 4. Thống kê theo group_code
        print(f"\n🏷️ Thống kê theo sản phẩm:")
        cursor.execute("""
            SELECT group_code, COUNT(*) as count, SUM(quantity) as total_qty, AVG(quantity) as avg_qty
            FROM model_data 
            GROUP BY group_code 
            ORDER BY total_qty DESC 
            LIMIT 5
        """)
        top_products = cursor.fetchall()
        for product in top_products:
            print(f"   - {product[0]}: {product[1]:,} records, {product[2]:,.0f} total qty, {product[3]:.1f} avg qty")
        
        # 5. Thống kê theo thời gian
        print(f"\n📅 Thống kê theo thời gian:")
        cursor.execute("""
            SELECT 
                MIN(doc_date) as min_date,
                MAX(doc_date) as max_date,
                COUNT(DISTINCT doc_date) as unique_dates
            FROM model_data
        """)
        time_stats = cursor.fetchone()
        print(f"   - Khoảng thời gian: {time_stats[0]} đến {time_stats[1]}")
        print(f"   - Số ngày unique: {time_stats[2]:,}")
        
        # 6. So sánh với file gốc
        print(f"\n📂 So sánh với file data_model.csv:")
        try:
            df = pd.read_csv('data_model.csv')
            print(f"   - File CSV: {len(df):,} dòng")
            print(f"   - Database: {total_count:,} dòng")
            if len(df) == total_count:
                print("   ✅ Số lượng records khớp!")
            else:
                print("   ⚠️ Số lượng records không khớp!")
        except Exception as e:
            print(f"   ❌ Không thể đọc file CSV: {e}")
        
        conn.close()
        print(f"\n✅ Hoàn thành kiểm tra bảng model_data")
        
    except Exception as e:
        print(f"❌ Lỗi: {e}")

if __name__ == "__main__":
    check_model_data()

