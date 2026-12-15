import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.requests import Request
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from app.models.database import create_tables
from app.routes import videos, downloads

# ─── Initialisation ───────────────────────────────────────────────────────────
app = FastAPI(
    title="Games of IBM Bob",
    description="Plateforme de replays et vidéos Arrow ECS France — IBM Distributor",
    version="1.0.0",
)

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
FRONTEND_DIR = BASE_DIR.parent / "frontend"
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


# ─── Routes HTML ──────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(request, "index.html")


@app.get("/catalogue", response_class=HTMLResponse)
async def catalogue(request: Request):
    return templates.TemplateResponse(request, "catalogue.html")


@app.get("/video/{video_id}", response_class=HTMLResponse)
async def video_player(request: Request, video_id: int):
    return templates.TemplateResponse(request, "player.html", {"video_id": video_id})


# ─── Démarrage ────────────────────────────────────────────────────────────────
@app.on_event("startup")
async def startup_event():
    create_tables()
    print("✅ Tables créées / vérifiées")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
