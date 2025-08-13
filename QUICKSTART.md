# 🚀 Quick Start Guide

## Cài đặt và chạy nhanh

### 1. Cài đặt dependencies
```bash
pip install -r requirements.txt
```

### 2. Chạy server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Test API
```bash
python test_api.py
```

### 4. Truy cập API docs
- http://localhost:8000/docs

## 📊 Demo Flow

1. **Upload file** → `demo_data.csv` (đã có sẵn)
2. **Train model** → ARIMA với auto-optimization
3. **Make forecast** → 12 periods
4. **Get metrics** → MAE, RMSE, MAPE, R²
5. **View results** → JSON response

## 🔧 Troubleshooting

### Lỗi import
```bash
# Đảm bảo đang ở thư mục gốc
cd /path/to/demand_forecasting_app
```

### Lỗi database
```bash
# Database sẽ tự động tạo khi chạy lần đầu
# Nếu có lỗi, xóa file demand_forecasting.db và chạy lại
rm demand_forecasting.db
```

### Lỗi dependencies
```bash
# Cài đặt lại dependencies
pip install --upgrade -r requirements.txt
```

## 📝 API Examples

### Upload file
```bash
curl -X POST "http://localhost:8000/api/v1/data/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@demo_data.csv" \
  -F "description=Demo data"
```

### Train model
```bash
curl -X POST "http://localhost:8000/api/v1/models/train" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "upload_id": 1,
    "model_type": "ARIMA",
    "parameters": {"p": 1, "d": 1, "q": 1}
  }'
```

### Make forecast
```bash
curl -X POST "http://localhost:8000/api/v1/models/forecast" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "model_id": 1,
    "periods": 12
  }'
```

## 🎯 Next Steps

1. **Frontend**: Phát triển React UI
2. **More Models**: Thêm Prophet, LSTM, TBATS
3. **Advanced Features**: 
   - Multiple seasonality
   - External regressors
   - Ensemble methods
4. **Deployment**: Docker, cloud deployment
5. **Monitoring**: Logging, metrics, alerts

