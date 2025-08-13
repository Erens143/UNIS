import requests
import pandas as pd
import json
import time
from datetime import datetime

# URL của API
BASE_URL = "http://localhost:8000/api/v1"

def test_health_check():
    """Kiểm tra sức khỏe hệ thống"""
    print("🔍 Kiểm tra sức khỏe hệ thống...")
    try:
        response = requests.get(f"{BASE_URL.replace('/api/v1', '')}/health")
        if response.status_code == 200:
            print("✅ Hệ thống hoạt động bình thường")
            return True
        else:
            print(f"❌ Lỗi: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Không thể kết nối đến server: {e}")
        return False

def upload_data_file(file_path, description=""):
    """Upload file dữ liệu"""
    print(f"📤 Upload file: {file_path}")
    try:
        with open(file_path, 'rb') as f:
            files = {'file': (file_path, f, 'text/csv')}
            data = {'description': description}
            response = requests.post(f"{BASE_URL}/data/upload", files=files, data=data)
            
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Upload thành công! ID: {result['id']}")
            return result['id']
        else:
            print(f"❌ Lỗi upload: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Lỗi: {e}")
        return None

def train_model(upload_id, model_type, parameters=None):
    """Huấn luyện model"""
    print(f"🤖 Huấn luyện model {model_type}...")
    try:
        data = {
            'upload_id': upload_id,
            'model_type': model_type,
            'parameters': parameters or {}
        }
        response = requests.post(f"{BASE_URL}/models/train", json=data)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Huấn luyện thành công! Model ID: {result['model_id']}")
            return result['model_id']
        else:
            print(f"❌ Lỗi huấn luyện: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Lỗi: {e}")
        return None

def make_forecast(model_id, periods=12):
    """Thực hiện dự báo"""
    print(f"🔮 Thực hiện dự báo {periods} chu kỳ...")
    try:
        data = {
            'model_id': model_id,
            'periods': periods
        }
        response = requests.post(f"{BASE_URL}/models/forecast", json=data)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Dự báo thành công! Forecast ID: {result['forecast_id']}")
            return result['forecast_id']
        else:
            print(f"❌ Lỗi dự báo: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Lỗi: {e}")
        return None

def get_forecast_metrics(forecast_id):
    """Lấy metrics của forecast"""
    print(f"📊 Lấy metrics cho forecast {forecast_id}...")
    try:
        response = requests.get(f"{BASE_URL}/evaluation/metrics/{forecast_id}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Metrics:")
            for metric, value in result['metrics'].items():
                print(f"   {metric}: {value:.4f}")
            return result
        else:
            print(f"❌ Lỗi lấy metrics: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Lỗi: {e}")
        return None

def get_system_stats():
    """Lấy thống kê hệ thống"""
    print("📈 Lấy thống kê hệ thống...")
    try:
        response = requests.get(f"{BASE_URL}/system/stats")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Thống kê hệ thống:")
            print(f"   - Tổng uploads: {result['total_uploads']}")
            print(f"   - Tổng models: {result['total_models']}")
            print(f"   - Tổng forecasts: {result['total_forecasts']}")
            print(f"   - Models theo loại: {result['models_by_type']}")
            return result
        else:
            print(f"❌ Lỗi lấy stats: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Lỗi: {e}")
        return None

def main():
    """Hàm chính để test với dữ liệu thực"""
    print("🚀 BẮT ĐẦU TEST VỚI DỮ LIỆU THỰC TẾ UNIS")
    print("=" * 60)
    
    # 1. Kiểm tra sức khỏe hệ thống
    if not test_health_check():
        print("❌ Không thể tiếp tục do hệ thống không hoạt động")
        return
    
    # 2. Upload file data_model.csv
    upload_id = upload_data_file(
        "data_model.csv", 
        "Dữ liệu UNIS đã được tổng hợp cho demand forecasting"
    )
    if not upload_id:
        print("❌ Không thể upload dữ liệu")
        return
    
    # 3. Huấn luyện model ARIMA
    print("\n" + "=" * 60)
    arima_model_id = train_model(upload_id, "ARIMA", {
        "auto_optimize": True,
        "max_p": 3,
        "max_d": 2,
        "max_q": 3
    })
    
    # 4. Huấn luyện model XGBoost
    print("\n" + "=" * 60)
    xgb_model_id = train_model(upload_id, "XGBoost", {
        "n_estimators": 100,
        "max_depth": 6,
        "learning_rate": 0.1
    })
    
    # 5. Thực hiện dự báo với ARIMA
    if arima_model_id:
        print("\n" + "=" * 60)
        arima_forecast_id = make_forecast(arima_model_id, 12)
        if arima_forecast_id:
            get_forecast_metrics(arima_forecast_id)
    
    # 6. Thực hiện dự báo với XGBoost
    if xgb_model_id:
        print("\n" + "=" * 60)
        xgb_forecast_id = make_forecast(xgb_model_id, 12)
        if xgb_forecast_id:
            get_forecast_metrics(xgb_forecast_id)
    
    # 7. So sánh models
    if arima_forecast_id and xgb_forecast_id:
        print("\n" + "=" * 60)
        print("🔍 So sánh hiệu suất các models...")
        try:
            data = {
                'forecast_ids': [arima_forecast_id, xgb_forecast_id]
            }
            response = requests.post(f"{BASE_URL}/evaluation/compare", json=data)
            
            if response.status_code == 200:
                result = response.json()
                print("✅ Kết quả so sánh:")
                for model_name, metrics in result['comparison'].items():
                    print(f"\n{model_name}:")
                    for metric, value in metrics.items():
                        print(f"   {metric}: {value:.4f}")
                
                print(f"\n🏆 Model tốt nhất theo RMSE: {result['best_model']}")
            else:
                print(f"❌ Lỗi so sánh: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"❌ Lỗi: {e}")
    
    # 8. Lấy thống kê cuối cùng
    print("\n" + "=" * 60)
    get_system_stats()
    
    print("\n" + "=" * 60)
    print("✅ HOÀN THÀNH TEST VỚI DỮ LIỆU THỰC TẾ")

if __name__ == "__main__":
    main()

