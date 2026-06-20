"""
Async SQLAlchemy database engine, session factory, and declarative base.
Uses asyncpg driver for PostgreSQL.
"""
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

# Async engine for FastAPI
engine = create_async_engine(settings.database_url, echo=settings.debug, future=True)

# Session factory — each request gets its own session via dependency
async_session_factory = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""
    pass


async def get_db() -> AsyncSession:
    """FastAPI dependency: yields an async database session per request."""
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def create_tables():
    """Create all tables defined in models. Called at application startup.

    For development/demo use. In production, use Alembic migrations instead
    (run `alembic upgrade head` before starting the app, or set USE_MIGRATIONS=true).
    """
    from app.models import species, ncrna, expression, experiment, functional  # noqa: F401
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def run_migrations():
    """Run Alembic migrations programmatically. For production use."""
    import os
    from alembic.config import Config
    from alembic import command

    alembic_ini = os.path.join(os.path.dirname(os.path.dirname(__file__)), "alembic.ini")
    if not os.path.exists(alembic_ini):
        return False

    alembic_cfg = Config(alembic_ini)
    async with engine.begin() as conn:
        await conn.run_sync(lambda sync_conn: command.upgrade(alembic_cfg, "head"))
    return True


async def drop_tables():
    """Drop all tables. Only for development / reset."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
