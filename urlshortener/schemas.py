"""Pydantic schemas for request/response validation."""

from datetime import datetime

from pydantic import BaseModel, HttpUrl, field_validator


class URLCreate(BaseModel):
    """Schema for creating a shortened URL."""

    original_url: HttpUrl
    custom_code: str | None = None
    expires_at: datetime | None = None

    @field_validator("custom_code")
    @classmethod
    def validate_custom_code(cls, v: str | None) -> str | None:
        if v is not None and (not v or not v.strip()):
            return None
        return v.strip() if v else v


class URLRead(BaseModel):
    """Schema for reading a shortened URL."""

    id: int
    original_url: str
    short_code: str
    short_url: str
    click_count: int
    expires_at: datetime | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class URLList(BaseModel):
    """Schema for listing URLs."""

    urls: list[URLRead]
    total: int


class ClickRead(BaseModel):
    """Schema for reading a click record."""

    id: int
    clicked_at: datetime
    referrer: str | None = None
    user_agent: str | None = None

    model_config = {"from_attributes": True}


class AnalyticsRead(BaseModel):
    """Schema for URL analytics."""

    short_code: str
    original_url: str
    total_clicks: int
    clicks: list[ClickRead]


class Message(BaseModel):
    """Generic message response."""

    detail: str
