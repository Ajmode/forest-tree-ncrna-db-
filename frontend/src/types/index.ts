/**
 * TypeScript type definitions for the Forest Tree ncRNA Database.
 * Mirrors the backend Pydantic schemas.
 */

// ── Common ───────────────────────────────────────────────────────

export interface PaginationResponse<T> {
  total: number
  page: number
  size: number
  pages: number
  items: T[]
}

export interface StatsResponse {
  total_ncrnas: number
  total_species: number
  total_experiments: number
  by_type: Record<string, number>
  by_species: Record<string, number>
}

// ── Species ──────────────────────────────────────────────────────

export interface Species {
  id: number
  name: string
  common_name: string | null
  genome_reference: string | null
  ncrna_count: number
}

// ── NcRNA ────────────────────────────────────────────────────────

export type NcRNAType = 'miRNA' | 'lncRNA' | 'tRF' | 'circRNA'

export interface NcRNAListItem {
  id: number
  name: string
  type: NcRNAType
  family: string | null
  length: number | null
  species_id: number
  species_name: string
  annotation: string | null
}

export interface ExpressionSummary {
  total_entries: number
  tissue_count: number
  condition_count: number
  avg_expression: number | null
  max_expression: number | null
}

export interface NcRNADetail {
  id: number
  name: string
  type: NcRNAType
  family: string | null
  length: number | null
  species_id: number
  sequence: string
  annotation: string | null
  genomic_location: string | null
  secondary_structure: string | null
  species_name: string
  species_common_name: string | null
  created_at: string | null
  expression_summary: ExpressionSummary | null
  functional_annotation: FunctionalAnnotation | null
}

// ── Expression ───────────────────────────────────────────────────

export interface ExpressionRecord {
  id: number
  ncRNA_id: number
  tissue: string
  condition: string
  expression_value: number
  expression_unit: string
  experiment_id: number | null
  developmental_stage: string | null
  sample_id: string | null
  log2_fold_change: number | null
  p_value: number | null
  experiment_accession: string | null
  created_at: string | null
}

export interface ExpressionMatrix {
  ncRNA_ids: number[]
  ncRNA_names: string[]
  tissues: string[]
  values: (number | null)[][]
}

export interface VolcanoDataPoint {
  ncRNA_id: number
  ncRNA_name: string
  log2_fold_change: number
  neg_log10_pvalue: number
  significant: boolean
}

export interface VolcanoResponse {
  data: VolcanoDataPoint[]
  comparison_label: string
}

// ── Functional Annotation ────────────────────────────────────────

export interface GOTerm {
  id: string
  term: string
  evidence: string
}

export interface KEGGPathway {
  id: string
  name: string
  description: string
}

export interface TargetGene {
  gene_id: string
  gene_name: string
  score: number
}

export interface FunctionalAnnotation {
  id: number
  ncRNA_id: number
  go_terms: GOTerm[] | null
  kegg_pathways: KEGGPathway[] | null
  predicted_function: string | null
  target_genes: TargetGene[] | null
  subcellular_localization: string | null
}

// ── Network ──────────────────────────────────────────────────────

export interface NetworkNode {
  id: string
  label: string
  type: 'ncrna' | 'gene'
  score: number
}

export interface NetworkEdge {
  source: string
  target: string
  weight: number
  correlation: number
}

export interface NetworkResponse {
  nodes: NetworkNode[]
  edges: NetworkEdge[]
}

// ── Search Params ────────────────────────────────────────────────

export interface SearchParams {
  q?: string
  type?: NcRNAType
  species_id?: number
  tissue?: string
  page?: number
  size?: number
}
