from sqlalchemy import Column, Integer, String, DateTime, Text, Float, ForeignKey, Date, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.config.database import Base

# =====================================================
# DATABASE MODELS CHO HỆ THỐNG DEMAND FORECASTING UNIS
# =====================================================

class SalesData(Base):
    """Dữ liệu gốc (Raw Data) - Lưu trữ toàn bộ dữ liệu ban đầu"""
    __tablename__ = "sales_data"
    
    id = Column(Integer, primary_key=True, index=True)
    doc_date = Column(Date, nullable=False, index=True)
    branch_code = Column(Integer, nullable=False, index=True)
    branch_name = Column(String(255), nullable=False)
    customer_code = Column(String(50), nullable=False, index=True)
    group_code = Column(String(100), nullable=False, index=True)
    group_name = Column(String(500), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit = Column(String(20), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class CleanedData(Base):
    """Dữ liệu đã tiền xử lý - Đã loại bỏ lỗi, chuẩn hóa tên"""
    __tablename__ = "cleaned_data"
    
    id = Column(Integer, primary_key=True, index=True)
    doc_date = Column(Date, nullable=False, index=True)
    group_code = Column(String(100), nullable=False, index=True)
    group_name = Column(String(500), nullable=False)
    branch_name = Column(String(255), nullable=False, index=True)
    customer_code = Column(String(50), nullable=False)
    unit = Column(String(20), nullable=False)
    quantity = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class ModelData(Base):
    """Dữ liệu cho mô hình huấn luyện - Chỉ giữ các trường cần thiết"""
    __tablename__ = "model_data"
    
    id = Column(Integer, primary_key=True, index=True)
    group_code = Column(String(100), nullable=False, index=True)
    doc_date = Column(Date, nullable=False, index=True)
    quantity = Column(Float, nullable=False)

class Model(Base):
    """Thông tin mô hình dự báo"""
    __tablename__ = "models"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    params = Column(Text, nullable=True)  # JSON string lưu hyperparameters
    model_type = Column(String(50), nullable=False)  # ARIMA, XGBoost, Prophet, etc.
    status = Column(String(20), default="active")  # active, inactive, deprecated
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    forecasts = relationship("Forecast", back_populates="model")
    forecast_runs = relationship("ForecastRun", back_populates="model")

class Forecast(Base):
    """Kết quả dự báo"""
    __tablename__ = "forecasts"
    
    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("models.id"), nullable=False, index=True)
    forecast_date = Column(Date, nullable=False)  # Ngày dự báo (ngày chạy model)
    target_date = Column(Date, nullable=False, index=True)  # Ngày được dự đoán
    branch_name = Column(String(255), nullable=True)  # Tên chi nhánh (optional)
    group_code = Column(String(100), nullable=False, index=True)  # Mã nhóm sản phẩm
    predicted_qty = Column(Float, nullable=False)  # Giá trị dự báo
    confidence_lower = Column(Float, nullable=True)  # Giới hạn dưới khoảng tin cậy
    confidence_upper = Column(Float, nullable=True)  # Giới hạn trên khoảng tin cậy
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    model = relationship("Model", back_populates="forecasts")

class ForecastRun(Base):
    """Lịch sử chạy mô hình"""
    __tablename__ = "forecast_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("models.id"), nullable=False, index=True)
    run_time = Column(DateTime, nullable=False, index=True)  # Ngày giờ chạy
    status = Column(String(20), nullable=False, index=True)  # success, failed, running
    notes = Column(Text, nullable=True)  # Ghi chú thêm
    execution_time = Column(Float, nullable=True)  # Thời gian thực thi (giây)
    records_processed = Column(Integer, nullable=True)  # Số bản ghi xử lý
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    model = relationship("Model", back_populates="forecast_runs")
    evaluation_metrics = relationship("EvaluationMetric", back_populates="forecast_run")

class EvaluationMetric(Base):
    """Metrics đánh giá mô hình"""
    __tablename__ = "evaluation_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    forecast_run_id = Column(Integer, ForeignKey("forecast_runs.id"), nullable=False, index=True)
    metric_name = Column(String(20), nullable=False, index=True)  # MAE, RMSE, MAPE, R2
    metric_value = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    forecast_run = relationship("ForecastRun", back_populates="evaluation_metrics")

class DataUpload(Base):
    """Lịch sử upload dữ liệu"""
    __tablename__ = "data_uploads"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=False)
    file_type = Column(String(10), nullable=False)  # csv, xlsx
    upload_date = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String(20), default="uploaded")  # uploaded, processing, completed, failed
    rows_count = Column(Integer, nullable=True)
    columns_count = Column(Integer, nullable=True)
    description = Column(Text, nullable=True)
    processing_time = Column(Float, nullable=True)  # Thời gian xử lý (giây)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

# =====================================================
# LEGACY MODELS (Để tương thích với code cũ)
# =====================================================

class UploadedData(Base):
    """Legacy model - Tương thích với code cũ"""
    __tablename__ = "uploaded_data"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=False)
    file_type = Column(String(10), nullable=False)
    upload_date = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String(20), default="uploaded")
    rows_count = Column(Integer, nullable=True)
    columns_count = Column(Integer, nullable=True)
    description = Column(Text, nullable=True)

class ForecastingModel(Base):
    """Legacy model - Tương thích với code cũ"""
    __tablename__ = "forecasting_models"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    model_type = Column(String(50), nullable=False)
    parameters = Column(Text, nullable=True)  # JSON string
    upload_id = Column(Integer, ForeignKey("uploaded_data.id"), nullable=False)
    created_date = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String(20), default="created")
    model_path = Column(String(500), nullable=True)
    training_time = Column(Float, nullable=True)
    description = Column(Text, nullable=True)
    
    # Relationships
    upload = relationship("UploadedData", backref="models")
    forecasts = relationship("LegacyForecast", back_populates="model")

class LegacyForecast(Base):
    """Legacy model - Tương thích với code cũ"""
    __tablename__ = "forecasts_legacy"
    
    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("forecasting_models.id"), nullable=False)
    forecast_date = Column(DateTime(timezone=True), server_default=func.now())
    periods = Column(Integer, nullable=False)
    forecast_data = Column(Text, nullable=False)  # JSON string
    confidence_intervals = Column(Text, nullable=True)  # JSON string
    status = Column(String(20), default="completed")
    
    # Relationships
    model = relationship("ForecastingModel", back_populates="forecasts")
    evaluation = relationship("LegacyEvaluationMetric", back_populates="forecast")

class LegacyEvaluationMetric(Base):
    """Legacy model - Tương thích với code cũ"""
    __tablename__ = "evaluation_metrics_legacy"
    
    id = Column(Integer, primary_key=True, index=True)
    forecast_id = Column(Integer, ForeignKey("forecasts_legacy.id"), nullable=False)
    metric_name = Column(String(20), nullable=False)
    metric_value = Column(Float, nullable=False)
    calculated_date = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    forecast = relationship("LegacyForecast", back_populates="evaluation")
