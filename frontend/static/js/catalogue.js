/**
 * catalogue.js — Page catalogue Games of IBM Bob — Saison 1
 * Affichage par épisode, filtrage par maison et recherche.
 */

/**
 * Clé de tri pour intercaler les spin-offs à leur bonne position.
 * Saison 1 : épisode N → N * 10
 * Spin-off (season=0) : position après l'épisode (episode_number * 10 - 5)
 * Ex : Spin-off 1 après Ép.2 → sort_order=25, entre Ép.2(20) et Ép.3(30)
 * Le spin-off porte sa position via episode_number (1=après Ép.2, 2=après Ép.4…)
 */
function sortKey(v) {
    const ep = v.episode_number || 0;
    if (Api.isSpinoff(v)) return ep * 10 + 5;   // après l'épisode de même numéro
    if (v.season === 1)   return ep * 10;
    return 9999;
}

let allVideos = [];

document.addEventListener('DOMContentLoaded', async () => {
    await loadCatalogueData();
    initFilters();
});

/* ─── Chargement ──────────────────────────────────────────────────────────── */
async function loadCatalogueData() {
    try {
        const videos = await Api.getVideos({ limit: 200 });
        allVideos = videos;

        // Remplir le filtre maisons à partir des maisons connues
        const catSelect = document.getElementById('filter-category');
        // Maisons confirmées présentes dans les vidéos
        const revealedHouses = Api.getRevealedHouses(videos).filter(h => h.revealed);
        revealedHouses.forEach(h => {
            const opt = document.createElement('option');
            opt.value = h.key;
            opt.textContent = h.label;
            catSelect.appendChild(opt);
        });

        // Pré-sélection depuis l'URL (?house=watsonx ou ?category=watsonx)
        const urlParams = new URLSearchParams(window.location.search);
        const urlHouse  = urlParams.get('house') || urlParams.get('category') || '';
        if (urlHouse && catSelect) catSelect.value = urlHouse;

        renderVideos(filterVideos());
    } catch (e) {
        document.getElementById('catalogue-grid').innerHTML =
            `<p class="loading-state" style="grid-column:1/-1; color:#e57373;">
                Impossible de charger les épisodes. Veuillez réessayer.
            </p>`;
    }
}

/* ─── Filtres ─────────────────────────────────────────────────────────────── */
function initFilters() {
    document.getElementById('filter-category')?.addEventListener('change', applyFilters);
    document.getElementById('filter-search')?.addEventListener('input', debounce(applyFilters, 250));
}

function applyFilters() { renderVideos(filterVideos()); }

function filterVideos() {
    const house  = document.getElementById('filter-category')?.value || '';
    const search = (document.getElementById('filter-search')?.value || '').toLowerCase().trim();

    return allVideos.filter(v => {
        const matchHouse  = !house  || (v.house || '').toLowerCase() === house.toLowerCase()
                                     || (v.category || '').toLowerCase() === house.toLowerCase();
        const matchSearch = !search ||
            (v.title || '').toLowerCase().includes(search) ||
            (v.description || '').toLowerCase().includes(search) ||
            (v.house || '').toLowerCase().includes(search) ||
            (v.tags  || '').toLowerCase().includes(search);
        return matchHouse && matchSearch;
    }).sort((a, b) => sortKey(a) - sortKey(b));
}

/* ─── Rendu ───────────────────────────────────────────────────────────────── */
function renderVideos(videos) {
    const grid       = document.getElementById('catalogue-grid');
    const emptyState = document.getElementById('empty-state');
    const countEl    = document.getElementById('results-count');
    if (!grid) return;

    if (countEl) countEl.textContent = `${videos.length} épisode${videos.length !== 1 ? 's' : ''}`;

    if (videos.length === 0) {
        grid.style.display       = 'none';
        emptyState.style.display = 'block';
        return;
    }
    grid.style.display       = '';
    emptyState.style.display = 'none';
    grid.innerHTML = '';
    videos.forEach(v => grid.appendChild(buildCatalogueCard(v)));
}

/* ─── Carte catalogue ─────────────────────────────────────────────────────── */
function buildCatalogueCard(video) {
    const card = document.createElement('article');
    card.className = 'video-card';

    const thumbUrlHD = Api.thumbnailUrlHD(video);   // maxresdefault — pas de bandes noires
    const thumbUrlSD = Api.thumbnailUrl(video);      // hqdefault — fallback
    const houseInfo = video.house ? Api.getHouseByKey(video.house) : null;
    const houseColor  = houseInfo?.color       || video.house_color  || '#c9a84c';
    const houseBorder = houseInfo?.borderColor || houseColor;
    const houseIcon   = houseInfo?.icon        || video.house_icon   || '🎬';
    const houseLabel  = houseInfo?.label       || video.house        || '';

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
            <div style="display:flex; gap:.4rem; flex-wrap:wrap; margin-bottom:.2rem; align-items:center;">
                ${houseLabel ? `<span style="font-family:var(--font-ui);font-size:.65rem;letter-spacing:.12em;text-transform:uppercase;color:${houseBorder};font-weight:600;">${houseIcon} ${escapeHtml(houseLabel)}</span>` : ''}
                ${video.file_size ? `<span style="font-family:var(--font-ui);font-size:.6rem;color:var(--color-text-dim);border:1px solid var(--color-border);padding:1px 6px;border-radius:3px;">${Api.formatSize(video.file_size)}</span>` : ''}
            </div>
            <h3 class="card-title">${escapeHtml(video.title)}</h3>
            ${video.description ? `<p class="card-description">${escapeHtml(video.description)}</p>` : ''}
            <div class="card-footer">
                <div class="card-stats">
                    <span title="Vues">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                            <circle cx="12" cy="12" r="3"/>
                        </svg>
                        ${Api.formatNumber(video.view_count)}
                    </span>
                    <span title="Téléchargements">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                            <polyline points="7,10 12,15 17,10"/>
                            <line x1="12" y1="15" x2="12" y2="3"/>
                        </svg>
                        ${Api.formatNumber(video.download_count)}
                    </span>
                </div>
                <button class="card-download-btn" data-id="${video.id}" title="Télécharger">⬇ DL</button>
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

function debounce(fn, delay) {
    let t;
    return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), delay); };
}

function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
