# fastapi-url-shortener

URL shortening service with click analytics, QR code generation, and expiration support.

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)](https://fastapi.tiangolo.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-d7314f.svg)](https://www.sqlalchemy.org/)
[![Alembic](https://img.shields.io/badge/Alembic-1.13-5c4a4e.svg)](https://alembic.sqlalchemy.org/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![mypy strict](https://img.shields.io/badge/mypy-strict-blue.svg)](http://mypy.readthedocs.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Features

- Create shortened URLs with optional custom short code
- Set expiration date on URLs
- Redirect short codes to original URLs with click tracking
- Click analytics (referrer, user agent, timestamp)
- List all URLs with pagination
- Async SQLAlchemy 2.0 + Alembic migrations
- Pydantic v2 schemas
- 100% typed, mypy strict, ruff lint + format
- pytest with coverage gate

## Quickstart

```bash
# Clone
git clone https://github.com/dblzroch/fastapi-url-shortener.git
cd fastapi-url-shortener

# Install deps
uv sync --dev

# Copy env example
cp .env.example .env
# Edit .env with your own SECRET_KEY and BASE_URL

# Run migrations
uv run alembic upgrade head

# Start server
uv run uvicorn urlshortener.main:app --reload

# Run tests
uv run pytest
```

## API Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/v1/urls` | Create a shortened URL | None |
| GET | `/api/v1/urls` | List all URLs | None |
| GET | `/api/v1/urls/{code}` | Get URL info | None |
| GET | `/{code}` | Redirect to original URL | None |
| GET | `/api/v1/analytics/{code}` | Click analytics | None |
| GET | `/health` | Health check | None |

## Tech Stack

- **Framework:** FastAPI
- **Database:** SQLAlchemy 2.0 (async) + Alembic
- **Validation:** Pydantic v2
- **Testing:** pytest, httpx, coverage
- **Lint/Format:** ruff
- **Types:** mypy strict

## Project Standards

- Python 3.12+
- `uv` with `[dependency-groups]` (PEP 735)
- `ruff check` + `ruff format`
- `mypy strict`
- `pytest` with coverage ≥ 60%
- CI on GitHub Actions
- `.env.example` committed, never `.env`
- Conventional Commits
- README in English
- MIT License, 2026, Diego (dblzroch)

## License

MIT License — see [LICENSE](LICENSE).
