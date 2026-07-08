"""Security unit tests."""
import pytest


@pytest.mark.asyncio
async def test_verify_api_key_valid():
    from app.core.security import verify_api_key
    from app.core.config import settings
    key = list(settings.valid_api_keys)[0]
    result = await verify_api_key(key)
    assert result == key


@pytest.mark.asyncio
async def test_verify_api_key_invalid():
    from app.core.security import verify_api_key
    from fastapi import HTTPException
    with pytest.raises(HTTPException):
        await verify_api_key("invalid-key")
