"""Tests for fastapi-url-shortener URL shortener service."""

from datetime import UTC, datetime, timedelta

import pytest
from httpx import AsyncClient
from urlshortener.config import settings


# ------------------------------------------------------------------
# Create short URL
# ------------------------------------------------------------------
@pytest.mark.asyncio
async def test_create_short_url(client: AsyncClient) -> None:
    resp = await client.post(
        "/api/v1/urls",
        json={"original_url": "https://example.com/very/long/path"},
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["original_url"] == "https://example.com/very/long/path"
    assert data["short_code"]
    assert data["short_url"] == f"{settings.BASE_URL}/{data['short_code']}"
    assert data["click_count"] == 0
    assert data["expires_at"] is None


@pytest.mark.asyncio
async def test_create_short_url_custom_code(client: AsyncClient) -> None:
    resp = await client.post(
        "/api/v1/urls",
        json={
            "original_url": "https://example.com/custom",
            "custom_code": "mycustom",
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["short_code"] == "mycustom"


@pytest.mark.asyncio
async def test_create_short_url_duplicate_custom_code(client: AsyncClient) -> None:
    await client.post(
        "/api/v1/urls",
        json={
            "original_url": "https://example.com/first",
            "custom_code": "dup",
        },
    )
    resp = await client.post(
        "/api/v1/urls",
        json={
            "original_url": "https://example.com/second",
            "custom_code": "dup",
        },
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_create_short_url_with_expiration(client: AsyncClient) -> None:
    future = datetime.now(UTC) + timedelta(days=7)
    resp = await client.post(
        "/api/v1/urls",
        json={
            "original_url": "https://example.com/expiring",
            "expires_at": future.isoformat(),
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["expires_at"] is not None


# ------------------------------------------------------------------
# List URLs
# ------------------------------------------------------------------
@pytest.mark.asyncio
async def test_list_urls(client: AsyncClient) -> None:
    await client.post(
        "/api/v1/urls",
        json={"original_url": "https://example.com/one"},
    )
    await client.post(
        "/api/v1/urls",
        json={"original_url": "https://example.com/two"},
    )
    resp = await client.get("/api/v1/urls")
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["total"] == 2
    assert len(data["urls"]) == 2


# ------------------------------------------------------------------
# Get URL info
# ------------------------------------------------------------------
@pytest.mark.asyncio
async def test_get_url_info(client: AsyncClient) -> None:
    create_resp = await client.post(
        "/api/v1/urls",
        json={"original_url": "https://example.com/info"},
    )
    short_code = create_resp.json()["short_code"]

    resp = await client.get(f"/api/v1/urls/{short_code}")
    assert resp.status_code == 200, resp.text
    assert short_code in resp.json()["detail"]


@pytest.mark.asyncio
async def test_get_url_info_not_found(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/urls/nonexistent")
    assert resp.status_code == 404


# ------------------------------------------------------------------
# Redirect
# ------------------------------------------------------------------
@pytest.mark.asyncio
async def test_redirect_short_url(client: AsyncClient) -> None:
    create_resp = await client.post(
        "/api/v1/urls",
        json={"original_url": "https://example.com/redirect-target"},
    )
    short_code = create_resp.json()["short_code"]

    resp = await client.get(f"/{short_code}", follow_redirects=False)
    assert resp.status_code == 307, resp.text
    assert resp.headers["location"] == "https://example.com/redirect-target"


@pytest.mark.asyncio
async def test_redirect_increments_click_count(client: AsyncClient) -> None:
    create_resp = await client.post(
        "/api/v1/urls",
        json={"original_url": "https://example.com/clicks"},
    )
    short_code = create_resp.json()["short_code"]

    await client.get(f"/{short_code}", follow_redirects=False)
    await client.get(f"/{short_code}", follow_redirects=False)

    list_resp = await client.get("/api/v1/urls")
    urls = list_resp.json()["urls"]
    target = [u for u in urls if u["short_code"] == short_code][0]
    assert target["click_count"] == 2


@pytest.mark.asyncio
async def test_redirect_not_found(client: AsyncClient) -> None:
    resp = await client.get("/nonexistent", follow_redirects=False)
    assert resp.status_code == 404


# ------------------------------------------------------------------
# Analytics
# ------------------------------------------------------------------
@pytest.mark.asyncio
async def test_get_analytics(client: AsyncClient) -> None:
    create_resp = await client.post(
        "/api/v1/urls",
        json={"original_url": "https://example.com/analytics"},
    )
    short_code = create_resp.json()["short_code"]

    await client.get(f"/{short_code}", follow_redirects=False)
    await client.get(f"/{short_code}", follow_redirects=False)

    resp = await client.get(f"/api/v1/analytics/{short_code}")
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["short_code"] == short_code
    assert data["original_url"] == "https://example.com/analytics"
    assert data["total_clicks"] == 2
    assert len(data["clicks"]) == 2


@pytest.mark.asyncio
async def test_get_analytics_not_found(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/analytics/nonexistent")
    assert resp.status_code == 404


# ------------------------------------------------------------------
# Health
# ------------------------------------------------------------------
@pytest.mark.asyncio
async def test_health(client: AsyncClient) -> None:
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
