from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

router = APIRouter(include_in_schema=False)
STATIC = Path(__file__).parent / "static"
PUBLIC_HEADERS = {"Referrer-Policy": "no-referrer"}


@router.get("/")
def home():
    return FileResponse(STATIC / "home.html", headers=PUBLIC_HEADERS)


@router.get("/privacy")
def privacy():
    return FileResponse(STATIC / "privacy.html", headers=PUBLIC_HEADERS)


@router.get("/public-analytics.js")
def public_analytics():
    return FileResponse(
        STATIC / "public-analytics.js",
        media_type="text/javascript",
        headers=PUBLIC_HEADERS,
    )
