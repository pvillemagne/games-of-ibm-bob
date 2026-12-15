"""
storage_service.py — Gestion du stockage vidéos.

Stratégie :
  - Si R2_ENDPOINT, R2_BUCKET, R2_ACCESS_KEY, R2_SECRET_KEY sont définis
    → les vidéos sont servies depuis Cloudflare R2 (URL publique)
  - Sinon → les vidéos sont servies depuis /uploads local (développement)

Les téléchargements de fichiers restent gérés par la route /api/downloads/file/{token}
qui streame depuis la source appropriée.
"""
import os
from pathlib import Path

R2_ENDPOINT   = os.getenv("R2_ENDPOINT", "")
R2_BUCKET     = os.getenv("R2_BUCKET", "")
R2_ACCESS_KEY = os.getenv("R2_ACCESS_KEY", "")
R2_SECRET_KEY = os.getenv("R2_SECRET_KEY", "")
R2_PUBLIC_URL = os.getenv("R2_PUBLIC_URL", "").rstrip("/")

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "./uploads"))

USE_R2 = all([R2_ENDPOINT, R2_BUCKET, R2_ACCESS_KEY, R2_SECRET_KEY, R2_PUBLIC_URL])


def video_public_url(filename: str) -> str:
    """
    Retourne l'URL publique d'une vidéo.
    - R2 activé  → https://pub-xxxx.r2.dev/mon-video.mp4
    - Local      → /uploads/mon-video.mp4  (servi par FastAPI StaticFiles)
    """
    if USE_R2:
        return f"{R2_PUBLIC_URL}/{filename}"
    return f"/uploads/{filename}"


def thumbnail_public_url(thumbnail: str | None) -> str | None:
    """Retourne l'URL publique d'une thumbnail."""
    if not thumbnail:
        return None
    if USE_R2:
        return f"{R2_PUBLIC_URL}/thumbnails/{thumbnail}"
    return f"/uploads/thumbnails/{thumbnail}"


def get_video_local_path(filename: str) -> Path:
    """Chemin local du fichier vidéo (pour le téléchargement tokenisé)."""
    return UPLOAD_DIR / filename


def upload_to_r2(local_path: Path, remote_key: str) -> bool:
    """
    Upload un fichier vers Cloudflare R2 via boto3.
    Retourne True si succès, False sinon.
    Nécessite : pip install boto3
    """
    if not USE_R2:
        return False
    try:
        import boto3
        from botocore.config import Config

        s3 = boto3.client(
            "s3",
            endpoint_url=R2_ENDPOINT,
            aws_access_key_id=R2_ACCESS_KEY,
            aws_secret_access_key=R2_SECRET_KEY,
            config=Config(signature_version="s3v4"),
            region_name="auto",
        )
        content_type = "video/mp4" if str(local_path).endswith(".mp4") else "application/octet-stream"
        s3.upload_file(
            str(local_path),
            R2_BUCKET,
            remote_key,
            ExtraArgs={"ContentType": content_type},
        )
        print(f"✅ Uploadé vers R2 : {remote_key}")
        return True
    except Exception as e:
        print(f"❌ Erreur upload R2 : {e}")
        return False


def storage_info() -> dict:
    """Retourne les infos de configuration du stockage (pour les logs)."""
    return {
        "mode": "Cloudflare R2" if USE_R2 else "Local",
        "r2_bucket": R2_BUCKET if USE_R2 else None,
        "r2_public_url": R2_PUBLIC_URL if USE_R2 else None,
        "upload_dir": str(UPLOAD_DIR),
    }
