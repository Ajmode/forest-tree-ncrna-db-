"""
NcRNA model — core entity representing a non-coding RNA molecule.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship

from app.database import Base


class NcRNA(Base):
    """Non-coding RNA entry with sequence, type, and species association."""

    __tablename__ = "ncrna"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, index=True, comment="ncRNA identifier/name")
    sequence = Column(Text, nullable=False, comment="RNA sequence (A,U,G,C)")
    type = Column(
        String(20),
        nullable=False,
        index=True,
        comment="ncRNA type: miRNA, lncRNA, tRF, circRNA",
    )
    family = Column(String(50), index=True, comment="Conserved family (e.g., MIR156, MIR169)")
    species_id = Column(Integer, ForeignKey("species.id"), nullable=False, index=True)
    length = Column(Integer, comment="Sequence length in nucleotides")
    annotation = Column(Text, comment="General annotation / description")
    genomic_location = Column(String(200), comment="Genomic coordinates (e.g., chr1:1000-2000)")
    secondary_structure = Column(Text, comment="Dot-bracket notation for secondary structure")
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    species = relationship("Species", back_populates="ncrnas")
    expressions = relationship("Expression", back_populates="ncrna", cascade="all, delete-orphan")
    functional_annotation = relationship(
        "FunctionalAnnotation", back_populates="ncrna", uselist=False, cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<NcRNA(id={self.id}, name='{self.name}', type='{self.type}')>"
