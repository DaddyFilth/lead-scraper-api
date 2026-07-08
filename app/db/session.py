"""Database session utilities."""
from app.core.database import async_session_maker


async def get_db_session():
    """Yield a DB session."""
    async with async_session_maker() as session:
        yield session
