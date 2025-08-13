#!/usr/bin/env python3
"""
Script test để demo Demand Forecasting API
"""

import requests
import json
import time
from typing import Dict, Any

BASE_URL = "http://localhost:8000/api/v1"

def test_health_check():
    """Test health check endpoint"""
    print("🔍 Testing health check...")
    response = requests.get(f"{BASE_URL.replace('/api/v1', '')}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_upload_file():
    """Test upload file endpoint"""
    print("📤 Testing file upload...")
    
    files = {'file': open('demo_data.csv', 'rb')}
    data = {'description': 'Demo sales data 2023'}
    
    response = requests.post(f"{BASE_URL}/data/upload", files=files, data=data)
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Upload successful!")
        print(f"Upload ID: {result['data']['id']}")
        print(f"Filename: {result['data']['filename']}")
        print(f"Analysis: {result['data']['analysis']}")
        return result['data']['id']
    else:
        print(f"❌ Upload failed: {response.text}")
        return None

def test_train_model(upload_id: int, model_type: str = "ARIMA"):
    """Test model training"""
    print(f"🤖 Training {model_type} model...")
    
    data = {
        "upload_id": upload_id,
        "model_type": model_type,
        "parameters": {"p": 1, "d": 1, "q": 1} if model_type == "ARIMA" else {}
    }
    
    response = requests.post(f"{BASE_URL}/models/train", json=data)
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Training successful!")
        print(f"Model ID: {result['data']['model_id']}")
        print(f"Training time: {result['data']['training_time']:.2f}s")
        return result['data']['model_id']
    else:
        print(f"❌ Training failed: {response.text}")
        return None

def test_forecast(model_id: int, periods: int = 12):
    """Test forecasting"""
    print(f"🔮 Making forecast for {periods} periods...")
    
    data = {
        "model_id": model_id,
        "periods": periods
    }
    
    response = requests.post(f"{BASE_URL}/models/forecast", json=data)
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Forecast successful!")
        print(f"Forecast ID: {result['data']['forecast_id']}")
        print(f"Forecast values: {result['data']['forecast_data'][:5]}...")  # Show first 5 values
        return result['data']['forecast_id']
    else:
        print(f"❌ Forecast failed: {response.text}")
        return None

def test_get_metrics(forecast_id: int):
    """Test getting evaluation metrics"""
    print(f"📊 Getting metrics for forecast {forecast_id}...")
    
    response = requests.get(f"{BASE_URL}/evaluation/metrics/{forecast_id}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Metrics retrieved!")
        print(f"Model: {result['data']['model_name']}")
        print(f"Metrics: {result['data']['metrics']}")
    else:
        print(f"❌ Failed to get metrics: {response.text}")

def test_list_models():
    """Test listing models"""
    print("📋 Listing all models...")
    
    response = requests.get(f"{BASE_URL}/models/list")
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Found {result['count']} models:")
        for model in result['data']:
            print(f"  - {model['model_name']} ({model['model_type']}) - {model['status']}")
    else:
        print(f"❌ Failed to list models: {response.text}")

def test_system_stats():
    """Test system statistics"""
    print("📈 Getting system statistics...")
    
    response = requests.get(f"{BASE_URL}/system/stats")
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ System stats:")
        print(f"  Uploads: {result['data']['uploads']['total']}")
        print(f"  Models: {result['data']['models']['total']}")
        print(f"  Forecasts: {result['data']['forecasts']['total']}")
    else:
        print(f"❌ Failed to get stats: {response.text}")

def main():
    """Main test function"""
    print("🚀 Starting Demand Forecasting API Test")
    print("=" * 50)
    
    # Test health check
    test_health_check()
    
    # Test upload
    upload_id = test_upload_file()
    if not upload_id:
        print("❌ Cannot continue without successful upload")
        return
    
    # Wait a bit
    time.sleep(1)
    
    # Test model training
    model_id = test_train_model(upload_id, "ARIMA")
    if not model_id:
        print("❌ Cannot continue without successful model training")
        return
    
    # Wait a bit
    time.sleep(1)
    
    # Test forecasting
    forecast_id = test_forecast(model_id, 12)
    if not forecast_id:
        print("❌ Cannot continue without successful forecast")
        return
    
    # Wait a bit
    time.sleep(1)
    
    # Test metrics
    test_get_metrics(forecast_id)
    
    # Test listing models
    test_list_models()
    
    # Test system stats
    test_system_stats()
    
    print("\n" + "=" * 50)
    print("✅ All tests completed!")
    print(f"📖 API Documentation: {BASE_URL.replace('/api/v1', '')}/docs")

if __name__ == "__main__":
    main()

