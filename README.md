# Hệ thống Demand Forecasting

Hệ thống web dự báo nhu cầu với nhiều mô hình Machine Learning, được xây dựng bằng FastAPI (backend) và React (frontend).

## 🏗️ Kiến trúc hệ thống

### Backend (FastAPI)
- **Cấu trúc module**: Mỗi tính năng được tổ chức thành module riêng biệt
- **Database**: SQLite với SQLAlchemy ORM
- **Models**: ARIMA, XGBoost, Prophet, LSTM, TBATS
- **API**: RESTful API với OpenAPI documentation

### Frontend (React)
- **UI Components**: Upload, Model Selection, Results Display
- **Charts**: Recharts hoặc Chart.js
- **State Management**: React Hooks hoặc Redux

## 📁 Cấu trúc thư mục

```
demand_forecasting_app/
│
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app chính
│   │   ├── config/
│   │   │   ├── database.py         # Database configuration
│   │   │   └── settings.py         # App settings
│   │   │
│   │   ├── data_ingestion/         # Module upload & xử lý dữ liệu
│   │   │   ├── controller.py       # API endpoints
│   │   │   ├── service.py          # Business logic
│   │   │   ├── models.py           # Database models
│   │   │   └── utils.py            # Utility functions
│   │   │
│   │   ├── models_forecasting/     # Module quản lý models
│   │   │   ├── controller.py
│   │   │   ├── service.py
│   │   │   ├── models.py
│   │   │   ├── arima_model.py      # ARIMA implementation
│   │   │   └── xgboost_model.py    # XGBoost implementation
│   │   │
│   │   ├── evaluation/             # Module đánh giá models
│   │   │   ├── controller.py
│   │   │   ├── service.py
│   │   │   └── metrics.py          # Evaluation metrics
│   │   │
│   │   ├── history/                # Module lịch sử
│   │   │   ├── controller.py
│   │   │   └── service.py
│   │   │
│   │   ├── system/                 # Module hệ thống
│   │   │   ├── controller.py
│   │   │   └── service.py
│   │   │
│   │   └── routes/
│   │       └── api_router.py       # Main API router
│   │
│   ├── requirements.txt
│   └── demand_forecasting.db       # SQLite database
│
└── frontend/                       # React frontend (sẽ tạo sau)
    ├── src/
    │   ├── components/
    │   ├── pages/
    │   └── App.js
    └── package.json
```

## 🚀 Cài đặt và chạy

### 1. Cài đặt dependencies

```bash
# Cài đặt Python dependencies
pip install -r requirements.txt
```

### 2. Chạy backend

```bash
# Chạy FastAPI server
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Truy cập API

- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **API Base URL**: http://localhost:8000/api/v1

## 📊 API Endpoints

### Data Ingestion
- `POST /api/v1/data/upload` - Upload file dữ liệu
- `GET /api/v1/data/uploads` - Lấy danh sách uploads
- `GET /api/v1/data/uploads/{id}` - Lấy chi tiết upload
- `DELETE /api/v1/data/uploads/{id}` - Xóa upload

### Models
- `POST /api/v1/models/train` - Huấn luyện model
- `POST /api/v1/models/forecast` - Thực hiện dự báo
- `GET /api/v1/models/list` - Lấy danh sách models
- `GET /api/v1/models/{id}` - Lấy chi tiết model
- `DELETE /api/v1/models/{id}` - Xóa model

### Evaluation
- `POST /api/v1/evaluation/compare` - So sánh models
- `GET /api/v1/evaluation/metrics/{id}` - Lấy metrics
- `GET /api/v1/evaluation/best-model` - Model tốt nhất

### History
- `GET /api/v1/history/forecasts` - Lịch sử dự báo
- `GET /api/v1/history/models` - Lịch sử models
- `GET /api/v1/history/forecasts/{id}` - Chi tiết forecast

### System
- `GET /api/v1/system/health` - Health check
- `GET /api/v1/system/stats` - Thống kê hệ thống
- `GET /api/v1/system/info` - Thông tin hệ thống

## 🔄 Flow dữ liệu

1. **Upload dữ liệu** → Lưu vào SQLite + phân tích cơ bản
2. **Chọn model** → Huấn luyện model → Lưu model file
3. **Dự báo** → Load model → Thực hiện dự báo → Lưu kết quả
4. **Đánh giá** → Tính metrics → So sánh models
5. **Hiển thị** → Trả về JSON/CSV + Biểu đồ

## 📈 Models được hỗ trợ

### ARIMA (AutoRegressive Integrated Moving Average)
- Phù hợp cho time series có trend và seasonality
- Tự động tối ưu tham số (p, d, q)
- Confidence intervals

### XGBoost
- Gradient boosting cho time series
- Feature engineering tự động (lags, rolling stats)
- Xử lý non-linear patterns

### Prophet (Facebook) - Optional
- Mô hình dự báo mạnh mẽ
- Xử lý seasonality và holidays
- Robust với missing data

### LSTM (Long Short-Term Memory) - Optional
- Deep learning cho time series
- Xử lý long-term dependencies
- Cần nhiều dữ liệu

### TBATS - Optional
- Multiple seasonality
- Box-Cox transformation
- ARMA errors

## 📊 Evaluation Metrics

- **MAE** (Mean Absolute Error)
- **RMSE** (Root Mean Square Error)
- **MAPE** (Mean Absolute Percentage Error)
- **R²** (R-squared Score)
- **MSE** (Mean Square Error)

## 🗄️ Database Schema

### uploaded_data
- id, filename, file_path, file_size, file_type
- upload_date, status, rows_count, columns_count

### forecasting_models
- id, name, model_type, parameters, upload_id
- created_date, status, model_path, training_time

### forecasts
- id, model_id, forecast_date, periods
- forecast_data (JSON), confidence_intervals (JSON)

### evaluation_metrics
- id, forecast_id, metric_name, metric_value

## 🔧 Cấu hình

### Settings (app/config/settings.py)
```python
# File upload
UPLOAD_DIR = "uploads"
MAX_FILE_SIZE = 50MB
ALLOWED_EXTENSIONS = [".csv", ".xlsx", ".xls"]

# Model settings
DEFAULT_FORECAST_PERIODS = 12
MIN_DATA_POINTS = 30

# CORS
BACKEND_CORS_ORIGINS = ["http://localhost:3000"]
```

## 🧪 Testing

```bash
# Chạy tests
pytest

# Test với coverage
pytest --cov=app
```

## 📝 Ví dụ sử dụng

### 1. Upload file
```bash
curl -X POST "http://localhost:8000/api/v1/data/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@data.csv" \
  -F "description=Sales data 2023"
```

### 2. Train ARIMA model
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

### 3. Make forecast
```bash
curl -X POST "http://localhost:8000/api/v1/models/forecast" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "model_id": 1,
    "periods": 12
  }'
```

## 🚧 Frontend (React) - Sẽ phát triển tiếp

Frontend sẽ bao gồm:
- Upload component với drag & drop
- Model selection với parameter configuration
- Interactive charts (Recharts)
- Comparison tables
- History management
- Export functionality

## 🤝 Đóng góp

1. Fork repository
2. Tạo feature branch
3. Commit changes
4. Push to branch
5. Tạo Pull Request

## 📄 License

MIT License - xem file LICENSE để biết thêm chi tiết.
