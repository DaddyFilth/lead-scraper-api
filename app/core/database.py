"""Database configuration - HARDENED VERSION."""
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy import event, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import settings

logger = logging.getLogger(__name__)

# =============================================================================
# ENGINE CONFIGURATION
# =============================================================================

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,  # NEVER enable echo in production (leaks queries/credentials)
    echo_pool="warning",  # Only log pool warnings
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    pool_pre_ping=True,  # Validate connections before use
    pool_recycle=3600,   # Recycle connections after 1 hour
    pool_timeout=30,
    connect_timeout=10,
)

# Connection pool monitoring
@event.listens_for(engine.sync_engine, "checkout")
def receive_checkout(dbapi_connection, connection_record, connection_proxy):
    logger.debug("Connection checked out from pool")

@event.listens_for(engine.sync_engine, "checkin")
def receive_checkin(dbapi_connection, connection_record):
    logger.debug("Connection returned to pool")

async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# =============================================================================
# SESSION UTILITIES
# =============================================================================

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency injector for FastAPI - provides DB session per request."""
    async with async_session_maker() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

async def execute_with_retry(session: AsyncSession, statement, max_retries: int = 3):
    """Execute query with exponential backoff retry."""
    import asyncio
    last_exception = None
    
    for attempt in range(max_retries):
        try:
            result = await session.execute(statement)
            await session.commit()
            return result
        except SQLAlchemyError as e:
            last_exception = e
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt
                logger.warning(f"Database error, retrying in {wait_time}s: {str(e)[:100]}")
                await asyncio.sleep(wait_time)
            else:
                logger.error(f"Database error after {max_retries} retries: {str(e)}")
                raise
        except Exception as e:
            logger.error(f"Non-database error: {str(e)}")
            raise
    
    raise last_exception

# =============================================================================
# INITIALIZATION
# =============================================================================

async def init_db() -> None:
    """Create database tables on startup - PROTECTED FOR PRODUCTION."""
    from app.models import Base
    
    if settings.ENVIRONMENT not in ["development", "test"]:
        logger.info("Skipping table creation in %s environment - use Alembic migrations", settings.ENVIRONMENT)
        return
    
    logger.info("Creating database tables (development mode only)...")
    
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables created successfully")
    except SQLAlchemyError as e:
        logger.warning("Table creation skipped or failed: %s", str(e)[:200])

async def close_db() -> None:
    """Dispose of engine connections - call on application shutdown."""
    logger.info("Disposing database connection pool...")
    await engine.dispose()
    logger.info("Database connections disposed successfully")

async def check_database_health() -> dict:
    """Check database connectivity for health endpoint."""
    try:
        async with async_session_maker() as session:
            result = await session.execute(text("SELECT 1"))
            result.fetchone()
            
            pool = engine.pool
            return {
                "status": "healthy",
                "pool_stats": {
                    "size": pool.size(),
                    "checkedout": pool.checkedout(),
                    "overflow": pool.overflow(),
                    "checkedin": pool.checkedin(),
                }
            }
    except SQLAlchemyError as e:
        return {"status": "unhealthy", "error": str(e)[:500]}
    except Exception as e:
        return {"status": "unknown", "error": str(e)[:500]}
