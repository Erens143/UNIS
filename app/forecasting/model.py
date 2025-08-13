"""
Forecasting models implementation
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime, timedelta
import time
from abc import ABC, abstractmethod

# Import ML libraries (with error handling for optional dependencies)
try:
    from statsmodels.tsa.arima.model import ARIMA
    from statsmodels.tsa.stattools import adfuller
    ARIMA_AVAILABLE = True
except ImportError:
    ARIMA_AVAILABLE = False

try:
    from prophet import Prophet
    PROPHET_AVAILABLE = True
except ImportError:
    PROPHET_AVAILABLE = False

try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout
    LSTM_AVAILABLE = True
except ImportError:
    LSTM_AVAILABLE = False

try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False

from app.common.logger import forecasting_logger
from app.common.exceptions import ModelNotFoundException, ModelTrainingException, PredictionException
from app.forecasting.schemas import ForecastPoint


class BaseForecastingModel(ABC):
    """Base class for all forecasting models"""
    
    def __init__(self, name: str, parameters: Dict[str, Any] = None):
        self.name = name
        self.parameters = parameters or {}
        self.model = None
        self.is_trained = False
        self.training_time = 0.0
        self.metadata = {}
    
    @abstractmethod
    def prepare_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Prepare data for the specific model"""
        pass
    
    @abstractmethod
    def train(self, data: pd.DataFrame) -> Dict[str, float]:
        """Train the model"""
        pass
    
    @abstractmethod
    def predict(self, periods: int, confidence_level: float = 0.95) -> List[ForecastPoint]:
        """Make predictions"""
        pass
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information"""
        return {
            "name": self.name,
            "is_trained": self.is_trained,
            "training_time": self.training_time,
            "parameters": self.parameters,
            "metadata": self.metadata
        }


class ARIMAModel(BaseForecastingModel):
    """ARIMA forecasting model"""
    
    def __init__(self, parameters: Dict[str, Any] = None):
        super().__init__("arima", parameters)
        if not ARIMA_AVAILABLE:
            raise ModelNotFoundException("ARIMA model requires statsmodels library")
        
        # Default ARIMA parameters
        self.order = parameters.get('order', (1, 1, 1))
        self.seasonal_order = parameters.get('seasonal_order', None)
    
    def prepare_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Prepare data for ARIMA"""
        # Ensure data is sorted by date
        data = data.sort_values('date').reset_index(drop=True)
        
        # Set date as index
        data = data.set_index('date')
        
        # Check for stationarity
        if not self._is_stationary(data['value']):
            forecasting_logger.info("Data is not stationary, applying differencing")
            data['value'] = data['value'].diff().dropna()
        
        return data
    
    def _is_stationary(self, series: pd.Series) -> bool:
        """Check if time series is stationary"""
        try:
            result = adfuller(series.dropna())
            return result[1] < 0.05  # p-value < 0.05 indicates stationarity
        except:
            return False
    
    def train(self, data: pd.DataFrame) -> Dict[str, float]:
        """Train ARIMA model"""
        start_time = time.time()
        
        try:
            # Prepare data
            prepared_data = self.prepare_data(data)
            
            # Fit ARIMA model
            if self.seasonal_order:
                self.model = ARIMA(prepared_data['value'], order=self.order, seasonal_order=self.seasonal_order)
            else:
                self.model = ARIMA(prepared_data['value'], order=self.order)
            
            self.model = self.model.fit()
            self.is_trained = True
            self.training_time = time.time() - start_time
            
            # Calculate metrics
            metrics = {
                'aic': float(self.model.aic),
                'bic': float(self.model.bic),
                'training_time': self.training_time
            }
            
            forecasting_logger.info(f"ARIMA model trained successfully. AIC: {metrics['aic']:.2f}")
            return metrics
            
        except Exception as e:
            forecasting_logger.error(f"ARIMA training failed: {str(e)}")
            raise ModelTrainingException(f"ARIMA training failed: {str(e)}")
    
    def predict(self, periods: int, confidence_level: float = 0.95) -> List[ForecastPoint]:
        """Make ARIMA predictions"""
        if not self.is_trained:
            raise PredictionException("Model must be trained before making predictions")
        
        try:
            # Get forecast
            forecast = self.model.forecast(steps=periods)
            conf_int = self.model.get_forecast(steps=periods).conf_int(alpha=1-confidence_level)
            
            # Generate future dates
            last_date = self.model.data.dates[-1] if hasattr(self.model.data, 'dates') else pd.Timestamp.now()
            future_dates = pd.date_range(start=last_date + timedelta(days=1), periods=periods, freq='D')
            
            forecast_points = []
            for i, (date, value) in enumerate(zip(future_dates, forecast)):
                forecast_points.append(ForecastPoint(
                    date=date,
                    value=float(value),
                    lower_bound=float(conf_int.iloc[i, 0]) if conf_int is not None else None,
                    upper_bound=float(conf_int.iloc[i, 1]) if conf_int is not None else None,
                    confidence=confidence_level
                ))
            
            return forecast_points
            
        except Exception as e:
            forecasting_logger.error(f"ARIMA prediction failed: {str(e)}")
            raise PredictionException(f"ARIMA prediction failed: {str(e)}")


class ProphetModel(BaseForecastingModel):
    """Prophet forecasting model"""
    
    def __init__(self, parameters: Dict[str, Any] = None):
        super().__init__("prophet", parameters)
        if not PROPHET_AVAILABLE:
            raise ModelNotFoundException("Prophet model requires prophet library")
        
        # Initialize Prophet with parameters
        self.prophet_params = parameters or {}
        self.model = Prophet(**self.prophet_params)
    
    def prepare_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Prepare data for Prophet"""
        # Prophet requires 'ds' (date) and 'y' (value) columns
        prepared_data = data.copy()
        prepared_data = prepared_data.rename(columns={'date': 'ds', 'value': 'y'})
        return prepared_data[['ds', 'y']]
    
    def train(self, data: pd.DataFrame) -> Dict[str, float]:
        """Train Prophet model"""
        start_time = time.time()
        
        try:
            # Prepare data
            prepared_data = self.prepare_data(data)
            
            # Fit Prophet model
            self.model.fit(prepared_data)
            self.is_trained = True
            self.training_time = time.time() - start_time
            
            # Calculate metrics (Prophet doesn't provide traditional metrics)
            metrics = {
                'training_time': self.training_time,
                'data_points': len(prepared_data)
            }
            
            forecasting_logger.info(f"Prophet model trained successfully")
            return metrics
            
        except Exception as e:
            forecasting_logger.error(f"Prophet training failed: {str(e)}")
            raise ModelTrainingException(f"Prophet training failed: {str(e)}")
    
    def predict(self, periods: int, confidence_level: float = 0.95) -> List[ForecastPoint]:
        """Make Prophet predictions"""
        if not self.is_trained:
            raise PredictionException("Model must be trained before making predictions")
        
        try:
            # Create future dataframe
            future = self.model.make_future_dataframe(periods=periods)
            
            # Make prediction
            forecast = self.model.predict(future)
            
            # Get the last 'periods' rows (future predictions)
            future_forecast = forecast.tail(periods)
            
            forecast_points = []
            for _, row in future_forecast.iterrows():
                forecast_points.append(ForecastPoint(
                    date=row['ds'],
                    value=float(row['yhat']),
                    lower_bound=float(row['yhat_lower']),
                    upper_bound=float(row['yhat_upper']),
                    confidence=confidence_level
                ))
            
            return forecast_points
            
        except Exception as e:
            forecasting_logger.error(f"Prophet prediction failed: {str(e)}")
            raise PredictionException(f"Prophet prediction failed: {str(e)}")


class LSTMModel(BaseForecastingModel):
    """LSTM forecasting model"""
    
    def __init__(self, parameters: Dict[str, Any] = None):
        super().__init__("lstm", parameters)
        if not LSTM_AVAILABLE:
            raise ModelNotFoundException("LSTM model requires tensorflow library")
        
        # Default LSTM parameters
        self.sequence_length = parameters.get('sequence_length', 60)
        self.units = parameters.get('units', 50)
        self.dropout = parameters.get('dropout', 0.2)
        self.epochs = parameters.get('epochs', 100)
        self.batch_size = parameters.get('batch_size', 32)
        
        self.scaler = None
        self.original_data = None
    
    def prepare_data(self, data: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare data for LSTM"""
        # Normalize data
        from sklearn.preprocessing import MinMaxScaler
        
        self.scaler = MinMaxScaler()
        scaled_data = self.scaler.fit_transform(data[['value']].values)
        
        # Create sequences
        X, y = [], []
        for i in range(self.sequence_length, len(scaled_data)):
            X.append(scaled_data[i-self.sequence_length:i, 0])
            y.append(scaled_data[i, 0])
        
        X = np.array(X)
        y = np.array(y)
        
        # Reshape for LSTM [samples, time steps, features]
        X = X.reshape((X.shape[0], X.shape[1], 1))
        
        return X, y
    
    def _build_model(self, input_shape: Tuple[int, int]) -> tf.keras.Model:
        """Build LSTM model architecture"""
        model = Sequential([
            LSTM(units=self.units, return_sequences=True, input_shape=input_shape),
            Dropout(self.dropout),
            LSTM(units=self.units, return_sequences=False),
            Dropout(self.dropout),
            Dense(1)
        ])
        
        model.compile(optimizer='adam', loss='mse')
        return model
    
    def train(self, data: pd.DataFrame) -> Dict[str, float]:
        """Train LSTM model"""
        start_time = time.time()
        
        try:
            # Prepare data
            X, y = self.prepare_data(data)
            self.original_data = data
            
            # Build and train model
            self.model = self._build_model((X.shape[1], X.shape[2]))
            
            # Train model
            history = self.model.fit(
                X, y,
                epochs=self.epochs,
                batch_size=self.batch_size,
                validation_split=0.2,
                verbose=0
            )
            
            self.is_trained = True
            self.training_time = time.time() - start_time
            
            # Calculate metrics
            train_loss = history.history['loss'][-1]
            val_loss = history.history['val_loss'][-1] if 'val_loss' in history.history else None
            
            metrics = {
                'train_loss': float(train_loss),
                'val_loss': float(val_loss) if val_loss else None,
                'training_time': self.training_time,
                'epochs': self.epochs
            }
            
            forecasting_logger.info(f"LSTM model trained successfully. Train loss: {train_loss:.4f}")
            return metrics
            
        except Exception as e:
            forecasting_logger.error(f"LSTM training failed: {str(e)}")
            raise ModelTrainingException(f"LSTM training failed: {str(e)}")
    
    def predict(self, periods: int, confidence_level: float = 0.95) -> List[ForecastPoint]:
        """Make LSTM predictions"""
        if not self.is_trained:
            raise PredictionException("Model must be trained before making predictions")
        
        try:
            # Get last sequence for prediction
            last_sequence = self.scaler.transform(self.original_data[['value']].tail(self.sequence_length).values)
            
            predictions = []
            current_sequence = last_sequence.copy()
            
            for _ in range(periods):
                # Reshape for prediction
                X_pred = current_sequence.reshape((1, self.sequence_length, 1))
                
                # Make prediction
                pred = self.model.predict(X_pred, verbose=0)
                
                # Inverse transform
                pred_value = self.scaler.inverse_transform(pred)[0, 0]
                predictions.append(pred_value)
                
                # Update sequence for next prediction
                current_sequence = np.append(current_sequence[1:], pred, axis=0)
            
            # Generate future dates
            last_date = self.original_data['date'].iloc[-1]
            future_dates = pd.date_range(start=last_date + timedelta(days=1), periods=periods, freq='D')
            
            forecast_points = []
            for date, value in zip(future_dates, predictions):
                forecast_points.append(ForecastPoint(
                    date=date,
                    value=float(value),
                    confidence=confidence_level
                ))
            
            return forecast_points
            
        except Exception as e:
            forecasting_logger.error(f"LSTM prediction failed: {str(e)}")
            raise PredictionException(f"LSTM prediction failed: {str(e)}")


class XGBoostModel(BaseForecastingModel):
    """XGBoost forecasting model"""
    
    def __init__(self, parameters: Dict[str, Any] = None):
        super().__init__("xgboost", parameters)
        if not XGBOOST_AVAILABLE:
            raise ModelNotFoundException("XGBoost model requires xgboost library")
        
        # Default XGBoost parameters
        self.xgb_params = parameters or {
            'n_estimators': 100,
            'max_depth': 6,
            'learning_rate': 0.1,
            'objective': 'reg:squarederror'
        }
        
        self.feature_columns = None
    
    def prepare_data(self, data: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """Prepare data for XGBoost"""
        # Create time-based features
        df = data.copy()
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month
        df['day'] = df['date'].dt.day
        df['day_of_week'] = df['date'].dt.dayofweek
        df['quarter'] = df['date'].dt.quarter
        
        # Create lag features
        for lag in [1, 7, 30]:
            df[f'lag_{lag}'] = df['value'].shift(lag)
        
        # Create rolling features
        for window in [7, 30]:
            df[f'rolling_mean_{window}'] = df['value'].rolling(window=window).mean()
            df[f'rolling_std_{window}'] = df['value'].rolling(window=window).std()
        
        # Drop NaN values
        df = df.dropna()
        
        # Select features
        feature_columns = [col for col in df.columns if col not in ['date', 'value']]
        self.feature_columns = feature_columns
        
        X = df[feature_columns]
        y = df['value']
        
        return X, y
    
    def train(self, data: pd.DataFrame) -> Dict[str, float]:
        """Train XGBoost model"""
        start_time = time.time()
        
        try:
            # Prepare data
            X, y = self.prepare_data(data)
            
            # Train XGBoost model
            self.model = xgb.XGBRegressor(**self.xgb_params)
            self.model.fit(X, y)
            
            self.is_trained = True
            self.training_time = time.time() - start_time
            
            # Calculate metrics
            y_pred = self.model.predict(X)
            mse = np.mean((y - y_pred) ** 2)
            mae = np.mean(np.abs(y - y_pred))
            
            metrics = {
                'mse': float(mse),
                'mae': float(mae),
                'rmse': float(np.sqrt(mse)),
                'training_time': self.training_time
            }
            
            forecasting_logger.info(f"XGBoost model trained successfully. RMSE: {metrics['rmse']:.4f}")
            return metrics
            
        except Exception as e:
            forecasting_logger.error(f"XGBoost training failed: {str(e)}")
            raise ModelTrainingException(f"XGBoost training failed: {str(e)}")
    
    def predict(self, periods: int, confidence_level: float = 0.95) -> List[ForecastPoint]:
        """Make XGBoost predictions"""
        if not self.is_trained:
            raise PredictionException("Model must be trained before making predictions")
        
        try:
            # Get last data for feature creation
            last_data = self.original_data.tail(30)  # Need at least 30 days for features
            
            predictions = []
            current_date = last_data['date'].iloc[-1]
            
            for _ in range(periods):
                # Create features for next date
                next_date = current_date + timedelta(days=1)
                
                # Create feature row
                feature_row = pd.DataFrame({
                    'year': [next_date.year],
                    'month': [next_date.month],
                    'day': [next_date.day],
                    'day_of_week': [next_date.weekday()],
                    'quarter': [next_date.quarter]
                })
                
                # Add lag features (use last known values)
                for lag in [1, 7, 30]:
                    if lag <= len(last_data):
                        feature_row[f'lag_{lag}'] = last_data['value'].iloc[-lag]
                    else:
                        feature_row[f'lag_{lag}'] = last_data['value'].mean()
                
                # Add rolling features
                for window in [7, 30]:
                    if len(last_data) >= window:
                        feature_row[f'rolling_mean_{window}'] = last_data['value'].tail(window).mean()
                        feature_row[f'rolling_std_{window}'] = last_data['value'].tail(window).std()
                    else:
                        feature_row[f'rolling_mean_{window}'] = last_data['value'].mean()
                        feature_row[f'rolling_std_{window}'] = last_data['value'].std()
                
                # Make prediction
                pred_value = self.model.predict(feature_row[self.feature_columns])[0]
                predictions.append(pred_value)
                
                # Update last_data for next iteration
                new_row = pd.DataFrame({
                    'date': [next_date],
                    'value': [pred_value]
                })
                last_data = pd.concat([last_data, new_row], ignore_index=True).tail(30)
                current_date = next_date
            
            # Generate future dates
            future_dates = pd.date_range(start=last_data['date'].iloc[-1] + timedelta(days=1), periods=periods, freq='D')
            
            forecast_points = []
            for date, value in zip(future_dates, predictions):
                forecast_points.append(ForecastPoint(
                    date=date,
                    value=float(value),
                    confidence=confidence_level
                ))
            
            return forecast_points
            
        except Exception as e:
            forecasting_logger.error(f"XGBoost prediction failed: {str(e)}")
            raise PredictionException(f"XGBoost prediction failed: {str(e)}")


class ModelFactory:
    """Factory class for creating forecasting models"""
    
    @staticmethod
    def create_model(model_name: str, parameters: Dict[str, Any] = None) -> BaseForecastingModel:
        """
        Create a forecasting model instance
        
        Args:
            model_name: Name of the model to create
            parameters: Model-specific parameters
            
        Returns:
            Model instance
            
        Raises:
            ModelNotFoundException: If model is not available or not found
        """
        model_name = model_name.lower()
        
        if model_name == 'arima':
            return ARIMAModel(parameters)
        elif model_name == 'prophet':
            return ProphetModel(parameters)
        elif model_name == 'lstm':
            return LSTMModel(parameters)
        elif model_name == 'xgboost':
            return XGBoostModel(parameters)
        else:
            raise ModelNotFoundException(f"Unknown model: {model_name}")
    
    @staticmethod
    def get_available_models() -> Dict[str, Dict[str, Any]]:
        """Get information about available models"""
        models = {
            'arima': {
                'display_name': 'ARIMA',
                'description': 'Autoregressive Integrated Moving Average model for time series forecasting',
                'available': ARIMA_AVAILABLE,
                'requirements': ['statsmodels']
            },
            'prophet': {
                'display_name': 'Prophet',
                'description': 'Facebook Prophet model for time series forecasting with seasonality',
                'available': PROPHET_AVAILABLE,
                'requirements': ['prophet']
            },
            'lstm': {
                'display_name': 'LSTM',
                'description': 'Long Short-Term Memory neural network for time series forecasting',
                'available': LSTM_AVAILABLE,
                'requirements': ['tensorflow']
            },
            'xgboost': {
                'display_name': 'XGBoost',
                'description': 'Extreme Gradient Boosting for time series forecasting with feature engineering',
                'available': XGBOOST_AVAILABLE,
                'requirements': ['xgboost']
            }
        }
        
        return models
