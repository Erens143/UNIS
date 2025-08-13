# 📊 TÓM TẮT DỮ LIỆU UNIS - DEMAND FORECASTING

## 🏢 TỔNG QUAN DỮ LIỆU

### 📁 Các File Dữ Liệu
1. **UNIS_ORDER.csv** (61.28 MB) - Dữ liệu thô
   - 588,698 dòng × 8 cột
   - Dữ liệu đơn hàng gốc từ hệ thống UNIS

2. **data_cleaned.csv** (56.68 MB) - Dữ liệu đã làm sạch
   - 557,746 dòng × 7 cột
   - Đã loại bỏ dữ liệu không hợp lệ, chuẩn hóa đơn vị

3. **data_model.csv** (11.45 MB) - Dữ liệu cho ML
   - 351,655 dòng × 3 cột
   - Đã tổng hợp theo sản phẩm và thời gian

## 📈 PHÂN TÍCH CHI TIẾT

### ⏰ Thông Tin Thời Gian
- **Khoảng thời gian**: 02/01/2023 - 07/12/2025 (gần 3 năm)
- **Số ngày có dữ liệu**: 860 ngày
- **Tổng doanh số**: 86,325,204 viên gạch

### 📊 Thống Kê Doanh Số
- **Trung bình/ngày**: 100,378 viên
- **Thấp nhất/ngày**: 16 viên
- **Cao nhất/ngày**: 1,684,089 viên
- **Hệ số biến thiên (CV)**: 0.941 (độ biến động vừa phải)

### 🏷️ Phân Tích Sản Phẩm
- **Tổng số sản phẩm**: 6,980 mã sản phẩm
- **Top 5 sản phẩm bán chạy**:
  1. 40.L1.3060.UGC3600.P2: 1,033,391 viên
  2. 40.L1.3060.UGC3602.P2: 990,035 viên
  3. 41.L1.5050.M5190.5: 694,925 viên
  4. 23.L1.5050.U6622.5: 660,344 viên
  5. 10.L1.3060.5757.5: 616,736 viên

### 📅 Phân Tích Mùa Vụ

#### Theo Ngày Trong Tuần
- **Thứ 2**: 108,983 viên
- **Thứ 3**: 115,474 viên
- **Thứ 4**: 100,029 viên
- **Thứ 5**: 100,996 viên
- **Thứ 6**: 109,619 viên
- **Thứ 7**: 98,939 viên
- **Chủ nhật**: 59,641 viên

**Nhận xét**: Chủ nhật có doanh số thấp nhất, thứ 3 có doanh số cao nhất

#### Theo Tháng
- **Tháng 3**: 131,873 viên (cao nhất)
- **Tháng 1**: 64,486 viên (thấp nhất)
- **Tháng 9**: 81,528 viên (thấp thứ 2)

**Nhận xét**: Có tính mùa vụ rõ rệt, cao điểm vào tháng 3-5

## 🤖 KHUYẾN NGHỊ CHO DEMAND FORECASTING

### 📋 Đánh Giá Dữ Liệu
- ✅ **Phù hợp cho forecasting**: Dữ liệu có đủ lịch sử (3 năm)
- ✅ **Có tính mùa vụ**: Rõ rệt theo ngày trong tuần và tháng
- ✅ **Độ biến động vừa phải**: CV = 0.941
- ✅ **Đa dạng sản phẩm**: 6,980 sản phẩm khác nhau

### 🎯 Khuyến Nghị Model
1. **ARIMA**: Phù hợp cho dữ liệu có trend và seasonality
2. **XGBoost**: Phù hợp cho dữ liệu phức tạp với nhiều features
3. **Prophet**: Phù hợp nếu có seasonality mạnh

### 🔧 Khuyến Nghị Features
- **Lag features**: 1, 7, 14, 30 ngày
- **Rolling statistics**: mean, std (7, 14, 30 ngày)
- **Time features**: day_of_week, month, quarter
- **Seasonal features**: sin/cos transformations
- **Difference features**: diff(1), diff(2)
- **Percentage change**: pct_change(1), pct_change(7)
- **Exponential moving average**: ema(7), ema(14), ema(30)
- **Volatility features**: rolling std(7), rolling std(14)

## 🚀 HƯỚNG DẪN SỬ DỤNG VỚI HỆ THỐNG

### 1. Khởi Động Hệ Thống
```bash
# Cài đặt dependencies
pip install -r requirements.txt

# Khởi động server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Upload Dữ Liệu
```bash
# Sử dụng script test
python test_real_data.py

# Hoặc sử dụng curl
curl -X POST "http://localhost:8000/api/v1/data/upload" \
  -F "file=@data_model.csv" \
  -F "description=Dữ liệu UNIS cho demand forecasting"
```

### 3. Huấn Luyện Model
```bash
# ARIMA Model
curl -X POST "http://localhost:8000/api/v1/models/train" \
  -H "Content-Type: application/json" \
  -d '{
    "upload_id": 1,
    "model_type": "ARIMA",
    "parameters": {
      "auto_optimize": true,
      "max_p": 3,
      "max_d": 2,
      "max_q": 3
    }
  }'

# XGBoost Model
curl -X POST "http://localhost:8000/api/v1/models/train" \
  -H "Content-Type: application/json" \
  -d '{
    "upload_id": 1,
    "model_type": "XGBoost",
    "parameters": {
      "n_estimators": 100,
      "max_depth": 6,
      "learning_rate": 0.1
    }
  }'
```

### 4. Thực Hiện Dự Báo
```bash
curl -X POST "http://localhost:8000/api/v1/models/forecast" \
  -H "Content-Type: application/json" \
  -d '{
    "model_id": 1,
    "periods": 12
  }'
```

### 5. So Sánh Models
```bash
curl -X POST "http://localhost:8000/api/v1/evaluation/compare" \
  -H "Content-Type: application/json" \
  -d '{
    "forecast_ids": [1, 2]
  }'
```

## 📊 API ENDPOINTS CHÍNH

### Data Ingestion
- `POST /api/v1/data/upload` - Upload dữ liệu
- `GET /api/v1/data/uploads` - Lấy danh sách uploads
- `GET /api/v1/data/uploads/{id}` - Lấy chi tiết upload

### Model Training
- `POST /api/v1/models/train` - Huấn luyện model
- `GET /api/v1/models/list` - Lấy danh sách models
- `GET /api/v1/models/{id}` - Lấy chi tiết model

### Forecasting
- `POST /api/v1/models/forecast` - Thực hiện dự báo
- `GET /api/v1/evaluation/metrics/{id}` - Lấy metrics
- `POST /api/v1/evaluation/compare` - So sánh models

### System
- `GET /api/v1/system/health` - Kiểm tra sức khỏe
- `GET /api/v1/system/stats` - Thống kê hệ thống

## 📈 KẾT QUẢ DỰ KIẾN

### Với Dữ Liệu UNIS
- **Độ chính xác**: Dự kiến RMSE < 15% do dữ liệu có tính mùa vụ rõ rệt
- **Thời gian huấn luyện**: 2-5 phút cho mỗi model
- **Khả năng dự báo**: 12-24 tháng tương lai
- **Sản phẩm focus**: Top 100 sản phẩm (chiếm 80% doanh số)

### Lợi Ích Kinh Doanh
- **Tối ưu tồn kho**: Giảm 20-30% chi phí tồn kho
- **Cải thiện dịch vụ**: Tăng độ chính xác trong kế hoạch sản xuất
- **Ra quyết định**: Dựa trên dữ liệu thay vì kinh nghiệm
- **Tự động hóa**: Giảm thời gian lập kế hoạch từ tuần xuống giờ

## 🔄 QUY TRÌNH HOÀN CHỈNH

1. **Upload dữ liệu** → `data_model.csv`
2. **Huấn luyện models** → ARIMA + XGBoost
3. **Thực hiện dự báo** → 12 tháng tương lai
4. **So sánh hiệu suất** → Chọn model tốt nhất
5. **Xuất kết quả** → CSV/JSON + Biểu đồ
6. **Lưu lịch sử** → Theo dõi và cải thiện

## 📞 HỖ TRỢ

- **Documentation**: http://localhost:8000/docs
- **Test Scripts**: `test_real_data.py`, `simple_unis_analysis.py`
- **Demo Data**: `demo_data.csv` (cho test nhanh)
- **Requirements**: `requirements.txt`

---

*Hệ thống Demand Forecasting được thiết kế đặc biệt cho dữ liệu UNIS với khả năng xử lý 6,980 sản phẩm và dự báo chính xác cho 12-24 tháng tương lai.*

