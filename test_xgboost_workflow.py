#!/usr/bin/env python3
"""
Script test toàn bộ workflow XGBoost
"""

import requests
import json
import time

def test_xgboost_workflow():
    """Test toàn bộ workflow XGBoost"""
    
    base_url = "http://localhost:8000/api/v1"
    
    print("🚀 Bắt đầu test workflow XGBoost...")
    
    # 1. Test health check
    print("\n1. Kiểm tra health check...")
    try:
        response = requests.get(f"{base_url.replace('/api/v1', '')}/health")
        print(f"✅ Health check: {response.json()}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return
    
    # 2. Lấy danh sách sản phẩm
    print("\n2. Lấy danh sách sản phẩm...")
    try:
        response = requests.get(f"{base_url}/forecasting/products")
        products = response.json()["products"]
        print(f"✅ Tìm thấy {len(products)} sản phẩm")
        
        # Chọn sản phẩm có nhiều dữ liệu nhất (sắp xếp theo stock)
        if products:
            # Sắp xếp theo stock (số lượng dữ liệu) giảm dần
            sorted_products = sorted(products, key=lambda x: x.get('stock', 0), reverse=True)
            selected_product = sorted_products[0]["id"]
            print(f"✅ Chọn sản phẩm: {selected_product} (stock: {sorted_products[0].get('stock', 0)})")
        else:
            print("❌ Không có sản phẩm nào")
            return
    except Exception as e:
        print(f"❌ Lỗi lấy danh sách sản phẩm: {e}")
        return
    
    # 3. Train model XGBoost
    print(f"\n3. Train model XGBoost cho sản phẩm {selected_product}...")
    try:
        train_request = {
            "model_type": "XGBoost",
            "parameters": {"group_code": selected_product},
            "data_source": "model_data"
        }
        
        response = requests.post(f"{base_url}/forecasting/train", json=train_request, timeout=60)
        train_result = response.json()
        
        if response.status_code == 200:
            model_id = train_result["model_id"]
            print(f"✅ Model trained thành công!")
            print(f"   - Model ID: {model_id}")
            print(f"   - Model Name: {train_result['model_name']}")
            print(f"   - Training Time: {train_result['training_time']:.2f}s")
            print(f"   - Metrics: MAE={train_result['metrics']['mae']:.2f}, RMSE={train_result['metrics']['rmse']:.2f}, MAPE={train_result['metrics']['mape']:.2f}%")
        else:
            print(f"❌ Train model failed: {train_result}")
            return
    except Exception as e:
        print(f"❌ Lỗi train model: {e}")
        return
    
    # 4. Lấy danh sách models
    print("\n4. Lấy danh sách models...")
    try:
        response = requests.get(f"{base_url}/forecasting/models")
        models = response.json()["models"]
        print(f"✅ Tìm thấy {len(models)} models")
        
        # Tìm model vừa train
        xgb_model = None
        for model in models:
            if model["id"] == model_id:
                xgb_model = model
                break
        
        if xgb_model:
            print(f"✅ Tìm thấy model vừa train: {xgb_model['name']}")
        else:
            print("❌ Không tìm thấy model vừa train")
            return
    except Exception as e:
        print(f"❌ Lỗi lấy danh sách models: {e}")
        return
    
    # 5. Tạo forecast
    print(f"\n5. Tạo forecast cho sản phẩm {selected_product}...")
    try:
        forecast_request = {
            "model_id": model_id,
            "group_code": selected_product,
            "periods": 4,
            "confidence_level": 0.95
        }
        
        response = requests.post(f"{base_url}/forecasting/forecast", json=forecast_request, timeout=30)
        forecast_result = response.json()
        
        if response.status_code == 200:
            print(f"✅ Forecast thành công!")
            print(f"   - Model: {forecast_result['model_name']}")
            print(f"   - Execution Time: {forecast_result['execution_time']:.2f}s")
            print(f"   - Confidence Score: {forecast_result['metrics']['confidence_score']:.2f}%")
            print(f"   - Forecast Points: {len(forecast_result['forecast_points'])}")
            
            for i, point in enumerate(forecast_result['forecast_points']):
                print(f"     Tuần {i+1}: {point['date']} - {point['value']:.2f} (CI: {point['confidence_lower']:.2f}-{point['confidence_upper']:.2f})")
        else:
            print(f"❌ Forecast failed: {forecast_result}")
            return
    except Exception as e:
        print(f"❌ Lỗi forecast: {e}")
        return
    
    # 6. Lấy lịch sử forecast
    print(f"\n6. Lấy lịch sử forecast cho sản phẩm {selected_product}...")
    try:
        response = requests.get(f"{base_url}/forecasting/history/{selected_product}")
        history = response.json()["history"]
        print(f"✅ Lấy được {len(history)} records lịch sử")
        
        if history:
            print(f"   - Dữ liệu từ: {history[0]['date']} đến {history[-1]['date']}")
            print(f"   - Số lượng dữ liệu: {len(history)} records")
    except Exception as e:
        print(f"❌ Lỗi lấy lịch sử: {e}")
    
    print("\n🎉 Test workflow XGBoost hoàn thành thành công!")
    print("\n📊 Tóm tắt:")
    print(f"   - Sản phẩm test: {selected_product}")
    print(f"   - Model ID: {model_id}")
    print(f"   - Forecast periods: 4")
    print(f"   - Confidence level: 95%")

if __name__ == "__main__":
    test_xgboost_workflow()
