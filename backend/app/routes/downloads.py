import os
import secrets
import hashlib
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, BackgroundTasks
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from ..models.database import get_db, Video, DownloadRequest
from ..models.schemas import DownloadRequestCreate, DownloadTokenResponse
from ..services.email_service import send_download_notification

router = APIRouter(prefix="/api/downloads", tags=["downloads"])

TOKEN_EXPIRY_HOURS = int(os.getenv("TOKEN_EXPIRY_HOURS", "24"))


def _youtube_watch_url(youtube_id: str) -> str:
    return f"https://www.youtube.com/watch?v={youtube_id}"


def _resolve_download_url(video) -> str:
    """Retourne box_url en priorité, sinon YouTube, sinon None."""
    if video.box_url:
        return video.box_url
    if video.youtube_id:
        return _youtube_watch_url(video.youtube_id)
    return None


@router.post("/request", response_model=DownloadTokenResponse)
async def request_download(
    payload: DownloadRequestCreate,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Enregistre les informations du demandeur (RGPD) et retourne le lien
    de téléchargement Box.com (ou YouTube en fallback).
    """
    video = db.query(Video).filter(
        Video.id == payload.video_id, Video.published == True
    ).first()
    if not video:
        raise HTTPException(status_code=404, detail="Vidéo introuvable")
    if not _resolve_download_url(video):
        raise HTTPException(status_code=404, detail="Aucun lien de téléchargement associé à cet épisode")
    if not payload.gdpr_consent:
        raise HTTPException(status_code=400, detail="Le consentement RGPD est obligatoire")

    # Token unique (trace l'accès, non réutilisable comme lien)
    raw_token  = secrets.token_urlsafe(48)
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()[:64]
    expires_at = datetime.utcnow() + timedelta(hours=TOKEN_EXPIRY_HOURS)

    dl_request = DownloadRequest(
        video_id=payload.video_id,
        video_title=video.title,
        first_name=payload.first_name,
        last_name=payload.last_name,
        email=payload.email,
        company=payload.company,
        job_title=payload.job_title,
        phone=payload.phone,
        country=payload.country,
        gdpr_consent=payload.gdpr_consent,
        newsletter_consent=payload.newsletter_consent,
        ip_address=request.client.host if request.client else "unknown",
        user_agent=request.headers.get("user-agent", ""),
        download_token=token_hash,
        token_expires_at=expires_at,
    )
    db.add(dl_request)

    video.download_count += 1
    db.commit()

    background_tasks.add_task(
        send_download_notification,
        requester_name=f"{payload.first_name} {payload.last_name}",
        requester_email=payload.email,
        company=payload.company,
        video_title=video.title,
    )

    download_url = _resolve_download_url(video)
    return DownloadTokenResponse(
        token=token_hash,
        video_title=video.title,
        expires_at=expires_at,
        download_url=download_url,
        youtube_id=video.youtube_id,
    )


@router.get("/watch/{token}")
async def watch_redirect(token: str, db: Session = Depends(get_db)):
    """
    Redirige vers la page YouTube après validation du token RGPD.
    Utilisé si le JS redirige via l'URL /api/downloads/watch/{token}.
    """
    dl_request = db.query(DownloadRequest).filter(
        DownloadRequest.download_token == token
    ).first()
    if not dl_request:
        raise HTTPException(status_code=404, detail="Lien invalide")
    if datetime.utcnow() > dl_request.token_expires_at:
        raise HTTPException(status_code=410, detail="Lien expiré")

    video = db.query(Video).filter(Video.id == dl_request.video_id).first()
    url   = _resolve_download_url(video) if video else None
    if not url:
        raise HTTPException(status_code=404, detail="Vidéo introuvable")

    return RedirectResponse(url=url, status_code=302)
