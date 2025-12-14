"""Pydantic models for analysis requests - Type-safe input validation."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, validator


class AnalysisRequest(BaseModel):
    """Type-safe PR analysis request. All validators ≤5 lines (SLAP)."""
    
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
        """Ensure end_date is after start_date. SLAP: check then return."""
        if v and 'start_date' in values and values['start_date']:
            cls._check_date_order(v, values['start_date'])
        return v
    
    @classmethod
    def _check_date_order(cls, end_date: datetime, start_date: datetime) -> None:
        """Validate end date is after start date."""
        if end_date < start_date:
            raise ValueError("end_date must be after start_date")
    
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
