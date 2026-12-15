from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ..models.database import get_db, Video
from ..models.schemas import VideoResponse

router = APIRouter(prefix="/api/videos", tags=["videos"])


@router.get("/", response_model=List[VideoResponse])
def list_videos(
    category: Optional[str] = Query(None),
    published_only: bool = True,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Liste toutes les vidéos publiées, avec filtrage optionnel par catégorie."""
    query = db.query(Video)
    if published_only:
        query = query.filter(Video.published == True)
    if category:
        query = query.filter(Video.category == category)
    return query.order_by(Video.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/{video_id}", response_model=VideoResponse)
def get_video(video_id: int, db: Session = Depends(get_db)):
    """Récupère les détails d'une vidéo et incrémente son compteur de vues."""
    video = db.query(Video).filter(Video.id == video_id, Video.published == True).first()
    if not video:
        raise HTTPException(status_code=404, detail="Vidéo introuvable")
    video.view_count += 1
    db.commit()
    db.refresh(video)
    return video


@router.get("/categories/list")
def list_categories(db: Session = Depends(get_db)):
    """Retourne la liste des catégories distinctes disponibles."""
    categories = db.query(Video.category).filter(
        Video.published == True,
        Video.category.isnot(None)
    ).distinct().all()
    return [c[0] for c in categories if c[0]]
