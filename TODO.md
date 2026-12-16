# 📋 TODO — Games of IBM Bob

> Suivi des tâches de développement du site https://games-of-ibm-bob.onrender.com

---

## ✅ Complété

- [x] Structure projet (backend FastAPI + frontend HTML/CSS/JS)
- [x] Modèles DB : `Video`, `DownloadRequest` (SQLAlchemy, PostgreSQL/SQLite)
- [x] Routes API : `/api/videos/`, `/api/downloads/request`, `/api/admin/videos`
- [x] Pages HTML : accueil (`index.html`), catalogue (`catalogue.html`), lecteur (`player.html`)
- [x] CSS thème Game of Thrones (dark fantasy, police Cinzel, couleurs sombres + or)
- [x] JS : `api.js`, `home.js`, `catalogue.js`, `player.js`
- [x] Logos Arrow ECS France + IBM Partner Plus Distributor
- [x] Déploiement Render.com + PostgreSQL (gratuit)
- [x] Migration auto colonnes DB au démarrage (`_run_migrations`)
- [x] Fix bug lecteur YouTube (`categoryBadgeClass` manquant)
- [x] Fix thumbnails : `maxresdefault` + fallback `hqdefault` + `onerror=null`
- [x] Fix ratio thumbnail : `16/7` + `object-position: center 15%`
- [x] Renommage "Maison/House" → "Royaume" dans toute l'UI
- [x] Logos dans le hero page d'accueil (plus grands : 56px / 68px)
- [x] Formulaire RGPD non bloquant (case optionnelle)
- [x] Téléchargement via Box.com (priorité sur YouTube)
- [x] Page admin `/admin` : tableau leads, stats, filtres, tri, export CSV
- [x] Routes admin : `GET /api/admin/requests`, `GET /api/admin/requests/export.csv`
- [x] Script `inject_episodes.py` : injection batch des épisodes
- [x] Support Spin-offs (`season=0`) : badge violet, `sortKey`, `spinoffLabel()`
- [x] Tri narratif `sortKey()` : spin-offs intercalés après l'épisode correspondant
- [x] NoCacheStaticMiddleware : évite le cache CDN Render sur `/static/`
- [x] Cache-bust CSS (`?v=3`) dans tous les templates

---

## 🎬 Épisodes Saison 1

| Ép. | Titre | Royaume | YouTube | Box | Publié |
|-----|-------|---------|---------|-----|--------|
| Spin-off 1 | Le Chancelier François, la modernisation du Trône ! | Transformation Numérique 🔮 | ✅ | ✅ | ✅ |
| 1 | La Découverte du Royaume | IBM Bob 👑 | ✅ | ✅ | ✅ |
| 2 | Les Secrets de l'IBM i | IBM i 🏛️ | ✅ | ✅ | ✅ |
| 3 | Les Gardiens du Mainframe IBM Z | Mainframe ⚡ | ✅ | ✅ | ✅ |
| 4 | Le Royaume IBM Maximo, le Gardien des Actifs ! | IBM Maximo 🏰 | ✅ | ✅ | ✅ |
| 5 | La transformation du Royaume COBOL vers Java ! | Modernisation ⚙️ | ✅ | ✅ | ✅ |
| 6 | Le Royaume des API remporte une bataille ! | API 🔗 | ✅ | ✅ | ✅ |
| Spin-off 2 | La souveraineté entre les Royaumes ! | Souveraineté 🛡️ | ✅ | ✅ | ✅ |
| 7 | ⏳ À définir | ⏳ | ⏳ | ⏳ | ⏳ |
| 8 | ⏳ À définir | ⏳ | ⏳ | ⏳ | ⏳ |
| 9 | ⏳ À définir | ⏳ | ⏳ | ⏳ | ⏳ |
| 10 | ⏳ À définir | ⏳ | ⏳ | ⏳ | ⏳ |
| 11 | ⏳ À définir | ⏳ | ⏳ | ⏳ | ⏳ |
| 12 | ⏳ À définir | ⏳ | ⏳ | ⏳ | ⏳ |

---

## 🚧 En cours / À faire

### 🎬 Contenu
- [ ] Épisode 7 : titre, description, YouTube, Box
- [ ] Épisode 8 : titre, description, YouTube, Box
- [ ] Épisode 9 : titre, description, YouTube, Box
- [ ] Épisode 10 : titre, description, YouTube, Box
- [ ] Épisode 11 : titre, description, YouTube, Box
- [ ] Épisode 12 (finale) : titre, description, YouTube, Box

### 🖼️ Assets
- [ ] Image hero `hero-main.jpg` (1920×800px, thème GoT) à déposer dans `frontend/static/images/`

### 🔐 Sécurité
- [ ] ⚠️ Révoquer le token GitHub exposé → https://github.com/settings/tokens

### 🛠️ Technique
- [ ] Vérifier affichage logos hero après déploiement NoCacheStaticMiddleware
- [ ] Tester formulaire RGPD + téléchargement Box sur épisodes 1→6
- [ ] Vérifier page admin `/admin` : stats, export CSV, tri

### ✨ Améliorations futures (backlog)
- [ ] Page de recherche globale (plein texte)
- [ ] Notifications email aux leads lors de la sortie d'un nouvel épisode
- [ ] Statistiques de vues par épisode dans le dashboard admin
- [ ] Saison 2 : préparer le catalogue
- [ ] SEO : meta og:image, og:description par épisode
- [ ] PWA : manifest + service worker pour accès offline

---

## 🔑 Référence rapide

| Ressource | Valeur |
|-----------|--------|
| Site production | https://games-of-ibm-bob.onrender.com |
| GitHub | https://github.com/pvillemagne/games-of-ibm-bob |
| Admin token | `LSYzqQ2m3gSJ5DsobuFdXQ0AbPFBpgDmAL6tAQ6yOoU` |
| Page admin | https://games-of-ibm-bob.onrender.com/admin |
| Injecter un épisode | `python3 backend/inject_episodes.py --episode N` |
| Voir le statut | `python3 backend/inject_episodes.py --status` |
