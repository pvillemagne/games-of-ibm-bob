"""
Script utilitaire pour ajouter des épisodes en base de données.
Usage : python add_video.py

Les 5 royaumes connus de la Saison 1 :
  - watsonx        🤖  #7c5cd8
  - Orchestrate    🔄  #0062ff
  - Mainframe      🏛️  #00a07a
  - IBM Bob        👑  #c9a84c
  - Dev            💻  #e34c26
"""
from pathlib import Path
import sys, re

sys.path.insert(0, str(Path(__file__).parent))
from app.models.database import SessionLocal, Video, create_tables

KNOWN_HOUSES = {
    "watsonx":    {"icon": "🤖", "color": "#7c5cd8", "motto": "La donnée intelligente, au service de vos idées"},
    "orchestrate":{"icon": "🔄", "color": "#0062ff", "motto": "Orchestrer. Automatiser. Accélérer."},
    "mainframe":  {"icon": "🏛️", "color": "#00a07a", "motto": "La puissance éprouvée. L'avenir assuré."},
    "ibm bob":    {"icon": "👑", "color": "#c9a84c", "motto": "Votre copilote IA pour tout construire"},
    "dev":        {"icon": "💻", "color": "#e34c26", "motto": "Générer. Expliquer. Optimiser. Déployer."},
    "instana":    {"icon": "👁️", "color": "#ff6b35", "motto": "L'œil du Royaume — Observer. Alerter. Agir."},
    "security":   {"icon": "🛡️", "color": "#8b1a1a", "motto": "Protéger le Royaume des ténèbres numériques"},
    "planning":   {"icon": "📊", "color": "#0f62fe", "motto": "Gouverner par les données"},
}


def extract_youtube_id(input_str: str) -> str:
    """Extrait l'ID YouTube depuis une URL ou retourne l'ID directement."""
    patterns = [
        r"youtu\.be/([A-Za-z0-9_-]{11})",
        r"youtube\.com/watch\?v=([A-Za-z0-9_-]{11})",
        r"youtube\.com/embed/([A-Za-z0-9_-]{11})",
        r"^([A-Za-z0-9_-]{11})$",   # ID direct
    ]
    for p in patterns:
        m = re.search(p, input_str.strip())
        if m:
            return m.group(1)
    return input_str.strip()  # retourner tel quel si non reconnu


def add_video_interactive():
    create_tables()
    db = SessionLocal()

    print("\n╔══════════════════════════════════════════╗")
    print("║   Ajouter un épisode — Games of IBM Bob   ║")
    print("╚══════════════════════════════════════════╝\n")

    title        = input("Titre de l'épisode                : ").strip()
    description  = input("Description (optionnelle)          : ").strip() or None
    season       = int(input("Numéro de saison [1]               : ").strip() or "1")
    ep_num       = input("Numéro d'épisode (1-12)            : ").strip()
    episode_number = int(ep_num) if ep_num else None

    print("\nRoyaumes connus :")
    for name, info in KNOWN_HOUSES.items():
        print(f"  {info['icon']}  {name.title()}")
    house_input = input("\nNom du Royaume révélé              : ").strip()
    house       = house_input or None
    house_key   = house_input.lower()

    if house_key in KNOWN_HOUSES:
        d = KNOWN_HOUSES[house_key]
        house_icon  = d['icon']
        house_color = d['color']
        house_motto = d['motto']
    else:
        house_icon  = input("Icône emoji (ex: 🤖)               : ").strip() or "🏰"
        house_color = input("Couleur hex (ex: #7c5cd8)          : ").strip() or "#c9a84c"
        house_motto = input("Devise du royaume                  : ").strip() or None

    # YouTube
    print("\n─── YouTube ───────────────────────────────")
    yt_input  = input("URL ou ID YouTube (ex: dQw4w9WgXcQ)  : ").strip()
    youtube_id  = extract_youtube_id(yt_input) if yt_input else None
    youtube_url = f"https://www.youtube.com/watch?v={youtube_id}" if youtube_id else None
    if youtube_id:
        print(f"  ✅ ID détecté : {youtube_id}")
        print(f"  🔗 URL        : {youtube_url}")

    duration = input("Durée (ex: 1:23:45)                : ").strip() or None
    tags     = input("Tags séparés par des virgules      : ").strip() or None

    video = Video(
        title=title,
        description=description,
        season=season,
        episode_number=episode_number,
        house=house,
        house_color=house_color,
        house_icon=house_icon,
        house_motto=house_motto,
        category=house,
        tags=tags,
        duration=duration,
        youtube_id=youtube_id,
        youtube_url=youtube_url,
        published=True,
    )
    db.add(video)
    db.commit()
    db.refresh(video)

    ep_label    = f"Épisode {episode_number} — " if episode_number else ""
    house_label = f"Maison {house}" if house else "sans maison"
    print(f"\n✅ {ep_label}{title} ({house_label}) ajouté avec l'ID {video.id}")
    if youtube_id:
        print(f"   YouTube : https://www.youtube.com/watch?v={youtube_id}")
    db.close()


if __name__ == "__main__":
    add_video_interactive()
