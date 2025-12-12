"""Pydantic models for analysis results - Type-safe outputs."""

from typing import Optional
from pydantic import BaseModel, Field


class PRAnalysisResult(BaseModel):
    """Type-safe PR analysis result."""
    
    username: str
    pr_count: int = Field(ge=0)
    total_comments: int = Field(ge=0)
    valid_comments: int = Field(ge=0)
    ignored_comments: int = Field(ge=0)
    avg_comments_per_pr: float = Field(ge=0.0)
    success: bool = True
    error_message: Optional[str] = None
    
    class Config:
        frozen = True  # Immutable result


class CommentAnalysisResult(BaseModel):
    """Type-safe comment analysis result."""
    
    valid: list[dict] = Field(default_factory=list)
    ignored: list[dict] = Field(default_factory=list)
    categories: dict[str, list[dict]] = Field(default_factory=dict)
    metrics: dict[str, float] = Field(default_factory=dict)
    
    class Config:
        frozen = True


class QualityMetrics(BaseModel):
    """Type-safe quality metrics."""
    
    total_prs: int = Field(ge=0)
    valid_comments: int = Field(ge=0)
    comments_per_pr: float = Field(ge=0.0)
    quality_tier: str
    tier_distribution: dict[str, int] = Field(default_factory=dict)
    acceptable_count: int = Field(ge=0)
    unacceptable_count: int = Field(ge=0)
    
    class Config:
        frozen = True
