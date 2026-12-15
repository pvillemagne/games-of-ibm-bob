#!/usr/bin/env python3
"""
start.py — Lance le site "Games of IBM Bob" en développement local.

Mode SQLite (défaut) : aucune installation de base de données requise.
Mode PostgreSQL      : définir DATABASE_URL dans l'environnement ou .env

Usage :
    python start.py              # démarre sur http://localhost:8000
    python start.py --port 9000  # port personnalisé
"""
import os
import sys
import subprocess
from pathlib import Path

# ─── Répertoire du script ────────────────────────────────────────────────────
ROOT   = Path(__file__).parent.resolve()
BACK   = ROOT / "backend"

# ─── Base de données ─────────────────────────────────────────────────────────
# Si DATABASE_URL n'est pas défini, utiliser SQLite local (aucune install)
if not os.environ.get("DATABASE_URL"):
    sqlite_path = ROOT / "data" / "gamesofibmbob.db"
    sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    os.environ["DATABASE_URL"] = f"sqlite:///{sqlite_path}"
    print(f"🗄️  Base de données SQLite : {sqlite_path}")
else:
    print(f"🗄️  Base de données : {os.environ['DATABASE_URL'][:40]}…")

# ─── Dossier uploads ─────────────────────────────────────────────────────────
uploads = ROOT / "uploads"
(uploads / "thumbnails").mkdir(parents=True, exist_ok=True)
os.environ.setdefault("UPLOAD_DIR", str(uploads))

# ─── Dépendances Python ───────────────────────────────────────────────────────
REQUIRED = [
    "fastapi",
    "uvicorn",
    "sqlalchemy",
    "jinja2",
    "aiofiles",
    "python_multipart",
    "pydantic",
    "pydantic_settings",
]

# SQLite n'a pas besoin de psycopg2 — on ajoute aiosqlite pour le support async
if "sqlite" in os.environ.get("DATABASE_URL", "sqlite"):
    REQUIRED.append("aiosqlite")

def check_and_install():
    missing = []
    for pkg in REQUIRED:
        try:
            __import__(pkg.replace("-", "_").replace("_settings", "").replace("aiosqlite", "aiosqlite"))
        except ImportError:
            missing.append(pkg)

    if missing:
        print(f"\n📦 Installation des dépendances manquantes : {', '.join(missing)}")
        subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing + ["--quiet"])
        print("✅ Dépendances installées\n")

check_and_install()

# ─── Port ─────────────────────────────────────────────────────────────────────
port = 8000
if "--port" in sys.argv:
    idx = sys.argv.index("--port")
    if idx + 1 < len(sys.argv):
        port = int(sys.argv[idx + 1])

# ─── Lancement ────────────────────────────────────────────────────────────────
print(f"""
╔══════════════════════════════════════════════════════╗
║          🏰  Games of IBM Bob — Saison 1              ║
║          Arrow ECS France × IBM Partner Plus         ║
╠══════════════════════════════════════════════════════╣
║  Site disponible sur : http://localhost:{port:<6}       ║
║  Catalogue          : http://localhost:{port}/catalogue ║
║  API docs           : http://localhost:{port}/docs      ║
╚══════════════════════════════════════════════════════╝
  Appuyer sur Ctrl+C pour arrêter.
""")

os.chdir(BACK)
subprocess.run([
    sys.executable, "-m", "uvicorn",
    "main:app",
    "--host", "0.0.0.0",
    "--port", str(port),
    "--reload",
    "--reload-dir", str(BACK),
    "--reload-dir", str(ROOT / "frontend"),
])
