"""
Pydantic schemas for Functional Annotation data.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class GOTerm(BaseModel):
    """A single Gene Ontology term."""
    id: str
    term: str
    evidence: str = ""


class KEGGPathway(BaseModel):
    """A single KEGG pathway entry."""
    id: str
    name: str
    description: str = ""


class TargetGene(BaseModel):
    """A predicted target gene of an ncRNA."""
    gene_id: str
    gene_name: str
    score: float = 0.0


class FunctionalAnnotationResponse(BaseModel):
    """Functional annotation for an ncRNA."""
    id: int
    ncRNA_id: int
    go_terms: Optional[list[GOTerm]] = None
    kegg_pathways: Optional[list[KEGGPathway]] = None
    predicted_function: Optional[str] = None
    target_genes: Optional[list[TargetGene]] = None
    subcellular_localization: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class NetworkNode(BaseModel):
    """Node in a co-expression network."""
    id: str
    label: str
    type: str = "ncrna"  # "ncrna" or "gene"
    score: float = 0.0


class NetworkEdge(BaseModel):
    """Edge in a co-expression network."""
    source: str
    target: str
    weight: float = 0.0
    correlation: float = 0.0


class NetworkResponse(BaseModel):
    """Co-expression network data for Cytoscape.js."""
    nodes: list[NetworkNode]
    edges: list[NetworkEdge]
