"""
Pydantic schemas for Expression data.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ExpressionBase(BaseModel):
    """Base expression fields."""
    ncRNA_id: int
    tissue: str
    condition: str = "normal"
    expression_value: float
    expression_unit: str = "FPKM"

    class Config:
        from_attributes = True


class ExpressionResponse(ExpressionBase):
    """Full expression record returned by the API."""
    id: int
    experiment_id: Optional[int] = None
    developmental_stage: Optional[str] = None
    sample_id: Optional[str] = None
    log2_fold_change: Optional[float] = None
    p_value: Optional[float] = None
    experiment_accession: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ExpressionMatrix(BaseModel):
    """Matrix format for heatmap visualization."""
    ncRNA_ids: list[int] = Field(description="Ordered list of ncRNA IDs (Y-axis)")
    ncRNA_names: list[str] = Field(description="Ordered list of ncRNA names (Y-axis labels)")
    tissues: list[str] = Field(description="Ordered list of tissue/condition labels (X-axis)")
    values: list[list[Optional[float]]] = Field(description="2D matrix of expression values [ncRNA][tissue]")


class HeatmapRequest(BaseModel):
    """Request parameters for generating a heatmap matrix."""
    ncRNA_ids: Optional[str] = Field(default=None, description="Comma-separated ncRNA IDs")
    type: Optional[str] = Field(default=None, description="Filter by ncRNA type")
    species_id: Optional[int] = Field(default=None, description="Filter by species")
    tissues: Optional[str] = Field(default=None, description="Comma-separated tissue names to include")
    condition: Optional[str] = Field(default=None, description="Filter by condition")
    max_items: int = Field(default=50, ge=1, le=200, description="Max ncRNAs to include")


class VolcanoData(BaseModel):
    """Data point for volcano plot (differential expression)."""
    ncRNA_id: int
    ncRNA_name: str
    log2_fold_change: float
    neg_log10_pvalue: float
    significant: bool = False


class VolcanoResponse(BaseModel):
    """Volcano plot data for a comparison."""
    data: list[VolcanoData]
    comparison_label: str = ""
