from pydantic import BaseModel, field_validator
from urllib.parse import urlparse


class URLRequest(BaseModel):
    url: str

    @field_validator("url")
    def validate_url(cls, value: str) -> str:
        formatted = value.strip()
        if not formatted:
            raise ValueError("URL is required")

        if "://" not in formatted:
            formatted = f"https://{formatted}"

        parsed = urlparse(formatted)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError("Invalid URL")

        hostname = parsed.hostname or ""
        if ".." in hostname or (
            "." not in hostname
            and hostname != "localhost"
            and not hostname.replace(".", "").isdigit()
        ):
            raise ValueError("Invalid URL")

        return formatted


class UrlData(BaseModel):
    id: int
    original_url: str
    short_code: str
    clicks: int
    created_at: str
    last_accessed: str | None = None

    class Config:
        orm_mode = True


class ClickHistoryItem(BaseModel):
    date: str
    clicks: int


class UrlAnalyticsResponse(BaseModel):
    url: UrlData
    total_clicks: int
    last_accessed: str | None = None
    click_history: list[ClickHistoryItem] = []
