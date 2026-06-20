# 🌳 Forest Tree ncRNA Database

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)](https://www.python.org/)
[![Vue](https://img.shields.io/badge/Vue-3.x-42b883.svg)](https://vuejs.org/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

> 📖 **User Manual**: See [OPERATION_MANUAL.md](OPERATION_MANUAL.md) for detailed usage guide (English / 中文)

An interactive database website for forest tree non-coding RNAs (ncRNAs), inspired by **deepBase v3.0** and **ENSURE**. Provides comprehensive browsing, searching, visualization, and download of ncRNA data across **18 forest tree species**.

## Features

- **18 Forest Tree Species**: From angiosperms (Populus, Eucalyptus, Quercus, Betula, Fagus, Castanea, Juglans, Robinia, Alnus, Tectona) to gymnosperms (Pinus, Picea, Pseudotsuga, Larix, Abies)
- **4 ncRNA Types**: miRNA (332), lncRNA (119), tRF (86), circRNA (91) — 628 total
- **Interactive Visualizations**:
  - Expression heatmaps across tissues and conditions
  - Volcano plots for differential expression analysis
  - Co-expression networks (ncRNA–target gene interactions)
  - RNA secondary structure diagrams
- **RESTful API**: FastAPI backend with full OpenAPI documentation
- **Data Export**: Download sequences as FASTA or expression data as CSV
- **Docker Deployment**: One-command setup with Docker Compose

## Tech Stack

| Layer    | Technology                          |
| -------- | ----------------------------------- |
| Backend  | Python 3.12, FastAPI, SQLAlchemy 2.0 (async), PostgreSQL 16 |
| Frontend | Vue 3, TypeScript, Element Plus, ECharts, Cytoscape.js |
| Deploy   | Docker Compose, Nginx               |

## Quick Start

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose
- Or: Python 3.12+, Node.js 20+, PostgreSQL 16

### With Docker (Recommended)

```bash
# Clone or navigate to the project directory
cd D:\AI20266

# Start all services
docker-compose up --build

# The application will be available at:
#   Frontend: http://localhost
#   API Docs: http://localhost:8000/docs
#   API:      http://localhost:8000/api
```

The database will be automatically created and seeded with demo data on first startup.

### Manual Setup (Development)

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or: venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Set environment variables (or create .env file)
export DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/ncrna_db"
export DEBUG=true

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server (proxies /api to backend)
npm run dev

# Frontend will be at http://localhost:5173
```

## API Endpoints

| Method | Endpoint                              | Description                    |
| ------ | ------------------------------------- | ------------------------------ |
| GET    | `/api/health`                         | Health check                   |
| GET    | `/api/stats`                          | Database summary statistics    |
| GET    | `/api/species`                        | List all tree species          |
| GET    | `/api/search?q=&type=&species_id=`   | Search ncRNAs                  |
| GET    | `/api/ncrna/{id}`                     | ncRNA detail with annotations  |
| GET    | `/api/ncrna/{id}/expression`          | Expression records             |
| GET    | `/api/ncrna/{id}/function`            | Functional annotation          |
| GET    | `/api/ncrna/{id}/network`             | Co-expression network          |
| GET    | `/api/expression/heatmap`             | Expression matrix for heatmap  |
| GET    | `/api/expression/volcano/{id}`        | Volcano plot data              |
| GET    | `/api/download/ncrna?format=csv`     | Download ncRNA data            |
| GET    | `/api/download/expression`            | Download expression data       |
| GET    | `/api/tissues`                        | List distinct tissues          |
| GET    | `/api/conditions`                     | List distinct conditions       |

Full interactive docs at `http://localhost:8000/docs`.

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Settings
│   │   ├── database.py          # Async SQLAlchemy setup
│   │   ├── models/              # ORM models (Species, NcRNA, Expression, etc.)
│   │   ├── schemas/             # Pydantic request/response schemas
│   │   ├── routers/             # API route handlers
│   │   └── seed.py              # Demo data seeder
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── main.ts              # Vue app entry
│   │   ├── App.vue              # Root component
│   │   ├── router/              # Vue Router config
│   │   ├── stores/              # Pinia state management
│   │   ├── api/                 # Axios API client
│   │   ├── types/               # TypeScript interfaces
│   │   ├── views/               # Page components
│   │   └── components/          # Reusable components
│   ├── Dockerfile
│   └── nginx-frontend.conf
├── docker-compose.yml
├── nginx.conf
└── README.md
```

## Demo Data

The seed script populates the database with:
- **5 forest tree species** with genome references
- **~50 ncRNAs** across miRNA, lncRNA, tRF, and circRNA types
- **~300 expression records** across tissues (leaf, root, xylem, cambium, etc.) and conditions (normal, drought, cold, heat, salt, etc.)
- **~35 functional annotations** with GO terms, KEGG pathways, and target genes
- **4 experiments** with GEO/SRA metadata

## License

This project is provided for educational and research purposes.
