"""
Species model — represents a forest tree species in the database.
"""
from sqlalchemy import Column, Integer, String, DateTime, func
from sqlalchemy.orm import relationship

from app.database import Base


class Species(Base):
    """Forest tree species (e.g., Populus trichocarpa, Eucalyptus grandis)."""

    __tablename__ = "species"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False, comment="Scientific name")
    common_name = Column(String(200), comment="Common English name")
    genome_reference = Column(String(500), comment="URL or identifier for reference genome")
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    ncrnas = relationship("NcRNA", back_populates="species", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Species(id={self.id}, name='{self.name}')>"
