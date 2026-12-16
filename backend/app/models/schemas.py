from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class VideoBase(BaseModel):
    title: str
    description: Optional[str] = None
    season: int = 1
    episode_number: Optional[int] = None
    house: Optional[str] = None
    house_color: Optional[str] = None
    house_icon: Optional[str] = None
    house_motto: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[str] = None
    duration: Optional[str] = None
    published: bool = True
    youtube_id: Optional[str] = None      # ex: "dQw4w9WgXcQ"
    youtube_url: Optional[str] = None
    box_url: Optional[str] = None         # lien Box.com de téléchargement
    thumbnail_url: Optional[str] = None   # URL vignette personnalisée (priorité sur YouTube)


class VideoCreate(VideoBase):
    pass


class VideoResponse(VideoBase):
    id: int
    created_at: datetime
    view_count: int
    download_count: int

    class Config:
        from_attributes = True


class DownloadRequestCreate(BaseModel):
    video_id: int
    first_name: str
    last_name: str
    email: EmailStr
    company: str
    job_title: Optional[str] = None
    phone: Optional[str] = None
    country: Optional[str] = "France"
    gdpr_consent: bool
    newsletter_consent: bool = False


class DownloadTokenResponse(BaseModel):
    token: str
    video_title: str
    expires_at: datetime
    download_url: str          # URL de la page YouTube (après validation RGPD)
    youtube_id: Optional[str] = None
