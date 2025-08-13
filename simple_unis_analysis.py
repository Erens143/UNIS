import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

def analyze_unis_data():
    """Phân tích dữ liệu UNIS một cách đơn giản"""
    print("📊 PHÂN TÍCH DỮ LIỆU UNIS")
    print("=" * 60)
    
    # Tải dữ liệu
    print("📂 Đang tải dữ liệu...")
    model_data = pd.read_csv('data_model.csv')
    
    # Chuyển đổi cột ngày tháng
    model_data['DocDate'] = pd.to_datetime(model_data['DocDate'], format='mixed', dayfirst=False)
    
    print(f"✅ Đã tải dữ liệu: {len(model_data)} dòng")
    
    # Phân tích cơ bản
    print(f"\n📈 PHÂN TÍCH CƠ BẢN:")
    print(f"   - Khoảng thời gian: {model_data['DocDate'].min()} đến {model_data['DocDate'].max()}")
    print(f"   - Tổng doanh số: {model_data['Quantity'].sum():,} viên")
    print(f"   - Doanh số trung bình: {model_data['Quantity'].mean():.0f} viên")
    print(f"   - Doanh số thấp nhất: {model_data['Quantity'].min():.0f} viên")
    print(f"   - Doanh số cao nhất: {model_data['Quantity'].max():.0f} viên")
    
    # Phân tích theo sản phẩm
    print(f"\n🏷️ PHÂN TÍCH SẢN PHẨM:")
    product_count = model_data['GroupCode'].nunique()
    print(f"   - Tổng số sản phẩm: {product_count}")
    
    # Top 5 sản phẩm bán chạy
    top_products = model_data.groupby('GroupCode')['Quantity'].sum().sort_values(ascending=False).head(5)
    print(f"   - Top 5 sản phẩm bán chạy:")
    for i, (product, sales) in enumerate(top_products.items(), 1):
        print(f"     {i}. {product}: {sales:,.0f} viên")
    
    # Phân tích theo thời gian
    print(f"\n📅 PHÂN TÍCH THEO THỜI GIAN:")
    
    # Tổng hợp theo ngày
    daily_sales = model_data.groupby('DocDate')['Quantity'].sum()
    print(f"   - Số ngày có dữ liệu: {len(daily_sales)}")
    print(f"   - Doanh số trung bình/ngày: {daily_sales.mean():.0f} viên")
    
    # Phân tích theo ngày trong tuần
    daily_sales_df = daily_sales.reset_index()
    daily_sales_df['day_of_week'] = daily_sales_df['DocDate'].dt.dayofweek
    weekday_avg = daily_sales_df.groupby('day_of_week')['Quantity'].mean()
    
    weekday_names = ['Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6', 'Thứ 7', 'Chủ nhật']
    print(f"   - Doanh số trung bình theo ngày trong tuần:")
    for i, (day, sales) in enumerate(weekday_avg.items()):
        print(f"     {weekday_names[day]}: {sales:,.0f} viên")
    
    # Phân tích theo tháng
    daily_sales_df['month'] = daily_sales_df['DocDate'].dt.month
    monthly_avg = daily_sales_df.groupby('month')['Quantity'].mean()
    
    month_names = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8', 'T9', 'T10', 'T11', 'T12']
    print(f"   - Doanh số trung bình theo tháng:")
    for i, (month, sales) in enumerate(monthly_avg.items()):
        print(f"     {month_names[month-1]}: {sales:,.0f} viên")
    
    # Khuyến nghị cho forecasting
    print(f"\n💡 KHUYẾN NGHỊ CHO DEMAND FORECASTING:")
    
    # Tính hệ số biến thiên
    cv = daily_sales.std() / daily_sales.mean()
    print(f"   - Hệ số biến thiên (CV): {cv:.3f}")
    
    if cv < 0.5:
        print("     → Dữ liệu khá ổn định, phù hợp cho forecasting")
    elif cv < 1.0:
        print("     → Dữ liệu có độ biến động vừa phải")
    else:
        print("     → Dữ liệu có độ biến động cao, cần xử lý đặc biệt")
    
    # Phân tích seasonality
    weekday_cv = weekday_avg.std() / weekday_avg.mean()
    print(f"   - CV theo ngày trong tuần: {weekday_cv:.3f}")
    
    if weekday_cv > 0.2:
        print("     → Có tính mùa vụ rõ rệt theo ngày trong tuần")
    
    # Khuyến nghị model
    print(f"\n🤖 KHUYẾN NGHỊ MODEL:")
    print(f"   1. ARIMA: Phù hợp cho dữ liệu có trend và seasonality")
    print(f"   2. XGBoost: Phù hợp cho dữ liệu phức tạp với nhiều features")
    print(f"   3. Prophet: Phù hợp nếu có seasonality mạnh")
    
    # Khuyến nghị features
    print(f"\n🔧 KHUYẾN NGHỊ FEATURES:")
    print(f"   - Lag features: 1, 7, 14, 30 ngày")
    print(f"   - Rolling statistics: mean, std (7, 14, 30 ngày)")
    print(f"   - Time features: day_of_week, month, quarter")
    print(f"   - Seasonal features: sin/cos transformations")
    
    print(f"\n✅ HOÀN THÀNH PHÂN TÍCH DỮ LIỆU UNIS")
    
    return model_data, daily_sales

if __name__ == "__main__":
    analyze_unis_data()

