/**
 * api.js — Client API Games of IBM Bob
 * Fournit les fonctions fetch vers le backend FastAPI + données des Maisons.
 */

const API_BASE = '';  // même origine

/* ═══════════════════════════════════════════════════════════════════════════
   RÉFÉRENTIEL DES ROYAUMES — Saison 1
   12 slots : chaque épisode révèle un royaume.
   Les royaumes non encore révélés restent "scellés" (sealed).
   ═══════════════════════════════════════════════════════════════════════════ */
const HOUSES_SEASON_1 = [
    // Royaumes révélés (Épisodes 1→5 + Spin-offs)
    { key: 'ibm bob',     label: 'Royaume IBM Bob',                icon: '👑', color: '#c9a84c', borderColor: '#e8d070', motto: 'Votre copilote IA pour tout construire' },
    { key: 'ibm i',       label: 'Royaume IBM i',                  icon: '🏛️', color: '#00a07a', borderColor: '#34d399', motto: 'La puissance éprouvée. L\'avenir assuré.' },
    { key: 'mainframe',   label: 'Royaume Mainframe',              icon: '⚡', color: '#1a6b4a', borderColor: '#22c55e', motto: 'Les gardiens de la puissance éprouvée.' },
    { key: 'maximo',      label: 'Royaume IBM Maximo',             icon: '🏰', color: '#b45309', borderColor: '#fbbf24', motto: 'Gardiens des actifs. Maîtres de la maintenance.' },
    { key: 'cobol',       label: 'Royaume Modernisation',            icon: '⚙️', color: '#1d4ed8', borderColor: '#60a5fa', motto: 'Moderniser le passé. Construire l\'avenir.' },
    { key: 'transition',  label: 'Royaume Transformation Numérique', icon: '🔮', color: '#7c5cd8', borderColor: '#c4b5fd', motto: 'Moderniser. Transformer. Gouverner.' },
    { key: 'api',         label: 'Royaume des API',                  icon: '🔗', color: '#0891b2', borderColor: '#22d3ee', motto: 'Connecter. Intégrer. Accélérer.' },
    { key: 'souverainete',   label: 'Royaume Souveraineté',          icon: '🛡️', color: '#be185d', borderColor: '#f472b6', motto: 'Souveraineté. Sécurité. Confidentialité.' },
    { key: 'cybersecurite',  label: 'Royaume Cybersécurité',         icon: '🔐', color: '#dc2626', borderColor: '#f87171', motto: 'Protéger. Détecter. Défendre.' },
    { key: 'planning',       label: 'Royaume Analytics',             icon: '📊', color: '#0d9488', borderColor: '#2dd4bf', motto: 'Modéliser. Anticiper. Piloter.' },
    // Royaumes encore scellés (révélés au fil des épisodes 9→12)
    { key: null, label: '???', icon: '🔒', color: '#1a1a2e', borderColor: '#2a2a4a', motto: 'Épisode 9 — Le royaume sera révélé…', sealed: true },
    { key: null, label: '???', icon: '🔒', color: '#1a1a2e', borderColor: '#2a2a4a', motto: 'Épisode 10 — Le royaume sera révélé…', sealed: true },
    { key: null, label: '???', icon: '🔒', color: '#1a1a2e', borderColor: '#2a2a4a', motto: 'Épisode 11 — Le royaume sera révélé…', sealed: true },
    { key: null, label: '???', icon: '🔒', color: '#1a1a2e', borderColor: '#2a2a4a', motto: 'Épisode 12 — Le royaume sera révélé…', sealed: true },
];

const Api = {

    houses: HOUSES_SEASON_1,

    /**
     * Liste les vidéos publiées.
     */
    async getVideos({ season = null, house = null, limit = 50, skip = 0 } = {}) {
        const params = new URLSearchParams({ limit, skip, published_only: true });
        if (season) params.set('season', season);
        if (house)  params.set('category', house);
        const res = await fetch(`${API_BASE}/api/videos/?${params}`);
        if (!res.ok) throw new Error(`API error ${res.status}`);
        return res.json();
    },

    /**
     * Récupère une vidéo par ID.
     */
    async getVideo(id) {
        const res = await fetch(`${API_BASE}/api/videos/${id}`);
        if (!res.ok) throw new Error(`API error ${res.status}`);
        return res.json();
    },

    /**
     * Récupère les catégories disponibles.
     */
    async getCategories() {
        const res = await fetch(`${API_BASE}/api/videos/categories/list`);
        if (!res.ok) throw new Error(`API error ${res.status}`);
        return res.json();
    },

    /**
     * Soumet un formulaire de demande de téléchargement.
     */
    async requestDownload(payload) {
        const res = await fetch(`${API_BASE}/api/downloads/request`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
        });
        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || `Erreur ${res.status}`);
        }
        return res.json();
    },

    /**
     * Retourne les royaumes révélés à partir de la liste des vidéos.
     * Un royaume est "révélé" si au moins une vidéo publiée a ce champ house.
     */
    getRevealedHouses(videos) {
        const revealedKeys = new Set(
            videos
                .filter(v => v.house)
                .map(v => v.house.toLowerCase())
        );
        return this.houses.map(h => ({
            ...h,
            revealed: !h.sealed && h.key && revealedKeys.has(h.key.toLowerCase()),
            videos: videos.filter(v => v.house && v.house.toLowerCase() === (h.key || '').toLowerCase()),
        }));
    },

    /**
     * Retourne les infos d'une maison par sa clé.
     */
    getHouseByKey(key) {
        return this.houses.find(h => h.key && h.key.toLowerCase() === (key || '').toLowerCase()) || null;
    },

    /* ── Formatage ─────────────────────────────────────────────────────────── */

    formatNumber(n) {
        if (n == null) return '—';
        if (n >= 1000) return (n / 1000).toFixed(1).replace(/\.0$/, '') + 'k';
        return n.toString();
    },

    formatSize(bytes) {
        if (!bytes) return '';
        if (bytes >= 1e9) return (bytes / 1e9).toFixed(1) + ' Go';
        return (bytes / 1e6).toFixed(0) + ' Mo';
    },

    /**
     * Thumbnail YouTube HD automatique — aucun upload nécessaire.
     * YouTube fournit plusieurs résolutions :
     *   maxresdefault.jpg (1280x720) — pas toujours disponible
     *   hqdefault.jpg     (480x360)  — toujours disponible
     *   mqdefault.jpg     (320x180)
     */
    thumbnailUrl(video) {
        if (video.thumbnail_url) return video.thumbnail_url;   // vignette personnalisée prioritaire
        if (video.youtube_id) {
            return `https://img.youtube.com/vi/${video.youtube_id}/sddefault.jpg`;
        }
        return null;
    },

    thumbnailUrlHD(video) {
        if (video.thumbnail_url) return video.thumbnail_url;   // vignette personnalisée prioritaire
        if (video.youtube_id) {
            return `https://img.youtube.com/vi/${video.youtube_id}/maxresdefault.jpg`;
        }
        return null;
    },

    youtubeEmbedUrl(youtube_id, options = {}) {
        const params = new URLSearchParams({
            rel: 0,           // pas de vidéos suggérées externes
            modestbranding: 1,// logo YouTube discret
            color: 'white',
            ...options,
        });
        return `https://www.youtube.com/embed/${youtube_id}?${params}`;
    },

    youtubeWatchUrl(youtube_id) {
        return `https://www.youtube.com/watch?v=${youtube_id}`;
    },

    /**
     * Classe CSS de badge selon le royaume / catégorie.
     * Alias categoryBadgeClass pour compatibilité avec player.js.
     */
    houseBadgeClass(house) {
        const map = {
            'watsonx':     'badge--house-watsonx',
            'orchestrate': 'badge--house-orchestrate',
            'ibm i':       'badge--house-mainframe',
            'mainframe':   'badge--house-mainframe',
            'ibm bob':     'badge--house-ibmbob',
            'dev':         'badge--house-dev',
            'transition':  'badge--spinoff',
            'maximo':      'badge--house-maximo',
            'cobol':       'badge--house-cobol',
            'api':         'badge--house-api',
            'souverainete':   'badge--house-souverainete',
            'cybersecurite':  'badge--house-cybersecurite',
            'planning':       'badge--house-planning',
        };
        return map[(house || '').toLowerCase()] || 'badge--category';
    },

    categoryBadgeClass(category) {
        if ((category || '').toLowerCase() === 'spinoff') return 'badge--spinoff';
        return this.houseBadgeClass(category);
    },

    isSpinoff(video) {
        return video.season === 0 || (video.category || '').toLowerCase() === 'spinoff';
    },

    spinoffLabel(video) {
        // Cherche spinoff_number dans les tags (ex: "spinoff_number=1")
        const tags = video.tags || '';
        const match = tags.match(/spinoff_number=(\d+)/);
        const num = match ? match[1] : video.episode_number;
        return `Spin-off ${num}`;
    },
};
