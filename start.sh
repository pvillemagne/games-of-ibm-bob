#!/bin/bash
# ════════════════════════════════════════════════════════════════════════════
#  start.sh — Lance le site "Games of IBM Bob" en local
#  Usage : bash start.sh
#  Le site reste actif jusqu'à Ctrl+C
# ════════════════════════════════════════════════════════════════════════════

ROOT="$(cd "$(dirname "$0")" && pwd)"

export DATABASE_URL="sqlite:///${ROOT}/data/gamesofibmbob.db"
export UPLOAD_DIR="${ROOT}/uploads"

mkdir -p "${ROOT}/data" "${ROOT}/uploads/thumbnails"

echo ""
echo "╔══════════════════════════════════════════════════╗"
echo "║   🏰  Games of IBM Bob — Saison 1                 ║"
echo "╠══════════════════════════════════════════════════╣"
echo "║  Accueil   → http://localhost:8000               ║"
echo "║  Catalogue → http://localhost:8000/catalogue     ║"
echo "║  API docs  → http://localhost:8000/docs          ║"
echo "╚══════════════════════════════════════════════════╝"
echo "  Ctrl+C pour arrêter."
echo ""

cd "${ROOT}/backend"
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
