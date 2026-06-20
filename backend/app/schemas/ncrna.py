"""
Pydantic schemas for NcRNA entities — request and response models.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# ── Request Schemas ──────────────────────────────────────────────

class SearchRequest(BaseModel):
    """Search query parameters passed as query string."""
    q: Optional[str] = Field(default=None, description="Search term (name, annotation, or partial sequence)")
    type: Optional[str] = Field(default=None, description="Filter by ncRNA type (miRNA, lncRNA, tRF, circRNA)")
    species_id: Optional[int] = Field(default=None, description="Filter by species ID")
    tissue: Optional[str] = Field(default=None, description="Filter ncRNAs expressed in this tissue")


# ── Response Schemas ─────────────────────────────────────────────

class NcRNABase(BaseModel):
    """Minimal ncRNA representation for list views."""
    id: int
    name: str
    type: str
    family: Optional[str] = None
    length: Optional[int] = None
    species_id: int

    class Config:
        from_attributes = True


class NcRNAListItem(NcRNABase):
    """ncRNA item in search/browse lists, includes species name."""
    species_name: str = ""
    annotation: Optional[str] = None

    class Config:
        from_attributes = True


class SpeciesResponse(BaseModel):
    """Species information."""
    id: int
    name: str
    common_name: Optional[str] = None
    genome_reference: Optional[str] = None
    ncrna_count: int = 0

    class Config:
        from_attributes = True


class NcRNADetail(NcRNABase):
    """Full ncRNA detail with sequence, annotation, and species info."""
    sequence: str
    annotation: Optional[str] = None
    genomic_location: Optional[str] = None
    secondary_structure: Optional[str] = None
    species_name: str = ""
    species_common_name: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class NcRNADetailWithExpression(NcRNADetail):
    """ncRNA detail including expression summary and functional annotation."""
    expression_summary: Optional[dict] = None
    functional_annotation: Optional[dict] = None


class SearchResponse(BaseModel):
    """Paginated search results."""
    total: int
    page: int
    size: int
    pages: int
    items: list[NcRNAListItem]
