"""
Data processing routes
"""
from fastapi import APIRouter, HTTPException, Depends
from app.data.schemas import (
    DataValidationRequest, DataValidationResponse,
    DataCleaningRequest, DataCleaningResponse,
    DataTransformRequest, DataTransformResponse
)
from app.data.service import DataService
from app.auth.routes import get_current_user
from app.common.logger import data_logger
from app.common.exceptions import ValidationException, InvalidDataException

router = APIRouter(prefix="/data", tags=["Data Processing"])


@router.post("/validate", response_model=DataValidationResponse)
async def validate_data(
    request: DataValidationRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Validate input data for forecasting
    
    Args:
        request: Data validation request
        current_user: Current authenticated user
        
    Returns:
        Data validation response with details
        
    Raises:
        HTTPException: If validation fails
    """
    try:
        data_logger.info(f"Data validation request from user: {current_user.username}")
        
        response = DataService.validate_data(
            data=request.data,
            min_points=request.min_data_points,
            max_points=request.max_data_points
        )
        
        data_logger.info(f"Data validation completed. Valid: {response.is_valid}")
        return response
    
    except ValidationException as e:
        data_logger.warning(f"Data validation failed: {e.message}")
        raise HTTPException(status_code=400, detail=e.message)
    
    except Exception as e:
        data_logger.error(f"Unexpected error during data validation: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/clean", response_model=DataCleaningResponse)
async def clean_data(
    request: DataCleaningRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Clean and preprocess data
    
    Args:
        request: Data cleaning request
        current_user: Current authenticated user
        
    Returns:
        Data cleaning response with cleaned data
        
    Raises:
        HTTPException: If cleaning fails
    """
    try:
        data_logger.info(f"Data cleaning request from user: {current_user.username}")
        
        response = DataService.clean_data(
            data=request.data,
            remove_outliers=request.remove_outliers,
            fill_missing=request.fill_missing,
            smoothing=request.smoothing,
            smoothing_window=request.smoothing_window
        )
        
        data_logger.info(f"Data cleaning completed. Original: {response.original_count}, Cleaned: {response.cleaned_count}")
        return response
    
    except InvalidDataException as e:
        data_logger.warning(f"Data cleaning failed: {e.message}")
        raise HTTPException(status_code=400, detail=e.message)
    
    except Exception as e:
        data_logger.error(f"Unexpected error during data cleaning: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/transform", response_model=DataTransformResponse)
async def transform_data(
    request: DataTransformRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Transform data using various methods
    
    Args:
        request: Data transformation request
        current_user: Current authenticated user
        
    Returns:
        Data transformation response with transformed data
        
    Raises:
        HTTPException: If transformation fails
    """
    try:
        data_logger.info(f"Data transformation request from user: {current_user.username}")
        
        response = DataService.transform_data(
            data=request.data,
            transformation_type=request.transformation_type,
            parameters=request.parameters
        )
        
        data_logger.info(f"Data transformation completed using {request.transformation_type}")
        return response
    
    except InvalidDataException as e:
        data_logger.warning(f"Data transformation failed: {e.message}")
        raise HTTPException(status_code=400, detail=e.message)
    
    except Exception as e:
        data_logger.error(f"Unexpected error during data transformation: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/statistics")
async def get_data_statistics(
    data: list,
    current_user: dict = Depends(get_current_user)
):
    """
    Get basic statistics for data
    
    Args:
        data: List of data points
        current_user: Current authenticated user
        
    Returns:
        Data statistics
        
    Raises:
        HTTPException: If analysis fails
    """
    try:
        data_logger.info(f"Data statistics request from user: {current_user.username}")
        
        # Convert to DataFrame for analysis
        import pandas as pd
        df = pd.DataFrame([{
            'date': point['date'],
            'value': point['value']
        } for point in data])
        
        stats = {
            'count': len(df),
            'mean': float(df['value'].mean()),
            'std': float(df['value'].std()),
            'min': float(df['value'].min()),
            'max': float(df['value'].max()),
            'median': float(df['value'].median()),
            'date_range': {
                'start': df['date'].min().isoformat(),
                'end': df['date'].max().isoformat()
            }
        }
        
        data_logger.info(f"Data statistics calculated for {len(df)} data points")
        return stats
    
    except Exception as e:
        data_logger.error(f"Error calculating data statistics: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
