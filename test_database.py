import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import json
import time

class DatabaseTester:
    """Class để test database sau khi migration"""
    
    def __init__(self, db_path="demand_forecasting.db"):
        self.db_path = db_path
        self.connection = None
        
    def connect_db(self):
        """Kết nối database"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            print(f"✅ Kết nối database thành công: {self.db_path}")
            return True
        except Exception as e:
            print(f"❌ Lỗi kết nối database: {e}")
            return False
    
    def test_tables_exist(self):
        """Kiểm tra các bảng đã được tạo"""
        print("\n📋 Kiểm tra các bảng...")
        
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            
            expected_tables = [
                'sales_data', 'cleaned_data', 'model_data', 'models',
                'forecasts', 'forecast_runs', 'evaluation_metrics', 'data_uploads'
            ]
            
            existing_tables = [table[0] for table in tables]
            
            for table in expected_tables:
                if table in existing_tables:
                    print(f"   ✅ {table}")
                else:
                    print(f"   ❌ {table} - KHÔNG TỒN TẠI")
            
            return len([t for t in expected_tables if t in existing_tables]) == len(expected_tables)
            
        except Exception as e:
            print(f"❌ Lỗi kiểm tra bảng: {e}")
            return False
    
    def test_data_counts(self):
        """Kiểm tra số lượng dữ liệu trong các bảng"""
        print("\n📊 Kiểm tra số lượng dữ liệu...")
        
        try:
            cursor = self.connection.cursor()
            
            tables_to_check = [
                ('sales_data', 'Dữ liệu gốc'),
                ('cleaned_data', 'Dữ liệu đã làm sạch'),
                ('model_data', 'Dữ liệu cho ML'),
                ('models', 'Models'),
                ('forecasts', 'Forecasts'),
                ('forecast_runs', 'Forecast runs'),
                ('evaluation_metrics', 'Evaluation metrics'),
                ('data_uploads', 'Data uploads')
            ]
            
            for table, description in tables_to_check:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                print(f"   {description}: {count:,} dòng")
            
            return True
            
        except Exception as e:
            print(f"❌ Lỗi kiểm tra số lượng: {e}")
            return False
    
    def test_views_exist(self):
        """Kiểm tra các views đã được tạo"""
        print("\n📊 Kiểm tra các views...")
        
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='view'")
            views = cursor.fetchall()
            
            expected_views = [
                'daily_sales_summary', 'top_products', 
                'forecast_results', 'model_comparison'
            ]
            
            existing_views = [view[0] for view in views]
            
            for view in expected_views:
                if view in existing_views:
                    print(f"   ✅ {view}")
                else:
                    print(f"   ❌ {view} - KHÔNG TỒN TẠI")
            
            return len([v for v in expected_views if v in existing_views]) == len(expected_views)
            
        except Exception as e:
            print(f"❌ Lỗi kiểm tra views: {e}")
            return False
    
    def test_sample_queries(self):
        """Test các query mẫu"""
        print("\n🔍 Test các query mẫu...")
        
        try:
            # Test 1: Lấy thống kê doanh số theo ngày
            print("   1. Thống kê doanh số theo ngày (10 ngày gần nhất):")
            df1 = pd.read_sql_query("""
                SELECT * FROM daily_sales_summary 
                ORDER BY doc_date DESC LIMIT 10
            """, self.connection)
            print(f"      - Kết quả: {len(df1)} dòng")
            if len(df1) > 0:
                print(f"      - Ngày gần nhất: {df1.iloc[0]['doc_date']}")
                print(f"      - Tổng quantity: {df1['total_quantity'].sum():,.0f}")
            
            # Test 2: Lấy top 10 sản phẩm
            print("   2. Top 10 sản phẩm bán chạy:")
            df2 = pd.read_sql_query("""
                SELECT * FROM top_products 
                ORDER BY total_quantity DESC LIMIT 10
            """, self.connection)
            print(f"      - Kết quả: {len(df2)} dòng")
            if len(df2) > 0:
                print(f"      - Sản phẩm #1: {df2.iloc[0]['group_code']}")
                print(f"      - Quantity: {df2.iloc[0]['total_quantity']:,.0f}")
            
            # Test 3: Lấy thông tin models
            print("   3. Thông tin models:")
            df3 = pd.read_sql_query("""
                SELECT name, model_type, status, created_at 
                FROM models 
                ORDER BY created_at DESC
            """, self.connection)
            print(f"      - Kết quả: {len(df3)} models")
            for _, row in df3.iterrows():
                print(f"      - {row['name']} ({row['model_type']}) - {row['status']}")
            
            # Test 4: Test query phức tạp
            print("   4. Query phức tạp - Doanh số theo tháng:")
            df4 = pd.read_sql_query("""
                SELECT 
                    strftime('%Y-%m', doc_date) as month,
                    COUNT(DISTINCT group_code) as unique_products,
                    SUM(quantity) as total_quantity,
                    AVG(quantity) as avg_quantity
                FROM model_data
                WHERE doc_date >= '2024-01-01'
                GROUP BY strftime('%Y-%m', doc_date)
                ORDER BY month DESC
                LIMIT 6
            """, self.connection)
            print(f"      - Kết quả: {len(df4)} tháng")
            if len(df4) > 0:
                print(f"      - Tháng gần nhất: {df4.iloc[0]['month']}")
                print(f"      - Tổng quantity: {df4['total_quantity'].sum():,.0f}")
            
            return True
            
        except Exception as e:
            print(f"❌ Lỗi test queries: {e}")
            return False
    
    def test_data_quality(self):
        """Kiểm tra chất lượng dữ liệu"""
        print("\n🔍 Kiểm tra chất lượng dữ liệu...")
        
        try:
            cursor = self.connection.cursor()
            
            # Kiểm tra missing values
            print("   1. Kiểm tra missing values:")
            tables_to_check = ['sales_data', 'cleaned_data', 'model_data']
            
            for table in tables_to_check:
                cursor.execute(f"SELECT COUNT(*) FROM {table} WHERE doc_date IS NULL")
                null_dates = cursor.fetchone()[0]
                print(f"      - {table}.doc_date NULL: {null_dates}")
            
            # Kiểm tra khoảng thời gian
            print("   2. Kiểm tra khoảng thời gian:")
            cursor.execute("SELECT MIN(doc_date), MAX(doc_date) FROM sales_data")
            date_range = cursor.fetchone()
            print(f"      - sales_data: {date_range[0]} đến {date_range[1]}")
            
            cursor.execute("SELECT MIN(doc_date), MAX(doc_date) FROM model_data")
            date_range = cursor.fetchone()
            print(f"      - model_data: {date_range[0]} đến {date_range[1]}")
            
            # Kiểm tra số lượng sản phẩm unique
            print("   3. Kiểm tra số lượng sản phẩm unique:")
            cursor.execute("SELECT COUNT(DISTINCT group_code) FROM sales_data")
            unique_sales = cursor.fetchone()[0]
            print(f"      - sales_data: {unique_sales:,} sản phẩm")
            
            cursor.execute("SELECT COUNT(DISTINCT group_code) FROM model_data")
            unique_model = cursor.fetchone()[0]
            print(f"      - model_data: {unique_model:,} sản phẩm")
            
            # Kiểm tra thống kê quantity
            print("   4. Thống kê quantity:")
            cursor.execute("""
                SELECT 
                    MIN(quantity) as min_qty,
                    MAX(quantity) as max_qty,
                    AVG(quantity) as avg_qty,
                    COUNT(*) as total_records
                FROM model_data
            """)
            stats = cursor.fetchone()
            print(f"      - Min: {stats[0]:,.0f}")
            print(f"      - Max: {stats[1]:,.0f}")
            print(f"      - Avg: {stats[2]:,.0f}")
            print(f"      - Total: {stats[3]:,} records")
            
            return True
            
        except Exception as e:
            print(f"❌ Lỗi kiểm tra chất lượng: {e}")
            return False
    
    def test_performance(self):
        """Test performance của database"""
        print("\n⚡ Test performance...")
        
        try:
            import time
            
            # Test 1: Query đơn giản
            start_time = time.time()
            cursor = self.connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM model_data")
            count = cursor.fetchone()[0]
            query_time = time.time() - start_time
            print(f"   1. Count model_data: {count:,} records - {query_time:.3f}s")
            
            # Test 2: Query với index
            start_time = time.time()
            cursor.execute("""
                SELECT SUM(quantity) FROM model_data 
                WHERE doc_date >= '2024-01-01' AND doc_date <= '2024-12-31'
            """)
            total = cursor.fetchone()[0]
            query_time = time.time() - start_time
            print(f"   2. Sum quantity 2024: {total:,.0f} - {query_time:.3f}s")
            
            # Test 3: Query với GROUP BY
            start_time = time.time()
            cursor.execute("""
                SELECT group_code, SUM(quantity) as total
                FROM model_data 
                GROUP BY group_code 
                ORDER BY total DESC 
                LIMIT 10
            """)
            results = cursor.fetchall()
            query_time = time.time() - start_time
            print(f"   3. Top 10 products: {len(results)} results - {query_time:.3f}s")
            
            # Test 4: Query view
            start_time = time.time()
            cursor.execute("SELECT COUNT(*) FROM daily_sales_summary")
            view_count = cursor.fetchone()[0]
            query_time = time.time() - start_time
            print(f"   4. Count daily_sales_summary: {view_count} - {query_time:.3f}s")
            
            return True
            
        except Exception as e:
            print(f"❌ Lỗi test performance: {e}")
            return False
    
    def generate_test_report(self):
        """Tạo báo cáo test"""
        print("\n📋 TẠO BÁO CÁO TEST")
        print("=" * 60)
        
        try:
            cursor = self.connection.cursor()
            
            # Thông tin database
            cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'")
            table_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='view'")
            view_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='index'")
            index_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='trigger'")
            trigger_count = cursor.fetchone()[0]
            
            print(f"📊 THỐNG KÊ DATABASE:")
            print(f"   - Tables: {table_count}")
            print(f"   - Views: {view_count}")
            print(f"   - Indexes: {index_count}")
            print(f"   - Triggers: {trigger_count}")
            
            # Thống kê dữ liệu
            print(f"\n📈 THỐNG KÊ DỮ LIỆU:")
            tables = ['sales_data', 'cleaned_data', 'model_data', 'models']
            for table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                print(f"   - {table}: {count:,} records")
            
            # Kiểm tra database size
            cursor.execute("PRAGMA page_count")
            page_count = cursor.fetchone()[0]
            cursor.execute("PRAGMA page_size")
            page_size = cursor.fetchone()[0]
            db_size_mb = (page_count * page_size) / (1024 * 1024)
            
            print(f"\n💾 KÍCH THƯỚC DATABASE:")
            print(f"   - Size: {db_size_mb:.2f} MB")
            print(f"   - Pages: {page_count:,}")
            print(f"   - Page size: {page_size:,} bytes")
            
            return True
            
        except Exception as e:
            print(f"❌ Lỗi tạo báo cáo: {e}")
            return False
    
    def close_connection(self):
        """Đóng kết nối database"""
        if self.connection:
            self.connection.close()
            print("✅ Đã đóng kết nối database")
    
    def run_all_tests(self):
        """Chạy tất cả các test"""
        print("🧪 BẮT ĐẦU TEST DATABASE")
        print("=" * 60)
        
        start_time = time.time()
        
        try:
            # 1. Kết nối database
            if not self.connect_db():
                return False
            
            # 2. Test các bảng
            if not self.test_tables_exist():
                print("❌ Test tables thất bại")
                return False
            
            # 3. Test số lượng dữ liệu
            if not self.test_data_counts():
                print("❌ Test data counts thất bại")
                return False
            
            # 4. Test views
            if not self.test_views_exist():
                print("❌ Test views thất bại")
                return False
            
            # 5. Test queries
            if not self.test_sample_queries():
                print("❌ Test queries thất bại")
                return False
            
            # 6. Test chất lượng dữ liệu
            if not self.test_data_quality():
                print("❌ Test data quality thất bại")
                return False
            
            # 7. Test performance
            if not self.test_performance():
                print("❌ Test performance thất bại")
                return False
            
            # 8. Tạo báo cáo
            if not self.generate_test_report():
                print("❌ Tạo báo cáo thất bại")
                return False
            
            # 9. Hoàn thành
            end_time = time.time()
            duration = end_time - start_time
            
            print("\n" + "=" * 60)
            print("✅ TẤT CẢ TESTS HOÀN THÀNH THÀNH CÔNG!")
            print(f"⏱️  Thời gian test: {duration:.2f} giây")
            print("🎉 Database sẵn sàng cho hệ thống demand forecasting!")
            
            return True
            
        except Exception as e:
            print(f"❌ Lỗi trong quá trình test: {e}")
            return False
        
        finally:
            self.close_connection()

def main():
    """Hàm chính"""
    import time
    
    tester = DatabaseTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎉 Database test thành công! Bạn có thể:")
        print("   1. Sử dụng database cho hệ thống demand forecasting")
        print("   2. Chạy script test_real_data.py để test API")
        print("   3. Truy cập http://localhost:8000/docs để xem API docs")
    else:
        print("\n❌ Database test thất bại! Vui lòng kiểm tra lỗi và thử lại.")

if __name__ == "__main__":
    main()
