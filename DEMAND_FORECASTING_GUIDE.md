# Hướng dẫn sử dụng trang Dự báo nhu cầu

## Tổng quan
Trang "Dự báo nhu cầu" cho phép người dùng dự báo nhu cầu cho từng sản phẩm trong tuần tiếp theo, sử dụng dữ liệu từ bảng `data_model` trong database và mô hình XGBoost.

## Tính năng chính

### 1. Bảng chọn sản phẩm & dự báo
- **Tìm kiếm sản phẩm**: Ô tìm kiếm theo tên sản phẩm hoặc mã sản phẩm
- **Dropdown chọn sản phẩm**: Hiển thị danh sách sản phẩm có sẵn
- **Dropdown chọn mô hình**: Chọn mô hình ML để thực hiện dự báo
- **Thông tin sản phẩm**: Hiển thị ngay khi chọn sản phẩm
  - Tên sản phẩm
  - Mã sản phẩm
  - Loại sản phẩm
  - Thông tin tồn kho hiện tại
- **Nút "Dự báo"**: Thực hiện dự báo khi bấm

### 2. Kết quả dự báo
- **Bảng dữ liệu**: Hiển thị
  - Tuần dự báo
  - Sản phẩm
  - Nhu cầu dự báo
  - Đơn vị
  - Độ tin cậy
- **Biểu đồ**:
  - Line chart: Lịch sử nhu cầu + giá trị dự báo tuần tiếp theo
  - Bar chart: So sánh nhu cầu thực tế các tuần gần đây với dự báo
- **Mức độ tin cậy**: Hiển thị dưới dạng badge màu
  - Xanh lá (≥80%): Cao
  - Vàng (60-79%): Trung bình
  - Đỏ (<60%): Thấp

## Luồng sử dụng

### Bước 1: Chọn sản phẩm
1. Sử dụng ô tìm kiếm để tìm sản phẩm nhanh
2. Chọn sản phẩm từ dropdown
3. Xem thông tin sản phẩm hiển thị

### Bước 2: Chọn mô hình
1. Chọn mô hình ML từ dropdown
2. Xem thông tin mô hình (tên, loại, độ chính xác)

### Bước 3: Thực hiện dự báo
1. Bấm nút "Dự báo nhu cầu"
2. Chờ quá trình xử lý (có loading indicator)
3. Xem kết quả dự báo

### Bước 4: Phân tích kết quả
1. Xem bảng dữ liệu dự báo
2. Phân tích biểu đồ xu hướng
3. Đánh giá độ tin cậy
4. So sánh với dữ liệu lịch sử

## API Endpoints

### Backend (FastAPI)
- `GET /api/v1/forecasting/products` - Lấy danh sách sản phẩm
- `GET /api/v1/forecasting/models` - Lấy danh sách mô hình
- `POST /api/v1/forecasting/forecast` - Tạo dự báo
- `GET /api/v1/forecasting/history/{product_id}` - Lấy lịch sử dự báo

### Frontend Service
- `forecastingService.getProducts()` - Lấy sản phẩm
- `forecastingService.getModels()` - Lấy mô hình
- `forecastingService.createForecast(request)` - Tạo dự báo
- `forecastingService.getForecastHistory(productId)` - Lấy lịch sử

## Cấu trúc dữ liệu

### ForecastRequest
```json
{
  "model_id": 1,
  "periods": 1,
  "confidence_level": 0.95
}
```

### ForecastResponse
```json
{
  "model_id": 1,
  "model_name": "XGBoost Model",
  "forecast_points": [
    {
      "date": "2025-08-19",
      "value": 1320,
      "confidence_lower": 1254,
      "confidence_upper": 1386
    }
  ],
  "metrics": {
    "confidence_score": 85.0,
    "execution_time": 2.3
  },
  "execution_time": 2.3
}
```

## Xử lý lỗi

### Lỗi thường gặp
1. **Không chọn sản phẩm**: Hiển thị thông báo "Vui lòng chọn sản phẩm để dự báo"
2. **Không chọn mô hình**: Hiển thị thông báo "Vui lòng chọn mô hình để dự báo"
3. **Lỗi API**: Hiển thị thông báo "Có lỗi xảy ra khi thực hiện dự báo. Vui lòng thử lại."
4. **Không có dữ liệu**: Fallback về mock data để demo

### Fallback Strategy
- Nếu API không khả dụng, sử dụng mock data
- Hiển thị thông báo lỗi rõ ràng
- Cho phép thử lại

## Tối ưu hóa

### Performance
- Lazy loading dữ liệu
- Caching kết quả dự báo
- Debounce tìm kiếm sản phẩm

### UX
- Loading indicators
- Error handling
- Responsive design
- Accessibility support

## Mở rộng tương lai

### Tính năng có thể thêm
1. **So sánh nhiều mô hình**: Chọn và so sánh kết quả từ nhiều mô hình
2. **Dự báo dài hạn**: Dự báo nhiều tuần/tháng
3. **Export kết quả**: Xuất PDF/Excel
4. **Lịch sử dự báo**: Xem và so sánh các lần dự báo trước
5. **Cảnh báo**: Thông báo khi dự báo vượt ngưỡng
6. **Tùy chỉnh tham số**: Cho phép điều chỉnh tham số mô hình

### Cải thiện mô hình
1. **Thêm mô hình mới**: ARIMA, LSTM, Prophet
2. **AutoML**: Tự động chọn mô hình tốt nhất
3. **Ensemble**: Kết hợp nhiều mô hình
4. **Feature engineering**: Tự động tạo features mới
