# Changelog

All notable changes to the Forest Tree ncRNA Database will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] — 2025-06-20

### Added
- Initial public release
- 18 forest tree species with 628 ncRNAs (miRNA, lncRNA, tRF, circRNA)
- 4,480 tissue/stage/condition expression records across 13 experiments
- 484 functional annotations with GO terms, KEGG pathways, and target genes
- Real miRNA sequences from miRBase (29 conserved plant miRNA families)
- Species-specific miRNAs for conifers, salt-tolerant poplars, and nitrogen-fixing legumes
- ncRNA types: miRNA (332), lncRNA (119), tRF (86), circRNA (91)
- Interactive web interface (Vue 3 + Element Plus)
  - Species browser with ncRNA type breakdowns
  - Full-text search across sequences, names, annotations
  - Expression heatmap with hierarchical clustering
  - Volcano plot for differential expression
  - ncRNA interaction network (Cytoscape.js)
  - RNA secondary structure visualization (custom SVG with dot-bracket parser)
  - CSVs export (ncRNA data and expression matrix)
  - Internationalization (English / 中文)
- RESTful API (FastAPI)
  - `/api/stats` — database statistics by type, species, tissue, condition
  - `/api/species` — species listing with ncRNA counts
  - `/api/search` — full-text search with type, species, family filters
  - `/api/expression/heatmap` — expression matrix data
  - `/api/expression/volcano/{id}` — differential expression data
  - `/api/function/{id}` — functional annotation (GO, KEGG, targets)
  - `/api/download/ncrnas` — ncRNA data CSV export
  - `/api/download/expressions` — expression data CSV export
- Docker Compose deployment (PostgreSQL + FastAPI + Nginx)
- Comprehensive user manual (OPERATION_MANUAL.md, English + 中文)
- MIT License
