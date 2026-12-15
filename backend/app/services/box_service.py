"""
box_service.py — Client API Box.com pour Games of IBM Bob

Authentification : OAuth 2.0 Client Credentials (Server Authentication)
  → Type d'app Box : "Custom App" > "Client Credentials Grant"
  → Pas de compte utilisateur requis, pas de refresh token manuel

Fonctionnalités :
  - Lister les épisodes depuis la structure de dossiers Box
  - Générer des URLs de streaming (embed Box ou lien direct)
  - Générer des liens de téléchargement sécurisés (durée limitée)
  - Récupérer les thumbnails automatiques de Box
"""

import os
import time
import logging
from functools import lru_cache
from typing import Optional

import requests

logger = logging.getLogger(__name__)

# ─── Configuration ────────────────────────────────────────────────────────────
BOX_CLIENT_ID       = os.getenv("BOX_CLIENT_ID", "")
BOX_CLIENT_SECRET   = os.getenv("BOX_CLIENT_SECRET", "")
BOX_ROOT_FOLDER_ID  = os.getenv("BOX_ROOT_FOLDER_ID", "0")   # ID du dossier "Games of IBM Bob"
BOX_ENTERPRISE_ID   = os.getenv("BOX_ENTERPRISE_ID", "")     # Optionnel (pour CCG enterprise)

BOX_API    = "https://api.box.com/2.0"
BOX_UPLOAD = "https://upload.box.com/api/2.0"
BOX_AUTH   = "https://api.box.com/oauth2/token"


class BoxTokenCache:
    """Cache du token d'accès Box (expire après ~1h)."""
    _token: Optional[str] = None
    _expires_at: float = 0.0

    @classmethod
    def get(cls) -> Optional[str]:
        if cls._token and time.time() < cls._expires_at - 60:
            return cls._token
        return None

    @classmethod
    def set(cls, token: str, expires_in: int):
        cls._token = token
        cls._expires_at = time.time() + expires_in


def _get_access_token() -> str:
    """
    Obtient un token d'accès Box via Client Credentials Grant (CCG).
    Compatible avec les app Box de type "Server Authentication (CCG)".
    """
    cached = BoxTokenCache.get()
    if cached:
        return cached

    if not BOX_CLIENT_ID or not BOX_CLIENT_SECRET:
        raise RuntimeError(
            "BOX_CLIENT_ID et BOX_CLIENT_SECRET doivent être définis dans .env\n"
            "→ Créer une Custom App sur https://app.box.com/developers/console"
        )

    data = {
        "client_id":     BOX_CLIENT_ID,
        "client_secret": BOX_CLIENT_SECRET,
        "grant_type":    "client_credentials",
        "box_subject_type": "enterprise" if BOX_ENTERPRISE_ID else "user",
    }
    if BOX_ENTERPRISE_ID:
        data["box_subject_id"] = BOX_ENTERPRISE_ID

    resp = requests.post(BOX_AUTH, data=data, timeout=10)
    resp.raise_for_status()
    payload = resp.json()

    token = payload["access_token"]
    BoxTokenCache.set(token, payload.get("expires_in", 3600))
    return token


def _headers() -> dict:
    return {"Authorization": f"Bearer {_get_access_token()}"}


# ════════════════════════════════════════════════════════════════════════════
#  LISTING DES DOSSIERS / FICHIERS
# ════════════════════════════════════════════════════════════════════════════

def list_episode_folders() -> list[dict]:
    """
    Liste les sous-dossiers du dossier principal "Games of IBM Bob".
    Chaque sous-dossier correspond à un épisode.

    Retourne : [{"id": "...", "name": "Episode 1 - ...", "sequence_id": "..."}, ...]
    """
    url = f"{BOX_API}/folders/{BOX_ROOT_FOLDER_ID}/items"
    params = {
        "fields": "id,name,type,sequence_id,description",
        "limit":  200,
        "offset": 0,
    }
    resp = requests.get(url, headers=_headers(), params=params, timeout=15)
    resp.raise_for_status()
    items = resp.json().get("entries", [])
    # Garder uniquement les dossiers
    return [i for i in items if i["type"] == "folder"]


def list_folder_contents(folder_id: str) -> dict:
    """
    Retourne le contenu d'un dossier épisode :
    {
      "videos": [{"id", "name", "size", ...}],
      "pdfs":   [{"id", "name", "size", ...}],
      "thumbnail_id": "..." ou None
    }
    """
    url = f"{BOX_API}/folders/{folder_id}/items"
    params = {"fields": "id,name,type,size,extension,representations", "limit": 100}
    resp = requests.get(url, headers=_headers(), params=params, timeout=15)
    resp.raise_for_status()
    items = resp.json().get("entries", [])

    videos    = [i for i in items if i.get("extension") in ("mp4", "mov", "avi", "mkv", "webm")]
    pdfs      = [i for i in items if i.get("extension") == "pdf"]
    # Chercher une image thumbnail (jpg, png, jpeg)
    images    = [i for i in items if i.get("extension") in ("jpg", "jpeg", "png", "webp")]
    thumbnail = images[0]["id"] if images else None

    return {"videos": videos, "pdfs": pdfs, "thumbnail_id": thumbnail}


def get_file_info(file_id: str) -> dict:
    """Récupère les métadonnées d'un fichier Box."""
    url = f"{BOX_API}/files/{file_id}"
    params = {"fields": "id,name,size,extension,description,created_at,shared_link"}
    resp = requests.get(url, headers=_headers(), params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()


# ════════════════════════════════════════════════════════════════════════════
#  URLs DE STREAMING ET TÉLÉCHARGEMENT
# ════════════════════════════════════════════════════════════════════════════

def get_embed_url(file_id: str) -> str:
    """
    Retourne l'URL d'intégration Box (lecteur Box natif).
    Compatible avec un <iframe> ou <video src=...>.
    """
    return f"https://app.box.com/embed/s/{file_id}?autoresize=1&showsidebar=0&theme=dark"


def get_stream_url(file_id: str) -> Optional[str]:
    """
    Retourne l'URL de streaming direct (lien de contenu) via l'API Box.
    Cette URL est temporaire (~15 min) et redirige vers le fichier.
    """
    url = f"{BOX_API}/files/{file_id}/content"
    # On fait une requête sans suivre la redirection pour obtenir l'URL
    resp = requests.get(url, headers=_headers(), allow_redirects=False, timeout=10)
    if resp.status_code in (301, 302):
        return resp.headers.get("Location")
    # Si le fichier est disponible directement
    if resp.status_code == 200:
        return url
    logger.warning(f"Box stream URL inattendue pour {file_id}: {resp.status_code}")
    return None


def get_download_url(file_id: str) -> str:
    """
    Génère un lien de téléchargement direct Box.
    Ce lien est valable ~15 minutes (token intégré dans l'URL de redirection).
    Utilisé pour le téléchargement tokenisé après validation du formulaire RGPD.
    """
    return f"{BOX_API}/files/{file_id}/content"


def get_thumbnail_url(file_id: str, size: str = "320x240") -> Optional[str]:
    """
    Récupère la thumbnail générée automatiquement par Box.
    size : "32x32", "94x94", "160x160", "320x240", "1024x768", "2048x1536"
    """
    url = f"{BOX_API}/files/{file_id}/thumbnail.jpg"
    params = {"min_width": size.split("x")[0], "min_height": size.split("x")[1]}
    resp = requests.get(url, headers=_headers(), params=params,
                        allow_redirects=False, timeout=10)
    if resp.status_code in (301, 302):
        return resp.headers.get("Location")
    if resp.status_code == 200:
        return url
    return None


def stream_file_response(file_id: str):
    """
    Streame un fichier Box vers le client HTTP.
    Retourne un iterator de chunks pour FastAPI StreamingResponse.
    """
    url = f"{BOX_API}/files/{file_id}/content"
    resp = requests.get(url, headers=_headers(), stream=True, timeout=30)
    resp.raise_for_status()
    return resp


# ════════════════════════════════════════════════════════════════════════════
#  CRÉATION D'UN LIEN PARTAGÉ TEMPORAIRE (SHARED LINK)
# ════════════════════════════════════════════════════════════════════════════

def create_shared_link(file_id: str, unshared_at: Optional[str] = None) -> dict:
    """
    Crée ou récupère un lien partagé Box pour un fichier.
    unshared_at : date ISO 8601 d'expiration optionnelle, ex: "2025-12-31T23:59:59Z"

    Retourne : {"url": "...", "download_url": "..."}
    """
    url = f"{BOX_API}/files/{file_id}"
    shared_link_data: dict = {"access": "open"}
    if unshared_at:
        shared_link_data["unshared_at"] = unshared_at

    payload = {"shared_link": shared_link_data}
    resp = requests.put(url, headers=_headers(), json=payload, timeout=10)
    resp.raise_for_status()
    sl = resp.json().get("shared_link", {})
    return {
        "url":          sl.get("url", ""),
        "download_url": sl.get("download_url", ""),
        "effective_access": sl.get("effective_access", ""),
    }


# ════════════════════════════════════════════════════════════════════════════
#  TEST DE CONNEXION
# ════════════════════════════════════════════════════════════════════════════

def test_connection() -> dict:
    """Teste la connexion à l'API Box. Retourne les infos du compte."""
    try:
        token = _get_access_token()
        resp  = requests.get(f"{BOX_API}/users/me", headers={"Authorization": f"Bearer {token}"}, timeout=10)
        resp.raise_for_status()
        user = resp.json()
        return {
            "status": "ok",
            "name":   user.get("name"),
            "login":  user.get("login"),
            "space_used": user.get("space_used"),
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}
