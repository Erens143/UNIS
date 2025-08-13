"""
Data processing schemas
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, validator
import pandas as pd


class DataPoint(BaseModel):
    """Single data point schema"""
    date: datetime
    value: float
    category: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class DataValidationRequest(BaseModel):
    """Data validation request schema"""
    data: List[DataPoint]
    required_fields: Optional[List[str]] = Field(default=["date", "value"])
    min_data_points: Optional[int] = Field(default=30, ge=1)
    max_data_points: Optional[int] = Field(default=10000, ge=1)
    
    @validator('data')
    def validate_data_length(cls, v):
        if len(v) < 30:
            raise ValueError("Data must contain at least 30 data points")
        if len(v) > 10000:
            raise ValueError("Data cannot exceed 10,000 data points")
        return v


class DataValidationResponse(BaseModel):
    """Data validation response schema"""
    is_valid: bool
    data_points_count: int
    date_range: Dict[str, datetime]
    value_stats: Dict[str, float]
    issues: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)


class DataCleaningRequest(BaseModel):
    """Data cleaning request schema"""
    data: List[DataPoint]
    remove_outliers: Optional[bool] = Field(default=True)
    fill_missing: Optional[bool] = Field(default=True)
    smoothing: Optional[bool] = Field(default=False)
    smoothing_window: Optional[int] = Field(default=7, ge=1)


class DataCleaningResponse(BaseModel):
    """Data cleaning response schema"""
    original_count: int
    cleaned_count: int
    removed_outliers: int
    filled_missing: int
    smoothed: bool
    data: List[DataPoint]


class DataTransformRequest(BaseModel):
    """Data transformation request schema"""
    data: List[DataPoint]
    transformation_type: str = Field(..., regex="^(log|sqrt|diff|normalize|standardize)$")
    parameters: Optional[Dict[str, Any]] = None


class DataTransformResponse(BaseModel):
    """Data transformation response schema"""
    transformation_type: str
    parameters: Dict[str, Any]
    data: List[DataPoint]
    original_stats: Dict[str, float]
    transformed_stats: Dict[str, float]
