# 📋 TODO — Games of IBM Bob

> Suivi complet des tâches de développement du site https://games-of-ibm-bob.onrender.com  
> Dernière mise à jour : 2026-12-16

---

## ✅ Complété — Infrastructure & Déploiement

- [x] Initialisation du dépôt GitHub public → https://github.com/pvillemagne/games-of-ibm-bob
- [x] Structure projet : `backend/` (FastAPI) + `frontend/` (templates + static)
- [x] `render.yaml` : configuration déploiement Render.com (web service + PostgreSQL free)
- [x] `docker-compose.yml` + `docker-compose.prod.yml` (dev local + prod Caddy)
- [x] `Dockerfile` backend
- [x] `Caddyfile` : reverse proxy HTTPS
- [x] `deploy.sh` : script déploiement Hetzner (optionnel)
- [x] `start.sh` : lancement local
- [x] `DEPLOY.md` : guide de déploiement complet
- [x] `requirements.txt` : fastapi, uvicorn, sqlalchemy, psycopg2, pydantic, jinja2, python-dotenv
- [x] `.env.example` : variables DATABASE_URL, TOKEN_EXPIRY_HOURS, SMTP_*
- [x] Premier déploiement Render.com + PostgreSQL → site en ligne
- [x] Redéploiement automatique à chaque push sur `main`
- [x] Migration auto colonnes DB au démarrage (`_run_migrations` — ALTER TABLE IF NOT EXISTS)
- [x] NoCacheStaticMiddleware : header `Cache-Control: no-store` sur `/static/` (fix cache CDN Render)
- [x] Cache-bust CSS `?v=3` dans tous les templates

---

## ✅ Complété — Backend FastAPI

- [x] `backend/main.py` : app FastAPI, middleware CORS, routes HTML, startup event
- [x] `backend/app/models/database.py` : modèles SQLAlchemy `Video` + `DownloadRequest`, compat SQLite/PostgreSQL
- [x] `backend/app/models/schemas.py` : schémas Pydantic `VideoBase`, `VideoCreate`, `VideoResponse`, `DownloadRequestCreate`, `DownloadTokenResponse`
- [x] `backend/app/routes/videos.py` : `GET /api/videos/`, `GET /api/videos/{id}`
- [x] `backend/app/routes/downloads.py` : `POST /api/downloads/request`, `GET /watch/{token}`
- [x] `backend/app/routes/admin.py` : `POST /api/admin/videos` (upsert protégé), `GET /api/admin/status`, `GET /api/admin/requests`, `GET /api/admin/requests/export.csv`, `DELETE /api/admin/videos/{id}`
- [x] `backend/app/services/email_service.py` : notifications SMTP
- [x] Colonne `box_url` ajoutée au modèle `Video` + migration auto
- [x] Colonne `youtube_id` / `youtube_url` vérifiées en migration
- [x] Route `/admin` HTML (page dashboard admin)
- [x] Logique `_resolve_download_url` : priorité `box_url` → `youtube_id` → erreur
- [x] RGPD non bloquant : consentement enregistré mais non obligatoire
- [x] `backend/inject_episodes.py` : script injection batch (--dry-run, --episode N, --status)
- [x] Fix SSL macOS dans `inject_episodes.py` (ctx.check_hostname=False)

---

## ✅ Complété — Frontend

- [x] `frontend/templates/index.html` : accueil (hero, stats, grille royaumes, derniers épisodes, about, footer)
- [x] `frontend/templates/catalogue.html` : catalogue filtrable (par royaume + recherche)
- [x] `frontend/templates/player.html` : lecteur YouTube iframe + modale RGPD + formulaire
- [x] `frontend/templates/admin.html` : dashboard admin (login par token, tableau leads, stats, filtres, export CSV)
- [x] `frontend/static/css/main.css` : thème complet Game of Thrones (~1465 lignes)
  - [x] Variables CSS (couleurs, typographie, espacements)
  - [x] Header fixe avec logos
  - [x] Hero plein écran avec overlay
  - [x] Grille des royaumes (révélés + scellés 🔒)
  - [x] Cards vidéo (thumbnail, badge épisode, badge royaume, stats)
  - [x] Modale RGPD (formulaire multi-étapes)
  - [x] Lecteur YouTube embed
  - [x] Footer
  - [x] Responsive mobile
  - [x] Badges royaumes : watsonx, ibm i, mainframe, maximo, cobol, api, souverainete, spinoff
- [x] `frontend/static/js/api.js` : client fetch API + référentiel HOUSES_SEASON_1 + helpers
- [x] `frontend/static/js/home.js` : grille royaumes révélés/scellés, stats, épisodes récents
- [x] `frontend/static/js/catalogue.js` : filtrage par royaume, recherche, tri narratif `sortKey()`
- [x] `frontend/static/js/player.js` : lecteur YouTube, modale RGPD, formulaire, gestion token
- [x] Logos `logo-arrow-ecs.png` + `logo-ibm-distributor.png` dans `frontend/static/images/`

---

## ✅ Complété — Corrections & Améliorations UI

- [x] Renommage "Maison/House" → "Royaume" dans toute l'UI (api.js, home.js, templates, css)
- [x] Fix bug lecteur : `categoryBadgeClass()` manquant dans `api.js` → page player plantait
- [x] Fix parsing URL player : `replace(/\/$/, '')` pour éviter NaN si URL se termine par `/`
- [x] Fix thumbnails tronquées : `maxresdefault.jpg` (sans bandes noires) + fallback `hqdefault`
- [x] Fix boucle infinie `onerror` : `this.onerror=null` avant fallback `hqdefault`
- [x] Fix ratio thumbnail : `aspect-ratio: 16/7` + `object-position: center 15%` (titre visible)
- [x] Logos dans le hero page d'accueil (bloc centré, bordure dorée, Arrow 56px + IBM 68px)
- [x] Logos header plus grands (Arrow 48px, IBM 56px, header 80px)
- [x] Modale succès : texte "Télécharger la vidéo" (au lieu de "Regarder sur YouTube")
- [x] Formulaire RGPD : `required` retiré de la case, plus de message d'erreur bloquant

---

## ✅ Complété — Système Spin-offs

- [x] Convention `season=0` pour les spin-offs
- [x] `spinoff_number=N` dans les tags pour dissocier numéro d'affichage du numéro de tri
- [x] `Api.isSpinoff(video)` : détection automatique
- [x] `Api.spinoffLabel(video)` : lecture `spinoff_number` depuis les tags
- [x] Badge **SPIN-OFF N** violet (`ep-badge--spinoff`) dans les cards
- [x] Tri narratif `sortKey()` : spin-off après l'épisode de même `episode_number`
- [x] Badges royaumes spin-offs : `transition` → violet, `souverainete` → rose/fuchsia

---

## ✅ Complété — Épisodes publiés

| # | Titre | Royaume | YouTube | Box | Publié |
|---|-------|---------|---------|-----|--------|
| Spin-off 1 | Le Chancelier François, la modernisation du Trône ! | 🔮 Transformation Numérique | ✅ | ✅ | ✅ |
| Ép. 1 | La Découverte du Royaume | 👑 IBM Bob | ✅ | ✅ | ✅ |
| Ép. 2 | Les Secrets de l'IBM i | 🏛️ IBM i | ✅ | ✅ | ✅ |
| Ép. 3 | Les Gardiens du Mainframe IBM Z | ⚡ Mainframe | ✅ | ✅ | ✅ |
| Ép. 4 | Le Royaume IBM Maximo, le Gardien des Actifs ! | 🏰 IBM Maximo | ✅ | ✅ | ✅ |
| Ép. 5 | La transformation du Royaume COBOL vers Java ! | ⚙️ Modernisation | ✅ | ✅ | ✅ |
| Ép. 6 | Le Royaume des API remporte une bataille ! | 🔗 API | ✅ | ✅ | ✅ |
| Spin-off 2 | La souveraineté entre les Royaumes ! | 🛡️ Souveraineté | ✅ | ✅ | ✅ |

---

## 🚧 À faire — Contenu

- [ ] Épisode 7 : titre, description, YouTube, Box, royaume
- [ ] Épisode 8 : titre, description, YouTube, Box, royaume
- [ ] Épisode 9 : titre, description, YouTube, Box, royaume
- [ ] Épisode 10 : titre, description, YouTube, Box, royaume
- [ ] Épisode 11 : titre, description, YouTube, Box, royaume
- [ ] Épisode 12 (grande finale) : titre, description, YouTube, Box, royaume
- [ ] Spin-offs additionnels éventuels (après Ép.7, 8, etc.)

---

## 🚧 À faire — Assets

- [ ] Image hero `hero-main.jpg` (1920×800px, thème GoT avec trône + bannières) → `frontend/static/images/`
- [ ] Favicon `favicon.ico` / `favicon.png` aux couleurs du site

---

## 🚧 À faire — Sécurité

- [ ] ⚠️ Révoquer le token GitHub exposé → https://github.com/settings/tokens
- [ ] Restreindre `allow_origins` CORS à `games-of-ibm-bob.onrender.com` en production

---

## 🚧 À faire — Vérifications

- [ ] Tester formulaire RGPD + téléchargement Box sur épisodes 1→6 + spin-offs
- [ ] Vérifier affichage logos hero (Arrow + IBM) sur toutes les pages
- [ ] Vérifier page admin `/admin` : stats, export CSV, tri colonnes
- [ ] Vérifier ordre d'affichage narratif : Ép.1 → Ép.2 → Spin-off 1 → Ép.3 → … → Ép.6 → Spin-off 2
- [ ] Test mobile (responsive) : header, cards, modale

---

## 💡 Backlog — Améliorations futures

- [ ] Recherche plein texte globale (titre + description + tags)
- [ ] Notifications email aux leads à la sortie d'un nouvel épisode (SMTP)
- [ ] Statistiques de vues / téléchargements par épisode dans le dashboard admin
- [ ] Graphiques dans l'admin (courbe de leads dans le temps, par épisode)
- [ ] SEO : balises `og:image`, `og:description` dynamiques par épisode
- [ ] Miniature personnalisée par épisode (si YouTube ne la génère pas)
- [ ] Saison 2 : préparer le catalogue (nouveaux royaumes, nouveau hero)
- [ ] PWA : manifest + service worker pour accès hors-ligne
- [ ] Internationalisation EN/FR (switch de langue)
- [ ] Partage réseaux sociaux (boutons LinkedIn, X/Twitter par épisode)
- [ ] Page "Intervenants" : fiches des speakers de chaque épisode

---

## 🔑 Référence rapide

| Ressource | Valeur |
|-----------|--------|
| 🌐 Site production | https://games-of-ibm-bob.onrender.com |
| 💻 GitHub | https://github.com/pvillemagne/games-of-ibm-bob |
| 🔐 Admin token | `LSYzqQ2m3gSJ5DsobuFdXQ0AbPFBpgDmAL6tAQ6yOoU` |
| 🛡️ Page admin | https://games-of-ibm-bob.onrender.com/admin |
| 📋 Injecter un épisode | `python3 backend/inject_episodes.py --episode N` |
| 📊 Voir le statut en prod | `python3 backend/inject_episodes.py --status` |
| 🧪 Dry-run | `python3 backend/inject_episodes.py --dry-run` |

---

## 📁 Fichiers clés

```
Games of IBM Bob/
├── TODO.md                              ← ce fichier
├── README.md
├── DEPLOY.md
├── render.yaml                          ← config Render (web + PostgreSQL)
├── backend/
│   ├── main.py                          ← FastAPI app
│   ├── inject_episodes.py               ← script injection épisodes
│   ├── requirements.txt
│   └── app/
│       ├── models/database.py           ← Video, DownloadRequest + migrations
│       ├── models/schemas.py            ← Pydantic schemas
│       ├── routes/videos.py             ← GET /api/videos/
│       ├── routes/downloads.py          ← POST /api/downloads/request
│       └── routes/admin.py              ← routes admin protégées
└── frontend/
    ├── templates/
    │   ├── index.html                   ← accueil
    │   ├── catalogue.html               ← catalogue
    │   ├── player.html                  ← lecteur + modale RGPD
    │   └── admin.html                   ← dashboard admin
    └── static/
        ├── css/main.css                 ← thème complet (~1465 lignes)
        ├── js/api.js                    ← client API + royaumes
        ├── js/home.js                   ← page accueil
        ├── js/catalogue.js              ← catalogue + tri
        ├── js/player.js                 ← lecteur + formulaire
        └── images/
            ├── logo-arrow-ecs.png
            ├── logo-ibm-distributor.png
            └── hero-main.jpg            ← ⚠️ MANQUANT
```
