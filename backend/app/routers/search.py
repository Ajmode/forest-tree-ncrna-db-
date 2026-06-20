"""
Search API routes — the primary entry point for querying ncRNAs.
Supports searching by name, type, species, tissue, and partial sequence.
"""
import math
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.database import get_db
from app.models.ncrna import NcRNA
from app.models.species import Species
from app.models.expression import Expression
from app.schemas.ncrna import NcRNAListItem, NcRNADetail, NcRNADetailWithExpression
from app.schemas.common import PaginationResponse

router = APIRouter(prefix="/api", tags=["search"])

# Valid ncRNA types
VALID_TYPES = {"miRNA", "lncRNA", "tRF", "circRNA"}


@router.get("/search")
async def search_ncrnas(
    q: str = Query(default=None, description="Search by name, annotation, or sequence"),
    type: str = Query(default=None, description="Filter by ncRNA type"),
    species_id: int = Query(default=None, description="Filter by species ID"),
    tissue: str = Query(default=None, description="Filter by tissue expression"),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """
    Search ncRNAs with multiple optional filters.
    Returns paginated results with species name included.
    """
    # Base query — join species for name
    query = select(
        NcRNA.id,
        NcRNA.name,
        NcRNA.type,
        NcRNA.family,
        NcRNA.length,
        NcRNA.species_id,
        NcRNA.annotation,
        Species.name.label("species_name"),
    ).join(Species, NcRNA.species_id == Species.id)

    count_query = select(func.count(NcRNA.id)).join(Species, NcRNA.species_id == Species.id)

    # Build filters
    conditions = []

    if q:
        search_term = f"%{q}%"
        conditions.append(
            or_(
                NcRNA.name.ilike(search_term),
                NcRNA.annotation.ilike(search_term),
                NcRNA.sequence.ilike(search_term),
                NcRNA.family.ilike(search_term),
            )
        )

    if type and type in VALID_TYPES:
        conditions.append(NcRNA.type == type)

    if species_id:
        conditions.append(NcRNA.species_id == species_id)

    if tissue:
        # Subquery: ncRNAs that have expression in this tissue
        tissue_subq = (
            select(Expression.ncRNA_id)
            .where(Expression.tissue.ilike(f"%{tissue}%"))
            .distinct()
            .subquery()
        )
        conditions.append(NcRNA.id.in_(select(tissue_subq.c.ncRNA_id)))

    if conditions:
        query = query.where(and_(*conditions))
        count_query = count_query.where(and_(*conditions))

    # Get total count
    total = (await db.execute(count_query)).scalar() or 0
    pages = max(1, math.ceil(total / size))

    # Apply pagination and ordering
    query = query.order_by(NcRNA.name).offset((page - 1) * size).limit(size)

    result = await db.execute(query)
    rows = result.all()

    items = [
        NcRNAListItem(
            id=row.id,
            name=row.name,
            type=row.type,
            family=row.family,
            length=row.length,
            species_id=row.species_id,
            species_name=row.species_name,
            annotation=row.annotation,
        )
        for row in rows
    ]

    return PaginationResponse(
        total=total,
        page=page,
        size=size,
        pages=pages,
        items=items,
    )


@router.get("/ncrna/{ncRNA_id}", response_model=NcRNADetailWithExpression)
async def get_ncrna_detail(ncRNA_id: int, db: AsyncSession = Depends(get_db)):
    """Get full detail for a single ncRNA including species info."""
    from fastapi import HTTPException

    result = await db.execute(
        select(
            NcRNA.id,
            NcRNA.name,
            NcRNA.type,
            NcRNA.family,
            NcRNA.length,
            NcRNA.species_id,
            NcRNA.sequence,
            NcRNA.annotation,
            NcRNA.genomic_location,
            NcRNA.secondary_structure,
            NcRNA.created_at,
            Species.name.label("species_name"),
            Species.common_name.label("species_common_name"),
        )
        .join(Species, NcRNA.species_id == Species.id)
        .where(NcRNA.id == ncRNA_id)
    )
    row = result.first()

    if not row:
        raise HTTPException(status_code=404, detail=f"ncRNA with id {ncRNA_id} not found")

    # Get expression summary
    expr_result = await db.execute(
        select(
            func.count(Expression.id).label("total_entries"),
            func.count(func.distinct(Expression.tissue)).label("tissue_count"),
            func.count(func.distinct(Expression.condition)).label("condition_count"),
            func.avg(Expression.expression_value).label("avg_expression"),
            func.max(Expression.expression_value).label("max_expression"),
        ).where(Expression.ncRNA_id == ncRNA_id)
    )
    expr_summary = expr_result.first()

    # Get functional annotation
    from app.models.functional import FunctionalAnnotation
    func_result = await db.execute(
        select(FunctionalAnnotation).where(FunctionalAnnotation.ncRNA_id == ncRNA_id)
    )
    func_ann = func_result.scalar_one_or_none()

    return NcRNADetailWithExpression(
        id=row.id,
        name=row.name,
        type=row.type,
        family=row.family,
        length=row.length,
        species_id=row.species_id,
        sequence=row.sequence,
        annotation=row.annotation,
        genomic_location=row.genomic_location,
        secondary_structure=row.secondary_structure,
        species_name=row.species_name,
        species_common_name=row.species_common_name,
        created_at=row.created_at,
        expression_summary={
            "total_entries": expr_summary.total_entries,
            "tissue_count": expr_summary.tissue_count,
            "condition_count": expr_summary.condition_count,
            "avg_expression": round(float(expr_summary.avg_expression), 2) if expr_summary.avg_expression else None,
            "max_expression": round(float(expr_summary.max_expression), 2) if expr_summary.max_expression else None,
        } if expr_summary else None,
        functional_annotation={
            "id": func_ann.id,
            "go_terms": func_ann.go_terms,
            "kegg_pathways": func_ann.kegg_pathways,
            "predicted_function": func_ann.predicted_function,
            "target_genes": func_ann.target_genes,
            "subcellular_localization": func_ann.subcellular_localization,
        } if func_ann else None,
    )


@router.get("/tissues")
async def list_tissues(db: AsyncSession = Depends(get_db)):
    """List all distinct tissue types in the database."""
    result = await db.execute(
        select(func.distinct(Expression.tissue)).order_by(Expression.tissue)
    )
    return [row[0] for row in result.all()]


@router.get("/conditions")
async def list_conditions(db: AsyncSession = Depends(get_db)):
    """List all distinct experimental conditions in the database."""
    result = await db.execute(
        select(func.distinct(Expression.condition)).order_by(Expression.condition)
    )
    return [row[0] for row in result.all()]
