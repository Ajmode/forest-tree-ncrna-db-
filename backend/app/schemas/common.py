"""
Common Pydantic schemas: pagination, error responses, and shared models.
"""
from typing import Generic, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T")


class PaginationParams(BaseModel):
    """Query parameters for paginated endpoints."""
    page: int = Field(default=1, ge=1, description="Page number (1-indexed)")
    size: int = Field(default=20, ge=1, le=100, description="Items per page")


class PaginationResponse(BaseModel, Generic[T]):
    """Standard paginated response wrapper."""
    total: int = Field(..., description="Total number of items")
    page: int = Field(..., description="Current page number")
    size: int = Field(..., description="Items per page")
    pages: int = Field(..., description="Total number of pages")
    items: list[T] = Field(default_factory=list, description="Items for the current page")


class ErrorResponse(BaseModel):
    """Standard error response."""
    detail: str = Field(..., description="Error message")
    status_code: int = Field(default=500, description="HTTP status code")


class StatsResponse(BaseModel):
    """Summary statistics for the database."""
    total_ncrnas: int
    total_species: int
    total_experiments: int
    by_type: dict[str, int] = Field(description="Count of ncRNAs per type")
    by_species: dict[str, int] = Field(description="Count of ncRNAs per species")
