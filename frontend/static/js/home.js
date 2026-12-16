/**
 * home.js — Page d'accueil Games of IBM Bob — Saison 1
 * Logique principale :
 *   - Particules dorées animées
 *   - Statistiques dynamiques
 *   - Grille des 12 maisons (révélées vs scellées)
 *   - Derniers épisodes
 */

document.addEventListener('DOMContentLoaded', () => {
    initParticles();
    loadPageData();
});

/* ─── Chargement principal (tout en parallèle) ────────────────────────────── */
async function loadPageData() {
    try {
        const videos = await Api.getVideos({ limit: 200 });
        loadStats(videos);
        loadHousesGrid(videos);
        loadFeaturedVideos(videos);
    } catch (e) {
        console.warn('Chargement échoué :', e.message);
        // Affichage dégradé : maisons en mode "toutes scellées"
        loadHousesGridSealed();
    }
}

/* ─── Particules dorées ───────────────────────────────────────────────────── */
function initParticles() {
    const container = document.getElementById('particles');
    if (!container) return;
    const count = window.innerWidth < 600 ? 12 : 25;
    for (let i = 0; i < count; i++) {
        const p = document.createElement('div');
        p.className = 'particle';
        p.style.left              = Math.random() * 100 + '%';
        p.style.width             = (Math.random() * 2 + 1) + 'px';
        p.style.height            = p.style.width;
        p.style.animationDelay    = (Math.random() * 8) + 's';
        p.style.animationDuration = (Math.random() * 6 + 6) + 's';
        p.style.opacity           = Math.random() * 0.5 + 0.1;
        container.appendChild(p);
    }
}

/* ─── Statistiques ────────────────────────────────────────────────────────── */
function loadStats(videos) {
    const totalViews     = videos.reduce((s, v) => s + (v.view_count || 0), 0);
    const totalDownloads = videos.reduce((s, v) => s + (v.download_count || 0), 0);
    animateNumber('stat-views',     totalViews);
    animateNumber('stat-downloads', totalDownloads);
}

function animateNumber(id, target) {
    const el = document.getElementById(id);
    if (!el) return;
    const dur   = 1400;
    const start = performance.now();
    const step  = (now) => {
        const p = Math.min((now - start) / dur, 1);
        const e = 1 - Math.pow(1 - p, 3);
        el.textContent = Api.formatNumber(Math.round(e * target));
        if (p < 1) requestAnimationFrame(step);
        else el.textContent = Api.formatNumber(target);
    };
    requestAnimationFrame(step);
}

/* ═══════════════════════════════════════════════════════════════════════════
   GRILLE DES 12 MAISONS
   Logique de révélation :
     - Si un épisode en base a un champ `house` correspondant → maison révélée
     - Sinon → carte scellée mystérieuse
   ═══════════════════════════════════════════════════════════════════════════ */
function loadHousesGrid(videos) {
    const grid      = document.getElementById('houses-grid');
    const countEl   = document.getElementById('houses-revealed-count');
    if (!grid) return;

    const housesWithState = Api.getRevealedHouses(videos);
    const revealedCount   = housesWithState.filter(h => h.revealed).length;

    if (countEl) {
        countEl.textContent = revealedCount > 0
            ? `${revealedCount} royaume${revealedCount > 1 ? 's révélés' : ' révélé'} sur 12 — ${12 - revealedCount} encore dans l'ombre`
            : '12 royaumes vous attendent — regardez les épisodes pour les découvrir';
    }

    grid.innerHTML = '';
    housesWithState.forEach((house, index) => {
        const card = buildHouseCard(house, index + 1);
        grid.appendChild(card);
    });
}

function loadHousesGridSealed() {
    const grid = document.getElementById('houses-grid');
    if (!grid) return;
    grid.innerHTML = '';
    // Afficher les 12 slots scellés depuis le référentiel statique
    Api.houses.forEach((house, index) => {
        grid.appendChild(buildHouseCard({ ...house, revealed: false, videos: [] }, index + 1));
    });
}

/**
 * Construit une carte de Maison.
 * - Révélée : bannière colorée avec nom, icône, devise et nombre d'épisodes
 * - Scellée : carte sombre mystérieuse avec verrou animé
 */
function buildHouseCard(house, episodeSlot) {
    const card = document.createElement('div');

    if (house.sealed || !house.revealed) {
        // ─── Carte scellée ──────────────────────────────────────────────────
        card.className = 'house-card house-card--sealed';
        card.innerHTML = `
            <div class="house-card-inner">
                <div class="house-sealed-icon">🔒</div>
                <div class="house-sealed-label">Épisode ${episodeSlot}</div>
                <div class="house-sealed-motto">${escapeHtml(house.motto)}</div>
            </div>`;
    } else {
        // ─── Carte révélée ──────────────────────────────────────────────────
        const epCount = house.videos ? house.videos.length : 0;
        card.className = 'house-card house-card--revealed';
        card.style.setProperty('--house-color',  house.color);
        card.style.setProperty('--house-border', house.borderColor);
        card.setAttribute('role', 'link');
        card.style.cursor = 'pointer';
        card.innerHTML = `
            <div class="house-card-inner">
                <div class="house-banner-top" style="background: linear-gradient(180deg, ${house.color}44, transparent);">
                    <div class="house-icon">${house.icon}</div>
                </div>
                <div class="house-name">${escapeHtml(house.label)}</div>
                <div class="house-motto">${escapeHtml(house.motto)}</div>
                <div class="house-footer">
                    <span class="house-ep-count">${epCount} épisode${epCount > 1 ? 's' : ''}</span>
                    <span class="house-watch-link">Explorer →</span>
                </div>
            </div>`;
        // Clic → catalogue filtré par royaume
        card.addEventListener('click', () => {
            window.location.href = `/catalogue?house=${encodeURIComponent(house.key)}`;
        });
    }
    return card;
}

/* ─── Derniers épisodes (6 max) ───────────────────────────────────────────── */
function loadFeaturedVideos(videos) {
    const grid = document.getElementById('featured-grid');
    if (!grid) return;

    // Trier par position narrative décroissante (derniers épisodes en premier)
    function sortKey(v) {
        const ep = v.episode_number || 0;
        if (Api.isSpinoff(v)) return ep * 10 + 5;
        if (v.season === 1)   return ep * 10;
        return 9999;
    }
    const sorted = [...videos].sort((a, b) => sortKey(b) - sortKey(a));
    const featured = sorted.slice(0, 6);

    grid.innerHTML = '';
    if (featured.length === 0) {
        grid.innerHTML = `<div class="loading-state" style="grid-column:1/-1;">
            <div class="empty-icon">🏰</div>
            <p>Les premiers épisodes arrivent bientôt. Restez en veille !</p>
        </div>`;
        return;
    }
    featured.forEach(v => grid.appendChild(buildEpisodeCard(v)));
}

/* ─── Carte épisode ───────────────────────────────────────────────────────── */
function buildEpisodeCard(video) {
    const card    = document.createElement('article');
    card.className = 'video-card';

    const thumbUrlHD = Api.thumbnailUrlHD(video);   // maxresdefault — pas de bandes noires
    const thumbUrlSD = Api.thumbnailUrl(video);      // hqdefault — fallback
    const houseInfo = video.house ? Api.getHouseByKey(video.house) : null;
    const houseColor = houseInfo?.color || video.house_color || '#c9a84c';
    const houseBorder = houseInfo?.borderColor || houseColor;
    const houseIcon  = houseInfo?.icon || video.house_icon || '🎬';
    const houseLabel = houseInfo?.label || video.house || '';

    const thumbMQ  = video.youtube_id ? `https://img.youtube.com/vi/${video.youtube_id}/mqdefault.jpg` : null;
    const thumbHtml = thumbUrlHD
        ? `<img src="${thumbUrlHD}" alt="${escapeHtml(video.title)}" loading="lazy"
               onerror="this.onerror=null;this.src='${thumbUrlSD}'">`
        : (thumbMQ
            ? `<img src="${thumbMQ}" alt="${escapeHtml(video.title)}" loading="lazy">`
            : `<div class="card-thumbnail-placeholder" style="background:linear-gradient(135deg,${houseColor}22,${houseColor}44);">
               <span class="placeholder-icon">${houseIcon}</span>
           </div>`);

    const isSpinoff = Api.isSpinoff(video);
    const epBadge = video.episode_number
        ? `<span class="ep-badge${isSpinoff ? ' ep-badge--spinoff' : ''}">${isSpinoff ? Api.spinoffLabel(video).toUpperCase() : `ÉP. ${video.episode_number}`}</span>`
        : '';

    card.innerHTML = `
        <div class="card-thumbnail" style="border-top: 2px solid ${houseBorder}">
            ${thumbHtml}
            <div class="card-play-overlay">
                <div class="card-play-btn">
                    <svg viewBox="0 0 24 24"><polygon points="5,3 19,12 5,21"/></svg>
                </div>
            </div>
            ${video.duration ? `<span class="card-duration-badge">${escapeHtml(video.duration)}</span>` : ''}
            ${epBadge}
        </div>
        <div class="card-body">
            ${houseLabel ? `<span class="card-category" style="color:${houseBorder};">${houseIcon} ${escapeHtml(houseLabel)}</span>` : ''}
            <h3 class="card-title">${escapeHtml(video.title)}</h3>
            ${video.description ? `<p class="card-description">${escapeHtml(video.description)}</p>` : ''}
            <div class="card-footer">
                <div class="card-stats">
                    <span>
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                            <circle cx="12" cy="12" r="3"/>
                        </svg>
                        ${Api.formatNumber(video.view_count)}
                    </span>
                    <span>
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                            <polyline points="7,10 12,15 17,10"/>
                            <line x1="12" y1="15" x2="12" y2="3"/>
                        </svg>
                        ${Api.formatNumber(video.download_count)}
                    </span>
                </div>
                <button class="card-download-btn" data-id="${video.id}" title="Télécharger">⬇</button>
            </div>
        </div>`;

    card.addEventListener('click', (e) => {
        if (e.target.closest('.card-download-btn')) return;
        window.location.href = `/video/${video.id}`;
    });
    card.querySelector('.card-download-btn').addEventListener('click', (e) => {
        e.stopPropagation();
        window.location.href = `/video/${video.id}?download=1`;
    });
    return card;
}

function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
