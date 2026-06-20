"""
FunctionalAnnotation model — GO terms, KEGG pathways, predicted functions for ncRNAs.
Uses JSON for flexible annotation storage.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, func
from sqlalchemy import JSON
from sqlalchemy.orm import relationship

from app.database import Base


class FunctionalAnnotation(Base):
    """Functional annotation for an ncRNA — one-to-one with NcRNA."""

    __tablename__ = "functional_annotation"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ncRNA_id = Column(Integer, ForeignKey("ncrna.id"), unique=True, nullable=False)
    go_terms = Column(JSON, comment='List of GO terms: [{"id": "GO:...", "term": "...", "evidence": "..."}]')
    kegg_pathways = Column(JSON, comment='List of KEGG pathways: [{"id": "path:...", "name": "...", "description": "..."}]')
    predicted_function = Column(Text, comment="Human-readable predicted function summary")
    target_genes = Column(JSON, comment='List of target genes: [{"gene_id": "...", "gene_name": "...", "score": 0.9}]')
    subcellular_localization = Column(String(200), comment="Predicted subcellular localization")
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    ncrna = relationship("NcRNA", back_populates="functional_annotation")

    def __repr__(self):
        return f"<FunctionalAnnotation(ncRNA_id={self.ncRNA_id})>"
