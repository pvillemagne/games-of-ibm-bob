# 🚀 Guide de déploiement — Games of IBM Bob

**Site public accessible en ~20 minutes. Coût : ~4-5 €/mois.**

---

## Architecture

```
Visiteur → Hetzner VPS (4,35 €/mois)
              ├── Caddy  (HTTPS automatique)
              ├── FastAPI (backend Python)
              └── PostgreSQL (base de données)

Les vidéos sont sur YouTube → zéro coût de stockage, streaming mondial gratuit.
```

---

## Étape 1 — Créer le serveur Hetzner (5 min)

1. Créer un compte sur **https://www.hetzner.com/cloud**
2. **Nouveau projet** → "Games of IBM Bob"
3. **Ajouter un serveur** :
   - Image : **Ubuntu 24.04**
   - Type : **CX22** (4 Go RAM, 2 vCPU) = ~4,35 €/mois
   - Datacenter : Falkenstein ou Helsinki
   - SSH Key : coller le contenu de `~/.ssh/id_rsa.pub`
     > Pas de clé SSH ? Exécuter : `ssh-keygen -t rsa -b 4096`
4. **Noter l'adresse IP** du serveur (ex : `65.21.123.45`)

---

## Étape 2 — Préparer la configuration (2 min)

```bash
cd "Games of IBM Bob/backend"
cp .env.example .env
```

Ouvrir `.env` et remplir **au minimum** :

```env
DATABASE_URL=postgresql://gamesuser:MOT_DE_PASSE_FORT@localhost:5432/gamesofibmbob
DB_PASSWORD=MOT_DE_PASSE_FORT
```

> Générer un mot de passe fort : `openssl rand -base64 24`

---

## Étape 3 — Déployer (3 min)

```bash
cd "Games of IBM Bob"
chmod +x deploy.sh
bash deploy.sh 65.21.123.45
```

Le script installe Docker, copie le projet, démarre les services.

**✅ Le site est en ligne sur `http://65.21.123.45`**

---

## Étape 4 — Publier les vidéos sur YouTube

Pour chaque épisode :
1. Uploader la vidéo sur **YouTube Studio** (https://studio.youtube.com)
2. Renseigner le titre, la description
3. Dans la section **Visibilité**, choisir **"Non répertorié"** ou **"Public"**
4. Une fois publié, copier l'**ID de la vidéo** dans l'URL :
   `https://www.youtube.com/watch?v=`**`dQw4w9WgXcQ`** ← c'est l'ID

---

## Étape 5 — Enregistrer les épisodes en base

```bash
ssh root@65.21.123.45 "cd /opt/gamesofibmbob/backend && python3 add_video.py"
```

Le script interactif demande :
- Titre de l'épisode
- Numéro (1 à 12)
- Maison révélée (watsonx, Orchestrate, Mainframe, IBM Bob, Dev…)
- **URL ou ID YouTube** (accepte `https://youtu.be/xxx`, `https://youtube.com/watch?v=xxx`, ou l'ID seul)
- Durée

---

## Étape 6 — Ajouter un domaine + HTTPS (optionnel, 10 min)

1. Acheter un domaine (ex : `gamesofibmbob.fr` sur OVH ~8€/an)
2. Créer un enregistrement DNS **A** : `gamesofibmbob.fr` → `65.21.123.45`
3. Sur le serveur, modifier le Caddyfile :
   ```bash
   ssh root@65.21.123.45 "nano /opt/gamesofibmbob/Caddyfile"
   ```
   Décommenter le bloc domaine, commenter `:80`.
4. Redémarrer Caddy :
   ```bash
   ssh root@65.21.123.45 "cd /opt/gamesofibmbob && docker-compose -f docker-compose.prod.yml restart caddy"
   ```
   → **HTTPS automatique** via Let's Encrypt ✅

---

## Commandes utiles

```bash
IP=65.21.123.45   # remplacer par votre IP

# Logs en temps réel
ssh root@$IP "cd /opt/gamesofibmbob && docker-compose -f docker-compose.prod.yml logs -f"

# Redémarrer après une modif
ssh root@$IP "cd /opt/gamesofibmbob && docker-compose -f docker-compose.prod.yml restart"

# Mettre à jour le code du site
bash deploy.sh $IP

# Ajouter un épisode
ssh root@$IP "cd /opt/gamesofibmbob/backend && python3 add_video.py"

# Voir les demandes de téléchargement
ssh root@$IP "cd /opt/gamesofibmbob && docker-compose -f docker-compose.prod.yml exec db \
  psql -U gamesuser -d gamesofibmbob \
  -c 'SELECT requested_at, first_name, last_name, email, company, video_title FROM download_requests ORDER BY requested_at DESC LIMIT 20;'"

# Espace disque utilisé par les vidéos
ssh root@$IP "du -sh /opt/gamesofibmbob/uploads/"
```

---

## Coûts récapitulatifs

| Service | Coût |
|---------|------|
| Hetzner CX22 (VPS) | ~4,35 €/mois |
| YouTube (stockage vidéos) | **Gratuit** |
| Thumbnails (générées par YouTube) | **Gratuit** |
| Domaine .fr (optionnel) | ~8 €/an |
| **Total** | **~5 €/mois** |

> Le CX22 (40 Go de disque) est largement suffisant — aucune vidéo stockée sur le serveur.
> Le serveur héberge uniquement le code, la base de données (~quelques Mo) et les assets statiques.
