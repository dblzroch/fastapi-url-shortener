"""Pytest configuration and fixtures."""

import asyncio
from collections.abc import AsyncGenerator
from typing import Any

import pytest
from httpx import ASGITransport, AsyncClient
from urlshortener.database import Base, async_session, engine
from urlshortener.main import app


@pytest.fixture
def event_loop() -> Any:
    """Create an instance of the default event loop for each test case."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(autouse=True)
async def init_db() -> AsyncGenerator[None, None]:
    """Create all database tables before each test, drop after."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def db_session(init_db: Any) -> AsyncGenerator[Any, None]:
    """Provide a transactional database session for tests."""
    async with async_session() as session:
        yield session
        await session.rollback()


@pytest.fixture
async def client(init_db: Any) -> AsyncGenerator[AsyncClient, None]:
    """Create an async HTTP client for testing (depends on init_db)."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://testserver"
    ) as ac:
        yield ac
