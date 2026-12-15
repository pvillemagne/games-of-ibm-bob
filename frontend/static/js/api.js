/**
 * api.js — Client API Games of IBM Bob
 * Fournit les fonctions fetch vers le backend FastAPI + données des Maisons.
 */

const API_BASE = '';  // même origine

/* ═══════════════════════════════════════════════════════════════════════════
   RÉFÉRENTIEL DES MAISONS — Saison 1
   12 slots : chaque épisode révèle une maison.
   Les maisons non encore révélées restent "scellées" (sealed).
   ═══════════════════════════════════════════════════════════════════════════ */
const HOUSES_SEASON_1 = [
    // Les 5 maisons visibles sur l'image principale
    { key: 'watsonx',     label: 'House watsonx',     icon: '🤖', color: '#7c5cd8', borderColor: '#a78bfa', motto: 'La donnée intelligente, au service de vos idées' },
    { key: 'orchestrate', label: 'House Orchestrate',  icon: '🔄', color: '#0062ff', borderColor: '#4589ff', motto: 'Orchestrer. Automatiser. Accélérer.' },
    { key: 'mainframe',   label: 'House Mainframe',    icon: '🏛️', color: '#00a07a', borderColor: '#34d399', motto: 'La puissance éprouvée. L\'avenir assuré.' },
    { key: 'ibm bob',     label: 'House IBM Bob',      icon: '👑', color: '#c9a84c', borderColor: '#e8d070', motto: 'Votre copilote IA pour tout construire' },
    { key: 'dev',         label: 'House Dev',          icon: '💻', color: '#e34c26', borderColor: '#f87171', motto: 'Générer. Expliquer. Optimiser. Déployer.' },
    // 7 maisons encore scellées (révélées au fil des épisodes 6→12)
    { key: null, label: '???', icon: '🔒', color: '#1a1a2e', borderColor: '#2a2a4a', motto: 'Épisode 6 — La maison sera révélée…', sealed: true },
    { key: null, label: '???', icon: '🔒', color: '#1a1a2e', borderColor: '#2a2a4a', motto: 'Épisode 7 — La maison sera révélée…', sealed: true },
    { key: null, label: '???', icon: '🔒', color: '#1a1a2e', borderColor: '#2a2a4a', motto: 'Épisode 8 — La maison sera révélée…', sealed: true },
    { key: null, label: '???', icon: '🔒', color: '#1a1a2e', borderColor: '#2a2a4a', motto: 'Épisode 9 — La maison sera révélée…', sealed: true },
    { key: null, label: '???', icon: '🔒', color: '#1a1a2e', borderColor: '#2a2a4a', motto: 'Épisode 10 — La maison sera révélée…', sealed: true },
    { key: null, label: '???', icon: '🔒', color: '#1a1a2e', borderColor: '#2a2a4a', motto: 'Épisode 11 — La maison sera révélée…', sealed: true },
    { key: null, label: '???', icon: '🔒', color: '#1a1a2e', borderColor: '#2a2a4a', motto: 'Épisode 12 — La maison sera révélée…', sealed: true },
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
     * Retourne les maisons révélées à partir de la liste des vidéos.
     * Une maison est "révélée" si au moins une vidéo publiée a ce champ house.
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
        if (video.youtube_id) {
            return `https://img.youtube.com/vi/${video.youtube_id}/hqdefault.jpg`;
        }
        return null;
    },

    thumbnailUrlHD(video) {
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
     * Classe CSS de badge selon la maison / catégorie.
     */
    houseBadgeClass(house) {
        const map = {
            'watsonx':    'badge--house-watsonx',
            'orchestrate':'badge--house-orchestrate',
            'mainframe':  'badge--house-mainframe',
            'ibm bob':    'badge--house-ibmbob',
            'dev':        'badge--house-dev',
        };
        return map[(house || '').toLowerCase()] || 'badge--category';
    },
};
