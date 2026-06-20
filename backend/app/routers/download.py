"""
Download API routes — export data in CSV and FASTA formats.
"""
import csv
import io
from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import StreamingResponse
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.ncrna import NcRNA
from app.models.expression import Expression
from app.models.species import Species
from app.limiter import limiter

router = APIRouter(prefix="/api/download", tags=["download"])

VALID_TYPES = {"miRNA", "lncRNA", "tRF", "circRNA"}


@router.get("/ncrna")
@limiter.limit("10/minute")
async def download_ncrnas(
    request: Request,
    type: str = Query(default=None, description="Filter by ncRNA type"),
    species_id: int = Query(default=None, description="Filter by species"),
    format: str = Query(default="csv", description="Output format: csv or fasta"),
    db: AsyncSession = Depends(get_db),
):
    """
    Download ncRNA data as CSV or FASTA.
    CSV includes metadata; FASTA includes sequence only.
    """
    query = select(
        NcRNA.id, NcRNA.name, NcRNA.type, NcRNA.family, NcRNA.length, NcRNA.sequence,
        NcRNA.annotation, NcRNA.genomic_location, NcRNA.species_id,
        Species.name.label("species_name"),
    ).join(Species, NcRNA.species_id == Species.id)

    conditions = []
    if type and type in VALID_TYPES:
        conditions.append(NcRNA.type == type)
    if species_id:
        conditions.append(NcRNA.species_id == species_id)

    if conditions:
        query = query.where(and_(*conditions))

    query = query.order_by(NcRNA.name)
    result = await db.execute(query)
    rows = result.all()

    if format == "fasta":
        # Build FASTA output
        fasta_lines = []
        for row in rows:
            fasta_lines.append(f">{row.name}|{row.type}|{row.species_name}|length={row.length}")
            # Wrap sequence at 80 chars
            seq = row.sequence
            for i in range(0, len(seq), 80):
                fasta_lines.append(seq[i:i + 80])
        output = "\n".join(fasta_lines) + "\n"

        return StreamingResponse(
            io.BytesIO(output.encode("utf-8")),
            media_type="text/plain",
            headers={"Content-Disposition": "attachment; filename=ncrna_sequences.fasta"},
        )
    else:
        # Build CSV output
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["id", "name", "type", "family", "length", "species", "annotation", "genomic_location", "sequence"])
        for row in rows:
            writer.writerow([
                row.id, row.name, row.type, row.family or "", row.length,
                row.species_name, row.annotation or "", row.genomic_location or "",
                row.sequence,
            ])

        csv_bytes = output.getvalue().encode("utf-8-sig")  # BOM for Excel
        return StreamingResponse(
            io.BytesIO(csv_bytes),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=ncrna_data.csv"},
        )


@router.get("/expression")
@limiter.limit("10/minute")
async def download_expression(
    request: Request,
    ncRNA_ids: str = Query(default=None, description="Comma-separated ncRNA IDs"),
    tissue: str = Query(default=None, description="Filter by tissue"),
    condition: str = Query(default=None, description="Filter by condition"),
    db: AsyncSession = Depends(get_db),
):
    """
    Download expression data as CSV.
    """
    query = select(
        Expression.id, Expression.ncRNA_id, NcRNA.name.label("ncRNA_name"),
        NcRNA.type.label("ncRNA_type"),
        Expression.tissue, Expression.developmental_stage, Expression.condition,
        Expression.expression_value, Expression.expression_unit,
        Expression.log2_fold_change, Expression.p_value, Expression.sample_id,
    ).join(NcRNA, Expression.ncRNA_id == NcRNA.id)

    conditions = []
    if ncRNA_ids:
        ids = [int(x.strip()) for x in ncRNA_ids.split(",") if x.strip()]
        conditions.append(Expression.ncRNA_id.in_(ids))
    if tissue:
        conditions.append(Expression.tissue.ilike(f"%{tissue}%"))
    if condition:
        conditions.append(Expression.condition.ilike(f"%{condition}%"))

    if conditions:
        query = query.where(and_(*conditions))

    query = query.order_by(Expression.ncRNA_id, Expression.tissue)
    result = await db.execute(query)
    rows = result.all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "id", "ncRNA_id", "ncRNA_name", "ncRNA_type", "tissue",
        "developmental_stage", "condition", "expression_value", "expression_unit",
        "log2_fold_change", "p_value", "sample_id",
    ])
    for row in rows:
        writer.writerow([
            row.id, row.ncRNA_id, row.ncRNA_name, row.ncRNA_type,
            row.tissue, row.developmental_stage or "", row.condition,
            row.expression_value, row.expression_unit,
            row.log2_fold_change or "", row.p_value or "", row.sample_id or "",
        ])

    csv_bytes = output.getvalue().encode("utf-8-sig")
    return StreamingResponse(
        io.BytesIO(csv_bytes),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=expression_data.csv"},
    )
