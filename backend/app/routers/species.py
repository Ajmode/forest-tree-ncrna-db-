"""
Species API routes — list and detail forest tree species.
"""
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.species import Species
from app.models.ncrna import NcRNA
from app.schemas.ncrna import SpeciesResponse

router = APIRouter(prefix="/api/species", tags=["species"])


@router.get("", response_model=list[SpeciesResponse])
async def list_species(db: AsyncSession = Depends(get_db)):
    """List all forest tree species with ncRNA counts."""
    # Subquery to count ncRNAs per species
    result = await db.execute(
        select(
            Species.id,
            Species.name,
            Species.common_name,
            Species.genome_reference,
            func.count(NcRNA.id).label("ncrna_count"),
        )
        .outerjoin(NcRNA, NcRNA.species_id == Species.id)
        .group_by(Species.id)
        .order_by(Species.name)
    )
    rows = result.all()
    return [
        SpeciesResponse(
            id=row.id,
            name=row.name,
            common_name=row.common_name,
            genome_reference=row.genome_reference,
            ncrna_count=row.ncrna_count,
        )
        for row in rows
    ]


@router.get("/{species_id}", response_model=SpeciesResponse)
async def get_species(species_id: int, db: AsyncSession = Depends(get_db)):
    """Get a single species by ID."""
    result = await db.execute(
        select(
            Species.id,
            Species.name,
            Species.common_name,
            Species.genome_reference,
            func.count(NcRNA.id).label("ncrna_count"),
        )
        .outerjoin(NcRNA, NcRNA.species_id == Species.id)
        .where(Species.id == species_id)
        .group_by(Species.id)
    )
    row = result.first()
    if not row:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Species not found")
    return SpeciesResponse(
        id=row.id,
        name=row.name,
        common_name=row.common_name,
        genome_reference=row.genome_reference,
        ncrna_count=row.ncrna_count,
    )
