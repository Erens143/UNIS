class ForecastingException(Exception):
    """Base exception for forecasting errors"""
    pass

class ModelNotFoundException(ForecastingException):
    """Raised when a model is not found"""
    pass

class ModelTrainingException(ForecastingException):
    """Raised when model training fails"""
    pass

class PredictionException(ForecastingException):
    """Raised when prediction fails"""
    pass

class DataValidationException(ForecastingException):
    """Raised when data validation fails"""
    pass

class ConfigurationException(ForecastingException):
    """Raised when configuration is invalid"""
    pass
