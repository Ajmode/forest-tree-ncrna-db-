"""
Expression API routes — query expression data, heatmap matrices, and volcano plot data.
"""
import math
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import select, func, and_, distinct
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.expression import Expression
from app.models.ncrna import NcRNA
from app.schemas.expression import (
    ExpressionResponse, ExpressionMatrix, VolcanoResponse, VolcanoData,
)

router = APIRouter(prefix="/api", tags=["expression"])


@router.get("/ncrna/{ncRNA_id}/expression")
async def get_expression(
    ncRNA_id: int,
    tissue: str = Query(default=None, description="Filter by tissue"),
    condition: str = Query(default=None, description="Filter by condition"),
    db: AsyncSession = Depends(get_db),
):
    """Get expression data for a specific ncRNA, optionally filtered by tissue/condition."""
    # Verify ncRNA exists
    ncrna = await db.get(NcRNA, ncRNA_id)
    if not ncrna:
        raise HTTPException(status_code=404, detail="ncRNA not found")

    query = select(
        Expression.id,
        Expression.ncRNA_id,
        Expression.tissue,
        Expression.condition,
        Expression.expression_value,
        Expression.expression_unit,
        Expression.experiment_id,
        Expression.developmental_stage,
        Expression.sample_id,
        Expression.log2_fold_change,
        Expression.p_value,
        Expression.created_at,
    ).where(Expression.ncRNA_id == ncRNA_id)

    if tissue:
        query = query.where(Expression.tissue.ilike(f"%{tissue}%"))
    if condition:
        query = query.where(Expression.condition.ilike(f"%{condition}%"))

    query = query.order_by(Expression.tissue, Expression.condition)

    result = await db.execute(query)
    rows = result.all()

    # Also get experiment accessions
    from app.models.experiment import Experiment
    exp_map = {}
    exp_ids = list(set(row.experiment_id for row in rows if row.experiment_id))
    if exp_ids:
        exp_result = await db.execute(
            select(Experiment.id, Experiment.accession).where(Experiment.id.in_(exp_ids))
        )
        exp_map = {row[0]: row[1] for row in exp_result.all()}

    return [
        ExpressionResponse(
            id=row.id,
            ncRNA_id=row.ncRNA_id,
            tissue=row.tissue,
            condition=row.condition,
            expression_value=row.expression_value,
            expression_unit=row.expression_unit,
            experiment_id=row.experiment_id,
            developmental_stage=row.developmental_stage,
            sample_id=row.sample_id,
            log2_fold_change=row.log2_fold_change,
            p_value=row.p_value,
            experiment_accession=exp_map.get(row.experiment_id),
            created_at=row.created_at,
        )
        for row in rows
    ]


@router.get("/expression/heatmap", response_model=ExpressionMatrix)
async def get_heatmap_matrix(
    ncRNA_ids: str = Query(default=None, description="Comma-separated ncRNA IDs"),
    type: str = Query(default=None, description="Filter by ncRNA type"),
    species_id: int = Query(default=None, description="Filter by species"),
    tissues: str = Query(default=None, description="Comma-separated tissue filters"),
    condition: str = Query(default=None, description="Filter by condition"),
    max_items: int = Query(default=50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    """
    Build an expression matrix for heatmap visualization.
    Returns [ncRNA x tissue] matrix with expression values.
    """
    # Determine which ncRNAs to include
    nc_query = select(NcRNA.id, NcRNA.name)

    if ncRNA_ids:
        ids = [int(x.strip()) for x in ncRNA_ids.split(",") if x.strip()]
        nc_query = nc_query.where(NcRNA.id.in_(ids))
    if type:
        nc_query = nc_query.where(NcRNA.type == type)
    if species_id:
        nc_query = nc_query.where(NcRNA.species_id == species_id)

    nc_query = nc_query.order_by(NcRNA.name).limit(max_items)
    nc_result = await db.execute(nc_query)
    nc_rows = nc_result.all()

    if not nc_rows:
        return ExpressionMatrix(ncRNA_ids=[], ncRNA_names=[], tissues=[], values=[])

    nc_ids = [row[0] for row in nc_rows]
    nc_names = [row[1] for row in nc_rows]
    nc_name_map = {row[0]: row[1] for row in nc_rows}

    # Get distinct tissues for these ncRNAs, optionally filtered
    tissue_query = select(distinct(Expression.tissue)).where(Expression.ncRNA_id.in_(nc_ids))
    if tissues:
        tissue_filter = [t.strip() for t in tissues.split(",") if t.strip()]
        tissue_query = tissue_query.where(Expression.tissue.in_(tissue_filter))
    if condition:
        tissue_query = tissue_query.where(Expression.condition == condition)

    tissue_query = tissue_query.order_by(Expression.tissue)
    tissue_result = await db.execute(tissue_query)
    tissue_list = [row[0] for row in tissue_result.all()]

    if not tissue_list:
        return ExpressionMatrix(ncRNA_ids=nc_ids, ncRNA_names=nc_names, tissues=[], values=[[] for _ in nc_ids])

    # Get expression values: average per ncRNA per tissue
    expr_query = (
        select(
            Expression.ncRNA_id,
            Expression.tissue,
            func.avg(Expression.expression_value).label("avg_val"),
        )
        .where(
            and_(
                Expression.ncRNA_id.in_(nc_ids),
                Expression.tissue.in_(tissue_list),
            )
        )
        .group_by(Expression.ncRNA_id, Expression.tissue)
    )
    if condition:
        expr_query = expr_query.where(Expression.condition == condition)

    expr_result = await db.execute(expr_query)
    expr_rows = expr_result.all()

    # Build matrix: dict[ncRNA_id][tissue] = value
    matrix_dict = {nid: {t: None for t in tissue_list} for nid in nc_ids}
    for row in expr_rows:
        matrix_dict[row.ncRNA_id][row.tissue] = round(float(row.avg_val), 2)

    values = [[matrix_dict[nid][t] for t in tissue_list] for nid in nc_ids]

    return ExpressionMatrix(
        ncRNA_ids=nc_ids,
        ncRNA_names=nc_names,
        tissues=tissue_list,
        values=values,
    )


@router.get("/expression/volcano/{ncRNA_id}", response_model=VolcanoResponse)
async def get_volcano_data(
    ncRNA_id: int,
    condition: str = Query(default="drought", description="Condition for comparison vs normal"),
    db: AsyncSession = Depends(get_db),
):
    """
    Get volcano plot data comparing expression of one ncRNA across conditions.
    Actually returns all ncRNAs of the same type for a richer plot.
    """
    # Get the target ncRNA
    ncrna = await db.get(NcRNA, ncRNA_id)
    if not ncrna:
        raise HTTPException(status_code=404, detail="ncRNA not found")

    # Get all ncRNAs of the same type with differential expression data
    result = await db.execute(
        select(
            Expression.ncRNA_id,
            NcRNA.name,
            func.avg(Expression.log2_fold_change).label("avg_log2fc"),
            func.avg(-func.ln(Expression.p_value + 1e-300) / func.ln(10)).label("avg_neg_log10_p"),
        )
        .join(NcRNA, Expression.ncRNA_id == NcRNA.id)
        .where(
            and_(
                NcRNA.type == ncrna.type,
                Expression.condition == condition,
                Expression.log2_fold_change.isnot(None),
                Expression.p_value.isnot(None),
            )
        )
        .group_by(Expression.ncRNA_id, NcRNA.name)
        .limit(100)
    )
    rows = result.all()

    data = []
    for row in rows:
        log2fc = float(row.avg_log2fc)
        neg_log10_p = float(row.avg_neg_log10_p)
        data.append(VolcanoData(
            ncRNA_id=row.ncRNA_id,
            ncRNA_name=row.name,
            log2_fold_change=round(log2fc, 3),
            neg_log10_pvalue=round(neg_log10_p, 3),
            significant=abs(log2fc) >= 1.0 and neg_log10_p >= -math.log10(0.05),
        ))

    return VolcanoResponse(
        data=data,
        comparison_label=f"{condition} vs normal ({ncrna.type})",
    )
