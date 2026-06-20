"""
Stats API route — database summary statistics for the home page.
"""
from fastapi import APIRouter, Depends
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.ncrna import NcRNA
from app.models.species import Species
from app.models.experiment import Experiment
from app.schemas.common import StatsResponse

router = APIRouter(prefix="/api", tags=["stats"])


@router.get("/stats", response_model=StatsResponse)
async def get_stats(db: AsyncSession = Depends(get_db)):
    """Get summary statistics for the database overview."""
    # Total counts
    total_ncrnas = (await db.execute(select(func.count(NcRNA.id)))).scalar() or 0
    total_species = (await db.execute(select(func.count(Species.id)))).scalar() or 0
    total_experiments = (await db.execute(select(func.count(Experiment.id)))).scalar() or 0

    # By type
    type_result = await db.execute(
        select(NcRNA.type, func.count(NcRNA.id)).group_by(NcRNA.type)
    )
    by_type = {row[0]: row[1] for row in type_result.all()}

    # By species
    sp_result = await db.execute(
        select(Species.name, func.count(NcRNA.id))
        .outerjoin(NcRNA, NcRNA.species_id == Species.id)
        .group_by(Species.name)
    )
    by_species = {row[0]: row[1] for row in sp_result.all()}

    return StatsResponse(
        total_ncrnas=total_ncrnas,
        total_species=total_species,
        total_experiments=total_experiments,
        by_type=by_type,
        by_species=by_species,
    )


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "app": "Forest Tree ncRNA Database"}
