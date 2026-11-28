#!/usr/bin/env python
"""URL shortener application entrypoint."""

from datetime import UTC, datetime

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import RedirectResponse

from urlshortener.api import api_router
from urlshortener.database import async_session
from urlshortener.models import URL, Click

app = FastAPI(
    title="URL Shortener",
    description=(
        "URL shortening service with click analytics, QR code generation, "
        "and expiration support"
    ),
    version="0.1.0",
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
async def health() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/{short_code}")
async def redirect_short_url(
    short_code: str,
    referrer: str | None = None,
    user_agent: str | None = None,
) -> RedirectResponse:
    """Redirect a short code to its original URL and record the click."""
    from sqlalchemy import select

    async with async_session() as session:
        result = await session.execute(select(URL).where(URL.short_code == short_code))
        url = result.scalar_one_or_none()
        if not url:
            raise HTTPException(status_code=404, detail="URL not found")

        if url.expires_at is not None and url.expires_at < datetime.now(UTC):
            raise HTTPException(status_code=410, detail="URL has expired")

        url.click_count += 1
        session.add(Click(url_id=url.id, referrer=referrer, user_agent=user_agent))
        await session.commit()

    return RedirectResponse(
        url=url.original_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT
    )
