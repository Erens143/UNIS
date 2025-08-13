"""
Forecasting routes
"""
from fastapi import APIRouter, HTTPException, Depends, Path
from typing import List
from app.forecasting.schemas import (
    ForecastRequest, ForecastResponse,
    ModelsResponse, ModelTrainingRequest, ModelTrainingResponse,
    ForecastComparisonRequest, ForecastComparisonResponse
)
from app.forecasting.service import ForecastingService
from app.auth.routes import get_current_user
from app.common.logger import forecasting_logger
from app.common.exceptions import (
    ModelNotFoundException, ModelTrainingException, 
    PredictionException, ValidationException
)

router = APIRouter(prefix="/forecast", tags=["Forecasting"])

# Initialize service
forecasting_service = ForecastingService()


@router.post("/{model_name}", response_model=ForecastResponse)
async def create_forecast(
    model_name: str = Path(..., description="Name of the forecasting model"),
    request: ForecastRequest = None,
    current_user: dict = Depends(get_current_user)
):
    """
    Create forecast using specified model
    
    Args:
        model_name: Name of the forecasting model
        request: Forecast request with data and parameters
        current_user: Current authenticated user
        
    Returns:
        Forecast response with predictions
        
    Raises:
        HTTPException: If forecast creation fails
    """
    try:
        forecasting_logger.info(f"Forecast request from user {current_user.username} using {model_name}")
        
        # Set model name from path parameter
        request.model_name = model_name
        
        response = forecasting_service.create_forecast(request)
        
        forecasting_logger.info(f"Forecast completed successfully for user {current_user.username}")
        return response
    
    except ModelNotFoundException as e:
        forecasting_logger.warning(f"Model not found: {e.message}")
        raise HTTPException(status_code=404, detail=e.message)
    
    except ValidationException as e:
        forecasting_logger.warning(f"Validation error: {e.message}")
        raise HTTPException(status_code=400, detail=e.message)
    
    except ModelTrainingException as e:
        forecasting_logger.error(f"Model training failed: {e.message}")
        raise HTTPException(status_code=500, detail=f"Model training failed: {e.message}")
    
    except PredictionException as e:
        forecasting_logger.error(f"Prediction failed: {e.message}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {e.message}")
    
    except Exception as e:
        forecasting_logger.error(f"Unexpected error during forecasting: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/models", response_model=ModelsResponse)
async def get_available_models(
    current_user: dict = Depends(get_current_user)
):
    """
    Get list of available forecasting models
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        List of available models with their information
    """
    try:
        forecasting_logger.info(f"Available models request from user {current_user.username}")
        
        response = forecasting_service.get_available_models()
        
        forecasting_logger.info(f"Retrieved {response.total_count} available models")
        return response
    
    except Exception as e:
        forecasting_logger.error(f"Error retrieving available models: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/train", response_model=ModelTrainingResponse)
async def train_model(
    request: ModelTrainingRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Train a specific forecasting model
    
    Args:
        request: Model training request
        current_user: Current authenticated user
        
    Returns:
        Training response with results
        
    Raises:
        HTTPException: If training fails
    """
    try:
        forecasting_logger.info(f"Model training request from user {current_user.username} for {request.model_name}")
        
        response = forecasting_service.train_model(request)
        
        if response.training_successful:
            forecasting_logger.info(f"Model training completed successfully for user {current_user.username}")
        else:
            forecasting_logger.warning(f"Model training failed for user {current_user.username}: {response.message}")
        
        return response
    
    except ModelNotFoundException as e:
        forecasting_logger.warning(f"Model not found: {e.message}")
        raise HTTPException(status_code=404, detail=e.message)
    
    except Exception as e:
        forecasting_logger.error(f"Unexpected error during model training: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/compare", response_model=ForecastComparisonResponse)
async def compare_models(
    request: ForecastComparisonRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Compare multiple forecasting models on the same dataset
    
    Args:
        request: Model comparison request
        current_user: Current authenticated user
        
    Returns:
        Comparison response with results from all models
        
    Raises:
        HTTPException: If comparison fails
    """
    try:
        forecasting_logger.info(f"Model comparison request from user {current_user.username} for models: {request.models}")
        
        response = forecasting_service.compare_models(request)
        
        forecasting_logger.info(f"Model comparison completed successfully. Best model: {response.best_model}")
        return response
    
    except Exception as e:
        forecasting_logger.error(f"Unexpected error during model comparison: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/models/{model_name}/performance")
async def get_model_performance(
    model_name: str = Path(..., description="Name of the forecasting model"),
    current_user: dict = Depends(get_current_user)
):
    """
    Get performance metrics for a specific model
    
    Args:
        model_name: Name of the forecasting model
        current_user: Current authenticated user
        
    Returns:
        Model performance metrics
        
    Raises:
        HTTPException: If model is not found
    """
    try:
        forecasting_logger.info(f"Performance request for model {model_name} from user {current_user.username}")
        
        performance = forecasting_service.get_model_performance(model_name)
        
        return performance
    
    except ModelNotFoundException as e:
        forecasting_logger.warning(f"Model not found: {e.message}")
        raise HTTPException(status_code=404, detail=e.message)
    
    except Exception as e:
        forecasting_logger.error(f"Error retrieving model performance: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/models/{model_name}/validate-parameters")
async def validate_model_parameters(
    model_name: str = Path(..., description="Name of the forecasting model"),
    parameters: dict = None,
    current_user: dict = Depends(get_current_user)
):
    """
    Validate parameters for a specific model
    
    Args:
        model_name: Name of the forecasting model
        parameters: Model parameters to validate
        current_user: Current authenticated user
        
    Returns:
        Parameter validation result
        
    Raises:
        HTTPException: If model is not found
    """
    try:
        forecasting_logger.info(f"Parameter validation request for model {model_name} from user {current_user.username}")
        
        validation_result = forecasting_service.validate_model_parameters(model_name, parameters or {})
        
        return validation_result
    
    except ModelNotFoundException as e:
        forecasting_logger.warning(f"Model not found: {e.message}")
        raise HTTPException(status_code=404, detail=e.message)
    
    except Exception as e:
        forecasting_logger.error(f"Error validating model parameters: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/health")
async def health_check():
    """
    Health check endpoint for forecasting service
    
    Returns:
        Health status
    """
    try:
        # Check if models are available
        models_response = forecasting_service.get_available_models()
        available_count = sum(1 for model in models_response.models if model.enabled)
        
        return {
            "status": "healthy",
            "available_models": available_count,
            "total_models": models_response.total_count,
            "service": "forecasting"
        }
    
    except Exception as e:
        forecasting_logger.error(f"Health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "service": "forecasting"
        }
