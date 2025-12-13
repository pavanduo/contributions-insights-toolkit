"""Pydantic models for analysis requests - Type-safe input validation."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, validator


class AnalysisRequest(BaseModel):
    """Type-safe PR analysis request."""
    
    username: str = Field(..., min_length=1, max_length=39)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    
    @validator('username')
    def validate_username(cls, v) -> str:
        """Validate GitHub username format."""
        if not v.replace('-', '').replace('_', '').isalnum():
            raise ValueError(f"Invalid username format: {v}")
        return v
    
    @validator('end_date')
    def validate_date_range(cls, v, values) -> dict:
        """Ensure end_date is after start_date."""
        if v and 'start_date' in values and values['start_date']:
            if v < values['start_date']:
                raise ValueError("end_date must be after start_date")
        return v
    
    class Config:
        """Pydantic configuration."""
        validate_assignment = True
        str_strip_whitespace = True


class JiraRequest(BaseModel):
    """Type-safe Jira ticket request."""
    
    username: str = Field(..., min_length=1)
    project: Optional[str] = None
    
    class Config:
        validate_assignment = True


class ComparisonRequest(BaseModel):
    """Type-safe engineer comparison request."""
    
    usernames: list[str] = Field(..., min_items=2)
    start_date: Optional[datetime] = None
    weeks: int = Field(default=26, ge=1, le=52)
    
    @validator('usernames')
    def validate_unique_usernames(cls, v) -> list:
        """Ensure usernames are unique."""
        if len(v) != len(set(v)):
            raise ValueError("Usernames must be unique")
        return v
    
    class Config:
        validate_assignment = True
