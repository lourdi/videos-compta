# Migration Buffer -> Postiz auto-hébergé (brief pour Claude Code)

## Objectif
Installer Postiz (https://github.com/gitroomhq/postiz-app) sur le VPS Oracle de Fettah pour publier les vidéos
de la chaîne compta/fiscalité PME algérienne sur YouTube (Short), TikTok, Facebook (Reel) ET Instagram (Reel).
Buffer gratuit est limité à 3 canaux ; il continue de publier tant que Postiz n'est pas prêt. Ne rien casser côté Buffer.

## Contexte du dépôt
- Deux séries de vidéos 9:16 : français (`videoN_fr.mp4`, N = 9 à 29) et darja (`videoN_ar.mp4`, N = 1 à 15).
- `state.json` : ce qui est approuvé / publié. Une tâche planifiée Claude (18h43 Alger) publie 1 vidéo fr + 1 darja par jour via Buffer.
- Pipeline de production dans `pipeline/` (voix Piper, personnage 3D, infographies). Hors sujet ici.
- Textes de post : français ou darja + « Contenu éducatif, voix et visuels générés par IA. » + hashtags, pas de promesse de gain.

## Ce qu'on sait de Postiz (docs lues le 2026-12-11, à revérifier)
- Auto-hébergé : AGPL-3.0, toutes les fonctions, API publique `https://<domaine>/api/public/v1`.
- Prérequis (docs.postiz.com/self-host/installation/system-requirements) : 2 vCPU / 2 Go RAM minimum (8 Go conseillés), 20 Go disque,
  PostgreSQL 14+, Redis 6+, Temporal (inclus dans le docker-compose officiel), HTTPS obligatoire (cookies sécurisés).
- Installation : `git clone https://github.com/gitroomhq/postiz-docker-compose` puis `docker compose up` ; UI :4007, Temporal :8080.
- En auto-hébergé il faut créer SOI-MÊME les apps développeur Meta (Facebook/Instagram), TikTok, Google (YouTube) ;
  la validation Meta/Google peut prendre plus d'un mois. Lancer ces demandes tout de suite.
- Doute : images Docker Postiz sur ARM (Oracle Ampere) -> à tester. Machine Oracle AMD Micro (1 Go) = insuffisante.

## Étapes
1. Vérifier la machine (arch, RAM, disque), Docker + compose installés.
2. Domaine/sous-domaine -> IP du VPS ; HTTPS (Caddy ou Nginx + Let's Encrypt) ; ouvrir 80/443 dans la liste de sécurité Oracle ET dans iptables/ufw de la VM.
3. Installer Postiz via le docker-compose officiel, volumes persistants, sauvegarde de la base, redémarrage automatique.
4. Créer le compte admin, désactiver l'inscription publique.
5. Créer les apps développeur (guides : docs.postiz.com/general/platforms/overview et docs.postiz.com/self-host/providers/overview), renseigner les clés dans le .env (jamais dans le dépôt).
6. Connecter les 4 canaux ; tester un post privé/brouillon par plateforme (TikTok : mode DIRECT_POST pour publier ; sans audit TikTok le post peut rester privé).
7. Générer une clé API Postiz ; tester `POST /public/v1/upload-from-url` (vidéo https://raw.githubusercontent.com/lourdi/videos-compta/main/video1_ar.mp4) puis `POST /public/v1/posts`.
8. Remonter à Fettah/Claude : URL, canaux connectés, ce qui reste bloqué. Ensuite seulement : adapter la tâche planifiée pour publier via Postiz.

## Règles de sécurité
- Aucun secret (clés API, tokens, .env, clé SSH) dans ce dépôt public.
- Utilisateur dédié sans mot de passe root, clé SSH propre à cette tâche, pare-feu minimal.
- Ne rien supprimer sur le VPS sans demande explicite de Fettah.

## MISE À JOUR : contexte réel du VPS (prime sur ce qui précède)
- La VM Oracle existe déjà et héberge **Coolify + Supabase auto-hébergé** + une app sur `app.comptable-fettah.dz` (conteneurs : supabase-*, coolify, ocr-worker, omniroute, rapidocr*, comptable-web-*). 4 vCPU, 23 Go de RAM ; l'OCR ssature le CPU.
- **Ne rien modifier, arrêter ou supprimer de l'existant.** Commencer par une inspection en lecture seule (architecture, RAM, disque, ports, conteneurs, config Coolify) et rapporter avant d'installer.
- **Correction (inspection du 2026-12-11)** : le proxy Traefik de Coolify n'existe pas ; les ports 80/443 sont tenus par `supabase-caddy`
  (Caddyfile : `/home/ubuntu/supabase-project/volumes/proxy/caddy/Caddyfile`). **Ne donner aucun domaine à Postiz dans Coolify** (Coolify tenterait de lancer Traefik),
  ne pas installer Caddy/nginx. Modèle suivi : comme `comptable-web`, Postiz rejoint le réseau `supabase_default` (alias `postiz-app`) et un bloc
  `postiz.comptable-fettah.dz` est ajouté au Caddy de Supabase (`postiz/ajouter-bloc-caddy.sh`, avec sauvegarde et retour arrière). HTTPS = Caddy/Let's Encrypt.
- Machine : ARM aarch64, ≈7 Go de RAM libres, swap presque plein (rapidocr/rapidocr3 ≈ 12 Go) ; 13 Go de disque libres.
- `postiz/docker-compose.yaml` est adapté à Coolify (voir `postiz/README.md`) : secrets dans les variables Coolify, pas de `ports`/`container_name`,
  Elasticsearch plafonné (768 Mo, requis par Postiz), limites de mémoire strictes. Le `Caddyfile` du dossier n'est pas utilisé.
- Pages légales `/privacy` et `/terms` : hébergées sur cPanel (`public_html/privacy/index.html`, `public_html/terms/index.html`), pas sur le VPS. Source : `postiz/site/`.
- Les informations d'accès (IP, clé SSH) restent hors du dépôt, dans les notes locales de Fettah.
