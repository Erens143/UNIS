import pandas as pd
import numpy as np
import sqlite3
import sys
import os
from datetime import datetime, timedelta

# Thêm đường dẫn app vào sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from models_forecasting.xgboost_model import XGBoostModel
from models_forecasting.data_preprocessing import create_features, FEATURES

def load_real_data_from_db():
    """Load dữ liệu thực từ database"""
    print("📊 Loading dữ liệu thực từ database...")
    
    try:
        conn = sqlite3.connect('demand_forecasting.db')
        
        # Lấy dữ liệu cho một sản phẩm cụ thể
        query = """
        SELECT group_code, doc_date, quantity
        FROM model_data 
        WHERE group_code = '40.L1.3060.UGC3600.P2'
        ORDER BY doc_date
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        print(f"   - Số lượng records: {len(df):,}")
        print(f"   - Sản phẩm: {df['group_code'].iloc[0]}")
        print(f"   - Khoảng thời gian: {df['doc_date'].min()} đến {df['doc_date'].max()}")
        print(f"   - Quantity trung bình: {df['quantity'].mean():.2f}")
        
        return df
        
    except Exception as e:
        print(f"❌ Lỗi load dữ liệu: {e}")
        return None

def prepare_data_for_xgboost(df):
    """Chuẩn bị dữ liệu cho XGBoost theo format mới"""
    print("🔧 Chuẩn bị dữ liệu cho XGBoost...")
    
    # Tổng hợp theo tuần
    df['doc_date'] = pd.to_datetime(df['doc_date'])
    df['week'] = df['doc_date'].dt.to_period('W').dt.start_time
    
    weekly_data = df.groupby('week')['quantity'].sum().reset_index()
    weekly_data.columns = ['Week', 'TotalQuantity']
    
    print(f"   - Số tuần: {len(weekly_data)}")
    print(f"   - Quantity trung bình/tuần: {weekly_data['TotalQuantity'].mean():.2f}")
    
    return weekly_data

def test_xgboost_with_real_data():
    """Test XGBoost với dữ liệu thực"""
    print("🧪 TEST XGBOOST VỚI DỮ LIỆU THỰC")
    print("=" * 60)
    
    # 1. Load dữ liệu
    df_raw = load_real_data_from_db()
    if df_raw is None:
        return
    
    # 2. Chuẩn bị dữ liệu
    df_prod = prepare_data_for_xgboost(df_raw)
    
    # 3. Test XGBoost model
    print("\n🤖 Test XGBoost model với dữ liệu thực...")
    xgb_model = XGBoostModel(
        n_estimators=100,
        learning_rate=0.1,
        random_state=42
    )
    
    # Training
    print("   - Training model...")
    model, test_df = xgb_model.train_xgb(df_prod, test_ratio=0.2)
    
    if model is not None:
        print("   ✅ Model training thành công!")
        print(f"   - Train samples: {len(df_prod) - len(test_df)}")
        print(f"   - Test samples: {len(test_df)}")
        
        # Tính metrics
        if test_df is not None and len(test_df) > 0:
            y_pred = model.predict(test_df[FEATURES])
            y_true = test_df['y']
            
            mae = np.mean(np.abs(y_true - y_pred))
            rmse = np.sqrt(np.mean((y_true - y_pred) ** 2))
            mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
            
            print(f"   - MAE: {mae:.2f}")
            print(f"   - RMSE: {rmse:.2f}")
            print(f"   - MAPE: {mape:.2f}%")
        
        # Forecasting
        print("\n   - Testing forecasting...")
        last_week = df_prod['Week'].max()
        future_weeks = pd.date_range(
            start=last_week + timedelta(weeks=1), 
            periods=12, 
            freq='W'
        )
        
        df_forecast = pd.DataFrame({
            'ds': future_weeks,
            'y': [np.nan] * 12
        })
        
        result_df = xgb_model.forecast_xgb("", df_forecast)
        
        if len(result_df) > 0:
            print("   ✅ Forecasting thành công!")
            print("   - Dự báo 12 tuần tiếp theo:")
            for i, (_, row) in enumerate(result_df.iterrows()):
                print(f"     Tuần {i+1}: {row['ds'].strftime('%Y-%m-%d')} -> {row['yhat']:.0f}")
        
        # Test API compatibility
        print("\n🔌 Test API compatibility...")
        
        # Test fit method
        print("   - Testing fit method...")
        data_series = pd.Series(df_prod['TotalQuantity'].values, index=df_prod['Week'])
        fit_result = xgb_model.fit(data_series, test_size=0.2)
        
        if 'error' not in fit_result:
            print("   ✅ Fit method hoạt động!")
            print(f"   - MAE: {fit_result.get('mae', 0):.2f}")
            print(f"   - RMSE: {fit_result.get('rmse', 0):.2f}")
        
        # Test forecast method
        print("   - Testing forecast method...")
        forecast_result = xgb_model.forecast(data_series, periods=12)
        
        if 'error' not in forecast_result:
            print("   ✅ Forecast method hoạt động!")
            forecast_data = forecast_result.get('forecast_data', [])
            print(f"   - Số predictions: {len(forecast_data)}")
            
            if len(forecast_data) > 0:
                print("   - 5 predictions đầu tiên:")
                for i, pred in enumerate(forecast_data[:5]):
                    print(f"     {pred['date']}: {pred['prediction']:.0f}")
        
    else:
        print("   ❌ Model training thất bại!")
    
    print("\n" + "=" * 60)
    print("✅ HOÀN THÀNH TEST XGBOOST VỚI DỮ LIỆU THỰC")

if __name__ == "__main__":
    test_xgboost_with_real_data()

