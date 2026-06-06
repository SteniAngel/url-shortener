from typing import Any, Dict, List, Optional

from models import URLRequest
from repositories import (
    create_short_url,
    get_all_urls,
    get_click_history,
    get_url_by_id,
    register_redirect,
)


def create_url(request: URLRequest) -> Dict[str, Any]:
    return create_short_url(request)


def list_urls() -> List[Dict[str, Any]]:
    return get_all_urls()


def get_url_analytics(url_id: int) -> Optional[Dict[str, Any]]:
    url_data = get_url_by_id(url_id)
    if not url_data:
        return None

    click_history = get_click_history(url_id)
    return {
        "url": url_data,
        "total_clicks": url_data["clicks"],
        "last_accessed": url_data.get("last_accessed"),
        "click_history": click_history,
    }


def resolve_short_code(short_code: str) -> Optional[Dict[str, Any]]:
    return register_redirect(short_code)
