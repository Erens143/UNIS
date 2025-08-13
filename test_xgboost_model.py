import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

# Thêm đường dẫn app vào sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from models_forecasting.xgboost_model import XGBoostModel
from models_forecasting.data_preprocessing import create_features, FEATURES

def test_xgboost_model():
    """Test XGBoost model với code mới"""
    print("🧪 TEST XGBOOST MODEL MỚI")
    print("=" * 50)
    
    # 1. Tạo dữ liệu test
    print("📊 Tạo dữ liệu test...")
    dates = pd.date_range(start='2023-01-01', end='2024-12-31', freq='D')
    np.random.seed(42)
    
    # Tạo dữ liệu với trend và seasonality
    trend = np.linspace(100, 200, len(dates))
    seasonality = 20 * np.sin(2 * np.pi * np.arange(len(dates)) / 365)
    noise = np.random.normal(0, 10, len(dates))
    values = trend + seasonality + noise
    
    # Tạo DataFrame theo format mới
    df_prod = pd.DataFrame({
        'Week': dates,
        'TotalQuantity': values
    })
    
    print(f"   - Số lượng records: {len(df_prod):,}")
    print(f"   - Khoảng thời gian: {df_prod['Week'].min()} đến {df_prod['Week'].max()}")
    print(f"   - Giá trị trung bình: {df_prod['TotalQuantity'].mean():.2f}")
    
    # 2. Test create_features
    print("\n🔧 Test create_features...")
    df_test = df_prod[['Week', 'TotalQuantity']].copy()
    df_test.columns = ['ds', 'y']
    df_test['ds'] = pd.to_datetime(df_test['ds'])
    
    df_features = create_features(df_test)
    print(f"   - Số features: {len(FEATURES)}")
    print(f"   - Features: {FEATURES}")
    print(f"   - Shape sau khi tạo features: {df_features.shape}")
    print(f"   - Missing values: {df_features.isnull().sum().sum()}")
    
    # 3. Test XGBoost model
    print("\n🤖 Test XGBoost model...")
    xgb_model = XGBoostModel(
        n_estimators=50,
        learning_rate=0.1,
        random_state=42
    )
    
    # Test train_xgb method
    print("   - Training model...")
    model, test_df = xgb_model.train_xgb(df_prod, test_ratio=0.2)
    
    if model is not None:
        print("   ✅ Model training thành công!")
        print(f"   - Test samples: {len(test_df) if test_df is not None else 0}")
        
        # Test forecasting
        print("   - Testing forecasting...")
        future_dates = pd.date_range(
            start=df_prod['Week'].max() + timedelta(days=1), 
            periods=30, 
            freq='D'
        )
        
        df_forecast = pd.DataFrame({
            'ds': future_dates,
            'y': [np.nan] * 30
        })
        
        result_df = xgb_model.forecast_xgb("", df_forecast)
        print(f"   ✅ Forecasting thành công!")
        print(f"   - Số predictions: {len(result_df)}")
        print(f"   - Predictions đầu tiên: {result_df['yhat'].head().tolist()}")
        
        # Test API compatibility
        print("\n🔌 Test API compatibility...")
        
        # Test fit method (API cũ)
        print("   - Testing fit method...")
        data_series = pd.Series(df_prod['TotalQuantity'].values, index=df_prod['Week'])
        fit_result = xgb_model.fit(data_series, test_size=0.2)
        
        if 'error' not in fit_result:
            print("   ✅ Fit method hoạt động!")
            print(f"   - Train samples: {fit_result.get('train_samples', 0)}")
            print(f"   - Test samples: {fit_result.get('test_samples', 0)}")
            print(f"   - MAE: {fit_result.get('mae', 0):.2f}")
            print(f"   - RMSE: {fit_result.get('rmse', 0):.2f}")
        else:
            print(f"   ❌ Fit method lỗi: {fit_result['error']}")
        
        # Test forecast method (API cũ)
        print("   - Testing forecast method...")
        forecast_result = xgb_model.forecast(data_series, periods=12)
        
        if 'error' not in forecast_result:
            print("   ✅ Forecast method hoạt động!")
            print(f"   - Số periods: {forecast_result.get('periods', 0)}")
            print(f"   - Forecast data: {len(forecast_result.get('forecast_data', []))} records")
        else:
            print(f"   ❌ Forecast method lỗi: {forecast_result['error']}")
        
        # Test get_model_info
        print("   - Testing get_model_info...")
        model_info = xgb_model.get_model_info()
        print(f"   ✅ Model info: {model_info}")
        
    else:
        print("   ❌ Model training thất bại!")
    
    print("\n" + "=" * 50)
    print("✅ HOÀN THÀNH TEST XGBOOST MODEL")

if __name__ == "__main__":
    test_xgboost_model()

