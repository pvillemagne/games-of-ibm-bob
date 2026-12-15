"""
Route d'administration pour injecter des épisodes en production.
Protégée par un token admin défini dans la variable d'environnement ADMIN_TOKEN.
"""
import os
import csv
import io
from fastapi import APIRouter, Depends, HTTPException, Header, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional

from ..models.database import get_db, Video, DownloadRequest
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
    count  = db.query(Video).count()
    leads  = db.query(DownloadRequest).count()
    return {"status": "ok", "episodes": count, "leads": leads}


@router.get("/requests")
def list_requests(
    db:     Session = Depends(get_db),
    _:      bool    = Depends(verify_admin),
    skip:   int     = Query(0,   ge=0),
    limit:  int     = Query(200, ge=1, le=1000),
    video_id: Optional[int] = Query(None),
):
    """Liste toutes les demandes d'accès, triées par date décroissante."""
    q = db.query(DownloadRequest)
    if video_id:
        q = q.filter(DownloadRequest.video_id == video_id)
    q = q.order_by(DownloadRequest.requested_at.desc())
    rows = q.offset(skip).limit(limit).all()
    return [
        {
            "id":                 r.id,
            "video_id":           r.video_id,
            "video_title":        r.video_title,
            "first_name":         r.first_name,
            "last_name":          r.last_name,
            "email":              r.email,
            "company":            r.company,
            "job_title":          r.job_title,
            "phone":              r.phone,
            "country":            r.country,
            "gdpr_consent":       r.gdpr_consent,
            "newsletter_consent": r.newsletter_consent,
            "requested_at":       r.requested_at.isoformat() if r.requested_at else None,
        }
        for r in rows
    ]


@router.get("/requests/export.csv")
def export_requests_csv(
    db: Session = Depends(get_db),
    _:  bool    = Depends(verify_admin),
):
    """Exporte toutes les demandes d'accès en CSV."""
    rows = db.query(DownloadRequest).order_by(DownloadRequest.requested_at.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output, dialect="excel")
    writer.writerow([
        "ID", "Vidéo", "Prénom", "Nom", "Email", "Société",
        "Fonction", "Téléphone", "Pays", "RGPD", "Newsletter", "Date demande",
    ])
    for r in rows:
        writer.writerow([
            r.id,
            r.video_title or f"Vidéo #{r.video_id}",
            r.first_name,
            r.last_name,
            r.email,
            r.company,
            r.job_title or "",
            r.phone or "",
            r.country or "",
            "Oui" if r.gdpr_consent else "Non",
            "Oui" if r.newsletter_consent else "Non",
            r.requested_at.strftime("%d/%m/%Y %H:%M") if r.requested_at else "",
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="leads-games-ibm-bob.csv"'},
    )
