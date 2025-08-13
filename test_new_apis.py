import requests
import json
import pandas as pd
from datetime import datetime, date
import time

# URL của API
BASE_URL = "http://localhost:8000/api/v1"

def test_data_ingestion_apis():
    """Test Data Ingestion APIs"""
    print("🧪 TEST DATA INGESTION APIS")
    print("=" * 50)
    
    # 1. Test preview data
    print("1. Testing /data/preview/model_data...")
    try:
        response = requests.get(f"{BASE_URL}/data/preview/model_data?limit=5")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success: {data['message']}")
            print(f"   📊 Records: {data['data']['total_records']}")
        else:
            print(f"   ❌ Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"   ❌ Exception: {e}")
    
    # 2. Test cleaning pipeline
    print("\n2. Testing /data/clean...")
    try:
        response = requests.get(f"{BASE_URL}/data/clean")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success: {data['message']}")
            print(f"   📊 Records processed: {data['data'].get('records_processed', 0)}")
        else:
            print(f"   ❌ Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"   ❌ Exception: {e}")

def test_models_management_apis():
    """Test Models Management APIs"""
    print("\n🧪 TEST MODELS MANAGEMENT APIS")
    print("=" * 50)
    
    # 1. Test get models
    print("1. Testing GET /models...")
    try:
        response = requests.get(f"{BASE_URL}/models")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success: {data['message']}")
            print(f"   📊 Models count: {data['count']}")
        else:
            print(f"   ❌ Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"   ❌ Exception: {e}")
    
    # 2. Test create model
    print("\n2. Testing POST /models...")
    try:
        model_data = {
            "name": "Test XGBoost Model",
            "description": "Test model for API testing",
            "model_type": "XGBoost",
            "params": '{"n_estimators": 100, "learning_rate": 0.1}'
        }
        response = requests.post(f"{BASE_URL}/models", json=model_data)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success: {data['message']}")
            model_id = data['data']['id']
            print(f"   📊 Created model ID: {model_id}")
            return model_id
        else:
            print(f"   ❌ Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"   ❌ Exception: {e}")
    
    return None

def test_forecasting_apis(model_id):
    """Test Forecasting APIs"""
    if not model_id:
        print("\n⚠️ Skipping forecasting tests - no model ID available")
        return
    
    print(f"\n🧪 TEST FORECASTING APIS (Model ID: {model_id})")
    print("=" * 50)
    
    # 1. Test run forecast
    print("1. Testing POST /forecast/run...")
    try:
        forecast_data = {
            "model_id": model_id,
            "start_date": "2025-01-01",
            "end_date": "2025-01-31",
            "group_code": "40.L1.3060.UGC3600.P2"
        }
        response = requests.post(f"{BASE_URL}/forecast/run", json=forecast_data)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success: {data['message']}")
            run_id = data['run_id']
            print(f"   📊 Run ID: {run_id}")
            
            # Wait a bit for processing
            time.sleep(2)
            
            # 2. Test get forecast results
            print("\n2. Testing GET /forecast/results/{run_id}...")
            response = requests.get(f"{BASE_URL}/forecast/results/{run_id}")
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Success: {data['message']}")
                print(f"   📊 Forecasts count: {len(data['data']['forecasts'])}")
            else:
                print(f"   ❌ Error: {response.status_code} - {response.text}")
            
            return run_id
        else:
            print(f"   ❌ Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"   ❌ Exception: {e}")
    
    return None

def test_runs_history_apis(run_id):
    """Test Runs History APIs"""
    if not run_id:
        print("\n⚠️ Skipping runs history tests - no run ID available")
        return
    
    print(f"\n🧪 TEST RUNS HISTORY APIS (Run ID: {run_id})")
    print("=" * 50)
    
    # 1. Test get runs
    print("1. Testing GET /runs...")
    try:
        response = requests.get(f"{BASE_URL}/runs")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success: {data['message']}")
            print(f"   📊 Runs count: {data['count']}")
        else:
            print(f"   ❌ Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"   ❌ Exception: {e}")
    
    # 2. Test get run by ID
    print(f"\n2. Testing GET /runs/{run_id}...")
    try:
        response = requests.get(f"{BASE_URL}/runs/{run_id}")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success: {data['message']}")
            print(f"   📊 Run status: {data['data']['status']}")
        else:
            print(f"   ❌ Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"   ❌ Exception: {e}")

def test_system_apis():
    """Test System APIs"""
    print("\n🧪 TEST SYSTEM APIS")
    print("=" * 50)
    
    # 1. Test health check
    print("1. Testing GET /system/health...")
    try:
        response = requests.get(f"{BASE_URL}/system/health")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success: System status: {data.get('status', 'unknown')}")
        else:
            print(f"   ❌ Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"   ❌ Exception: {e}")
    
    # 2. Test system config
    print("\n2. Testing GET /system/config...")
    try:
        response = requests.get(f"{BASE_URL}/system/config")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success: {data['message']}")
            print(f"   📊 Project: {data['data']['api']['project_name']}")
        else:
            print(f"   ❌ Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"   ❌ Exception: {e}")

def main():
    """Hàm chính để test tất cả APIs"""
    print("🚀 BẮT ĐẦU TEST CÁC API MỚI")
    print("=" * 60)
    
    # Test Data Ingestion APIs
    test_data_ingestion_apis()
    
    # Test Models Management APIs
    model_id = test_models_management_apis()
    
    # Test Forecasting APIs
    run_id = test_forecasting_apis(model_id)
    
    # Test Runs History APIs
    test_runs_history_apis(run_id)
    
    # Test System APIs
    test_system_apis()
    
    print("\n" + "=" * 60)
    print("✅ HOÀN THÀNH TEST CÁC API MỚI")
    print("\n📋 TÓM TẮT:")
    print("   - Data Ingestion: Upload, preview, cleaning pipeline")
    print("   - Models Management: CRUD operations")
    print("   - Forecasting: Run forecasts, get results")
    print("   - Runs History: View and manage forecast runs")
    print("   - System: Health check, configuration")

if __name__ == "__main__":
    main()

