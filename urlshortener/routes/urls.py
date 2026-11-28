"""URL routes: create, list, redirect shortened URLs."""

import secrets
import string

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from urlshortener.config import settings
from urlshortener.database import get_db
from urlshortener.models import URL
from urlshortener.schemas import (
    Message,
    URLCreate,
    URLList,
    URLRead,
)

router = APIRouter()


def generate_short_code(length: int = 8) -> str:
    """Generate a random short code."""
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


@router.post("", response_model=URLRead, status_code=status.HTTP_201_CREATED)
async def create_short_url(
    url_in: URLCreate, db: AsyncSession = Depends(get_db)
) -> URLRead:
    """Create a shortened URL."""
    from sqlalchemy import select

    short_code = url_in.custom_code or generate_short_code()

    if url_in.custom_code:
        result = await db.execute(select(URL).where(URL.short_code == short_code))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Short code already taken")

    url = URL(
        original_url=str(url_in.original_url),
        short_code=short_code,
        expires_at=url_in.expires_at,
    )
    db.add(url)
    await db.commit()
    await db.refresh(url)
    return URLRead(
        id=url.id,
        original_url=url.original_url,
        short_code=url.short_code,
        short_url=f"{settings.BASE_URL}/{url.short_code}",
        click_count=url.click_count,
        expires_at=url.expires_at,
        created_at=url.created_at,
    )


@router.get("", response_model=URLList)
async def list_urls(
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
) -> URLList:
    """List all shortened URLs."""
    from sqlalchemy import func, select

    result = await db.execute(select(URL).offset(skip).limit(limit))
    urls = result.scalars().all()

    count_result = await db.execute(select(func.count()).select_from(URL))
    total = count_result.scalar() or 0

    return URLList(
        urls=[
            URLRead(
                id=u.id,
                original_url=u.original_url,
                short_code=u.short_code,
                short_url=f"{settings.BASE_URL}/{u.short_code}",
                click_count=u.click_count,
                expires_at=u.expires_at,
                created_at=u.created_at,
            )
            for u in urls
        ],
        total=total,
    )


@router.get("/{short_code}", response_model=Message)
async def get_url_info(short_code: str, db: AsyncSession = Depends(get_db)) -> Message:
    """Get info about a shortened URL without redirecting."""
    from sqlalchemy import select

    result = await db.execute(select(URL).where(URL.short_code == short_code))
    url = result.scalar_one_or_none()
    if not url:
        raise HTTPException(status_code=404, detail="URL not found")
    return Message(
        detail=f"{url.short_code} -> {url.original_url} ({url.click_count} clicks)"
    )
