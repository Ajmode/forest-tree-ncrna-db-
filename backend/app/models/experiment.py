"""
Experiment model — metadata about the source experiment / study.
"""
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, func
from sqlalchemy.orm import relationship

from app.database import Base


class Experiment(Base):
    """Experimental dataset metadata (e.g., GEO/SRA submission)."""

    __tablename__ = "experiment"

    id = Column(Integer, primary_key=True, autoincrement=True)
    accession = Column(String(50), unique=True, nullable=False, comment="Accession ID (GEO/SRA)")
    title = Column(String(300), comment="Experiment title")
    description = Column(Text, comment="Experiment description")
    source = Column(String(50), comment="Data source: GEO, SRA, ArrayExpress")
    pub_date = Column(Date, comment="Publication date")
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    expressions = relationship("Expression", back_populates="experiment")

    def __repr__(self):
        return f"<Experiment(id={self.id}, accession='{self.accession}')>"
