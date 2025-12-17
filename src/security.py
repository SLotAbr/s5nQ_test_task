from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader
from src.config import config


async def security_header(
    key: str = Depends(APIKeyHeader(name="Access_key"))
):
    if key != config.STATIC_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )

