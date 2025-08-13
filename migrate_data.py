import pandas as pd
import sqlite3
import json
import time
from datetime import datetime
from pathlib import Path
import os

class DataMigrator:
    """Class để migrate dữ liệu từ CSV files vào database SQLite"""
    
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
    
    def create_schema(self):
        """Tạo schema database từ file SQL"""
        try:
            with open('database_schema.sql', 'r', encoding='utf-8') as f:
                schema_sql = f.read()
            
            cursor = self.connection.cursor()
            cursor.executescript(schema_sql)
            self.connection.commit()
            print("✅ Tạo schema database thành công")
            return True
        except Exception as e:
            print(f"❌ Lỗi tạo schema: {e}")
            return False
    
    def migrate_sales_data(self):
        """Migrate dữ liệu từ UNIS_ORDER.csv vào sales_data"""
        print("\n📊 Migrate dữ liệu sales_data...")
        
        try:
            # Đọc file CSV
            df = pd.read_csv('UNIS_ORDER.csv')
            print(f"   - Đọc {len(df)} dòng từ UNIS_ORDER.csv")
            
            # Chuyển đổi cột ngày tháng
            df['DocDate'] = pd.to_datetime(df['DocDate'], format='mixed', dayfirst=False)
            
            # Chuẩn bị dữ liệu cho insert
            data_to_insert = []
            for _, row in df.iterrows():
                data_to_insert.append((
                    row['DocDate'].date(),
                    row['BranchCode0'],
                    row['BranchName0'],
                    row['CustomerCode'],
                    row['GroupCode'],
                    row['GroupName'],
                    row['Quantity'],
                    row['Unit']
                ))
            
            # Insert vào database
            cursor = self.connection.cursor()
            cursor.executemany("""
                INSERT INTO sales_data 
                (doc_date, branch_code, branch_name, customer_code, group_code, group_name, quantity, unit)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, data_to_insert)
            
            self.connection.commit()
            print(f"✅ Đã migrate {len(data_to_insert)} dòng vào sales_data")
            return True
            
        except Exception as e:
            print(f"❌ Lỗi migrate sales_data: {e}")
            return False
    
    def migrate_cleaned_data(self):
        """Migrate dữ liệu từ data_cleaned.csv vào cleaned_data"""
        print("\n🧹 Migrate dữ liệu cleaned_data...")
        
        try:
            # Đọc file CSV
            df = pd.read_csv('data_cleaned.csv')
            print(f"   - Đọc {len(df)} dòng từ data_cleaned.csv")
            
            # Chuyển đổi cột ngày tháng
            df['DocDate'] = pd.to_datetime(df['DocDate'], format='mixed', dayfirst=False)
            
            # Chuẩn bị dữ liệu cho insert
            data_to_insert = []
            for _, row in df.iterrows():
                data_to_insert.append((
                    row['DocDate'].date(),
                    row['GroupCode'],
                    row['GroupName'],
                    row['BranchName0'],
                    row['CustomerCode'],
                    row['Unit'],
                    row['Quantity']
                ))
            
            # Insert vào database
            cursor = self.connection.cursor()
            cursor.executemany("""
                INSERT INTO cleaned_data 
                (doc_date, group_code, group_name, branch_name, customer_code, unit, quantity)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, data_to_insert)
            
            self.connection.commit()
            print(f"✅ Đã migrate {len(data_to_insert)} dòng vào cleaned_data")
            return True
            
        except Exception as e:
            print(f"❌ Lỗi migrate cleaned_data: {e}")
            return False
    
    def migrate_model_data(self):
        """Migrate dữ liệu từ data_model.csv vào model_data"""
        print("\n🤖 Migrate dữ liệu model_data...")
        
        try:
            # Đọc file CSV
            df = pd.read_csv('data_model.csv')
            print(f"   - Đọc {len(df)} dòng từ data_model.csv")
            
            # Chuyển đổi cột ngày tháng
            df['DocDate'] = pd.to_datetime(df['DocDate'], format='mixed', dayfirst=False)
            
            # Chuẩn bị dữ liệu cho insert
            data_to_insert = []
            for _, row in df.iterrows():
                data_to_insert.append((
                    row['GroupCode'],
                    row['DocDate'].date(),
                    float(row['Quantity'])
                ))
            
            # Insert vào database
            cursor = self.connection.cursor()
            cursor.executemany("""
                INSERT INTO model_data 
                (group_code, doc_date, quantity)
                VALUES (?, ?, ?)
            """, data_to_insert)
            
            self.connection.commit()
            print(f"✅ Đã migrate {len(data_to_insert)} dòng vào model_data")
            return True
            
        except Exception as e:
            print(f"❌ Lỗi migrate model_data: {e}")
            return False
    
    def insert_sample_models(self):
        """Insert các model mẫu"""
        print("\n🎯 Insert sample models...")
        
        try:
            sample_models = [
                {
                    'name': 'ARIMA_Default',
                    'description': 'ARIMA model với auto-optimization',
                    'params': json.dumps({
                        'auto_optimize': True,
                        'max_p': 3,
                        'max_d': 2,
                        'max_q': 3
                    }),
                    'model_type': 'ARIMA'
                },
                {
                    'name': 'XGBoost_Default',
                    'description': 'XGBoost model với default parameters',
                    'params': json.dumps({
                        'n_estimators': 100,
                        'max_depth': 6,
                        'learning_rate': 0.1,
                        'random_state': 42
                    }),
                    'model_type': 'XGBoost'
                },
                {
                    'name': 'Prophet_Default',
                    'description': 'Prophet model với default parameters',
                    'params': json.dumps({
                        'changepoint_prior_scale': 0.05,
                        'seasonality_prior_scale': 10,
                        'holidays_prior_scale': 10
                    }),
                    'model_type': 'Prophet'
                }
            ]
            
            cursor = self.connection.cursor()
            for model in sample_models:
                cursor.execute("""
                    INSERT INTO models (name, description, params, model_type)
                    VALUES (?, ?, ?, ?)
                """, (model['name'], model['description'], model['params'], model['model_type']))
            
            self.connection.commit()
            print(f"✅ Đã insert {len(sample_models)} sample models")
            return True
            
        except Exception as e:
            print(f"❌ Lỗi insert sample models: {e}")
            return False
    
    def create_views(self):
        """Tạo các views cho báo cáo"""
        print("\n📊 Tạo database views...")
        
        try:
            views_sql = [
                """
                CREATE VIEW IF NOT EXISTS daily_sales_summary AS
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
                """,
                """
                CREATE VIEW IF NOT EXISTS top_products AS
                SELECT 
                    group_code,
                    SUM(quantity) as total_quantity,
                    COUNT(DISTINCT doc_date) as days_with_sales,
                    AVG(quantity) as avg_daily_quantity
                FROM model_data
                GROUP BY group_code
                ORDER BY total_quantity DESC
                """,
                """
                CREATE VIEW IF NOT EXISTS forecast_results AS
                SELECT 
                    f.id,
                    f.target_date,
                    f.group_code,
                    f.predicted_qty,
                    f.confidence_lower,
                    f.confidence_upper,
                    m.name as model_name,
                    m.model_type,
                    fr.run_time,
                    fr.status as run_status
                FROM forecasts f
                JOIN models m ON f.model_id = m.id
                JOIN forecast_runs fr ON fr.model_id = m.id
                ORDER BY f.target_date DESC, f.group_code
                """
            ]
            
            cursor = self.connection.cursor()
            for view_sql in views_sql:
                cursor.execute(view_sql)
            
            self.connection.commit()
            print("✅ Đã tạo các database views")
            return True
            
        except Exception as e:
            print(f"❌ Lỗi tạo views: {e}")
            return False
    
    def generate_statistics(self):
        """Tạo thống kê về dữ liệu đã migrate"""
        print("\n📈 Thống kê dữ liệu...")
        
        try:
            cursor = self.connection.cursor()
            
            # Thống kê sales_data
            cursor.execute("SELECT COUNT(*) FROM sales_data")
            sales_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT MIN(doc_date), MAX(doc_date) FROM sales_data")
            sales_date_range = cursor.fetchone()
            
            cursor.execute("SELECT COUNT(DISTINCT group_code) FROM sales_data")
            unique_products = cursor.fetchone()[0]
            
            # Thống kê cleaned_data
            cursor.execute("SELECT COUNT(*) FROM cleaned_data")
            cleaned_count = cursor.fetchone()[0]
            
            # Thống kê model_data
            cursor.execute("SELECT COUNT(*) FROM model_data")
            model_count = cursor.fetchone()[0]
            
            # Thống kê models
            cursor.execute("SELECT COUNT(*) FROM models")
            models_count = cursor.fetchone()[0]
            
            print(f"   📊 sales_data: {sales_count:,} dòng")
            print(f"      - Khoảng thời gian: {sales_date_range[0]} đến {sales_date_range[1]}")
            print(f"      - Sản phẩm unique: {unique_products:,}")
            print(f"   🧹 cleaned_data: {cleaned_count:,} dòng")
            print(f"   🤖 model_data: {model_count:,} dòng")
            print(f"   🎯 models: {models_count} models")
            
            return True
            
        except Exception as e:
            print(f"❌ Lỗi tạo thống kê: {e}")
            return False
    
    def close_connection(self):
        """Đóng kết nối database"""
        if self.connection:
            self.connection.close()
            print("✅ Đã đóng kết nối database")
    
    def run_migration(self):
        """Chạy toàn bộ quá trình migration"""
        print("🚀 BẮT ĐẦU MIGRATION DỮ LIỆU UNIS")
        print("=" * 60)
        
        start_time = time.time()
        
        try:
            # 1. Kết nối database
            if not self.connect_db():
                return False
            
            # 2. Tạo schema
            if not self.create_schema():
                return False
            
            # 3. Migrate dữ liệu
            if not self.migrate_sales_data():
                return False
            
            if not self.migrate_cleaned_data():
                return False
            
            if not self.migrate_model_data():
                return False
            
            # 4. Insert sample models
            if not self.insert_sample_models():
                return False
            
            # 5. Tạo views
            if not self.create_views():
                return False
            
            # 6. Tạo thống kê
            if not self.generate_statistics():
                return False
            
            # 7. Hoàn thành
            end_time = time.time()
            duration = end_time - start_time
            
            print("\n" + "=" * 60)
            print("✅ MIGRATION HOÀN THÀNH THÀNH CÔNG!")
            print(f"⏱️  Thời gian thực hiện: {duration:.2f} giây")
            print(f"💾 Database: {self.db_path}")
            print("📊 Có thể sử dụng database cho hệ thống demand forecasting")
            
            return True
            
        except Exception as e:
            print(f"❌ Lỗi trong quá trình migration: {e}")
            return False
        
        finally:
            self.close_connection()

def main():
    """Hàm chính"""
    migrator = DataMigrator()
    success = migrator.run_migration()
    
    if success:
        print("\n🎉 Migration thành công! Bạn có thể:")
        print("   1. Sử dụng database cho hệ thống demand forecasting")
        print("   2. Chạy script test_real_data.py để test API")
        print("   3. Truy cập http://localhost:8000/docs để xem API docs")
    else:
        print("\n❌ Migration thất bại! Vui lòng kiểm tra lỗi và thử lại.")

if __name__ == "__main__":
    main()

