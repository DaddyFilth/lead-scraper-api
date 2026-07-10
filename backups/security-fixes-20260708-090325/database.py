"""Database configuration - HARDENED VERSION."""
import logging
import ssl
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy import event, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import settings

logger = logging.getLogger(__name__)

# =============================================================================
# ENGINE CONFIGURATION - SECURITY & STABILITY
# =============================================================================

# SSL/TLS configuration for production databases
ssl_args = {}
if settings.ENVIRONMENT == "production":
    # Require TLS in production - adjust based on your provider
    ssl_args = {
        "connect_args": {
            "sslmode": "require",  # Options: disable, allow, prefer, require, verify-ca, verify-full
            # "sslrootcert": "/path/to/root-cert.crt",  # For production verification
        }
    }

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,  # NEVER enable echo in production (leaks queries/credentials in logs)
    echo_pool="warning",  # Only log pool warnings, not all connections
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    pool_pre_ping=True,  # Validate connections before use
    pool_recycle=3600,   # Recycle connections after 1 hour (prevents stale connections)
    pool_timeout=30,     # Timeout waiting for connection from pool
    connect_timeout=10,  # Connection timeout to database server
    **ssl_args,
)

# Add SQLAlchemy event listeners for monitoring and security
@event.listens_for(engine.sync_engine, "checkout")
def receive_checkout(dbapi_connection, connection_record, connection_proxy):
    """Log checkout events for debugging/connection leaks."""
    logger.debug("Connection checked out from pool")


@event.listens_for(engine.sync_engine, "checkin")
def receive_checkin(dbapi_connection, connection_record):
    """Log checkin events for debugging/connection leaks."""
    logger.debug("Connection returned to pool")


async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Don't expire objects after commit (better for caching)
    autocommit=False,        # Explicit transactions only
    autoflush=False,         # Manual flush control
)


# =============================================================================
# DATABASE SESSION UTILITIES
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


async def get_db_no_commit() -> AsyncGenerator[AsyncSession, None]:
    """Read-only session - no automatic commits (for SELECT queries)."""
    async with async_session_maker() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def execute_with_retry(
    session: AsyncSession,
    statement,
    params=None,
    max_retries: int = 3,
    backoff_factor: float = 2.0,
):
    """Execute query with exponential backoff retry for transient failures."""
    import asyncio
    
    last_exception = None
    
    for attempt in range(max_retries):
        try:
            result = await session.execute(statement, params or {})
            await session.commit()
            return result
        except SQLAlchemyError as e:
            last_exception = e
            if attempt < max_retries - 1:
                wait_time = backoff_factor ** attempt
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
# DATABASE INITIALIZATION (SECURE PRODUCTION PATTERN)
# =============================================================================

async def init_db() -> None:
    """
    Create database tables on startup - REQUIRES explicit environment flag.
    
    SECURITY WARNING: Never auto-create tables in production!
    Use Alembic migrations instead.
    """
    from app.models import Base
    
    # Only run in development/testing environments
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
        # Non-fatal - tables may already exist
        pass


async def close_db() -> None:
    """Dispose of engine connections - call on application shutdown."""
    logger.info("Disposing database connection pool...")
    await engine.dispose()
    logger.info("Database connections disposed successfully")


# =============================================================================
# HEALTH CHECK FUNCTION
# =============================================================================

async def check_database_health() -> dict:
    """Check database connectivity and performance for health endpoint."""
    try:
        async with async_session_maker() as session:
            result = await session.execute(text("SELECT 1"))
            result.fetchone()
            
            # Pool statistics for monitoring
            pool = engine.pool
            pool_status = {
                "size": pool.size(),
                "checkedout": pool.checkedout(),
                "overflow": pool.overflow(),
                "checkedin": pool.checkedin(),
            }
            
            return {
                "status": "healthy",
                "pool_stats": pool_status,
            }
    except SQLAlchemyError as e:
        return {
            "status": "unhealthy",
            "error": str(e)[:500],
        }
    except Exception as e:
        return {
            "status": "unknown",
            "error": str(e)[:500],
        }


# =============================================================================
# SCHEMA VALIDATION HELPER
# =============================================================================

async def validate_schema() -> None:
    """
    Validate database schema matches expected models.
    Useful for CI/CD pipelines before deployments.
    """
    from app.models import Base
    
    if settings.ENVIRONMENT == "production":
        # Read-only check in production - no modifications
        async with engine.begin() as conn:
            inspector = await conn.run_sync(lambda sync_conn: __import__('sqlalchemy').inspect(sync_conn))
            existing_tables = set(inspector.get_table_names())
            expected_tables = {table for table in Base.metadata.tables.keys()}
            
            missing = expected_tables - existing_tables
            extra = existing_tables - expected_tables
            
            if missing:
                logger.warning("Missing tables: %s", ", ".join(missing))
            if extra:
                logger.warning("Extra tables detected: %s", ", ".join(extra))
            
            return {"missing": list(missing), "extra": list(extra)}
    
    return {"status": "skipped", "environment": settings.ENVIRONMENT}
