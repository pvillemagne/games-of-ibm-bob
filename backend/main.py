import os
import time
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.requests import Request
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request as StarletteRequest

from app.models.database import create_tables
from app.routes import videos, downloads, admin


class NoCacheStaticMiddleware(BaseHTTPMiddleware):
    """Force no-cache sur les fichiers statiques pour éviter le cache CDN Render."""
    async def dispatch(self, request: StarletteRequest, call_next):
        response = await call_next(request)
        if request.url.path.startswith("/static/"):
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            response.headers["Pragma"] = "no-cache"
        return response

# ─── Initialisation ───────────────────────────────────────────────────────────
app = FastAPI(
    title="Games of IBM Bob",
    description="Plateforme de replays et vidéos Arrow ECS France — IBM Distributor",
    version="1.0.0",
)

# ─── Middleware no-cache statiques ────────────────────────────────────────────
app.add_middleware(NoCacheStaticMiddleware)

# ─── CORS ─────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # À restreindre en production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Répertoires ──────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent

# En production Render, le repo est cloné tel quel — frontend/ est à côté de backend/
# On cherche d'abord ../frontend (structure locale), puis ./frontend (si deploy flat)
_frontend_candidates = [
    BASE_DIR.parent / "frontend",   # local : Games of IBM Bob/frontend/
    BASE_DIR / "frontend",          # fallback
]
FRONTEND_DIR = next((p for p in _frontend_candidates if p.exists()), _frontend_candidates[0])

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", str(BASE_DIR.parent / "uploads")))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# ─── Fichiers statiques ───────────────────────────────────────────────────────
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR / "static")), name="static")
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

# ─── Templates Jinja2 ─────────────────────────────────────────────────────────
templates = Jinja2Templates(directory=str(FRONTEND_DIR / "templates"))

# ─── Routes API ───────────────────────────────────────────────────────────────
app.include_router(videos.router)
app.include_router(downloads.router)
app.include_router(admin.router)


# ─── Version statiques (cache-bust) ──────────────────────────────────────────
_STATIC_VERSION = str(int(time.time()))   # timestamp au démarrage → invalide le cache à chaque deploy

# ─── Routes HTML ──────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(request, "index.html", {"v": _STATIC_VERSION})


@app.get("/catalogue", response_class=HTMLResponse)
async def catalogue(request: Request):
    return templates.TemplateResponse(request, "catalogue.html", {"v": _STATIC_VERSION})


@app.get("/video/{video_id}", response_class=HTMLResponse)
async def video_player(request: Request, video_id: int):
    return templates.TemplateResponse(request, "player.html", {"video_id": video_id, "v": _STATIC_VERSION})


@app.get("/admin", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    return templates.TemplateResponse(request, "admin.html", {"v": _STATIC_VERSION})


# ─── Démarrage ────────────────────────────────────────────────────────────────
@app.on_event("startup")
async def startup_event():
    create_tables()
    print(f"✅ Tables créées / vérifiées — static v={_STATIC_VERSION}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
