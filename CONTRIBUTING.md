# Contributing to Forest Tree ncRNA Database

Thank you for your interest in contributing! This document outlines how to set up your development environment and submit contributions.

## Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md). Please read it before participating.

## Getting Started

### Prerequisites

- **Python 3.10+** with pip
- **Node.js 18+** with npm
- **Git**

### Development Setup

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/forest-tree-ncrna-db.git
cd forest-tree-ncrna-db

# Backend setup
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Frontend setup
cd ../frontend
npm install
```

### Running in Development

```bash
# Terminal 1 — Backend (from project root)
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2 — Frontend (from project root)
cd frontend
npm run dev
```

The app will be available at:
- **Frontend**: http://localhost:5173
- **API docs**: http://localhost:8000/docs

Or use the provided scripts:
- **Windows**: `start-dev.bat`
- **Linux/macOS**: `./start-dev.sh`

### Using Docker

```bash
docker compose up -d
```

## Project Structure

```
├── backend/               # FastAPI + SQLAlchemy backend
│   ├── app/
│   │   ├── models/        # SQLAlchemy ORM models
│   │   ├── schemas/       # Pydantic request/response schemas
│   │   ├── routers/       # API route handlers
│   │   ├── config.py      # Application settings
│   │   ├── database.py    # Async engine & sessions
│   │   └── seed.py        # Demo data seeder
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/              # Vue 3 + TypeScript frontend
│   ├── src/
│   │   ├── views/         # Page components
│   │   ├── components/    # Reusable components
│   │   ├── stores/        # Pinia state management
│   │   ├── api/           # Axios API client
│   │   └── types/         # TypeScript type definitions
│   └── package.json
├── docker-compose.yml     # Multi-service Docker setup
├── nginx.conf             # Production nginx config
└── README.md
```

## How to Contribute

### Reporting Bugs

1. Check the [existing issues](https://github.com/YOUR_USERNAME/forest-tree-ncrna-db/issues) to avoid duplicates.
2. Open a new issue with:
   - A clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - Your environment (OS, browser, Python/Node versions)

### Suggesting Features

Open an issue with the "enhancement" label. Describe:
- The problem your feature solves
- Your proposed solution
- Any alternatives you've considered

### Pull Requests

1. Fork the repository and create a branch from `main`.
2. Make your changes, following the existing code style.
3. Add tests if applicable.
4. Ensure the app runs correctly (`start-dev.bat` or `./start-dev.sh`).
5. Update documentation if needed.
6. Submit a pull request with a clear description of the changes.

### Commit Messages

- Use present tense ("Add feature" not "Added feature")
- Keep the first line under 72 characters
- Reference issues with `#123` when relevant

## Code Style

- **Python**: Follow PEP 8. Use type hints where practical.
- **TypeScript/Vue**: Follow the existing patterns. All new Vue components should use `<script setup lang="ts">`.

## Adding New Species Data

The database seeder is in `backend/app/seed.py`. To contribute new forest tree ncRNA data:

1. Add species entries to `SPECIES_DATA` with scientific name, common name, and genome reference DOI/URL.
2. For species-specific miRNAs, add a new data block following the pattern of `PICEA_SPECIFIC_MIRNAS` or `CONIFER_SPECIFIC_MIRNAS`.
3. New lncRNA/circRNA templates can be added to the respective `_TEMPLATES` lists.
4. Ensure all data has proper citations to published literature.

## Questions?

Open a [discussion](https://github.com/YOUR_USERNAME/forest-tree-ncrna-db/discussions) or email the maintainers.

Thank you for contributing! 🌲
