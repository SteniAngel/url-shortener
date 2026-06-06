from fastapi import APIRouter, HTTPException, Path
from fastapi.responses import RedirectResponse
from pydantic import constr

from models import URLRequest, UrlAnalyticsResponse, UrlData
from services import create_url, get_url_analytics, list_urls, resolve_short_code

router = APIRouter()


@router.post("/api/urls", response_model=UrlData, status_code=201)
def create_url_route(req: URLRequest):
    try:
        url_data = create_url(req)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    if not url_data:
        raise HTTPException(status_code=500, detail="Unable to generate short URL")

    return url_data


@router.get("/api/urls", response_model=list[UrlData])
def list_urls_route():
    return list_urls()


@router.get("/api/urls/{url_id}/analytics", response_model=UrlAnalyticsResponse)
def analytics_route(url_id: int = Path(..., gt=0)):
    analytics_data = get_url_analytics(url_id)
    if not analytics_data:
        raise HTTPException(status_code=404, detail="URL not found")

    return analytics_data


@router.get("/{short_code}")
def redirect(
    short_code: constr(pattern="^[A-Za-z0-9]{4,16}$") = Path(..., min_length=4, max_length=16)
):
    url_data = resolve_short_code(short_code)
    if not url_data:
        raise HTTPException(status_code=404, detail="Short URL not found")

    return RedirectResponse(url=url_data["original_url"])
