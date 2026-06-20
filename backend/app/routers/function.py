"""
Functional annotation API routes — GO terms, KEGG pathways, target genes, and network data.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.functional import FunctionalAnnotation
from app.models.ncrna import NcRNA
from app.schemas.function import (
    FunctionalAnnotationResponse, NetworkResponse, NetworkNode, NetworkEdge,
    GOTerm, KEGGPathway, TargetGene,
)

router = APIRouter(prefix="/api", tags=["function"])


@router.get("/ncrna/{ncRNA_id}/function", response_model=FunctionalAnnotationResponse)
async def get_functional_annotation(ncRNA_id: int, db: AsyncSession = Depends(get_db)):
    """Get functional annotation for a specific ncRNA."""
    # Verify ncRNA exists
    ncrna = await db.get(NcRNA, ncRNA_id)
    if not ncrna:
        raise HTTPException(status_code=404, detail="ncRNA not found")

    result = await db.execute(
        select(FunctionalAnnotation).where(FunctionalAnnotation.ncRNA_id == ncRNA_id)
    )
    func_ann = result.scalar_one_or_none()

    if not func_ann:
        return FunctionalAnnotationResponse(
            id=0,
            ncRNA_id=ncRNA_id,
            go_terms=[],
            kegg_pathways=[],
            predicted_function="No functional annotation available for this ncRNA.",
            target_genes=[],
        )

    # Parse JSONB into Pydantic models
    go_terms = [GOTerm(**g) for g in (func_ann.go_terms or [])]
    kegg = [KEGGPathway(**k) for k in (func_ann.kegg_pathways or [])]
    targets = [TargetGene(**t) for t in (func_ann.target_genes or [])]

    return FunctionalAnnotationResponse(
        id=func_ann.id,
        ncRNA_id=func_ann.ncRNA_id,
        go_terms=go_terms,
        kegg_pathways=kegg,
        predicted_function=func_ann.predicted_function,
        target_genes=targets,
        subcellular_localization=func_ann.subcellular_localization,
        created_at=func_ann.created_at,
    )


@router.get("/ncrna/{ncRNA_id}/network", response_model=NetworkResponse)
async def get_network(ncRNA_id: int, db: AsyncSession = Depends(get_db)):
    """
    Build a co-expression / interaction network centered on a given ncRNA.
    Includes the ncRNA itself, its target genes, and connects them.
    """
    # Verify ncRNA exists
    ncrna = await db.get(NcRNA, ncRNA_id)
    if not ncrna:
        raise HTTPException(status_code=404, detail="ncRNA not found")

    # Get functional annotation for target genes
    result = await db.execute(
        select(FunctionalAnnotation).where(FunctionalAnnotation.ncRNA_id == ncRNA_id)
    )
    func_ann = result.scalar_one_or_none()

    nodes = [
        NetworkNode(
            id=f"ncrna_{ncRNA_id}",
            label=ncrna.name,
            type="ncrna",
            score=1.0,
        )
    ]
    edges = []

    if func_ann and func_ann.target_genes:
        for tg in func_ann.target_genes:
            gene_id = tg.get("gene_id", f"gene_{len(nodes)}")
            gene_name = tg.get("gene_name", gene_id)
            score = tg.get("score", 0.5)

            nodes.append(NetworkNode(
                id=gene_id,
                label=gene_name,
                type="gene",
                score=score,
            ))
            edges.append(NetworkEdge(
                source=f"ncrna_{ncRNA_id}",
                target=gene_id,
                weight=score,
                correlation=score,
            ))

    return NetworkResponse(nodes=nodes, edges=edges)
