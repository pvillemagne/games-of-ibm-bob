"""
Route d'administration pour injecter des épisodes en production.
Protégée par un token admin défini dans la variable d'environnement ADMIN_TOKEN.
"""
import os
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import Optional

from ..models.database import get_db, Video
from ..models.schemas import VideoCreate, VideoResponse

router = APIRouter(prefix="/api/admin", tags=["admin"])

ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "")


def verify_admin(x_admin_token: Optional[str] = Header(None)):
    if not ADMIN_TOKEN:
        raise HTTPException(status_code=503, detail="ADMIN_TOKEN non configuré")
    if x_admin_token != ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail="Token invalide")
    return True


@router.post("/videos", response_model=VideoResponse)
def create_video(
    payload: VideoCreate,
    db: Session = Depends(get_db),
    _: bool = Depends(verify_admin),
):
    """Crée un épisode en base de données (admin uniquement)."""
    # Vérifier si l'épisode existe déjà (par youtube_id)
    if payload.youtube_id:
        existing = db.query(Video).filter(Video.youtube_id == payload.youtube_id).first()
        if existing:
            # Mettre à jour plutôt que dupliquer
            for k, v in payload.model_dump(exclude_unset=True).items():
                setattr(existing, k, v)
            db.commit()
            db.refresh(existing)
            return existing

    video = Video(**payload.model_dump())
    db.add(video)
    db.commit()
    db.refresh(video)
    return video


@router.delete("/videos/{video_id}")
def delete_video(
    video_id: int,
    db: Session = Depends(get_db),
    _: bool = Depends(verify_admin),
):
    """Supprime un épisode (admin uniquement)."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Épisode introuvable")
    db.delete(video)
    db.commit()
    return {"deleted": video_id}


@router.get("/status")
def admin_status(
    db: Session = Depends(get_db),
    _: bool = Depends(verify_admin),
):
    """Vérifie le statut de la base de données."""
    count = db.query(Video).count()
    return {"status": "ok", "episodes": count}
