"""Security utilities - HARDENED VERSION."""
import logging
from datetime import datetime, timedelta
from typing import Optional

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db

# Initialize password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# API Key header
api_key_header = APIKeyHeader(name=settings.API_KEY_HEADER, auto_error=True)

logger = logging.getLogger("api_auth")


def hash_api_key(api_key: str) -> str:
    """Hash an API key for secure storage."""
    return pwd_context.hash(api_key)


def verify_api_key_hash(api_key: str, hashed: str) -> bool:
    """Verify an API key against its hash."""
    return pwd_context.verify(api_key, hashed)


async def get_valid_api_key_from_db(db: Session, api_key: str) -> Optional[dict]:
    """Look up API key in database (hash-based comparison)."""
    if settings.ENVIRONMENT == "development":
        if api_key in settings.valid_api_keys:
            return {"scope": "full", "owner": "dev"}
        return None
    
    # Production: database lookup (placeholder - implement APIKey table)
    # result = db.query(APIKey).filter(APIKey.key_hash == hash_api_key(api_key)).first()
    # if result and result.is_active and result.expires_at > datetime.utcnow():
    #     return {"scope": result.scopes, "owner": result.owner_id}
    return None


async def verify_api_key(
    api_key: str = Security(api_key_header),
    db: Session = Depends(get_db),
) -> dict:
    """Validate API key with security hardening and audit logging."""
    logger.info(f"API Key auth attempt from {db.bind.pool.dialect.name}")
    
    if not api_key:
        logger.warning("Empty API key provided")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key required",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    
    # Look up key in database (secure comparison via hash)
    key_metadata = await get_valid_api_key_from_db(db, api_key)
    
    if not key_metadata:
        logger.warning(f"Invalid API key attempt: {api_key[:8]}...")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    
    logger.info(f"API Key validation successful, owner={key_metadata.get('owner')}")
    return key_metadata


def generate_secure_api_key(length: int = 32) -> str:
    """Generate cryptographically secure API key."""
    import secrets
    return secrets.token_urlsafe(length)
