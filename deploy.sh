#!/bin/bash
# ════════════════════════════════════════════════════════════════════════════
#  deploy.sh — Déploiement automatique "Games of IBM Bob" sur Hetzner Cloud
#  Usage : bash deploy.sh <IP_DU_SERVEUR>
#  Exemple : bash deploy.sh 65.21.123.45
# ════════════════════════════════════════════════════════════════════════════
set -e

SERVER_IP="${1:-}"
if [ -z "$SERVER_IP" ]; then
    echo "❌  Usage : bash deploy.sh <IP_DU_SERVEUR>"
    echo "   Exemple : bash deploy.sh 65.21.123.45"
    exit 1
fi

SSH="ssh -o StrictHostKeyChecking=no root@$SERVER_IP"
REMOTE_DIR="/opt/gamesofibmbob"
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo ""
echo "╔══════════════════════════════════════════════════════╗"
echo "║   🏰  Déploiement Games of IBM Bob                   ║"
echo "║   Serveur : $SERVER_IP"
echo "╚══════════════════════════════════════════════════════╝"
echo ""

# ─── 1. Préparer le serveur ──────────────────────────────────────────────────
echo "⚙️  [1/5] Préparation du serveur…"
$SSH "
    apt-get update -qq &&
    apt-get install -y -qq docker.io docker-compose rsync curl &&
    systemctl enable docker --now &&
    mkdir -p $REMOTE_DIR/uploads/thumbnails
"

# ─── 2. Copier les fichiers du projet ────────────────────────────────────────
echo "📦  [2/5] Envoi des fichiers…"
rsync -az --progress \
    --exclude='uploads/' \
    --exclude='data/' \
    --exclude='__pycache__/' \
    --exclude='*.pyc' \
    --exclude='.env' \
    --exclude='venv/' \
    "$PROJECT_DIR/" "root@$SERVER_IP:$REMOTE_DIR/"

# ─── 3. Créer le fichier .env sur le serveur ──────────────────────────────────
echo "🔑  [3/5] Configuration de l'environnement…"
if [ ! -f "$PROJECT_DIR/backend/.env" ]; then
    echo ""
    echo "⚠️  Aucun fichier backend/.env trouvé."
    echo "    Copie backend/.env.example en backend/.env et remplis les valeurs."
    echo "    Puis relance ce script."
    exit 1
fi
scp "$PROJECT_DIR/backend/.env" "root@$SERVER_IP:$REMOTE_DIR/backend/.env"

# ─── 4. Lancer les containers ────────────────────────────────────────────────
echo "🚀  [4/5] Lancement des services…"
$SSH "
    cd $REMOTE_DIR &&
    docker-compose -f docker-compose.prod.yml down --remove-orphans 2>/dev/null || true &&
    docker-compose -f docker-compose.prod.yml up -d --build
"

# ─── 5. Vérification ────────────────────────────────────────────────────────
echo "✅  [5/5] Vérification…"
sleep 5
HTTP_CODE=$($SSH "curl -s -o /dev/null -w '%{http_code}' http://localhost:8000/ || echo 000")
if [ "$HTTP_CODE" = "200" ]; then
    echo ""
    echo "🎉  Site déployé avec succès !"
    echo "    URL : http://$SERVER_IP"
    echo "    API : http://$SERVER_IP/docs"
else
    echo "⚠️  Le site répond avec le code HTTP $HTTP_CODE"
    echo "    Logs : ssh root@$SERVER_IP 'cd $REMOTE_DIR && docker-compose -f docker-compose.prod.yml logs --tail=50'"
fi
