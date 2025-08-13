import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Cấu hình matplotlib cho tiếng Việt
plt.rcParams['font.family'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def load_and_analyze_data():
    """Tải và phân tích dữ liệu UNIS"""
    print("📊 PHÂN TÍCH CHI TIẾT DỮ LIỆU UNIS")
    print("=" * 60)
    
    # Tải dữ liệu
    print("📂 Đang tải dữ liệu...")
    raw_data = pd.read_csv('UNIS_ORDER.csv')
    cleaned_data = pd.read_csv('data_cleaned.csv')
    model_data = pd.read_csv('data_model.csv')
    
    # Chuyển đổi cột ngày tháng
    for df in [raw_data, cleaned_data, model_data]:
        df['DocDate'] = pd.to_datetime(df['DocDate'], format='mixed', dayfirst=False)
    
    return raw_data, cleaned_data, model_data

def analyze_time_series(model_data):
    """Phân tích chuỗi thời gian"""
    print("\n📈 PHÂN TÍCH CHUỖI THỜI GIAN")
    print("-" * 40)
    
    # Tổng hợp theo ngày
    daily_sales = model_data.groupby('DocDate')['Quantity'].sum().reset_index()
    daily_sales = daily_sales.set_index('DocDate').sort_index()
    
    print(f"📅 Khoảng thời gian: {daily_sales.index.min()} đến {daily_sales.index.max()}")
    print(f"📊 Tổng số ngày có dữ liệu: {len(daily_sales)}")
    print(f"💰 Tổng doanh số: {daily_sales['Quantity'].sum():,} viên")
    print(f"📈 Doanh số trung bình/ngày: {daily_sales['Quantity'].mean():.0f} viên")
    print(f"📉 Doanh số thấp nhất/ngày: {daily_sales['Quantity'].min():.0f} viên")
    print(f"📈 Doanh số cao nhất/ngày: {daily_sales['Quantity'].max():.0f} viên")
    
    # Phân tích theo tháng
    monthly_sales = daily_sales.resample('M').sum()
    print(f"\n📅 Phân tích theo tháng:")
    max_month = monthly_sales.idxmax()
    min_month = monthly_sales.idxmin()
    max_value = monthly_sales.max()
    min_value = monthly_sales.min()
    print(f"   - Tháng có doanh số cao nhất: {str(max_month)[:7]} ({max_value:,.0f} viên)")
    print(f"   - Tháng có doanh số thấp nhất: {str(min_month)[:7]} ({min_value:,.0f} viên)")
    
    return daily_sales, monthly_sales

def analyze_products(model_data):
    """Phân tích sản phẩm"""
    print("\n🏷️ PHÂN TÍCH SẢN PHẨM")
    print("-" * 40)
    
    # Top sản phẩm theo doanh số
    product_sales = model_data.groupby('GroupCode')['Quantity'].sum().sort_values(ascending=False)
    
    print(f"📦 Tổng số sản phẩm: {len(product_sales)}")
    print(f"💰 Top 10 sản phẩm bán chạy:")
    for i, (product, sales) in enumerate(product_sales.head(10).items(), 1):
        print(f"   {i:2d}. {product}: {sales:,.0f} viên")
    
    # Phân tích phân phối doanh số
    print(f"\n📊 Phân tích phân phối doanh số:")
    print(f"   - 80% doanh số đến từ {len(product_sales[product_sales.cumsum() <= product_sales.sum() * 0.8])} sản phẩm")
    print(f"   - 50% doanh số đến từ {len(product_sales[product_sales.cumsum() <= product_sales.sum() * 0.5])} sản phẩm")
    
    return product_sales

def analyze_seasonality(daily_sales):
    """Phân tích tính mùa vụ"""
    print("\n🌍 PHÂN TÍCH TÍNH MÙA VỤ")
    print("-" * 40)
    
    # Phân tích theo ngày trong tuần
    daily_sales['day_of_week'] = daily_sales.index.dayofweek
    daily_sales['day_name'] = daily_sales.index.day_name()
    
    weekday_sales = daily_sales.groupby('day_of_week')['Quantity'].mean()
    weekday_names = ['Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6', 'Thứ 7', 'Chủ nhật']
    
    print("📅 Doanh số trung bình theo ngày trong tuần:")
    for i, (day, sales) in enumerate(weekday_sales.items()):
        print(f"   {weekday_names[day]}: {sales:,.0f} viên")
    
    # Phân tích theo tháng
    daily_sales['month'] = daily_sales.index.month
    monthly_avg = daily_sales.groupby('month')['Quantity'].mean()
    month_names = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8', 'T9', 'T10', 'T11', 'T12']
    
    print(f"\n📅 Doanh số trung bình theo tháng:")
    for i, (month, sales) in enumerate(monthly_avg.items()):
        print(f"   {month_names[month-1]}: {sales:,.0f} viên")
    
    return weekday_sales, monthly_avg

def create_visualizations(daily_sales, monthly_sales, product_sales, weekday_sales, monthly_avg):
    """Tạo các biểu đồ minh họa"""
    print("\n📊 TẠO BIỂU ĐỒ MINH HỌA")
    print("-" * 40)
    
    # Tạo figure với subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('PHÂN TÍCH DỮ LIỆU UNIS - DEMAND FORECASTING', fontsize=16, fontweight='bold')
    
    # 1. Biểu đồ doanh số theo thời gian
    axes[0, 0].plot(daily_sales.index, daily_sales['Quantity'], alpha=0.7, linewidth=0.8)
    axes[0, 0].set_title('Doanh Số Theo Thời Gian', fontweight='bold')
    axes[0, 0].set_xlabel('Thời gian')
    axes[0, 0].set_ylabel('Số lượng (viên)')
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. Biểu đồ doanh số theo tháng
    axes[0, 1].bar(monthly_sales.index, monthly_sales['Quantity'], alpha=0.7)
    axes[0, 1].set_title('Doanh Số Theo Tháng', fontweight='bold')
    axes[0, 1].set_xlabel('Tháng')
    axes[0, 1].set_ylabel('Số lượng (viên)')
    axes[0, 1].grid(True, alpha=0.3)
    
    # 3. Biểu đồ doanh số theo ngày trong tuần
    weekday_names = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN']
    axes[1, 0].bar(weekday_names, weekday_sales.values, alpha=0.7)
    axes[1, 0].set_title('Doanh Số Trung Bình Theo Ngày Trong Tuần', fontweight='bold')
    axes[1, 0].set_xlabel('Ngày trong tuần')
    axes[1, 0].set_ylabel('Số lượng (viên)')
    axes[1, 0].grid(True, alpha=0.3)
    
    # 4. Biểu đồ top 10 sản phẩm
    top_10_products = product_sales.head(10)
    product_labels = [f"SP{i+1}" for i in range(len(top_10_products))]
    axes[1, 1].barh(product_labels, top_10_products.values, alpha=0.7)
    axes[1, 1].set_title('Top 10 Sản Phẩm Bán Chạy', fontweight='bold')
    axes[1, 1].set_xlabel('Số lượng (viên)')
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('unis_data_analysis.png', dpi=300, bbox_inches='tight')
    print("✅ Đã lưu biểu đồ: unis_data_analysis.png")
    
    # Tạo biểu đồ chi tiết cho forecasting
    create_forecasting_charts(daily_sales)

def create_forecasting_charts(daily_sales):
    """Tạo biểu đồ cho forecasting"""
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('PHÂN TÍCH CHO DEMAND FORECASTING', fontsize=16, fontweight='bold')
    
    # 1. Rolling statistics
    rolling_mean_7 = daily_sales['Quantity'].rolling(window=7).mean()
    rolling_mean_30 = daily_sales['Quantity'].rolling(window=30).mean()
    
    axes[0, 0].plot(daily_sales.index, daily_sales['Quantity'], alpha=0.5, label='Dữ liệu gốc')
    axes[0, 0].plot(daily_sales.index, rolling_mean_7, label='Trung bình 7 ngày', linewidth=2)
    axes[0, 0].plot(daily_sales.index, rolling_mean_30, label='Trung bình 30 ngày', linewidth=2)
    axes[0, 0].set_title('Dữ Liệu Và Trung Bình Động', fontweight='bold')
    axes[0, 0].set_xlabel('Thời gian')
    axes[0, 0].set_ylabel('Số lượng (viên)')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. Seasonal decomposition (simplified)
    # Tính seasonal pattern đơn giản
    daily_sales['day_of_week'] = daily_sales.index.dayofweek
    seasonal_pattern = daily_sales.groupby('day_of_week')['Quantity'].mean()
    
    axes[0, 1].bar(range(7), seasonal_pattern.values, alpha=0.7)
    axes[0, 1].set_title('Pattern Theo Ngày Trong Tuần', fontweight='bold')
    axes[0, 1].set_xlabel('Ngày trong tuần (0=Thứ 2)')
    axes[0, 1].set_ylabel('Số lượng trung bình')
    axes[0, 1].grid(True, alpha=0.3)
    
    # 3. Distribution of daily sales
    axes[1, 0].hist(daily_sales['Quantity'], bins=50, alpha=0.7, edgecolor='black')
    axes[1, 0].set_title('Phân Phối Doanh Số Hàng Ngày', fontweight='bold')
    axes[1, 0].set_xlabel('Số lượng (viên)')
    axes[1, 0].set_ylabel('Tần suất')
    axes[1, 0].grid(True, alpha=0.3)
    
    # 4. Autocorrelation (simplified)
    # Tính autocorrelation cho lag 1-30
    autocorr = []
    lags = range(1, 31)
    for lag in lags:
        corr = daily_sales['Quantity'].autocorr(lag=lag)
        autocorr.append(corr)
    
    axes[1, 1].plot(lags, autocorr, marker='o', alpha=0.7)
    axes[1, 1].set_title('Autocorrelation', fontweight='bold')
    axes[1, 1].set_xlabel('Lag')
    axes[1, 1].set_ylabel('Autocorrelation')
    axes[1, 1].grid(True, alpha=0.3)
    axes[1, 1].axhline(y=0, color='r', linestyle='--', alpha=0.5)
    
    plt.tight_layout()
    plt.savefig('unis_forecasting_analysis.png', dpi=300, bbox_inches='tight')
    print("✅ Đã lưu biểu đồ forecasting: unis_forecasting_analysis.png")

def generate_forecasting_recommendations(daily_sales, product_sales):
    """Tạo khuyến nghị cho forecasting"""
    print("\n💡 KHUYẾN NGHỊ CHO DEMAND FORECASTING")
    print("-" * 50)
    
    # Phân tích tính ổn định
    cv = daily_sales['Quantity'].std() / daily_sales['Quantity'].mean()
    print(f"📊 Hệ số biến thiên (CV): {cv:.3f}")
    if cv < 0.5:
        print("   → Dữ liệu khá ổn định, phù hợp cho forecasting")
    elif cv < 1.0:
        print("   → Dữ liệu có độ biến động vừa phải")
    else:
        print("   → Dữ liệu có độ biến động cao, cần xử lý đặc biệt")
    
    # Phân tích seasonality
    daily_sales['day_of_week'] = daily_sales.index.dayofweek
    weekday_std = daily_sales.groupby('day_of_week')['Quantity'].std()
    weekday_mean = daily_sales.groupby('day_of_week')['Quantity'].mean()
    weekday_cv = weekday_std / weekday_mean
    
    print(f"\n📅 Phân tích seasonality theo ngày trong tuần:")
    print(f"   - CV trung bình: {weekday_cv.mean():.3f}")
    if weekday_cv.mean() > 0.3:
        print("   → Có tính mùa vụ rõ rệt theo ngày trong tuần")
    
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
    
    # Khuyến nghị preprocessing
    print(f"\n⚙️ KHUYẾN NGHỊ PREPROCESSING:")
    print(f"   - Xử lý outliers (loại bỏ giá trị cực đoan)")
    print(f"   - Normalization/Standardization")
    print(f"   - Handling missing values")
    print(f"   - Feature engineering cho time series")

def main():
    """Hàm chính"""
    try:
        # Tải dữ liệu
        raw_data, cleaned_data, model_data = load_and_analyze_data()
        
        # Phân tích chuỗi thời gian
        daily_sales, monthly_sales = analyze_time_series(model_data)
        
        # Phân tích sản phẩm
        product_sales = analyze_products(model_data)
        
        # Phân tích seasonality
        weekday_sales, monthly_avg = analyze_seasonality(daily_sales)
        
        # Tạo biểu đồ
        create_visualizations(daily_sales, monthly_sales, product_sales, weekday_sales, monthly_avg)
        
        # Tạo khuyến nghị
        generate_forecasting_recommendations(daily_sales, product_sales)
        
        print("\n" + "=" * 60)
        print("✅ HOÀN THÀNH PHÂN TÍCH DỮ LIỆU UNIS")
        print("📊 Các file đã tạo:")
        print("   - unis_data_analysis.png")
        print("   - unis_forecasting_analysis.png")
        
    except Exception as e:
        print(f"❌ Lỗi: {e}")

if __name__ == "__main__":
    main()
