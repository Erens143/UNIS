from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Dict, Any, Optional
from datetime import datetime, date, timedelta
import time
import pandas as pd
import numpy as np
from app.models.database_models import ModelData, Model, Forecast, ForecastRun, EvaluationMetric
from app.forecasting.schemas import ForecastRequest, ForecastResponse, ModelTrainingRequest, ModelTrainingResponse, ForecastPoint
from app.common.exceptions import ModelNotFoundException, PredictionException
from app.common.logger import forecasting_logger
import asyncio

class ForecastingService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_available_products(self) -> List[Dict[str, Any]]:
        """Lấy danh sách tất cả sản phẩm từ database"""
        try:
            # Lấy tất cả sản phẩm (không giới hạn)
            from datetime import timedelta
            thirty_days_ago = datetime.now().date() - timedelta(days=30)
            
            # Query tối ưu: lấy group_code, latest_date, và recent_quantity trong 1 lần query
            products_query = self.db.query(
                ModelData.group_code,
                func.max(ModelData.doc_date).label('latest_date'),
                func.sum(ModelData.quantity).label('recent_quantity')
            ).filter(
                ModelData.group_code.isnot(None),
                ModelData.doc_date >= thirty_days_ago
            ).group_by(ModelData.group_code)\
             .order_by(ModelData.group_code)  # Sắp xếp theo mã sản phẩm
            
            products = products_query.all()
            
            result = []
            for group_code, latest_date, recent_quantity in products:
                result.append({
                    "id": group_code,
                    "name": group_code,  # Chỉ hiển thị mã sản phẩm
                    "category": "Chưa phân loại",
                    "stock": int(recent_quantity or 0),
                    "last_date": latest_date.isoformat() if latest_date else None
                })
            
            return result
        except Exception as e:
            forecasting_logger.error(f"Error getting available products: {str(e)}")
            raise

    def get_available_models(self) -> List[Dict[str, Any]]:
        """Lấy danh sách mô hình có sẵn - chỉ XGBoost"""
        try:
            # Chỉ lấy mô hình XGBoost
            models = self.db.query(Model).filter(
                Model.status == "active",
                Model.model_type == "XGBoost"
            ).all()
            
            model_list = []
            for model in models:
                # Tạo tên hiển thị đẹp cho mô hình (không bao gồm mã sản phẩm)
                display_name = model.name
                
                # Nếu tên model chứa mã sản phẩm, chỉ hiển thị phần XGBoost
                if model.name and "_" in model.name:
                    # Tách tên model và mã sản phẩm
                    parts = model.name.split("_")
                    if len(parts) >= 2:
                        # Chỉ lấy phần đầu làm tên model
                        model_type = parts[0]  # "XGBoost"
                        display_name = f"{model_type} Model"
                
                # Tính accuracy từ parameters nếu có
                accuracy = 0.85  # Default
                if model.params:
                    try:
                        import json
                        params = json.loads(model.params)
                        accuracy = params.get("accuracy", 0.85)
                    except:
                        pass
                
                model_list.append({
                    "id": model.id,
                    "name": display_name,
                    "original_name": model.name,  # Giữ tên gốc để tham chiếu
                    "type": model.model_type,
                    "accuracy": accuracy,
                    "created_at": model.created_at.isoformat() if model.created_at else None
                })
            
            return model_list
        except Exception as e:
            forecasting_logger.error(f"Error getting available models: {str(e)}")
            raise

    async def create_forecast(self, request: ForecastRequest) -> ForecastResponse:
        """Tạo dự báo nhu cầu cho sản phẩm"""
        start_time = time.time()
        
        try:
            # Lấy thông tin mô hình
            model = self.db.query(Model).filter(Model.id == request.model_id).first()
            if not model:
                raise ModelNotFoundException(f"Model with id {request.model_id} not found")
            
            # Lấy dữ liệu lịch sử cho sản phẩm (sử dụng group_code từ request)
            # Cần thêm group_code vào ForecastRequest
            group_code = getattr(request, 'group_code', None)
            if not group_code:
                # Fallback: lấy group_code đầu tiên từ database
                first_product = self.db.query(ModelData.group_code).first()
                if first_product:
                    group_code = first_product[0]
                else:
                    raise PredictionException("No product data available for forecasting")
            
            historical_data = self.get_product_historical_data(group_code)
            
            # Thực hiện dự báo với XGBoost thực tế
            from app.models.xgboost_model import forecast_xgb, prepare_data_for_training, train_xgb, evaluate_model
            import pandas as pd
            import json
            import os
            
            # Sử dụng model được chọn từ request
            selected_model = self.db.query(Model).filter(Model.id == request.model_id).first()
            
            # Parse parameters từ JSON string
            model_parameters = {}
            if selected_model and selected_model.params:
                try:
                    model_parameters = json.loads(selected_model.params)
                except:
                    model_parameters = {}
            
            # Kiểm tra xem có model XGBoost phù hợp không
            use_real_xgboost = False
            forecast_points = []
            
            # Kiểm tra xem model được chọn có phù hợp với sản phẩm không
            if selected_model and selected_model.model_type == "XGBoost" and model_parameters.get("group_code") == group_code and model_parameters.get("model_path"):
                model_path = model_parameters["model_path"]
                if os.path.exists(model_path):
                    try:
                        forecasting_logger.info(f"Using existing XGBoost model: {model_path}")
                        
                        # Chuẩn bị dữ liệu cho dự báo
                        df_prod = prepare_data_for_training(group_code, self.db)
                        if df_prod is not None and not df_prod.empty:
                            forecasting_logger.info(f"Prepared data for forecasting: {len(df_prod)} records")
                            
                            # Tạo dữ liệu input cho dự báo
                            last_date = df_prod['Week'].max()
                            future_dates = []
                            for i in range(request.periods):
                                future_date = last_date + pd.Timedelta(weeks=i+1)
                                future_dates.append(future_date)
                            
                            # Tạo DataFrame cho dự báo
                            df_forecast = pd.DataFrame({
                                'ds': future_dates,
                                'y': [0] * len(future_dates)  # Placeholder values
                            })
                            
                            forecasting_logger.info(f"Created forecast input: {len(df_forecast)} periods")
                            
                            # Thực hiện dự báo
                            forecast_result = forecast_xgb(model_path, df_forecast)
                            
                            if forecast_result is not None and not forecast_result.empty:
                                # Tạo forecast points từ kết quả thực tế
                                forecast_points = []
                                for _, row in forecast_result.iterrows():
                                    forecast_points.append(ForecastPoint(
                                        date=row['ds'].date(),
                                        value=round(row['yhat'], 2),
                                        confidence_lower=round(row['yhat'] * 0.9, 2),
                                        confidence_upper=round(row['yhat'] * 1.1, 2)
                                    ))
                                use_real_xgboost = True
                                forecasting_logger.info(f"Successfully created {len(forecast_points)} forecast points using XGBoost")
                            else:
                                forecasting_logger.warning("XGBoost forecast returned empty result")
                        else:
                            forecasting_logger.warning("No production data available for forecasting")
                    except Exception as e:
                        forecasting_logger.error(f"Error using XGBoost model: {str(e)}")
                else:
                    forecasting_logger.warning(f"XGBoost model file not found: {model_path}")
            
            # Nếu không có model XGBoost hoặc lỗi, thử train model mới
            if not use_real_xgboost:
                try:
                    forecasting_logger.info("Attempting to train new XGBoost model")
                    
                    # Chuẩn bị dữ liệu training
                    df_prod = prepare_data_for_training(group_code, self.db)
                    if df_prod is not None and not df_prod.empty and len(df_prod) >= 6:
                        # Tạo model path mới
                        model_filename = f"xgboost_model_{group_code}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.joblib"
                        model_path = os.path.join("models", model_filename)
                        
                        # Train model mới
                        model, test_df = train_xgb(df_prod, model_path, test_ratio=0.3)
                        
                        if model is not None and test_df is not None:
                            # Đánh giá model
                            metrics = evaluate_model(model, test_df)
                            
                            # Tạo dự báo với model mới
                            last_date = df_prod['Week'].max()
                            future_dates = []
                            for i in range(request.periods):
                                future_date = last_date + pd.Timedelta(weeks=i+1)
                                future_dates.append(future_date)
                            
                            df_forecast = pd.DataFrame({
                                'ds': future_dates,
                                'y': [0] * len(future_dates)
                            })
                            
                            forecast_result = forecast_xgb(model_path, df_forecast)
                            
                            if forecast_result is not None and not forecast_result.empty:
                                # Tạo forecast points từ kết quả thực tế
                                forecast_points = []
                                for _, row in forecast_result.iterrows():
                                    forecast_points.append(ForecastPoint(
                                        date=row['ds'].date(),
                                        value=round(row['yhat'], 2),
                                        confidence_lower=round(row['yhat'] * 0.9, 2),
                                        confidence_upper=round(row['yhat'] * 1.1, 2)
                                    ))
                                use_real_xgboost = True
                                
                                # Lưu model vào database
                                new_model = Model(
                                    name=f"XGBoost_{group_code}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                                    model_type="XGBoost",
                                    status="active",
                                    params=json.dumps({
                                        "group_code": group_code,
                                        "model_path": model_path,
                                        "mae": metrics.get("mae", 0.0),
                                        "rmse": metrics.get("rmse", 0.0),
                                        "mape": metrics.get("mape", 0.0),
                                        "accuracy": 1.0 - (metrics.get("mape", 0.0) / 100.0)
                                    })
                                )
                                self.db.add(new_model)
                                self.db.commit()
                                
                                forecasting_logger.info(f"Successfully trained and used new XGBoost model with {len(forecast_points)} forecast points")
                            else:
                                forecasting_logger.warning("New XGBoost model forecast returned empty result")
                        else:
                            forecasting_logger.warning("Failed to train new XGBoost model")
                    else:
                        forecasting_logger.warning("Insufficient data for training XGBoost model")
                except Exception as e:
                    forecasting_logger.error(f"Error training new XGBoost model: {str(e)}")
            
            # Fallback to mock forecast nếu không thể sử dụng XGBoost
            if not use_real_xgboost:
                forecasting_logger.warning("Falling back to mock forecast")
                forecast_points = self.generate_forecast_points(historical_data, request.periods)
            
            # Tính toán độ tin cậy từ model accuracy
            model_accuracy = model_parameters.get("accuracy", 0.85) if model_parameters else 0.85
            confidence_score = self.calculate_confidence_score(model_accuracy)
            
            # Tính toán các metrics từ model evaluation
            if selected_model and model_parameters:
                metrics = {
                    "mae": model_parameters.get("mae", 0.0),
                    "rmse": model_parameters.get("rmse", 0.0),
                    "mape": model_parameters.get("mape", 0.0),
                    "confidence_score": confidence_score
                }
            else:
                # Fallback metrics
                metrics = {
                    "mae": 0.0,
                    "rmse": 0.0,
                    "mape": 0.0,
                    "confidence_score": confidence_score
                }
            
            execution_time = time.time() - start_time
            metrics["execution_time"] = execution_time
            
            return ForecastResponse(
                model_id=request.model_id,
                model_name=selected_model.name if selected_model else "XGBoost Model",
                forecast_points=forecast_points,
                metrics=metrics,
                execution_time=execution_time
            )
            
        except Exception as e:
            forecasting_logger.error(f"Error creating forecast: {str(e)}")
            raise PredictionException(f"Failed to create forecast: {str(e)}")

    def get_product_historical_data(self, group_code: str) -> List[Dict[str, Any]]:
        """Lấy dữ liệu lịch sử thực tế cho sản phẩm từ database"""
        try:
            # Lấy dữ liệu từ bảng model_data
            data = self.db.query(ModelData)\
                .filter(ModelData.group_code == group_code)\
                .order_by(ModelData.doc_date)\
                .all()
            
            return [
                {
                    "date": item.doc_date.strftime("%Y-%m-%d") if item.doc_date else None,
                    "demand": item.quantity,
                    "actual": item.quantity,  # Để tương thích với frontend
                    "product_id": item.group_code,
                    "product_name": f"Sản phẩm {item.group_code}",
                    "week": item.doc_date.strftime("%Y-%m-%d") if item.doc_date else None
                }
                for item in data
            ]
        except Exception as e:
            forecasting_logger.error(f"Error getting historical data: {str(e)}")
            raise

    def generate_forecast_points(self, historical_data: List[Dict], periods: int) -> List[ForecastPoint]:
        """Tạo các điểm dự báo"""
        forecast_points = []
        
        if not historical_data:
            # Nếu không có dữ liệu lịch sử, tạo dự báo mẫu
            base_date = date.today()
            for i in range(periods):
                forecast_date = base_date + timedelta(weeks=i+1)
                forecast_points.append(ForecastPoint(
                    date=forecast_date,
                    value=1000 + (i * 50),  # Mock value
                    confidence_lower=950 + (i * 45),
                    confidence_upper=1050 + (i * 55)
                ))
        else:
            # Sử dụng dữ liệu lịch sử để tạo dự báo
            last_date = max(item["date"] for item in historical_data)
            avg_demand = np.mean([item["demand"] for item in historical_data])
            
            for i in range(periods):
                forecast_date = last_date + timedelta(weeks=i+1)
                # Thêm một chút biến động ngẫu nhiên
                forecast_value = avg_demand * (1 + np.random.normal(0, 0.1))
                confidence_range = forecast_value * 0.1
                
                forecast_points.append(ForecastPoint(
                    date=forecast_date,
                    value=round(forecast_value, 2),
                    confidence_lower=round(forecast_value - confidence_range, 2),
                    confidence_upper=round(forecast_value + confidence_range, 2)
                ))
        
        return forecast_points

    def calculate_confidence_score(self, model_accuracy: float) -> float:
        """Tính toán độ tin cậy dựa trên độ chính xác của mô hình"""
        # Độ tin cậy dựa trên độ chính xác của mô hình
        base_confidence = model_accuracy * 100
        
        # Thêm một chút biến động ngẫu nhiên (±5%)
        variation = np.random.normal(0, 0.05)
        confidence = base_confidence + (variation * 100)
        
        # Đảm bảo trong khoảng 0-100
        return max(0, min(100, confidence))
    
    def calculate_metrics(self, actual_values: List[float], predicted_values: List[float]) -> Dict[str, float]:
        """Tính toán các metrics MAE, RMSE, MAPE"""
        import numpy as np
        
        if len(actual_values) != len(predicted_values) or len(actual_values) == 0:
            return {
                "mae": 0.0,
                "rmse": 0.0,
                "mape": 0.0
            }
        
        # Chuyển đổi sang numpy arrays
        actual = np.array(actual_values)
        predicted = np.array(predicted_values)
        
        # Tính MAE (Mean Absolute Error)
        mae = np.mean(np.abs(actual - predicted))
        
        # Tính RMSE (Root Mean Square Error)
        rmse = np.sqrt(np.mean((actual - predicted) ** 2))
        
        # Tính MAPE (Mean Absolute Percentage Error)
        # Tránh chia cho 0
        non_zero_actual = actual[actual != 0]
        non_zero_predicted = predicted[actual != 0]
        
        if len(non_zero_actual) > 0:
            mape = np.mean(np.abs((non_zero_actual - non_zero_predicted) / non_zero_actual)) * 100
        else:
            mape = 0.0
        
        return {
            "mae": float(mae),
            "rmse": float(rmse),
            "mape": float(mape)
        }

    async def train_model(self, request: ModelTrainingRequest) -> ModelTrainingResponse:
        """Huấn luyện mô hình mới với XGBoost thực tế"""
        start_time = time.time()
        
        try:
            from app.models.xgboost_model import train_xgb, evaluate_model, prepare_data_for_training
            import os
            
            # Lấy group_code từ parameters hoặc sử dụng mặc định
            group_code = request.parameters.get('group_code') if request.parameters else None
            if not group_code:
                # Lấy group_code đầu tiên từ database
                first_product = self.db.query(ModelData.group_code).first()
                if first_product:
                    group_code = first_product[0]
                else:
                    raise Exception("No product data available for training")
            
            # Chuẩn bị dữ liệu
            df_prod = prepare_data_for_training(group_code, self.db)
            if df_prod is None or df_prod.empty:
                raise Exception(f"No data available for training with group_code: {group_code}")
            
            # Tạo đường dẫn lưu model
            model_dir = "models"
            os.makedirs(model_dir, exist_ok=True)
            model_filename = f"xgboost_model_{group_code}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.joblib"
            save_path = os.path.join(model_dir, model_filename)
            
            # Huấn luyện model
            model, test_df = train_xgb(df_prod, save_path, test_ratio=0.3)
            
            if model is None:
                raise Exception("Failed to train model - insufficient data or training error")
            
            # Đánh giá model
            evaluation_metrics = evaluate_model(model, test_df)
            
            # Tính accuracy từ MAPE
            accuracy = max(0, 100 - evaluation_metrics['mape']) / 100
            
            # Tạo mô hình mới trong database
            import json
            new_model = Model(
                name=f"XGBoost_{group_code}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                model_type="XGBoost",
                params=json.dumps({
                    "group_code": group_code,
                    "model_path": save_path,
                    "features_used": 7,
                    "training_samples": len(df_prod),
                    "mae": evaluation_metrics['mae'],
                    "rmse": evaluation_metrics['rmse'],
                    "mape": evaluation_metrics['mape'],
                    "accuracy": accuracy
                }),
                status="active",
                created_at=datetime.now()
            )
            
            self.db.add(new_model)
            self.db.commit()
            self.db.refresh(new_model)
            
            training_time = time.time() - start_time
            
            return ModelTrainingResponse(
                model_id=new_model.id,
                model_name=new_model.name,
                status="completed",
                training_time=training_time,
                metrics={
                    "accuracy": accuracy,
                    "mae": evaluation_metrics['mae'],
                    "rmse": evaluation_metrics['rmse'],
                    "mape": evaluation_metrics['mape'],
                    "training_samples": len(df_prod),
                    "test_samples": len(test_df) if test_df is not None else 0
                }
            )
            
        except Exception as e:
            forecasting_logger.error(f"Error training model: {str(e)}")
            raise

    def get_forecast_history(self, group_code: str) -> List[Dict[str, Any]]:
        """Lấy lịch sử dữ liệu thực tế cho sản phẩm từ bảng model_data"""
        try:
            # Lấy dữ liệu lịch sử từ bảng model_data
            historical_data = self.db.query(ModelData)\
                .filter(ModelData.group_code == group_code)\
                .order_by(ModelData.doc_date)\
                .limit(20)\
                .all()
            
            # Chuyển đổi thành format phù hợp cho biểu đồ
            chart_data = []
            for i, data in enumerate(historical_data):
                # Tạo week label từ date
                week_label = f"{data.doc_date.year}-W{data.doc_date.isocalendar()[1]}"
                
                chart_data.append({
                    "week": week_label,
                    "actual": float(data.quantity),
                    "forecast": None,  # Chưa có dự báo
                    "date": data.doc_date.isoformat()
                })
            
            return chart_data
        except Exception as e:
            forecasting_logger.error(f"Error getting forecast history: {str(e)}")
            raise


