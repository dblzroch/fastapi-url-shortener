"""Analytics routes: click statistics for shortened URLs."""

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from urlshortener.database import get_db
from urlshortener.models import URL, Click
from urlshortener.schemas import AnalyticsRead, ClickRead

router = APIRouter()


@router.get("/{short_code}", response_model=AnalyticsRead)
async def get_analytics(
    short_code: str,
    db: AsyncSession = Depends(get_db),
    start_date: datetime | None = Query(None),
    end_date: datetime | None = Query(None),
) -> AnalyticsRead:
    """Get click analytics for a shortened URL."""
    from sqlalchemy import select

    result = await db.execute(select(URL).where(URL.short_code == short_code))
    url = result.scalar_one_or_none()
    if not url:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="URL not found")

    query = select(Click).where(Click.url_id == url.id)
    if start_date:
        query = query.where(Click.clicked_at >= start_date)
    if end_date:
        query = query.where(Click.clicked_at <= end_date)

    result = await db.execute(query)
    clicks = result.scalars().all()

    return AnalyticsRead(
        short_code=url.short_code,
        original_url=url.original_url,
        total_clicks=url.click_count,
        clicks=[
            ClickRead(
                id=c.id,
                clicked_at=c.clicked_at,
                referrer=c.referrer,
                user_agent=c.user_agent,
            )
            for c in clicks
        ],
    )
