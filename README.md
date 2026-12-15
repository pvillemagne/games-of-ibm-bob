# 🎬 Games of IBM Bob

> Plateforme de replays et vidéos IBM — Arrow ECS France × IBM Distributor

---

## 📋 Description

Site web public permettant aux partenaires Arrow ECS France de :
- Visionner en streaming les replays et vidéos IBM Bob
- Télécharger les vidéos en qualité originale (après formulaire RGPD)
- Explorer les sessions par thématique (watsonx, Cloud, Security, Power, Z Systems…)

**100% gratuit. Aucun abonnement.**

---

## 🏗️ Architecture

```
Games of IBM Bob/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   │   ├── database.py      ← Modèles SQLAlchemy (Video, DownloadRequest)
│   │   │   └── schemas.py       ← Schémas Pydantic (validation API)
│   │   ├── routes/
│   │   │   ├── videos.py        ← API GET /api/videos/
│   │   │   └── downloads.py     ← API POST /api/downloads/request + GET /file/{token}
│   │   └── services/
│   │       └── email_service.py ← Notifications e-mail admin
│   ├── main.py                  ← Point d'entrée FastAPI
│   ├── add_video.py             ← Script interactif d'ajout de vidéo
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── templates/
│   │   ├── index.html           ← Page d'accueil
│   │   ├── catalogue.html       ← Catalogue / galerie
│   │   └── player.html          ← Lecteur vidéo + modale téléchargement
│   └── static/
│       ├── css/main.css         ← Thème "Games of IBM Bob" (dark fantasy)
│       ├── js/
│       │   ├── api.js           ← Client API fetch
│       │   ├── home.js          ← Script page d'accueil
│       │   ├── catalogue.js     ← Script page catalogue
│       │   └── player.js        ← Script lecteur + formulaire de téléchargement
│       └── images/
│           ├── logo-arrow-ecs.png       ← ⚠️ À REMPLACER
│           └── logo-ibm-distributor.png ← ⚠️ À REMPLACER
├── uploads/                     ← Vidéos MP4 + thumbnails (non versionné)
│   └── thumbnails/
├── nginx/
│   └── nginx.conf               ← Configuration reverse proxy
└── docker-compose.yml
```

---

## 🚀 Installation et démarrage

### Prérequis
- Docker & Docker Compose
- ou Python 3.12+ et PostgreSQL

### Option 1 — Docker (recommandé)

```bash
# 1. Cloner / copier le projet
cd "Games of IBM Bob"

# 2. Configurer les variables d'environnement
cp backend/.env.example backend/.env
# Éditer backend/.env avec vos valeurs

# 3. Lancer les services
docker-compose up -d

# 4. Le site est disponible sur http://localhost:8000
```

### Option 2 — Développement local

```bash
cd backend

# Créer l'environnement Python
python -m venv venv
source venv/bin/activate      # Windows : venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt

# Configurer
cp .env.example .env
# Éditer .env

# Démarrer PostgreSQL (ou adapter DATABASE_URL pour SQLite)
# puis lancer le serveur
python main.py
# ou
uvicorn main:app --reload
```

---

## 📁 Ajouter des vidéos

### Via le script interactif

```bash
cd backend
source venv/bin/activate
python add_video.py
```

Le script vous demandera :
- **Titre** de la vidéo
- **Description** (optionnel)
- **Catégorie** : watsonx / Cloud / Security / Power / Z Systems
- **Tags** (séparés par des virgules)
- **Nom du fichier MP4** (à placer dans `uploads/`)
- **Thumbnail** (à placer dans `uploads/thumbnails/`)
- **Durée** (ex: `1:23:45`)

### Structure du dossier uploads

```
uploads/
├── mon-replay-watsonx.mp4
├── demo-ibm-cloud.mp4
└── thumbnails/
    ├── mon-replay-watsonx.jpg
    └── demo-ibm-cloud.jpg
```

---

## 🖼️ Remplacer les logos

Déposer vos logos dans `frontend/static/images/` :
- `logo-arrow-ecs.png` — Logo Arrow ECS France (hauteur recommandée : 72px)
- `logo-ibm-distributor.png` — Logo IBM Distributor (hauteur recommandée : 72px)

---

## 🌐 Mise en production

1. Modifier `nginx/nginx.conf` → remplacer `gamesofibmbob.fr` par votre domaine
2. Installer des certificats SSL (Let's Encrypt recommandé) dans `nginx/certs/`
3. Changer le mot de passe PostgreSQL dans `docker-compose.yml`
4. Configurer le SMTP dans les variables d'environnement pour les notifications
5. Restreindre le CORS dans `backend/main.py` (remplacer `"*"` par votre domaine)

---

## 📊 Administration

### Consulter les téléchargements

```sql
SELECT
    dr.requested_at,
    dr.first_name || ' ' || dr.last_name AS nom,
    dr.email,
    dr.company,
    dr.video_title,
    dr.country,
    dr.newsletter_consent
FROM download_requests dr
ORDER BY dr.requested_at DESC;
```

### Statistiques vidéos

```sql
SELECT title, view_count, download_count, category
FROM videos
ORDER BY download_count DESC;
```

---

## 🔧 Variables d'environnement

| Variable | Description | Exemple |
|---|---|---|
| `DATABASE_URL` | URL PostgreSQL | `postgresql://user:pwd@localhost/db` |
| `UPLOAD_DIR` | Chemin des vidéos | `../uploads` |
| `TOKEN_EXPIRY_HOURS` | Durée lien de téléchargement | `24` |
| `SMTP_HOST` | Serveur SMTP | `smtp.gmail.com` |
| `SMTP_PORT` | Port SMTP | `587` |
| `SMTP_USER` | Compte SMTP | `email@gmail.com` |
| `SMTP_PASSWORD` | Mot de passe SMTP | `xxxx` |
| `ADMIN_EMAIL` | E-mail admin notifications | `admin@votresite.fr` |

---

## 🛡️ RGPD

Chaque téléchargement enregistre :
- Nom, prénom, e-mail, société, fonction, téléphone, pays
- Consentement RGPD (obligatoire)
- Consentement newsletter (optionnel)
- IP et user-agent (traçabilité)

Les données sont stockées dans la table `download_requests` de PostgreSQL.

---

*Made with ❤️ by Arrow ECS France — Games of IBM Bob*
