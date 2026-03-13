from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from web_mouse.config import settings

router = APIRouter()
templates = Jinja2Templates(directory=str(settings.templates_dir))

CAPTCHA_TYPES = {"recaptcha", "hcaptcha", "turnstile", "geetest"}


@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(request, "index.html")


@router.get("/captcha/{captcha_type}", response_class=HTMLResponse)
async def captcha_page(request: Request, captcha_type: str):
    if captcha_type not in CAPTCHA_TYPES:
        return templates.TemplateResponse(request, "index.html", status_code=404)
    return templates.TemplateResponse(request, f"{captcha_type}.html")


@router.get("/sessions", response_class=HTMLResponse)
async def sessions_page(request: Request):
    return templates.TemplateResponse(request, "sessions.html")
