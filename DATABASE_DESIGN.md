# 🗄️ THIẾT KẾ DATABASE - HỆ THỐNG DEMAND FORECASTING UNIS

## 📋 TỔNG QUAN

Database được thiết kế để hỗ trợ hệ thống demand forecasting với dữ liệu UNIS, bao gồm:
- **8 bảng chính** cho quản lý dữ liệu và mô hình
- **Indexes tối ưu** cho performance
- **Views** cho báo cáo thường xuyên
- **Triggers** cho automation
- **Legacy models** để tương thích với code cũ

## 🏗️ CẤU TRÚC DATABASE

### 1. 📊 **sales_data** - Dữ liệu gốc (Raw Data)
```sql
CREATE TABLE sales_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    doc_date DATE NOT NULL,                    -- Ngày đặt hàng
    branch_code INTEGER NOT NULL,              -- Mã chi nhánh (0–222)
    branch_name TEXT NOT NULL,                 -- Tên chi nhánh (84 chi nhánh)
    customer_code TEXT NOT NULL,               -- Mã khách hàng (4,926 khách hàng)
    group_code TEXT NOT NULL,                  -- Mã nhóm sản phẩm (7,056 mã)
    group_name TEXT NOT NULL,                  -- Tên sản phẩm (3,010 sản phẩm)
    quantity INTEGER NOT NULL,                 -- Số lượng (1–53,750)
    unit TEXT NOT NULL,                        -- Đơn vị tính
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

**Mục đích**: Lưu trữ toàn bộ dữ liệu ban đầu từ hệ thống UNIS
**Ước tính**: ~588,698 dòng, ~100MB

### 2. 🧹 **cleaned_data** - Dữ liệu đã tiền xử lý
```sql
CREATE TABLE cleaned_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    doc_date DATE NOT NULL,                    -- Ngày đặt hàng
    group_code TEXT NOT NULL,                  -- Mã nhóm sản phẩm
    group_name TEXT NOT NULL,                  -- Tên sản phẩm
    branch_name TEXT NOT NULL,                 -- Tên chi nhánh
    customer_code TEXT NOT NULL,               -- Mã khách hàng
    unit TEXT NOT NULL,                        -- Đơn vị
    quantity INTEGER NOT NULL,                 -- Số lượng
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

**Mục đích**: Dữ liệu đã loại bỏ lỗi, chuẩn hóa tên, lọc theo yêu cầu
**Ước tính**: ~557,746 dòng, ~80MB

### 3. 🤖 **model_data** - Dữ liệu cho ML
```sql
CREATE TABLE model_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_code TEXT NOT NULL,                  -- Mã nhóm sản phẩm
    doc_date DATE NOT NULL,                    -- Ngày bán
    quantity REAL NOT NULL,                    -- Số lượng bán
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

**Mục đích**: Chỉ giữ các trường cần thiết để train model
**Ước tính**: ~351,655 dòng, ~20MB

### 4. 🎯 **models** - Thông tin mô hình dự báo
```sql
CREATE TABLE models (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,                 -- Tên mô hình
    description TEXT,                          -- Mô tả ngắn
    params TEXT,                               -- JSON string hyperparameters
    model_type TEXT NOT NULL,                  -- ARIMA, XGBoost, Prophet, etc.
    status TEXT DEFAULT 'active',              -- active, inactive, deprecated
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

**Mục đích**: Quản lý thông tin các mô hình dự báo
**Ước tính**: ~10-50 dòng

### 5. 🔮 **forecasts** - Kết quả dự báo
```sql
CREATE TABLE forecasts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_id INTEGER NOT NULL,                 -- FK → models.id
    forecast_date DATE NOT NULL,               -- Ngày dự báo
    target_date DATE NOT NULL,                 -- Ngày được dự đoán
    branch_name TEXT,                          -- Tên chi nhánh (optional)
    group_code TEXT NOT NULL,                  -- Mã nhóm sản phẩm
    predicted_qty REAL NOT NULL,               -- Giá trị dự báo
    confidence_lower REAL,                     -- Giới hạn dưới khoảng tin cậy
    confidence_upper REAL,                     -- Giới hạn trên khoảng tin cậy
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (model_id) REFERENCES models(id)
);
```

**Mục đích**: Lưu trữ kết quả dự báo từ các mô hình
**Ước tính**: ~1,000-10,000 dòng/tháng

### 6. 📈 **forecast_runs** - Lịch sử chạy mô hình
```sql
CREATE TABLE forecast_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_id INTEGER NOT NULL,                 -- FK → models.id
    run_time DATETIME NOT NULL,                -- Ngày giờ chạy
    status TEXT NOT NULL,                      -- success, failed, running
    notes TEXT,                                -- Ghi chú thêm
    execution_time REAL,                       -- Thời gian thực thi (giây)
    records_processed INTEGER,                 -- Số bản ghi xử lý
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (model_id) REFERENCES models(id)
);
```

**Mục đích**: Theo dõi lịch sử chạy các mô hình
**Ước tính**: ~100-1,000 dòng

### 7. 📊 **evaluation_metrics** - Metrics đánh giá
```sql
CREATE TABLE evaluation_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    forecast_run_id INTEGER NOT NULL,          -- FK → forecast_runs.id
    metric_name TEXT NOT NULL,                 -- MAE, RMSE, MAPE, R2
    metric_value REAL NOT NULL,                -- Giá trị metric
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (forecast_run_id) REFERENCES forecast_runs(id)
);
```

**Mục đích**: Lưu trữ metrics đánh giá hiệu suất mô hình
**Ước tính**: ~500-5,000 dòng

### 8. 📤 **data_uploads** - Lịch sử upload dữ liệu
```sql
CREATE TABLE data_uploads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,                    -- Tên file
    file_path TEXT NOT NULL,                   -- Đường dẫn file
    file_size INTEGER NOT NULL,                -- Kích thước file (bytes)
    file_type TEXT NOT NULL,                   -- csv, xlsx
    upload_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'uploaded',            -- uploaded, processing, completed, failed
    rows_count INTEGER,                        -- Số dòng dữ liệu
    columns_count INTEGER,                     -- Số cột dữ liệu
    description TEXT,                          -- Mô tả
    processing_time REAL,                      -- Thời gian xử lý (giây)
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

**Mục đích**: Theo dõi lịch sử upload và xử lý dữ liệu
**Ước tính**: ~10-100 dòng

## 🔗 RELATIONSHIPS

```
models (1) ←→ (N) forecasts
models (1) ←→ (N) forecast_runs
forecast_runs (1) ←→ (N) evaluation_metrics
```

## 📈 INDEXES CHO PERFORMANCE

### sales_data
- `idx_sales_data_doc_date` - Query theo ngày
- `idx_sales_data_branch_code` - Query theo chi nhánh
- `idx_sales_data_group_code` - Query theo sản phẩm
- `idx_sales_data_customer_code` - Query theo khách hàng

### cleaned_data
- `idx_cleaned_data_doc_date` - Query theo ngày
- `idx_cleaned_data_group_code` - Query theo sản phẩm
- `idx_cleaned_data_branch_name` - Query theo chi nhánh

### model_data
- `idx_model_data_doc_date` - Query theo ngày
- `idx_model_data_group_code` - Query theo sản phẩm
- `idx_model_data_date_group` - Composite index (doc_date, group_code)

### forecasts
- `idx_forecasts_model_id` - Query theo model
- `idx_forecasts_target_date` - Query theo ngày dự báo
- `idx_forecasts_group_code` - Query theo sản phẩm
- `idx_forecasts_date_range` - Composite index (target_date, group_code)

## 📊 VIEWS CHO BÁO CÁO

### 1. **daily_sales_summary**
```sql
SELECT 
    doc_date,
    COUNT(DISTINCT group_code) as unique_products,
    SUM(quantity) as total_quantity,
    AVG(quantity) as avg_quantity,
    MIN(quantity) as min_quantity,
    MAX(quantity) as max_quantity
FROM model_data
GROUP BY doc_date
ORDER BY doc_date;
```

### 2. **top_products**
```sql
SELECT 
    group_code,
    SUM(quantity) as total_quantity,
    COUNT(DISTINCT doc_date) as days_with_sales,
    AVG(quantity) as avg_daily_quantity
FROM model_data
GROUP BY group_code
ORDER BY total_quantity DESC;
```

### 3. **forecast_results**
```sql
SELECT 
    f.id, f.target_date, f.group_code, f.predicted_qty,
    f.confidence_lower, f.confidence_upper,
    m.name as model_name, m.model_type,
    fr.run_time, fr.status as run_status
FROM forecasts f
JOIN models m ON f.model_id = m.id
JOIN forecast_runs fr ON fr.model_id = m.id
ORDER BY f.target_date DESC, f.group_code;
```

### 4. **model_comparison**
```sql
SELECT 
    m.name as model_name, m.model_type,
    em.metric_name,
    AVG(em.metric_value) as avg_metric_value,
    MIN(em.metric_value) as min_metric_value,
    MAX(em.metric_value) as max_metric_value,
    COUNT(em.id) as metric_count
FROM models m
JOIN forecast_runs fr ON m.id = fr.model_id
JOIN evaluation_metrics em ON fr.id = em.forecast_run_id
WHERE fr.status = 'success'
GROUP BY m.name, m.model_type, em.metric_name
ORDER BY m.name, em.metric_name;
```

## ⚡ TRIGGERS CHO AUTOMATION

### Cập nhật timestamp tự động
```sql
CREATE TRIGGER update_sales_data_timestamp 
    AFTER UPDATE ON sales_data
BEGIN
    UPDATE sales_data SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;
```

Tương tự cho `cleaned_data`, `model_data`, `models`

## 🔄 MIGRATION PROCESS

### 1. Tạo Database
```bash
python migrate_data.py
```

### 2. Quá trình Migration
1. **Kết nối database** → SQLite
2. **Tạo schema** → Từ file `database_schema.sql`
3. **Migrate sales_data** → Từ `UNIS_ORDER.csv`
4. **Migrate cleaned_data** → Từ `data_cleaned.csv`
5. **Migrate model_data** → Từ `data_model.csv`
6. **Insert sample models** → ARIMA, XGBoost, Prophet
7. **Tạo views** → Cho báo cáo
8. **Tạo thống kê** → Kiểm tra dữ liệu

### 3. Kết quả Migration
- **sales_data**: 588,698 dòng
- **cleaned_data**: 557,746 dòng
- **model_data**: 351,655 dòng
- **models**: 3 sample models
- **Tổng thời gian**: ~30-60 giây

## 📊 ESTIMATED STORAGE

| Bảng | Dòng | Kích thước |
|------|------|------------|
| sales_data | 588,698 | ~100MB |
| cleaned_data | 557,746 | ~80MB |
| model_data | 351,655 | ~20MB |
| models | 10-50 | ~1MB |
| forecasts | 1K-10K/tháng | ~5MB |
| forecast_runs | 100-1K | ~1MB |
| evaluation_metrics | 500-5K | ~1MB |
| data_uploads | 10-100 | ~1MB |
| **TỔNG** | **~1.5M** | **~210MB** |

## 🚀 USAGE EXAMPLES

### Query doanh số theo ngày
```sql
SELECT * FROM daily_sales_summary 
WHERE doc_date >= '2024-01-01' 
ORDER BY doc_date DESC LIMIT 30;
```

### Query top sản phẩm
```sql
SELECT * FROM top_products 
WHERE total_quantity > 100000 
ORDER BY total_quantity DESC LIMIT 20;
```

### Query kết quả dự báo
```sql
SELECT * FROM forecast_results 
WHERE target_date >= '2025-01-01' 
AND model_type = 'ARIMA'
ORDER BY target_date, group_code;
```

### Query so sánh models
```sql
SELECT * FROM model_comparison 
WHERE metric_name = 'RMSE' 
ORDER BY avg_metric_value ASC;
```

## 🔧 MAINTENANCE

### Backup Database
```bash
sqlite3 demand_forecasting.db ".backup backup_$(date +%Y%m%d).db"
```

### Optimize Database
```sql
VACUUM;
ANALYZE;
```

### Check Database Size
```sql
SELECT 
    name,
    page_count * page_size as size_bytes,
    page_count * page_size / 1024 / 1024 as size_mb
FROM pragma_page_count(), pragma_page_size()
WHERE name = 'demand_forecasting';
```

## 📝 NOTES

1. **Legacy Models**: Giữ lại để tương thích với code cũ
2. **Indexes**: Tối ưu cho các query thường xuyên
3. **Views**: Tự động cập nhật khi dữ liệu thay đổi
4. **Triggers**: Tự động cập nhật timestamps
5. **Foreign Keys**: Đảm bảo tính toàn vẹn dữ liệu

---

*Database được thiết kế để hỗ trợ hệ thống demand forecasting với khả năng mở rộng và hiệu suất cao.*

