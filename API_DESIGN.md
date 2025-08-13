# 🚀 THIẾT KẾ API HỆ THỐNG DEMAND FORECASTING

## 📋 Tổng quan

Hệ thống API được thiết kế theo kiến trúc RESTful với 5 nhóm chính:

1. **Data Ingestion** - Quản lý việc tải lên và xử lý dữ liệu
2. **Models Management** - Quản lý thông tin các mô hình dự báo
3. **Forecasting** - Chạy dự báo và lấy kết quả
4. **Forecast Runs History** - Theo dõi lịch sử chạy model
5. **System** - Quản lý thông tin hệ thống

---

## 1. 📊 Data Ingestion APIs

### 1.1 Upload dữ liệu gốc
```http
POST /api/v1/data/upload/raw
Content-Type: multipart/form-data

file: CSV/Excel file
description: string (optional)
```

**Response:**
```json
{
  "message": "Raw data uploaded successfully",
  "records_saved": 1000,
  "data": {
    "file_info": {
      "filename": "sales_data.csv",
      "rows": 1000,
      "columns": 8
    }
  }
}
```

### 1.2 Upload dữ liệu đã xử lý
```http
POST /api/v1/data/upload/cleaned
Content-Type: multipart/form-data

file: CSV/Excel file
description: string (optional)
```

### 1.3 Upload dữ liệu cho model
```http
POST /api/v1/data/upload/model
Content-Type: multipart/form-data

file: CSV/Excel file
description: string (optional)
```

### 1.4 Chạy pipeline cleaning
```http
GET /api/v1/data/clean
```

**Response:**
```json
{
  "message": "Cleaning pipeline completed",
  "data": {
    "records_processed": 1000,
    "records_cleaned": 950,
    "cleaning_rules_applied": [
      "Removed duplicates",
      "Standardized product names",
      "Validated quantities",
      "Normalized dates"
    ]
  }
}
```

### 1.5 Xem trước dữ liệu
```http
GET /api/v1/data/preview/{table_name}?limit=10
```

**Parameters:**
- `table_name`: `sales_data`, `cleaned_data`, `model_data`
- `limit`: Số lượng records (1-100)

**Response:**
```json
{
  "message": "Preview data from model_data",
  "table_name": "model_data",
  "limit": 10,
  "data": {
    "total_records": 351655,
    "columns": ["id", "group_code", "doc_date", "quantity"],
    "data": [...]
  }
}
```

---

## 2. 🤖 Models Management APIs

### 2.1 Lấy danh sách models
```http
GET /api/v1/models?limit=50&offset=0&model_type=XGBoost&status=active
```

**Parameters:**
- `limit`: Số lượng models (1-100)
- `offset`: Vị trí bắt đầu
- `model_type`: Loại model (XGBoost, ARIMA, etc.)
- `status`: Trạng thái (active, inactive, deprecated)

**Response:**
```json
{
  "message": "Models retrieved successfully",
  "data": [
    {
      "id": 1,
      "name": "XGBoost Model v1",
      "description": "XGBoost model for demand forecasting",
      "params": "{\"n_estimators\": 100, \"learning_rate\": 0.1}",
      "model_type": "XGBoost",
      "status": "active",
      "created_at": "2024-01-01T00:00:00",
      "updated_at": "2024-01-01T00:00:00"
    }
  ],
  "count": 1,
  "pagination": {
    "limit": 50,
    "offset": 0
  }
}
```

### 2.2 Tạo model mới
```http
POST /api/v1/models
Content-Type: application/json

{
  "name": "XGBoost Model v2",
  "description": "Improved XGBoost model",
  "model_type": "XGBoost",
  "params": "{\"n_estimators\": 200, \"learning_rate\": 0.05}"
}
```

### 2.3 Lấy thông tin model
```http
GET /api/v1/models/{model_id}
```

### 2.4 Cập nhật model
```http
PUT /api/v1/models/{model_id}
Content-Type: application/json

{
  "description": "Updated description",
  "status": "inactive"
}
```

### 2.5 Xóa model
```http
DELETE /api/v1/models/{model_id}
```

---

## 3. 🔮 Forecasting APIs

### 3.1 Chạy dự báo
```http
POST /api/v1/forecast/run
Content-Type: application/json

{
  "model_id": 1,
  "start_date": "2025-01-01",
  "end_date": "2025-01-31",
  "branch_name": "Chi nhánh Hà Nội",
  "group_code": "40.L1.3060.UGC3600.P2"
}
```

**Response:**
```json
{
  "message": "Forecast run started successfully",
  "run_id": 123
}
```

### 3.2 Lấy kết quả dự báo
```http
GET /api/v1/forecast/results/{run_id}
```

**Response:**
```json
{
  "message": "Forecast results retrieved successfully",
  "run_id": 123,
  "data": {
    "run_info": {
      "id": 123,
      "model_id": 1,
      "run_time": "2024-01-01T10:00:00",
      "status": "completed",
      "execution_time": 5.2,
      "records_processed": 31,
      "notes": "Forecast from 2025-01-01 to 2025-01-31"
    },
    "forecasts": [
      {
        "id": 1,
        "target_date": "2025-01-01",
        "predicted_qty": 1500.5,
        "confidence_lower": 1200.0,
        "confidence_upper": 1800.0,
        "branch_name": "Chi nhánh Hà Nội",
        "group_code": "40.L1.3060.UGC3600.P2"
      }
    ],
    "metrics": [
      {
        "metric_name": "MAE",
        "metric_value": 150.2
      }
    ]
  }
}
```

### 3.3 Lấy dự báo mới nhất
```http
GET /api/v1/forecast/latest/{model_id}
```

### 3.4 So sánh kết quả nhiều model
```http
GET /api/v1/forecast/compare?model_ids=1,2,3&date_range=2025-01-01,2025-01-31
```

**Parameters:**
- `model_ids`: Danh sách ID models (comma-separated)
- `date_range`: Khoảng thời gian (start_date,end_date)

**Response:**
```json
{
  "message": "Forecast comparison completed",
  "model_ids": [1, 2, 3],
  "date_range": "2025-01-01,2025-01-31",
  "data": {
    "models": [
      {
        "model_id": 1,
        "model_name": "XGBoost Model",
        "model_type": "XGBoost",
        "forecast_count": 31,
        "avg_prediction": 1500.5,
        "min_prediction": 1200.0,
        "max_prediction": 1800.0,
        "forecasts": [...]
      }
    ],
    "summary": {
      "total_models": 3,
      "total_forecasts": 93,
      "best_model": "XGBoost Model"
    }
  }
}
```

---

## 4. 📈 Forecast Runs History APIs

### 4.1 Lấy danh sách runs
```http
GET /api/v1/runs?limit=50&offset=0&model_id=1&status=completed
```

**Parameters:**
- `limit`: Số lượng runs (1-100)
- `offset`: Vị trí bắt đầu
- `model_id`: ID của model
- `status`: Trạng thái (running, completed, failed)

**Response:**
```json
{
  "message": "Forecast runs retrieved successfully",
  "data": [
    {
      "id": 123,
      "model_id": 1,
      "model_name": "XGBoost Model",
      "model_type": "XGBoost",
      "run_time": "2024-01-01T10:00:00",
      "status": "completed",
      "execution_time": 5.2,
      "records_processed": 31,
      "notes": "Forecast from 2025-01-01 to 2025-01-31",
      "created_at": "2024-01-01T10:00:00"
    }
  ],
  "count": 1,
  "pagination": {
    "limit": 50,
    "offset": 0
  }
}
```

### 4.2 Xem chi tiết run
```http
GET /api/v1/runs/{run_id}
```

**Response:**
```json
{
  "message": "Forecast run details retrieved successfully",
  "data": {
    "id": 123,
    "model_id": 1,
    "model_name": "XGBoost Model",
    "model_type": "XGBoost",
    "run_time": "2024-01-01T10:00:00",
    "status": "completed",
    "execution_time": 5.2,
    "records_processed": 31,
    "notes": "Forecast from 2025-01-01 to 2025-01-31",
    "created_at": "2024-01-01T10:00:00",
    "metrics": [
      {
        "metric_name": "MAE",
        "metric_value": 150.2,
        "created_at": "2024-01-01T10:00:00"
      }
    ]
  }
}
```

### 4.3 Xóa run
```http
DELETE /api/v1/runs/{run_id}
```

---

## 5. ⚙️ System APIs

### 5.1 Health check
```http
GET /api/v1/system/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T10:00:00",
  "checks": {
    "database": {
      "status": "healthy",
      "message": "Database connection successful"
    },
    "disk": {
      "status": "healthy",
      "message": "Disk usage: 45.2%",
      "available_gb": 500.5
    },
    "memory": {
      "status": "healthy",
      "message": "Memory usage: 65.8%",
      "available_gb": 8.2
    }
  }
}
```

### 5.2 Lấy config hệ thống
```http
GET /api/v1/system/config
```

**Response:**
```json
{
  "message": "System configuration retrieved successfully",
  "data": {
    "api": {
      "version": "/api/v1",
      "project_name": "Demand Forecasting API"
    },
    "database": {
      "url": "sqlite:///./demand_forecasting.db",
      "type": "SQLite"
    },
    "cors": {
      "allowed_origins": ["http://localhost:3000"]
    },
    "file_upload": {
      "upload_dir": "uploads",
      "max_file_size_mb": 50,
      "allowed_extensions": [".csv", ".xlsx", ".xls"]
    },
    "forecasting": {
      "default_periods": 12,
      "min_data_points": 30,
      "evaluation_metrics": ["MAE", "RMSE", "MAPE", "R2"]
    },
    "timestamp": "2024-01-01T10:00:00"
  }
}
```

---

## 🎯 Cách sử dụng

### 1. Khởi động server
```bash
python -m uvicorn app.main:app --reload
```

### 2. Truy cập API docs
```
http://localhost:8000/docs
```

### 3. Test APIs
```bash
python test_new_apis.py
```

### 4. Workflow điển hình

1. **Upload dữ liệu:**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/data/upload/model" \
        -F "file=@data_model.csv" \
        -F "description=Model data for forecasting"
   ```

2. **Tạo model:**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/models" \
        -H "Content-Type: application/json" \
        -d '{
          "name": "XGBoost Model",
          "description": "XGBoost for demand forecasting",
          "model_type": "XGBoost",
          "params": "{\"n_estimators\": 100, \"learning_rate\": 0.1}"
        }'
   ```

3. **Chạy dự báo:**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/forecast/run" \
        -H "Content-Type: application/json" \
        -d '{
          "model_id": 1,
          "start_date": "2025-01-01",
          "end_date": "2025-01-31",
          "group_code": "40.L1.3060.UGC3600.P2"
        }'
   ```

4. **Xem kết quả:**
   ```bash
   curl "http://localhost:8000/api/v1/forecast/results/1"
   ```

---

## 📊 Database Schema

### Tables chính:
- `sales_data` - Dữ liệu gốc
- `cleaned_data` - Dữ liệu đã xử lý
- `model_data` - Dữ liệu cho model
- `models` - Thông tin models
- `forecast_runs` - Lịch sử chạy
- `forecasts` - Kết quả dự báo
- `evaluation_metrics` - Metrics đánh giá

### Views:
- `daily_sales_summary` - Tổng hợp theo ngày
- `top_products` - Sản phẩm bán chạy
- `forecast_results` - Kết quả dự báo
- `model_comparison` - So sánh models

---

## 🔧 Cấu hình

### Settings (`app/config/settings.py`):
- `API_V1_STR`: "/api/v1"
- `PROJECT_NAME`: "Demand Forecasting API"
- `DATABASE_URL`: "sqlite:///./demand_forecasting.db"
- `UPLOAD_DIR`: "uploads"
- `MAX_FILE_SIZE`: 50MB
- `ALLOWED_EXTENSIONS`: [".csv", ".xlsx", ".xls"]
- `DEFAULT_FORECAST_PERIODS`: 12
- `MIN_DATA_POINTS`: 30
- `METRICS`: ["MAE", "RMSE", "MAPE", "R2"]

---

## 🚀 Tính năng nâng cao

### 1. XGBoost Model với code tối ưu
- 18 features được tối ưu
- Sinusoidal features cho seasonality
- Rolling statistics
- Lag features

### 2. ARIMA Model
- Auto-parameter selection
- Stationarity check
- Confidence intervals

### 3. Evaluation Metrics
- MAE, RMSE, MAPE, R²
- Model comparison
- Best model selection

### 4. Data Pipeline
- Raw data upload
- Cleaning pipeline
- Model data preparation
- Automated validation

---

## 📝 Ghi chú

- Tất cả APIs trả về JSON format
- Error handling với HTTP status codes
- Pagination cho các API list
- Validation cho input data
- Logging cho debugging
- CORS enabled cho frontend

---

## 🔮 Roadmap

### Phase 1 (Đã hoàn thành):
- ✅ Basic CRUD APIs
- ✅ Data ingestion
- ✅ Model management
- ✅ Forecasting
- ✅ System monitoring

### Phase 2 (Kế hoạch):
- 🔄 Real-time forecasting
- 🔄 Batch processing
- 🔄 Advanced analytics
- 🔄 User authentication
- 🔄 Role-based access

### Phase 3 (Tương lai):
- 🔮 Machine learning pipeline
- 🔮 Model versioning
- 🔮 A/B testing
- 🔮 Performance optimization
- 🔮 Microservices architecture

