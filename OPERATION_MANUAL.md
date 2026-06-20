# 🌳 Forest Tree ncRNA Database — Operation Manual

> Version 1.0 | June 2026  
> A comprehensive interactive database for non-coding RNAs in forest tree species

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [Installation & Deployment](#2-installation--deployment)
3. [Database Structure](#3-database-structure)
4. [User Interface Guide](#4-user-interface-guide)
5. [REST API Reference](#5-rest-api-reference)
6. [Visualization Components](#6-visualization-components)
7. [Data Download Guide](#7-data-download-guide)
8. [Internationalization](#8-internationalization)
9. [Development Guide](#9-development-guide)
10. [Troubleshooting](#10-troubleshooting)

---

## 1. System Overview

### 1.1 What is this database?

The Forest Tree ncRNA Database is an interactive web application for browsing, searching, visualizing, and downloading non-coding RNA (ncRNA) data from forest tree species. It integrates four major ncRNA types across 18 economically and ecologically important tree species.

### 1.2 ncRNA Types

| Type | Full Name | Typical Length | Biological Role |
|------|-----------|---------------|-----------------|
| **miRNA** | microRNA | ~21 nt | Post-transcriptional gene silencing; development and stress response |
| **lncRNA** | Long non-coding RNA | >200 nt | Chromatin remodeling, transcriptional regulation, miRNA sponging |
| **tRF** | tRNA-derived fragment | 15–40 nt | Translation inhibition, stress signaling, systemic communication |
| **circRNA** | Circular RNA | 200–1000 nt | miRNA sponge, protein scaffold, transcriptional regulation |

### 1.3 Tree Species

| # | Scientific Name | Common Name | Genome Reference |
|---|----------------|-------------|------------------|
| 1 | *Populus trichocarpa* | Black cottonwood / Poplar | Phytozome v4.1 |
| 2 | *Eucalyptus grandis* | Rose gum | Phytozome v2.0 |
| 3 | *Pinus taeda* | Loblolly pine | TreeGenesDB |
| 4 | *Quercus robur* | English oak | Oak Genome Project |
| 5 | *Betula pendula* | Silver birch | Nature Genetics 2017 |
| 6 | *Picea abies* | Norway spruce | ConGenIE |
| 7 | *Salix purpurea* | Purple willow | Phytozome v5.1 |
| 8 | *Fraxinus excelsior* | European ash | Nature 2017 |
| 9 | *Pseudotsuga menziesii* | Douglas fir | TreeGenesDB |
| 10 | *Fagus sylvatica* | European beech | Nature 2022 |
| 11 | *Castanea mollissima* | Chinese chestnut | GigaScience 2019 |
| 12 | *Juglans regia* | Persian walnut | Plant Journal 2017 |
| 13 | *Robinia pseudoacacia* | Black locust | Plant Journal 2020 |
| 14 | *Populus euphratica* | Euphrates poplar | Horticulture Res 2020 |
| 15 | *Alnus glutinosa* | Black alder | Plant Journal 2022 |
| 16 | *Larix kaempferi* | Japanese larch | Horticulture Res 2024 |
| 17 | *Tectona grandis* | Teak | Horticulture Res 2024 |
| 18 | *Abies alba* | Silver fir | Conifer Science |

### 1.4 Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| **Backend** | Python + FastAPI | 3.12 / 0.115 |
| **ORM** | SQLAlchemy (async) | 2.0 |
| **Database** | PostgreSQL 16 / SQLite | — |
| **Frontend** | Vue 3 + TypeScript | 3.5 |
| **UI Library** | Element Plus | 2.8 |
| **Charts** | ECharts | 5.5 |
| **Networks** | Cytoscape.js | 3.30 |
| **i18n** | vue-i18n | 9.x |
| **Deployment** | Docker Compose + Nginx | — |

### 1.5 Database Scale

| Metric | Count |
|--------|-------|
| Total ncRNAs | **628** |
| miRNAs (with real miRBase sequences) | 332 |
| lncRNAs (from published research) | 119 |
| tRFs (with real tRNA fragment sequences) | 86 |
| circRNAs | 91 |
| Expression records | 4,480 |
| Functional annotations | 484 |
| Experiments (real GEO/SRA accessions) | 13 |
| miRNA families (conserved + species-specific) | 45+ |
| Tissues sampled | 15 |
| Experimental conditions | 10 |

---

## 2. Installation & Deployment

### 2.1 Prerequisites

| Requirement | Recommended Version | Notes |
|-------------|--------------------|-------|
| Docker + Docker Compose | Latest | **Recommended** — one-command setup |
| Python | 3.12+ | Only for manual setup |
| Node.js | 20+ | Only for manual setup |
| PostgreSQL | 16 | Only for manual setup |

### 2.2 Docker Deployment (Recommended)

```bash
# 1. Navigate to the project directory
cd D:\AI20266

# 2. Build and start all services
docker-compose up --build

# 3. Access the application
#    Frontend:  http://localhost
#    API Docs:  http://localhost:8000/docs
#    API:       http://localhost:8000/api
```

**Docker Compose services:**

| Service | Container Name | Port | Description |
|---------|---------------|------|-------------|
| `postgres` | ncrna-postgres | 5432 | PostgreSQL 16 database |
| `backend` | ncrna-backend | 8000 | FastAPI application |
| `frontend` | ncrna-frontend | 80 | Vue 3 SPA served by Nginx |

**Docker commands:**

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (reset database)
docker-compose down -v

# View logs
docker-compose logs -f backend

# Rebuild a specific service
docker-compose up --build backend
```

### 2.3 Manual Setup (Development)

#### Backend

```bash
cd backend

# 1. Create Python virtual environment
python -m venv venv

# 2. Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Install dependencies
pip install fastapi "uvicorn[standard]" "sqlalchemy[asyncio]" aiosqlite pydantic pydantic-settings

# 4. Set environment variables (create .env file)
DATABASE_URL=sqlite+aiosqlite:///./ncrna.db    # SQLite for development
# DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/ncrna_db  # PostgreSQL for production
DEBUG=true

# 5. Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The database is automatically created and seeded with demo data on first startup.  
To reset: delete `ncrna.db` and restart.

#### Frontend

```bash
cd frontend

# 1. Install dependencies
npm install

# 2. Start development server
npm run dev

# 3. Access at http://localhost:5173
#    The Vite dev server proxies /api requests to http://localhost:8000
```

#### Production Build

```bash
cd frontend

# 1. Type-check and build
npm run build

# 2. Preview the production build
npm run preview
```

### 2.4 Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite+aiosqlite:///./ncrna.db` | Async database connection URL |
| `DATABASE_URL_SYNC` | `sqlite:///./ncrna.db` | Sync database URL (migrations) |
| `DEBUG` | `true` | Enable debug mode (auto-seed, SQL logging) |
| `CORS_ORIGINS` | `["*"]` | Allowed CORS origins (JSON array) |
| `APP_NAME` | `Forest Tree ncRNA Database` | Application display name |

---

## 3. Database Structure

### 3.1 Entity Relationship Diagram

```
┌──────────────┐       ┌──────────────────────┐       ┌──────────────────┐
│   Species    │       │       NcRNA          │       │   Functional     │
│              │1    * │                      │1    1 │   Annotation     │
│  id (PK)     │──────▶│  id (PK)             │──────▶│  id (PK)         │
│  name        │       │  name                │       │  ncRNA_id (FK,U)  │
│  common_name │       │  sequence (TEXT)     │       │  go_terms (JSON) │
│  genome_ref  │       │  type (miRNA/lncRNA/ │       │  kegg_pathways   │
│  created_at  │       │        tRF/circRNA)  │       │  predicted_func  │
└──────────────┘       │  family              │       │  target_genes    │
                       │  species_id (FK)     │       │  subcell_local   │
                       │  length              │       │  created_at      │
                       │  annotation          │       └──────────────────┘
                       │  genomic_location    │
                       │  secondary_structure │       ┌──────────────────┐
                       │  created_at          │       │   Experiment     │
                       └──────────┬───────────┘       │                  │
                                  │1              * │  id (PK)         │
                                  │       ┌─────────│  accession (U)   │
                                  │       │         │  title           │
                                  │       │         │  description     │
                                  │       │         │  source (GEO/SRA)│
                                  │       │         │  pub_date        │
                                  │       │         └────────┬─────────┘
                                  ▼       ▼                  │
                       ┌──────────────────────┐              │
                       │    Expression        │             *│
                       │                      │              │
                       │  id (PK)             │◄─────────────┘
                       │  ncRNA_id (FK)       │
                       │  experiment_id (FK)  │
                       │  tissue              │
                       │  developmental_stage │
                       │  condition           │
                       │  expression_value    │
                       │  expression_unit     │
                       │  sample_id           │
                       │  log2_fold_change    │
                       │  p_value             │
                       └──────────────────────┘
```

### 3.2 Model Details

#### Species
| Column | Type | Description |
|--------|------|-------------|
| `id` | Integer (PK) | Auto-incrementing primary key |
| `name` | String(100) | Scientific name (unique) |
| `common_name` | String(200) | Common English name |
| `genome_reference` | String(500) | URL to reference genome |
| `created_at` | DateTime | Auto-set timestamp |

#### NcRNA
| Column | Type | Description |
|--------|------|-------------|
| `id` | Integer (PK) | Auto-incrementing primary key |
| `name` | String(100) | ncRNA identifier (e.g., mir156_Pop) |
| `sequence` | Text | RNA sequence (A, U, G, C) |
| `type` | String(20) | One of: miRNA, lncRNA, tRF, circRNA |
| `family` | String(50) | Conserved family (e.g., MIR156, MIR169) |
| `species_id` | Integer (FK) | Foreign key to Species |
| `length` | Integer | Sequence length in nucleotides |
| `annotation` | Text | Functional description |
| `genomic_location` | String(200) | Chromosome coordinates |
| `secondary_structure` | Text | Dot-bracket notation |
| `created_at` | DateTime | Auto-set timestamp |

#### Expression
| Column | Type | Description |
|--------|------|-------------|
| `id` | Integer (PK) | Auto-incrementing primary key |
| `ncRNA_id` | Integer (FK) | Foreign key to NcRNA |
| `experiment_id` | Integer (FK) | Foreign key to Experiment |
| `tissue` | String(100) | Tissue type (leaf, xylem, etc.) |
| `developmental_stage` | String(100) | Stage (seedling, mature, etc.) |
| `condition` | String(100) | Treatment condition |
| `expression_value` | Float | Expression level |
| `expression_unit` | String(10) | FPKM, RPM, or TPM |
| `sample_id` | String(100) | Sample identifier |
| `log2_fold_change` | Float | Differential expression (log2FC) |
| `p_value` | Float | Statistical significance |

#### FunctionalAnnotation
| Column | Type | Description |
|--------|------|-------------|
| `id` | Integer (PK) | Auto-incrementing primary key |
| `ncRNA_id` | Integer (FK, Unique) | One-to-one with NcRNA |
| `go_terms` | JSON | Array of GO term objects |
| `kegg_pathways` | JSON | Array of KEGG pathway objects |
| `predicted_function` | Text | Human-readable function prediction |
| `target_genes` | JSON | Array of target gene objects |
| `subcellular_localization` | String(200) | Predicted cellular location |

#### Experiment
| Column | Type | Description |
|--------|------|-------------|
| `id` | Integer (PK) | Auto-incrementing primary key |
| `accession` | String(50) | GEO/SRA accession (unique) |
| `title` | String(300) | Experiment title |
| `description` | Text | Detailed description |
| `source` | String(50) | Repository (GEO, SRA) |
| `pub_date` | Date | Publication date |

### 3.3 Supported Tissues

`leaf`, `root`, `xylem`, `phloem`, `cambium`, `bud`, `flower`, `seed`, `bark`, `shoot_tip`, `root_tip`, `stem`, `petiole`, `apical_meristem`, `lateral_root`

### 3.4 Supported Conditions

`normal`, `drought`, `cold`, `heat`, `salt`, `pathogen_infection`, `low_nitrogen`, `low_phosphate`, `mechanical_stress`, `wounding`

### 3.5 Developmental Stages

`embryo`, `seedling`, `juvenile`, `mature`, `senescent`, `dormant`

---

## 4. User Interface Guide

### 4.1 Navigation Bar

The top navigation bar is always visible and contains:

```
┌─────────────────────────────────────────────────────────────────────────┐
│ 🌳 Forest Tree ncRNA DB    Home  Browse  Download  [🔍 Search...] [🌍 EN]│
└─────────────────────────────────────────────────────────────────────────┘
```

- **Logo** (🌳 Forest Tree ncRNA DB): Click to return to the homepage
- **Home**: Database overview with statistics
- **Browse**: Filterable, sortable table of all ncRNAs
- **Download**: Bulk data export forms
- **Search bar**: Search by name, family, annotation, or partial sequence. Press Enter or click Search
- **Language toggle** (🌍 EN / 中): Switch between English and Simplified Chinese. Preference is saved in your browser

### 4.2 Home Page (`/`)

The home page provides an overview of the entire database:

#### Hero Section
- Gradient banner with database title and description
- Large search input for quick access — type a query and press Enter
- Clicking "Search Database" navigates to the Browse page with results

#### Database Overview (Stats Cards)
- **Total ncRNAs** — total count of all ncRNA entries
- **Tree Species** — number of species in the database
- **Experiments** — number of experimental datasets
- **Type-specific cards** — count per ncRNA type (clickable — filters browse by that type)

#### Browse by RNA Type
Four interactive cards, one for each ncRNA type:
- **miRNA** 🧬 — Description and biology
- **lncRNA** 📜 — Description and biology
- **tRF** 🔬 — Description and biology
- **circRNA** ⭕ — Description and biology

Each card is clickable and navigates to Browse with the type filter applied.

#### Forest Tree Species
- Cards showing each species with common name, scientific name, and ncRNA count

### 4.3 Browse Page (`/browse`)

The primary data exploration interface:

```
┌────────────────────────────────────────────────────────────┐
│ Browse ncRNAs                                              │
│                                                            │
│ [Filter by type ▼]  [Filter by species ▼]  [Clear Filters] │
│                                          274 results found  │
│                                                            │
│ ┌──────────────────────────────────────────────────────────┐│
│ │ ID │ Name       │ Type  │ Family  │ Species    │ ...    ││
│ ├────┼────────────┼───────┼─────────┼────────────┼────────┤│
│ │ 1  │ mir156_Pop │ miRNA │ MIR156  │ Populus... │ ...    ││
│ │ 2  │ miR159_Pop │ miRNA │ MIR159  │ Populus... │ ...    ││
│ │ ...│            │       │         │            │        ││
│ └──────────────────────────────────────────────────────────┘│
│                                                            │
│   Total 274  [10/page ▼]  ◀ 1 2 3 ... 14 ▶  Go to: [__]  │
└────────────────────────────────────────────────────────────┘
```

#### Features:
- **Filter dropdowns**: Filter by ncRNA type (miRNA/lncRNA/tRF/circRNA) and/or species
- **Family column**: Shows conserved miRNA family tags (e.g., MIR156, MIR169). Only populated for miRNAs
- **Type badges**: Color-coded tags (blue=miRNA, red=lncRNA, orange=tRF, green=circRNA)
- **Clickable names**: Each ncRNA name is a link to its detail page
- **Sortable columns**: Click column headers to sort (ID, Name, Species, Length)
- **Pagination**: Navigate through results; choose 10, 20, 50, or 100 items per page
- **Overflow tooltips**: Long annotations show a tooltip on hover
- **Auto-search**: Filters apply with a 300ms debounce after selection change

### 4.4 Detail Page (`/ncrna/:id`)

The most feature-rich page with four tab panels:

#### Tab: Overview
```
┌────────────────────────────────────────────────────────┐
│ mir156_Pop  [miRNA] [MIR156]                           │
│ Species: Populus trichocarpa | Length: 21 nt            │
│                                                        │
│ ┌─ Descriptions ──────────────────────────────────────┐│
│ │ Name      │ mir156_Pop                             ││
│ │ Type      │ miRNA                                  ││
│ │ Family    │ MIR156                                 ││
│ │ Species   │ Populus trichocarpa                    ││
│ │ Length    │ 21 nt                                  ││
│ │ Location  │ chr3:12450000-12450021                 ││
│ │ Annotation│ Targets SPL transcription factors...   ││
│ └────────────────────────────────────────────────────┘│
│                                                        │
│ Expression Summary (4 stat cards)                      │
│ Functional Annotation (predicted function, localization)│
└────────────────────────────────────────────────────────┘
```

#### Tab: Expression
- **Expression Heatmap**: Color-coded grid showing expression values across tissues. Red = high, blue = low. Includes:
  - Tooltips showing exact values on hover
  - Color scale legend
  - Save as PNG button
  - Y-axis slider for datasets with >20 ncRNAs
- **Volcano Plot**: Scatter plot showing differential expression:
  - X-axis: log₂ fold change
  - Y-axis: -log₁₀(p-value)
  - Red points: significantly up-regulated
  - Blue points: significantly down-regulated
  - Gray points: not significant
  - Dashed lines: log₂FC = ±1 and p = 0.05 thresholds
  - Hover: shows ncRNA name and exact values
- **Expression Records Table**: Detailed expression measurements showing tissue, developmental stage, condition, expression value, fold change, p-value, and experiment accession

#### Tab: Function & Network
- **GO Terms**: Interactive tag cloud of Gene Ontology annotations with evidence codes (hover for details)
- **KEGG Pathways**: Table of metabolic/signaling pathways with IDs, names, and descriptions
- **Target Genes**: Table of predicted target genes with:
  - Gene ID and name (e.g., MYB46, CesA7, PAL1)
  - Prediction score as a progress bar (green > 0.8, orange < 0.8)
- **Co-expression Network**: Interactive Cytoscape.js network graph:
  - Red center node: the queried ncRNA
  - Blue surrounding nodes: target genes (size = prediction score)
  - Gray edges: correlation strength (thickness = weight)
  - **Click a node**: highlights its neighborhood (others dim)
  - **Click background**: resets highlighting
  - Mouse wheel: zoom in/out
  - Drag: pan the canvas

#### Tab: Sequence & Structure
- **RNA Sequence**: Full nucleotide sequence in monospace font with scroll
- **Copy Sequence** button — copies to clipboard
- **Secondary Structure**: SVG visualization of dot-bracket notation:
  - Color-coded nucleotides: A=red, U=blue, G=orange, C=green
  - Arc connections showing base pairs (color depth = nesting level)
  - Paired positions shown in **bold**
  - Position markers and 5′/3′ labels
  - Stats panel: length, base pair count, GC content, per-base composition
  - Scrollable for long sequences
- **Download FASTA** button: exports the ncRNA in FASTA format

### 4.5 Download Page (`/download`)

Three card sections for data export:

```
┌──────────────────────────────────────────────────────────┐
│ Download Data                                            │
│                                                          │
│ ┌─ Download ncRNA Data ─────────────────────────────────┐│
│ │ ncRNA Type: [All types ▼]                             ││
│ │ Species:    [All species ▼]                           ││
│ │ Format:     ○ CSV (metadata + sequences)              ││
│ │             ○ FASTA (sequences only)                  ││
│ │ [Download ncRNA Data]                                 ││
│ └──────────────────────────────────────────────────────┘│
│                                                          │
│ ┌─ Download Expression Data ────────────────────────────┐│
│ │ ncRNA IDs: [1,2,5 (leave blank for all)    ]         ││
│ │ Tissue:    [e.g., leaf, root (optional)     ]         ││
│ │ Condition: [e.g., drought, normal (optional)]         ││
│ │ [Download Expression Data (CSV)]                      ││
│ └──────────────────────────────────────────────────────┘│
│                                                          │
│ ┌─ API Access ──────────────────────────────────────────┐│
│ │ All data available via REST API. See API docs.        ││
│ │ /api  |  /search  |  /ncrna/{id}  |  /download/...   ││
│ └──────────────────────────────────────────────────────┘│
└──────────────────────────────────────────────────────────┘
```

**Download Formats:**

| Format | Content | File Extension |
|--------|---------|----------------|
| CSV (ncRNA) | Columns: id, name, type, family, length, species, annotation, genomic_location, sequence | `.csv` |
| FASTA (ncRNA) | Header: `>name|type|species|length=N` followed by wrapped sequence | `.fasta` |
| CSV (Expression) | Columns: id, ncRNA_id, ncRNA_name, ncRNA_type, tissue, stage, condition, value, unit, log2FC, p_value, sample_id | `.csv` |

---

## 5. REST API Reference

### 5.1 Base URL

```
http://localhost:8000/api
```

### 5.2 Endpoints

#### Health & Stats

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check |
| `GET` | `/api/stats` | Database summary statistics |

**Example: `/api/stats` Response**
```json
{
  "total_ncrnas": 274,
  "total_species": 8,
  "total_experiments": 8,
  "by_type": {
    "miRNA": 145,
    "lncRNA": 49,
    "tRF": 38,
    "circRNA": 42
  },
  "by_species": {
    "Populus trichocarpa": 34,
    "Eucalyptus grandis": 35,
    ...
  }
}
```

#### Species

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/species` | List all tree species with ncRNA counts |
| `GET` | `/api/species/{id}` | Get species detail by ID |

#### Search & Browse

| Method | Endpoint | Parameters | Description |
|--------|----------|-----------|-------------|
| `GET` | `/api/search` | `q`, `type`, `species_id`, `tissue`, `page`, `size` | Search ncRNAs with filters and pagination |
| `GET` | `/api/ncrna/{id}` | — | Full ncRNA detail with expression summary and functional annotation |

**Search Parameters:**

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `q` | string | Search by name, annotation, sequence, or family | `MIR156` |
| `type` | string | Filter by type | `miRNA` |
| `species_id` | int | Filter by species ID | `1` |
| `tissue` | string | Filter ncRNAs expressed in tissue | `xylem` |
| `page` | int | Page number (1-indexed) | `1` |
| `size` | int | Items per page (max 100) | `20` |

**Example:**
```bash
curl "http://localhost:8000/api/search?type=miRNA&species_id=1&page=1&size=10"
```

#### Expression

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/ncrna/{id}/expression` | Expression records for an ncRNA (optional: `?tissue=&condition=`) |
| `GET` | `/api/expression/heatmap` | Expression matrix for heatmap visualization (see parameters below) |
| `GET` | `/api/expression/volcano/{id}` | Volcano plot data comparing conditions |

**Heatmap Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `ncRNA_ids` | string | Comma-separated ncRNA IDs |
| `type` | string | Filter by ncRNA type |
| `species_id` | int | Filter by species |
| `tissues` | string | Comma-separated tissues |
| `condition` | string | Filter by condition |
| `max_items` | int | Max ncRNAs (default 50, max 200) |

**Volcano Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `condition` | string | `drought` | Condition to compare vs normal |

#### Function & Network

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/ncrna/{id}/function` | GO terms, KEGG pathways, target genes, predicted function |
| `GET` | `/api/ncrna/{id}/network` | Cytoscape.js network data (nodes + edges) |

#### Download

| Method | Endpoint | Parameters | Description |
|--------|----------|-----------|-------------|
| `GET` | `/api/download/ncrna` | `type`, `species_id`, `format` | Download ncRNAs as CSV or FASTA |
| `GET` | `/api/download/expression` | `ncRNA_ids`, `tissue`, `condition` | Download expression data as CSV |

#### Reference Data

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/tissues` | List distinct tissues |
| `GET` | `/api/conditions` | List distinct conditions |

### 5.3 Interactive API Documentation

Full interactive Swagger UI: **http://localhost:8000/docs**

Alternative ReDoc format: **http://localhost:8000/redoc**

### 5.4 Python API Client Example

```python
import httpx
import asyncio

BASE_URL = "http://localhost:8000/api"

async def search_ncrnas(query: str, ncrna_type: str = None):
    async with httpx.AsyncClient() as client:
        params = {"q": query, "size": 50}
        if ncrna_type:
            params["type"] = ncrna_type
        resp = await client.get(f"{BASE_URL}/search", params=params)
        resp.raise_for_status()
        return resp.json()

async def get_ncrna_detail(ncrna_id: int):
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{BASE_URL}/ncrna/{ncrna_id}")
        resp.raise_for_status()
        return resp.json()

# Usage
results = asyncio.run(search_ncrnas("MIR156", "miRNA"))
detail = asyncio.run(get_ncrna_detail(1))
```

### 5.5 JavaScript (Browser) Client Example

```javascript
// Search for miRNAs in Populus
const response = await fetch('/api/search?type=miRNA&species_id=1&size=20');
const data = await response.json();
console.log(`Found ${data.total} miRNAs`);

// Get detail for ncRNA ID #1
const detail = await fetch('/api/ncrna/1').then(r => r.json());
console.log(detail.name, detail.sequence);

// Download all miRNAs as FASTA
window.open('/api/download/ncrna?type=miRNA&format=fasta');
```

---

## 6. Visualization Components

### 6.1 Expression Heatmap

**Library**: ECharts (HeatmapChart)  
**Data source**: `/api/expression/heatmap`

The heatmap shows a color-coded matrix where:
- **Rows**: ncRNA names
- **Columns**: tissue types
- **Color**: expression level (blue = low, red = high)

**Features:**
- Color scale with "Low" / "High" labels
- Tooltips showing ncRNA name, tissue, and exact expression value
- Y-axis data zoom slider (appears when >20 ncRNAs)
- Save as PNG button (top-right)
- Auto-height calculation based on row count

### 6.2 Volcano Plot

**Library**: ECharts (ScatterChart)  
**Data source**: `/api/expression/volcano/{id}`

The volcano plot visualizes differential expression:
- Each point = one ncRNA of the same type
- **Red**: significantly up-regulated (log₂FC ≥ 1, p ≤ 0.05)
- **Blue**: significantly down-regulated (log₂FC ≤ −1, p ≤ 0.05)
- **Gray**: not significant

**Threshold lines:**
- Vertical dashed lines at log₂FC = ±1
- Horizontal dashed line at p = 0.05 (−log₁₀(0.05) ≈ 1.3)

**Tooltip**: ncRNA name, log₂FC, −log₁₀(p), significance label

### 6.3 Co-expression Network

**Library**: Cytoscape.js  
**Data source**: `/api/ncrna/{id}/network`

Interactive network graph showing ncRNA–target gene relationships:

- **Red central node**: the queried ncRNA (larger, bold label)
- **Blue nodes**: target genes (size proportional to prediction score)
- **Gray edges**: correlation → thickness maps to weight
- **Layout**: Concentric for small networks (≤10 nodes), force-directed (CoSE) for larger

**Interactions:**
- **Hover**: shows node details (name, type, score)
- **Click a node**: highlights its neighborhood; other nodes dim to 25% opacity
- **Click background**: resets highlighting
- **Scroll**: zoom in/out
- **Drag**: pan the canvas

### 6.4 Secondary Structure

**Library**: Custom SVG rendering  
**Data source**: dot-bracket notation from NcRNA model

Renders RNA secondary structure as:
- **Nucleotide grid**: color-coded characters (A=red, U=blue, G=orange, C=green)
- **Arc connections**: colored bezier curves showing base-pairing
  - Arc color depth increases with nesting level
  - Cross-row pairs use smooth cubic bezier curves
- **Paired positions**: displayed in **bold**
- **Position markers**: left-side numbering for each row
- **5′ and 3′ labels**: directional indicators
- **Stats panel**: length, base pairs, GC content, nucleotide composition
- **Scrollable**: max-height 600px with overflow for long sequences
- **Download**: exports dot-bracket + sequence as text file

---

## 7. Data Download Guide

### 7.1 Via Web Interface

1. Navigate to **Download** page
2. Select desired filters (type, species) and format (CSV/FASTA)
3. Click download button — file saves to your browser's download folder

### 7.2 Via API (Programmatic)

```bash
# Download all miRNAs as FASTA
curl -o mirnas.fasta "http://localhost:8000/api/download/ncrna?type=miRNA&format=fasta"

# Download all ncRNAs as CSV
curl -o all_ncrnas.csv "http://localhost:8000/api/download/ncrna?format=csv"

# Download Populus trichocarpa ncRNAs
curl -o populus.csv "http://localhost:8000/api/download/ncrna?species_id=1&format=csv"

# Download expression data for specific ncRNAs
curl -o expression.csv "http://localhost:8000/api/download/expression?ncRNA_ids=1,2,5,10"

# Download drought expression data from xylem
curl -o drought_xylem.csv "http://localhost:8000/api/download/expression?tissue=xylem&condition=drought"
```

### 7.3 FASTA Format

```
>mir156_Pop|miRNA|Populus trichocarpa|length=21
UGACAGAAGAGAGUGAGCAC
>miR159_Pop|miRNA|Populus trichocarpa|length=21
UUUGGAUUGAAGGGAGCUCUA
```

### 7.4 CSV Format (ncRNA)

```csv
id,name,type,family,length,species,annotation,genomic_location,sequence
1,mir156_Pop,miRNA,MIR156,21,Populus trichocarpa,"Targets SPL...",chr3:12450000-12450021,UGACAGAAGAGAGUGAGCAC
```

---

## 8. Internationalization

### 8.1 Switching Languages

The language switcher is located in the **top-right corner** of the navigation bar:
- **EN** → English
- **中** → Simplified Chinese (中文)

Click to toggle. The preference is saved in localStorage and persists across browser sessions.

### 8.2 Translation Coverage

All UI text is translated, including:
- Navigation, footer, and page titles
- All form labels, buttons, and placeholders
- Table column headers
- Chart tooltips, legends, and axis labels
- No-data and error messages
- RNA type descriptions
- Tissue, condition, and stage names
- API documentation text

### 8.3 Adding a New Language

1. Create a new locale file: `frontend/src/locales/fr.ts` (copy from `en.ts`)
2. Translate all string values
3. Register in `frontend/src/i18n.ts`:
```typescript
import fr from '@/locales/fr'

const i18n = createI18n({
  messages: { en, 'zh-CN': zhCN, fr },
  // ...
})
```
4. Update the language switcher in `AppHeader.vue`

---

## 9. Development Guide

### 9.1 Project Structure

```
D:\AI20266\
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point + lifespan
│   │   ├── config.py            # pydantic-settings configuration
│   │   ├── database.py          # Async SQLAlchemy engine + session
│   │   ├── models/              # ORM models (5 files)
│   │   │   ├── species.py
│   │   │   ├── ncrna.py
│   │   │   ├── expression.py
│   │   │   ├── experiment.py
│   │   │   └── functional.py
│   │   ├── schemas/             # Pydantic request/response models
│   │   │   ├── common.py
│   │   │   ├── ncrna.py
│   │   │   ├── expression.py
│   │   │   └── function.py
│   │   ├── routers/             # API route handlers (6 files)
│   │   │   ├── species.py
│   │   │   ├── stats.py
│   │   │   ├── search.py
│   │   │   ├── expression.py
│   │   │   ├── function.py
│   │   │   └── download.py
│   │   └── seed.py              # Database seeder (274 ncRNAs)
│   ├── requirements.txt
│   ├── Dockerfile
│   └── venv/
├── frontend/
│   ├── src/
│   │   ├── main.ts              # Vue app entry + plugins
│   │   ├── App.vue              # Root component (layout shell)
│   │   ├── i18n.ts              # vue-i18n configuration
│   │   ├── router/index.ts      # Vue Router (4 routes)
│   │   ├── locales/             # i18n translation files
│   │   │   ├── en.ts            # English
│   │   │   └── zh-CN.ts         # Simplified Chinese
│   │   ├── types/index.ts       # TypeScript interfaces
│   │   ├── api/                 # Axios API client modules
│   │   │   ├── client.ts        # Axios instance + interceptors
│   │   │   ├── search.ts        # Search + species + stats API
│   │   │   ├── expression.ts    # Expression + volcano + heatmap API
│   │   │   ├── function.ts      # Functional annotation + network API
│   │   │   └── download.ts      # Download API calls
│   │   ├── stores/              # Pinia state management
│   │   │   ├── search.ts        # Search state + pagination
│   │   │   ├── species.ts       # Species list
│   │   │   └── ncrna.ts         # Current ncRNA detail + related data
│   │   ├── views/               # Page components
│   │   │   ├── HomePage.vue     # Home page with stats + type cards
│   │   │   ├── BrowsePage.vue   # Filterable ncRNA table
│   │   │   ├── DetailPage.vue   # 4-tab ncRNA detail
│   │   │   └── DownloadPage.vue # CSV/FASTA export forms
│   │   └── components/
│   │       ├── layout/
│   │       │   ├── AppHeader.vue  # Nav bar + search + language
│   │       │   └── AppFooter.vue  # Footer with links
│   │       └── charts/
│   │           ├── ExpressionHeatmap.vue
│   │           ├── VolcanoPlot.vue
│   │           ├── CoexpressionNetwork.vue
│   │           └── SecondaryStructure.vue
│   ├── package.json
│   ├── vite.config.ts
│   ├── Dockerfile
│   └── nginx-frontend.conf
├── docker-compose.yml
├── nginx.conf
├── README.md
└── OPERATION_MANUAL.md          # This file
```

### 9.2 Adding a New Species

**Backend:** Add to `SPECIES_DATA` in `backend/app/seed.py`:
```python
{
    "name": "Your Species name",
    "common_name": "Common name",
    "genome_reference": "https://example.com/genome",
},
```
Delete `ncrna.db` and restart backend to re-seed.

**Frontend:** No changes needed — the species list is loaded dynamically from the API.

### 9.3 Adding a New ncRNA Type

1. **Backend model** (`models/ncrna.py`): update the `type` column comment
2. **Backend seed** (`seed.py`): add new type templates and seeding logic
3. **Backend routers**: add type to `VALID_TYPES` in `search.py`, `download.py`
4. **Frontend types** (`types/index.ts`): add to `NcRNAType` union type
5. **Frontend views**: add type color in `typeColors` in HomePage, BrowsePage, DetailPage
6. **Frontend BrowsePage**: add to `ncRNATypes` array
7. **Locales**: add type name and description to `en.ts` and `zh-CN.ts`

### 9.4 Running Tests

```bash
# Backend (from backend directory)
cd backend
source venv/Scripts/activate
python -m pytest

# Frontend (from frontend directory)
cd frontend
npx vue-tsc --noEmit    # TypeScript type checking
npm run build            # Production build verification
```

### 9.5 Database Management

```bash
# Reset database (SQLite)
rm backend/ncrna.db
# Restart backend — database will be auto-created and seeded

# Reset database (PostgreSQL)
docker-compose down -v   # Removes the postgres_data volume
docker-compose up --build  # Fresh start
```

---

## 10. Troubleshooting

### 10.1 Common Issues

| Symptom | Possible Cause | Solution |
|---------|---------------|----------|
| Backend won't start | Port 8000 in use | `lsof -i :8000` → kill the process |
| | Python 3.14 DLL errors | Use Python 3.12 as documented |
| | `UnicodeEncodeError` in seed | Check seed.py has no non-ASCII characters in print() |
| Frontend won't build | Missing npm packages | `cd frontend && npm install` |
| | TypeScript errors | `npx vue-tsc --noEmit` to check types |
| API returns 404 | Wrong base URL | Ensure `/api` prefix is included |
| | Router not registered | Check `main.py` includes all routers |
| Charts not rendering | ECharts not installed | `npm install echarts` (should be in package.json) |
| | Data is empty/null | Check browser console for API errors |
| | Null/NaN values | The chart components handle these as empty states |
| Language toggle doesn't work | i18n not initialized | Check `main.ts` includes `app.use(i18n)` |
| | Locale files missing | Verify `locales/en.ts` and `locales/zh-CN.ts` exist |
| Database not seeding | Old database exists | Delete `ncrna.db` and restart |
| | DB locked by another process | Stop all backend processes, delete DB, restart |

### 10.2 Logs

```bash
# Docker logs
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres

# Manual backend logs
# Visible in the terminal running uvicorn (with --reload flag)
# SQLAlchemy SQL logging is enabled when DEBUG=true

# Frontend dev logs
# Visible in the terminal running Vite
# Browser console (F12) for runtime errors
```

### 10.3 Quick Reset

```bash
# Full reset (Docker)
docker-compose down -v
docker-compose up --build

# Full reset (Manual)
rm backend/ncrna.db
# Restart backend, then:
cd frontend && npm run dev
```

### 10.4 Support

For issues, check:
1. Browser console (F12 → Console tab) for frontend errors
2. Backend terminal for server-side errors
3. Network tab (F12 → Network) to check API responses
4. API docs at `http://localhost:8000/docs` to test endpoints directly

---

## Appendix A: Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Enter` (in search) | Execute search |
| `Ctrl+C` | Copy selected text |
| `F5` | Refresh page |
| `F12` | Open browser developer tools |

## Appendix B: Browser Compatibility

| Browser | Minimum Version |
|---------|----------------|
| Chrome | 90+ |
| Firefox | 90+ |
| Edge | 90+ |
| Safari | 15+ |

---

*Document version 1.0 | Last updated: June 9, 2026*
