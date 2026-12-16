#!/usr/bin/env python3
"""
inject_episodes.py — Injecte tous les épisodes de la Saison 1 en production.

Usage :
    python inject_episodes.py                   # injecte tous les épisodes publiés
    python inject_episodes.py --dry-run         # affiche ce qui serait injecté
    python inject_episodes.py --episode 3       # injecte uniquement l'épisode 3
    python inject_episodes.py --status          # liste les épisodes en production

Variables d'environnement :
    API_URL      (défaut : https://games-of-ibm-bob.onrender.com)
    ADMIN_TOKEN  (défaut : LSYzqQ2m3gSJ5DsobuFdXQ0AbPFBpgDmAL6tAQ6yOoU)
"""

import sys
import os
import json
import argparse
import urllib.request
import urllib.error

# ─── Configuration ────────────────────────────────────────────────────────────
API_URL     = os.getenv("API_URL",     "https://games-of-ibm-bob.onrender.com")
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "LSYzqQ2m3gSJ5DsobuFdXQ0AbPFBpgDmAL6tAQ6yOoU")

# ─── Catalogue Saison 1 ───────────────────────────────────────────────────────
# Remplissez youtube_id dès qu'une vidéo est disponible sur YouTube.
# published=False  → visible en base mais masqué sur le site public
# published=True   → visible sur le site

EPISODES = [
    {
        "episode_number": 1,
        "title":          "La Découverte du Royaume",
        "description":    "Saison 1, Épisode 1 — La naissance de la saga Games of IBM Bob. "
                          "Découvrez IBM Bob, votre copilote IA, et comment il peut transformer "
                          "votre façon de travailler au quotidien.",
        "season":         1,
        "house":          "ibm bob",
        "house_color":    "#c9a84c",
        "house_icon":     "👑",
        "house_motto":    "Votre copilote IA pour tout construire",
        "category":       "ibm bob",
        "youtube_id":     "SAh1reAMLYI",   # ✅ disponible
        "box_url":        "https://app.box.com/s/ukbkcemp3ss9fxd1i15b9fpavsa41qj1",
        "published":      True,
    },
    {
        "episode_number": 2,
        "title":          "Les Secrets de l'IBM i",
        "description":    "Saison 1, Épisode 2 — Plongez dans le Royaume de l'IBM i et découvrez "
                          "la puissance éprouvée de cette plateforme au service du futur.",
        "season":         1,
        "house":          "ibm i",
        "house_color":    "#00a07a",
        "house_icon":     "🏛️",
        "house_motto":    "La puissance éprouvée. L'avenir assuré.",
        "category":       "ibm i",
        "youtube_id":     "5_iVVIe1Udc",   # ✅ disponible
        "box_url":        "https://app.box.com/s/t2coqmvyphfo82dn1kbey3g6gtbk7qn3",
        "published":      True,
    },
    {
        "episode_number": 3,
        "title":          "Les Gardiens du Mainframe IBM Z",
        "description":    "Saison 1, Épisode 3 — Plongez dans le Royaume du Mainframe IBM Z et "
                          "découvrez les gardiens de la puissance éprouvée au service du futur.",
        "season":         1,
        "house":          "mainframe",
        "house_color":    "#00a07a",
        "house_icon":     "🏛️",
        "house_motto":    "La puissance éprouvée. L'avenir assuré.",
        "category":       "mainframe",
        "youtube_id":     "o3CinZ80Q7I",   # ✅ disponible
        "box_url":        "https://app.box.com/s/ymfi49rq9c82lc8ydqb5y5ga3bz5axpq",
        "published":      True,
    },
    # ── SPIN-OFFS ─────────────────────────────────────────────────────────────
    {
        "episode_number": 2,              # position après Ép.2 (sortKey = 2*10+5 = 25)
        "season":         0,              # 0 = spin-off
        "title":          "Le Chancelier François, la modernisation du Trône !",
        "description":    "⚔️ Découvrez comment IBM Bob devient un véritable copilote stratégique "
                          "pour les Directions Générales, DSI et Métiers, en accélérant l'analyse, "
                          "la prise de décision et la transformation numérique grâce à l'IA. "
                          "🚀 Avec François Guérin (H-Urban) et Patrice Villemagne (Arrow ECS France), "
                          "explorez comment IBM Bob permet d'identifier les opportunités de modernisation, "
                          "d'anticiper les impacts et d'améliorer la gouvernance à travers des cas d'usage "
                          "et des démonstrations concrètes !",
        "house":          "transition",
        "house_color":    "#7c5cd8",
        "house_icon":     "🔮",
        "house_motto":    "Royaume Transformation Numérique",
        "category":       "spinoff",
        "tags":           "spinoff,spinoff_number=1,transition numérique,DG,DSI,modernisation,IA,stratégie",
        "youtube_id":     "IITWDZJbQ6A",   # ✅ disponible
        "box_url":        "https://app.box.com/s/1znhm73hnbi9eisojj2znnwmclmy7sgp",
        "published":      True,
    },
    {
        "episode_number": 6,              # position après Ép.6 (sortKey = 6*10+5 = 65)
        "season":         0,              # 0 = spin-off
        "title":          "La souveraineté entre les Royaumes !",
        "description":    "⚔️ Découvrez comment IBM Bob On-Premises associe la puissance de l'IA "
                          "générative et agentique aux exigences de souveraineté numérique, de "
                          "sécurité et de confidentialité des données, tout en accélérant la "
                          "modernisation des applications.\n\n"
                          "🚀 Avec Alain Airom (IBM) et Patrice Villemagne (Arrow ECS France), "
                          "explorez les avantages d'IBM Bob On-Premises pour garder le contrôle "
                          "de votre infrastructure, protéger votre patrimoine applicatif et "
                          "améliorer la productivité des développeurs à travers des cas d'usage "
                          "et des démonstrations concrètes !",
        "house":          "souverainete",
        "house_color":    "#be185d",
        "house_icon":     "🛡️",
        "house_motto":    "Souveraineté. Sécurité. Confidentialité.",
        "category":       "spinoff",
        "tags":           "spinoff,spinoff_number=2,souveraineté,on-premises,sécurité,IBM Bob",
        "youtube_id":     "efh_dqkZQis",  # ✅ disponible — thumbnail: sddefault.jpg (122kb)
        "box_url":        "https://app.box.com/s/wlxr4eayooeyxs3l49hejiwz2w66ip0o",
        "published":      True,
    },
    # ── SAISON 1 (suite) ──────────────────────────────────────────────────────
    {
        "episode_number": 4,
        "title":          "Le Royaume IBM Maximo, le Gardien des Actifs !",
        "description":    "⚔️ Découvrez comment l'alliance entre IBM Bob et IBM Maximo révolutionne "
                          "la gestion des actifs, accélère les diagnostics, optimise la maintenance "
                          "et améliore la productivité des équipes grâce à l'IA générative.\n\n"
                          "🚀 Avec Katia Luce (IBM) et Patrice Villemagne (Arrow ECS France), "
                          "explorez les synergies entre IBM Bob et IBM Maximo à travers des cas "
                          "d'usage, des démonstrations concrètes et des retours d'expérience !",
        "season":         1,
        "house":          "maximo",
        "house_color":    "#b45309",
        "house_icon":     "🏰",
        "house_motto":    "Gardiens des actifs. Maîtres de la maintenance.",
        "category":       "maximo",
        "youtube_id":     "W5J-2NbEkA8",   # ✅ disponible
        "box_url":        "https://app.box.com/s/fafuj3f5vjhxfxugsxf34y79n3nb2ulx",
        "published":      True,
    },
    {
        "episode_number": 5,
        "title":          "La transformation du Royaume COBOL vers Java !",
        "description":    "⚔️ Découvrez comment IBM Bob accompagne la modernisation des applications "
                          "COBOL vers Java, facilite la rétro-documentation, préserve la logique "
                          "métier et accélère la transformation du code grâce à l'IA générative et "
                          "agentique.\n\n"
                          "🚀 Avec Alain Airom (IBM) et Patrice Villemagne (Arrow ECS France), "
                          "explorez comment IBM Bob simplifie l'analyse du code historique, la "
                          "génération de code Java et les tests à travers des cas d'usage et des "
                          "démonstrations concrètes !",
        "season":         1,
        "house":          "cobol",
        "house_color":    "#1d4ed8",
        "house_icon":     "⚙️",
        "house_motto":    "Moderniser le passé. Construire l'avenir.",
        "category":       "cobol",
        "youtube_id":     "fwpz_NIVX5s",   # ✅ disponible
        "box_url":        "https://app.box.com/s/pkhaiouk77zqyvs0g0muelald68erqqa",
        "published":      True,
    },
    {
        "episode_number": 6,
        "title":          "Le Royaume des API remporte une bataille !",
        "description":    "⚔️ Découvrez comment l'alliance entre IBM Bob et IBM webMethods révolutionne "
                          "l'intégration des applications, des API et des données, simplifie les "
                          "architectures hybrides et accélère la modernisation grâce à l'IA générative "
                          "et agentique.\n\n"
                          "🚀 Avec Thibaut Volpoet (E-Mothep) et Patrice Villemagne (Arrow ECS France), "
                          "explorez les synergies entre IBM Bob et IBM webMethods à travers des cas "
                          "d'usage, des démonstrations concrètes et des retours d'expérience !",
        "season":         1,
        "house":          "api",
        "house_color":    "#0891b2",
        "house_icon":     "🔗",
        "house_motto":    "Connecter. Intégrer. Accélérer.",
        "category":       "api",
        "youtube_id":     "vJ4oXK-ssRM",   # ✅ disponible
        "box_url":        "https://app.box.com/s/3bpk8e4pm2gvx2sswdkd2jxmivwtlhhn",
        "published":      True,
    },
    {
        "episode_number": 7,
        "title":          "La sécurité des royaumes est remise en cause !",
        "description":    "⚔️ Découvrez comment IBM Bob et les technologies de cybersécurité "
                          "HashiCorp Vault, Claude Mythos et Project Glasswing ouvrent de nouvelles "
                          "perspectives pour sécuriser le développement logiciel, protéger les secrets, "
                          "détecter les vulnérabilités et anticiper les nouvelles menaces à l'ère de "
                          "l'IA générative et agentique.\n\n"
                          "🚀 Avec Rageevan Thanabalan (Becycure), Alain Airom (IBM) et Patrice "
                          "Villemagne (Arrow ECS France), explorez les synergies entre l'intelligence "
                          "artificielle et la cybersécurité pour renforcer la protection de vos "
                          "applications et défendre vos royaumes numériques !",
        "season":         1,
        "house":          "cybersecurite",
        "house_color":    "#dc2626",
        "house_icon":     "🔐",
        "house_motto":    "Protéger. Détecter. Défendre.",
        "category":       "cybersecurite",
        "youtube_id":     "jyvYh_rvTrw",   # ✅ disponible
        "box_url":        "https://app.box.com/s/ankesnilrnqfm31f543rr7juzrrntcw0",
        "published":      True,
    },
    {
        "episode_number": 8,
        "title":          "Le Royaume de la Performance – Quand IBM Bob rencontre IBM Planning Analytics !",
        "description":    "⚔️ Découvrez comment l'alliance entre IBM Bob et IBM Planning Analytics "
                          "ouvre de nouvelles perspectives pour accélérer la modélisation financière, "
                          "automatiser les processus de planification, optimiser les prévisions et "
                          "faciliter la prise de décision grâce à l'IA générative et agentique.\n\n"
                          "🚀 Avec Jean-Philippe Audoynaud (IBM), Alain Airom (IBM) et Patrice "
                          "Villemagne (Arrow ECS France), explorez les synergies entre IBM Bob et "
                          "IBM Planning Analytics pour améliorer la productivité des équipes, "
                          "anticiper les défis, simuler les futurs possibles et piloter la performance "
                          "de votre royaume avec confiance !",
        "season":         1,
        "house":          "planning",
        "house_color":    "#0d9488",
        "house_icon":     "📊",
        "house_motto":    "Modéliser. Anticiper. Piloter.",
        "category":       "planning",
        "youtube_id":     "AJlBDQ-CJi4",   # ✅ disponible
        "box_url":        "https://app.box.com/s/oc5qenw8vt14fy0dqpl57wsgg90ujota",
        "published":      True,
    },
    {
        "episode_number": 9,
        "title":          "Le Neuvième Royaume",
        "description":    "Saison 1, Épisode 9 — Un nouveau royaume se révèle…",
        "season":         1,
        "house":          "",
        "house_color":    "#1a1a2e",
        "house_icon":     "🔒",
        "house_motto":    "Épisode 9 — Le royaume sera révélé…",
        "category":       "",
        "youtube_id":     "",
        "published":      False,
    },
    {
        "episode_number": 10,
        "title":          "Le Dixième Royaume",
        "description":    "Saison 1, Épisode 10 — Un nouveau royaume se révèle…",
        "season":         1,
        "house":          "",
        "house_color":    "#1a1a2e",
        "house_icon":     "🔒",
        "house_motto":    "Épisode 10 — Le royaume sera révélé…",
        "category":       "",
        "youtube_id":     "",
        "published":      False,
    },
    {
        "episode_number": 11,
        "title":          "Le Onzième Royaume",
        "description":    "Saison 1, Épisode 11 — Un nouveau royaume se révèle…",
        "season":         1,
        "house":          "",
        "house_color":    "#1a1a2e",
        "house_icon":     "🔒",
        "house_motto":    "Épisode 11 — Le royaume sera révélé…",
        "category":       "",
        "youtube_id":     "",
        "published":      False,
    },
    {
        "episode_number": 12,
        "title":          "Le Grand Finale — Saison 1",
        "description":    "Saison 1, Épisode 12 — Le dernier royaume se révèle. "
                          "Le grand finale de la Saison 1 de Games of IBM Bob.",
        "season":         1,
        "house":          "",
        "house_color":    "#c9a84c",
        "house_icon":     "🏆",
        "house_motto":    "Épisode 12 — Le royaume final se révèle…",
        "category":       "",
        "youtube_id":     "",
        "published":      False,
    },
]

# ─── Helpers ──────────────────────────────────────────────────────────────────

def api_call(method, path, body=None):
    import ssl
    url  = f"{API_URL}{path}"
    data = json.dumps(body).encode() if body else None
    req  = urllib.request.Request(
        url, data=data, method=method,
        headers={
            "Content-Type":  "application/json",
            "x-admin-token": ADMIN_TOKEN,
        }
    )
    # Sur macOS le certificat système peut manquer — on désactive la vérif en dev local
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode    = ssl.CERT_NONE
    try:
        with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
            return json.loads(resp.read()), resp.status
    except urllib.error.HTTPError as e:
        return json.loads(e.read()), e.code


def inject_episode(ep, dry_run=False):
    num = ep["episode_number"]
    # On n'injecte que les épisodes avec un youtube_id OU les épisodes publiés
    payload = {k: v for k, v in ep.items() if v != ""}
    # Forcer youtube_id à None si vide
    if not ep.get("youtube_id"):
        payload.pop("youtube_id", None)

    if dry_run:
        status = "✅ publié" if ep["published"] else "⏳ non publié"
        yt = ep.get("youtube_id") or "(sans YouTube)"
        print(f"  Ep{num:02d} [{status}] — {ep['title']} — {yt}")
        return True

    result, code = api_call("POST", "/api/admin/videos", payload)
    if code in (200, 201):
        action = "mis à jour" if code == 200 else "créé"
        print(f"  ✅ Ep{num:02d} {action} — ID={result.get('id')} — {ep['title']}")
        return True
    else:
        print(f"  ❌ Ep{num:02d} ERREUR {code} — {result}")
        return False


def print_status():
    result, code = api_call("GET", "/api/videos/?limit=50&published_only=false")
    if code != 200:
        # Essayer sans published_only
        result, code = api_call("GET", "/api/videos/?limit=50")
    if code != 200:
        print(f"❌ Erreur API {code}: {result}")
        return
    videos = result if isinstance(result, list) else result.get("items", [])
    print(f"\n📊 {len(videos)} épisode(s) en production ({API_URL}):\n")
    for v in sorted(videos, key=lambda x: x.get("episode_number") or 0):
        pub  = "✅" if v.get("published") else "⏳"
        yt   = v.get("youtube_id") or "(sans YouTube)"
        ep   = v.get("episode_number") or "?"
        print(f"  {pub} Ep{str(ep):>2} ID={v['id']:>3} — {v['title'][:50]:<50} [{yt}]")
    print()


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Injecte les épisodes Saison 1 en production")
    parser.add_argument("--dry-run",  action="store_true", help="Affiche sans injecter")
    parser.add_argument("--episode",  type=int,            help="Injecte un seul épisode")
    parser.add_argument("--status",   action="store_true", help="Liste les épisodes en production")
    args = parser.parse_args()

    if args.status:
        print_status()
        return

    episodes = EPISODES
    if args.episode:
        episodes = [e for e in EPISODES if e["episode_number"] == args.episode]
        if not episodes:
            print(f"❌ Épisode {args.episode} introuvable dans le catalogue.")
            sys.exit(1)

    mode = "DRY RUN" if args.dry_run else "INJECTION"
    print(f"\n🎬 Games of IBM Bob — Saison 1 ({mode})")
    print(f"   API: {API_URL}\n")

    ok = err = 0
    for ep in episodes:
        if inject_episode(ep, dry_run=args.dry_run):
            ok += 1
        else:
            err += 1

    print(f"\n{'─'*60}")
    if args.dry_run:
        print(f"   {ok} épisode(s) seraient injectés.")
    else:
        print(f"   {ok} injecté(s), {err} erreur(s).")
    print()


if __name__ == "__main__":
    main()
