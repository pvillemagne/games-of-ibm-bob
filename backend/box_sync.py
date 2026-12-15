"""
box_sync.py — Synchronisation Box → base de données Games of IBM Bob

Ce script parcourt la structure Box :
  Games of IBM Bob/
  ├── Episode 1 - House watsonx/
  │   ├── replay.mp4
  │   ├── presentation.pdf
  │   └── thumbnail.jpg
  ├── Episode 2 - House Orchestrate/
  │   └── ...
  └── ...

Et crée / met à jour les enregistrements Video en base de données
avec les IDs Box correspondants (box_file_id, box_folder_id).

Usage :
    python box_sync.py              # synchro automatique
    python box_sync.py --dry-run    # aperçu sans modifier la DB
    python box_sync.py --test       # teste la connexion Box
"""

import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.models.database import SessionLocal, Video, create_tables
from app.services import box_service as box

# ─── Référentiel des maisons (correspondance nom dossier → maison) ────────────
HOUSE_PATTERNS = {
    r"watsonx":    {"key": "watsonx",    "icon": "🤖", "color": "#7c5cd8", "motto": "La donnée intelligente, au service de vos idées"},
    r"orchestrat": {"key": "orchestrate","icon": "🔄", "color": "#0062ff", "motto": "Orchestrer. Automatiser. Accélérer."},
    r"mainframe":  {"key": "mainframe",  "icon": "🏛️", "color": "#00a07a", "motto": "La puissance éprouvée. L'avenir assuré."},
    r"ibm.?bob":   {"key": "ibm bob",   "icon": "👑", "color": "#c9a84c", "motto": "Votre copilote IA pour tout construire"},
    r"\bdev\b|dévelo": {"key": "dev",   "icon": "💻", "color": "#e34c26", "motto": "Générer. Expliquer. Optimiser. Déployer."},
    r"instana":    {"key": "instana",    "icon": "👁️", "color": "#ff6b35", "motto": "L'œil du Royaume — Observer. Alerter. Agir."},
    r"cybersec|securit": {"key": "security", "icon": "🛡️", "color": "#8b1a1a", "motto": "Protéger le Royaume des ténèbres numériques"},
    r"planning.?analyt": {"key": "planning", "icon": "📊", "color": "#0f62fe", "motto": "Gouverner par les données. Décider par les chiffres."},
    r"power":      {"key": "power",      "icon": "⚡", "color": "#ffc300", "motto": "La puissance brute au service du Royaume"},
    r"z.?system|mainz": {"key": "z-systems", "icon": "🏰", "color": "#198038", "motto": "Le socle indestructible de l'Empire"},
    r"cloud":      {"key": "cloud",      "icon": "☁️", "color": "#4589ff", "motto": "Conquérir les cieux numériques"},
    r"turbonomic|autonom": {"key": "turbonomic", "icon": "⚙️", "color": "#9f1853", "motto": "Optimiser. Automatiser. Dominer."},
}


def detect_house(folder_name: str) -> dict:
    """Détecte automatiquement la maison IBM depuis le nom du dossier."""
    name_lower = folder_name.lower()
    for pattern, house in HOUSE_PATTERNS.items():
        if re.search(pattern, name_lower, re.IGNORECASE):
            return house
    return {"key": None, "icon": "🏰", "color": "#c9a84c", "motto": ""}


def extract_episode_number(folder_name: str) -> int | None:
    """Extrait le numéro d'épisode du nom de dossier.
    Ex: 'Episode 3 - House watsonx' → 3
        'Série 1 Episode 8 - Games of IBM Bob…' → 8
        'EP07 - Cybersécurité' → 7
    """
    patterns = [
        r"[eé]pisode\s*(\d+)",
        r"\bep\s*\.?\s*(\d+)\b",
        r"s\d+\s*[eé]p?\s*(\d+)",
        r"#(\d+)",
        r"^(\d+)\s*[-–—]",
    ]
    for p in patterns:
        m = re.search(p, folder_name, re.IGNORECASE)
        if m:
            return int(m.group(1))
    return None


def clean_title(folder_name: str, ep_num: int | None) -> str:
    """Génère un titre propre depuis le nom du dossier Box."""
    # Supprimer le préfixe épisode si présent
    name = re.sub(
        r"^(s[eé]rie?\s*\d+\s*)?[eé]pisode\s*\d+\s*[-–—:]\s*",
        "", folder_name, flags=re.IGNORECASE
    ).strip()
    name = re.sub(r"^ep\s*\.?\s*\d+\s*[-–—:]\s*", "", name, flags=re.IGNORECASE).strip()
    name = re.sub(r"^\d+\s*[-–—]\s*", "", name).strip()
    if not name:
        name = folder_name
    return name


def sync_from_box(dry_run: bool = False) -> None:
    """Synchronise les dossiers Box vers la base de données."""
    print("\n" + "═" * 60)
    print("  🔄  Synchronisation Box → Games of IBM Bob")
    print("═" * 60)

    # Test de connexion
    conn = box.test_connection()
    if conn["status"] != "ok":
        print(f"\n❌ Connexion Box échouée : {conn['message']}")
        print("   Vérifie BOX_CLIENT_ID, BOX_CLIENT_SECRET dans .env")
        return
    print(f"\n✅ Connecté à Box : {conn['name']} ({conn['login']})")

    # Lister les dossiers épisodes
    print(f"\n📁 Dossier racine Box ID : {box.BOX_ROOT_FOLDER_ID}")
    folders = box.list_episode_folders()
    print(f"   {len(folders)} sous-dossier(s) trouvé(s)\n")

    if not folders:
        print("⚠️  Aucun sous-dossier trouvé. Vérifie BOX_ROOT_FOLDER_ID.")
        return

    if dry_run:
        print("🔍 MODE DRY-RUN — aucune modification en base\n")

    db = SessionLocal() if not dry_run else None

    synced = 0
    skipped = 0
    errors  = 0

    for folder in sorted(folders, key=lambda f: f.get("name", "")):
        folder_name = folder["name"]
        folder_id   = folder["id"]

        try:
            ep_num  = extract_episode_number(folder_name)
            house   = detect_house(folder_name)
            title   = clean_title(folder_name, ep_num)
            contents = box.list_folder_contents(folder_id)

            # Prendre la première vidéo du dossier
            video_file = contents["videos"][0] if contents["videos"] else None
            pdf_file   = contents["pdfs"][0]   if contents["pdfs"]   else None
            thumb_id   = contents["thumbnail_id"]

            ep_label = f"Ép.{ep_num:02d}" if ep_num else "??"
            house_label = house["key"] or "inconnue"
            vid_label   = f"✅ {video_file['name'][:40]}" if video_file else "⚠️  pas de vidéo"
            pdf_label   = f"✅ PDF" if pdf_file else "—"

            print(f"  [{ep_label}] {title[:45]:<45} | 🏠 {house_label:<12} | 🎬 {vid_label} | 📄 {pdf_label}")

            if dry_run:
                continue

            # Vérifier si l'épisode existe déjà en base (par box_folder_id)
            existing = db.query(Video).filter(
                Video.box_folder_id == folder_id
            ).first()

            video_data = {
                "title":          title,
                "season":         1,
                "episode_number": ep_num,
                "house":          house["key"],
                "house_color":    house["color"],
                "house_icon":     house["icon"],
                "house_motto":    house["motto"],
                "category":       house["key"],
                "box_folder_id":  folder_id,
                "box_file_id":    video_file["id"] if video_file else None,
                "box_pdf_id":     pdf_file["id"]   if pdf_file   else None,
                "box_thumb_id":   thumb_id,
                "file_size":      video_file.get("size") if video_file else None,
                # filename vide — on utilise box_file_id pour le streaming
                "filename":       video_file["name"] if video_file else "",
                "published":      True,
            }

            if existing:
                for k, v in video_data.items():
                    setattr(existing, k, v)
                db.commit()
                skipped += 1
                print(f"      → mis à jour (ID {existing.id})")
            else:
                new_video = Video(**video_data)
                db.add(new_video)
                db.commit()
                db.refresh(new_video)
                synced += 1
                print(f"      → créé (ID {new_video.id})")

        except Exception as e:
            errors += 1
            print(f"  ❌ Erreur sur '{folder_name}' : {e}")

    if db:
        db.close()

    print(f"\n{'─' * 60}")
    print(f"  ✅ Nouveaux épisodes : {synced}")
    print(f"  🔄 Mis à jour       : {skipped}")
    print(f"  ❌ Erreurs          : {errors}")
    print(f"{'─' * 60}\n")


if __name__ == "__main__":
    create_tables()
    if "--test" in sys.argv:
        result = box.test_connection()
        print(f"\nConnexion Box : {result}")
    elif "--dry-run" in sys.argv:
        sync_from_box(dry_run=True)
    else:
        sync_from_box(dry_run=False)
