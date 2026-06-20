"""
FastAPI application entry point.
Wires together all routers, CORS middleware, and database initialization.
Run with: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.config import settings
from app.database import create_tables, run_migrations
from app.limiter import limiter


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: run migrations or create tables on startup."""
    # Try Alembic migrations first; fall back to create_all for dev convenience
    use_migrations = settings.debug is False
    if use_migrations:
        migrated = await run_migrations()
        if migrated:
            print("[OK] Database migrated via Alembic")
        else:
            print("[INFO] No alembic.ini found, using create_all for dev")
            await create_tables()
    else:
        await create_tables()

    # Optionally seed the database with demo data (only in debug mode)
    if settings.debug:
        from app.database import async_session_factory
        from app.seed import seed_database
        async with async_session_factory() as db:
            await seed_database(db)

    yield


app = FastAPI(
    title=settings.app_name,
    description="Interactive database for forest tree non-coding RNAs (ncRNAs) — miRNA, lncRNA, tRF, circRNA",
    version="1.0.0",
    lifespan=lifespan,
)

# ── Rate limiting ────────────────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── Secure headers ───────────────────────────────────────────────
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    return response

# ── Compression ──────────────────────────────────────────────────
app.add_middleware(GZipMiddleware, minimum_size=1000)

# ── CORS ─────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register routers ─────────────────────────────────────────────

from app.routers import stats, species, search, expression, function, download

app.include_router(stats.router)
app.include_router(species.router)
app.include_router(search.router)
app.include_router(expression.router)
app.include_router(function.router)
app.include_router(download.router)


@app.get("/")
async def root():
    """API root — redirects to docs."""
    return {
        "app": settings.app_name,
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
    }
