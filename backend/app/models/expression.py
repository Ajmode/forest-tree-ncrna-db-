"""
Expression model — stores expression levels of ncRNAs across tissues/conditions.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship

from app.database import Base


class Expression(Base):
    """Expression value for an ncRNA in a specific tissue/condition/experiment."""

    __tablename__ = "expression"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ncRNA_id = Column(Integer, ForeignKey("ncrna.id"), nullable=False, index=True)
    experiment_id = Column(Integer, ForeignKey("experiment.id"), nullable=False)
    tissue = Column(String(100), nullable=False, index=True, comment="Tissue type (leaf, root, xylem, etc.)")
    developmental_stage = Column(String(100), comment="Developmental stage (seedling, mature, etc.)")
    condition = Column(String(100), default="normal", index=True, comment="Treatment or stress condition")
    expression_value = Column(Float, nullable=False, comment="Expression level (FPKM/RPM)")
    expression_unit = Column(String(10), default="FPKM", comment="Unit: FPKM, RPM, TPM")
    sample_id = Column(String(100), comment="Sample identifier")
    log2_fold_change = Column(Float, comment="log2 fold change vs control (for differential expression)")
    p_value = Column(Float, comment="p-value for differential expression")
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    ncrna = relationship("NcRNA", back_populates="expressions")
    experiment = relationship("Experiment", back_populates="expressions")

    def __repr__(self):
        return f"<Expression(ncRNA_id={self.ncRNA_id}, tissue='{self.tissue}', value={self.expression_value})>"
