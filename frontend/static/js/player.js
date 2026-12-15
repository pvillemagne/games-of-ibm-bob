/**
 * player.js — Page lecteur vidéo Games of IBM Bob
 * Gère : chargement vidéo, lecteur HTML5, sidebar, modale de téléchargement.
 */

// Extrait l'ID vidéo depuis l'URL /video/{id}
const _pathParts = window.location.pathname.replace(/\/$/, '').split('/');
const VIDEO_ID = parseInt(_pathParts[_pathParts.length - 1], 10);
const OPEN_DOWNLOAD = new URLSearchParams(window.location.search).has('download');

document.addEventListener('DOMContentLoaded', async () => {
    if (isNaN(VIDEO_ID)) {
        showPlayerError('Identifiant de vidéo invalide.');
        return;
    }
    await Promise.all([
        loadVideo(),
        loadSidebar(),
    ]);
    initDownloadModal();
    if (OPEN_DOWNLOAD) openModal();
});

/* ═══════════════════════════════════════════════════════════════════════════
   LECTEUR PRINCIPAL
═══════════════════════════════════════════════════════════════════════════ */
async function loadVideo() {
    try {
        const video = await Api.getVideo(VIDEO_ID);
        renderPlayer(video);
        try { renderMeta(video); } catch(em) { console.warn('renderMeta:', em); }
    } catch (e) {
        console.error('loadVideo error:', e);
        showPlayerError('Vidéo introuvable ou indisponible.');
    }
}

function renderPlayer(video) {
    const wrapper = document.getElementById('video-wrapper');
    if (!wrapper) return;

    if (!video.youtube_id) {
        wrapper.innerHTML = `
            <div class="loading-state loading-state--player" style="color:#e57373;">
                <span style="font-size:3rem;">⚠️</span>
                <p>Vidéo non encore disponible sur YouTube.</p>
            </div>`;
        return;
    }

    const embedUrl = Api.youtubeEmbedUrl(video.youtube_id, { autoplay: 0 });

    wrapper.innerHTML = `
        <div style="position:relative; width:100%; aspect-ratio:16/9; background:#000; border-radius:var(--radius-lg); overflow:hidden;">
            <iframe
                id="yt-player"
                src="${embedUrl}"
                title="${escapeHtml(video.title)}"
                allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
                allowfullscreen
                style="position:absolute; inset:0; width:100%; height:100%; border:none;"
                loading="lazy"
            ></iframe>
        </div>`;
}

function renderMeta(video) {
    // Breadcrumb
    const bcTitle = document.getElementById('bc-title');
    if (bcTitle) bcTitle.textContent = video.title;

    // Titre de la page
    const pageTitle = document.getElementById('page-title');
    if (pageTitle) pageTitle.textContent = `${video.title} — Games of IBM Bob`;

    // Badges
    const catEl = document.getElementById('meta-category');
    if (catEl && video.category) {
        catEl.textContent = video.category;
        catEl.className   = `badge ${Api.categoryBadgeClass(video.category)}`;
    } else if (catEl) {
        catEl.style.display = 'none';
    }

    const durEl = document.getElementById('meta-duration');
    if (durEl && video.duration) {
        durEl.textContent = video.duration;
    } else if (durEl) {
        durEl.style.display = 'none';
    }

    // Vues
    const viewEl = document.getElementById('meta-views');
    if (viewEl) viewEl.innerHTML = `
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:14px;height:14px;">
            <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
            <circle cx="12" cy="12" r="3"/>
        </svg>
        ${Api.formatNumber(video.view_count)} vue${video.view_count !== 1 ? 's' : ''}`;

    // Titre, description
    const titleEl = document.getElementById('meta-title');
    if (titleEl) titleEl.textContent = video.title;

    const descEl = document.getElementById('meta-description');
    if (descEl) descEl.textContent = video.description || '';

    // Tags
    const tagsEl = document.getElementById('meta-tags');
    if (tagsEl && video.tags) {
        video.tags.split(',').forEach(tag => {
            const t = tag.trim();
            if (!t) return;
            const span = document.createElement('span');
            span.className   = 'tag';
            span.textContent = t;
            tagsEl.appendChild(span);
        });
    }

    // Afficher la zone méta et le CTA téléchargement
    const metaEl = document.getElementById('video-meta');
    if (metaEl) metaEl.style.display = '';

    const ctaEl = document.getElementById('download-cta');
    if (ctaEl) ctaEl.style.display = '';

    // Stocker l'ID pour le formulaire
    const hiddenId = document.getElementById('form-video-id');
    if (hiddenId) hiddenId.value = video.id;
}

function showPlayerError(msg) {
    const wrapper = document.getElementById('video-wrapper');
    if (wrapper) wrapper.innerHTML = `
        <div class="loading-state loading-state--player" style="color:#e57373;">
            <span style="font-size:3rem;">⚠️</span>
            <p>${msg}</p>
            <a href="/catalogue" class="btn btn-ghost" style="margin-top:1rem;">← Retour au catalogue</a>
        </div>`;
}

/* ═══════════════════════════════════════════════════════════════════════════
   SIDEBAR — Autres vidéos
═══════════════════════════════════════════════════════════════════════════ */
async function loadSidebar() {
    const container = document.getElementById('sidebar-videos');
    if (!container) return;
    try {
        const videos = await Api.getVideos({ limit: 20 });
        const others = videos.filter(v => v.id !== VIDEO_ID).slice(0, 8);

        if (others.length === 0) {
            container.innerHTML = '<p style="font-size:.8rem; color:var(--color-text-dim); padding:.5rem;">Aucune autre vidéo.</p>';
            return;
        }

        container.innerHTML = '';
        others.forEach(v => {
            const a = document.createElement('a');
            a.href      = `/video/${v.id}`;
            a.className = 'sidebar-card';
            const thumb = Api.thumbnailUrl(v);
            a.innerHTML = `
                <div class="sidebar-thumb">
                    ${thumb ? `<img src="${thumb}" alt="${escapeHtml(v.title)}" loading="lazy">` : '<div class="card-thumbnail-placeholder" style="height:100%;"><span style="font-size:1.5rem;opacity:.3;">🎬</span></div>'}
                </div>
                <div class="sidebar-info">
                    <div class="sidebar-title-text">${escapeHtml(v.title)}</div>
                    ${v.duration ? `<div class="sidebar-dur">${escapeHtml(v.duration)}</div>` : ''}
                </div>`;
            container.appendChild(a);
        });
    } catch (e) {
        container.innerHTML = '';
    }
}

/* ═══════════════════════════════════════════════════════════════════════════
   MODALE TÉLÉCHARGEMENT
═══════════════════════════════════════════════════════════════════════════ */
function initDownloadModal() {
    const modal      = document.getElementById('download-modal');
    const openBtn    = document.getElementById('btn-download-open');
    const closeBtn   = document.getElementById('modal-close');
    const cancelBtn  = document.getElementById('btn-cancel-form');
    const form       = document.getElementById('download-form');

    openBtn?.addEventListener('click', openModal);
    closeBtn?.addEventListener('click', closeModal);
    cancelBtn?.addEventListener('click', closeModal);
    modal?.addEventListener('click', (e) => { if (e.target === modal) closeModal(); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') closeModal(); });
    form?.addEventListener('submit', handleFormSubmit);
}

function openModal() {
    const modal = document.getElementById('download-modal');
    if (!modal) return;
    // Reset au formulaire
    document.getElementById('modal-step-form').style.display = '';
    document.getElementById('modal-step-success').style.display = 'none';
    clearFormErrors();
    modal.style.display = 'flex';
    document.body.style.overflow = 'hidden';
    // Focus premier champ
    setTimeout(() => document.getElementById('f-first-name')?.focus(), 100);
}

function closeModal() {
    const modal = document.getElementById('download-modal');
    if (modal) modal.style.display = 'none';
    document.body.style.overflow = '';
}

async function handleFormSubmit(e) {
    e.preventDefault();
    clearFormErrors();

    const form      = e.target;
    const submitBtn = document.getElementById('btn-submit-form');
    const btnText   = submitBtn.querySelector('.btn-text');
    const btnLoading = submitBtn.querySelector('.btn-loading');

    // Validation côté client
    const errors = validateForm(form);
    if (errors.length > 0) {
        showFormError(errors[0]);
        return;
    }

    // État loading
    btnText.style.display    = 'none';
    btnLoading.style.display = 'inline-flex';
    submitBtn.disabled       = true;

    try {
        const payload = {
            video_id:           parseInt(document.getElementById('form-video-id').value, 10),
            first_name:         form.first_name.value.trim(),
            last_name:          form.last_name.value.trim(),
            email:              form.email.value.trim(),
            company:            form.company.value.trim(),
            job_title:          form.job_title?.value.trim() || null,
            phone:              form.phone?.value.trim()     || null,
            country:            form.country?.value          || 'France',
            gdpr_consent:       form.gdpr_consent.checked,
            newsletter_consent: form.newsletter_consent?.checked || false,
        };

        const result = await Api.requestDownload(payload);
        showDownloadSuccess(result);

    } catch (err) {
        showFormError(err.message || 'Une erreur est survenue. Veuillez réessayer.');
        btnText.style.display    = '';
        btnLoading.style.display = 'none';
        submitBtn.disabled       = false;
    }
}

function validateForm(form) {
    const errors = [];
    if (!form.first_name.value.trim()) errors.push('Le prénom est obligatoire.');
    if (!form.last_name.value.trim())  errors.push('Le nom est obligatoire.');
    if (!form.email.value.trim() || !isValidEmail(form.email.value))
        errors.push('Veuillez saisir une adresse e-mail valide.');
    if (!form.company.value.trim())    errors.push('Le nom de votre société est obligatoire.');
    if (!form.gdpr_consent.checked)    errors.push('Le consentement RGPD est obligatoire pour continuer.');

    // Marquer les champs invalides
    ['first_name','last_name','email','company'].forEach(name => {
        const el = form[name];
        if (el && !el.value.trim()) el.classList.add('error');
    });
    return errors;
}

function isValidEmail(email) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function showFormError(msg) {
    const el = document.getElementById('form-error');
    if (!el) return;
    el.textContent    = msg;
    el.style.display  = 'block';
    el.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function clearFormErrors() {
    const el = document.getElementById('form-error');
    if (el) { el.style.display = 'none'; el.textContent = ''; }
    document.querySelectorAll('.download-form .error').forEach(f => f.classList.remove('error'));
}

function showDownloadSuccess(result) {
    document.getElementById('modal-step-form').style.display = 'none';
    const successStep = document.getElementById('modal-step-success');
    successStep.style.display = '';

    // Configurer le bouton → ouvre YouTube dans un nouvel onglet
    const dlBtn = document.getElementById('direct-download-btn');
    if (dlBtn && result.download_url) {
        dlBtn.href   = result.download_url;
        dlBtn.target = '_blank';
        dlBtn.rel    = 'noopener noreferrer';
        dlBtn.removeAttribute('download');
        dlBtn.textContent = '▶ Regarder sur YouTube';
    }

    // Ouvrir automatiquement YouTube après 1,5s
    setTimeout(() => {
        if (result.download_url) {
            window.open(result.download_url, '_blank', 'noopener,noreferrer');
        }
    }, 1500);
}

/* ─── Utilitaires ─────────────────────────────────────────────────────────── */
function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
