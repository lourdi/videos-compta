# Postiz sur le VPS Oracle (Coolify)

Contexte réel du VPS (inspection du 2026-12-11) : ARM aarch64, 4 vCPU, 23 Go de RAM (≈7 Go libres, swap presque plein à cause de l'OCR),
Coolify 4.7.10 **sans proxy Traefik**. Les ports 80/443 appartiennent à `supabase-caddy`
(`/home/ubuntu/supabase-project/volumes/proxy/caddy/Caddyfile`). Postiz suit le même modèle que `comptable-web` :
déployé par Coolify, rejoint le réseau `supabase_default` (alias `postiz-app`), routé par Caddy. Le `Caddyfile` de ce dossier n'est pas utilisé.

## Installation
1. **Coolify** (tunnel SSH vers le port 8100) → projet dédié « Postiz » → *New Resource* → *Docker Compose Empty* ou *Public Repository*
   (`https://github.com/lourdi/videos-compta`, branche `claude/friendly-davinci-344fy4` puis `main` après fusion).
   *Base Directory* : `/postiz` ; fichier : `/docker-compose.yaml`. **Ne renseigner aucun domaine** (sinon Coolify tente de démarrer Traefik sur 80/443).
2. Variables d'environnement Coolify (voir `.env.example`) : `POSTIZ_URL=https://postiz.comptable-fettah.dz`, et trois secrets
   (`openssl rand -hex 32`) : `JWT_SECRET`, `POSTGRES_PASSWORD`, `TEMPORAL_DB_PASSWORD`. Clés des apps développeur plus tard.
3. *Deploy*. Premier démarrage : plusieurs minutes. Vérifier : tous les services « healthy », `docker stats` sous les limites.
4. Sur le VPS, une fois Postiz sain : `bash postiz/ajouter-bloc-caddy.sh` (copie datée du Caddyfile, validation, rechargement, retour arrière automatique).
   Les pages `/privacy` et `/terms` restent sur cPanel (`site/`).
5. Ouvrir https://postiz.comptable-fettah.dz, créer le compte admin, puis passer `DISABLE_REGISTRATION=true` dans Coolify et redéployer.
6. Apps développeur : `APPS_DEVELOPPEUR.md` → renseigner les clés dans Coolify → redéployer. Connecter les canaux, `test_api.sh`.
7. Sauvegarde : sur le VPS, `bash postiz/installer-sauvegarde.sh` (sauvegarde test + cron 3h, dans ~/postiz-backup/backups, 14 jours conservés). Le dossier `backups/` est ignoré par git.

## Limites mémoire (compose)
Postiz 2 Go, Elasticsearch 768 Mo, Temporal 512 Mo, chaque Postgres 256 Mo, Redis 128 Mo (≈3,9 Go au plus), `memswap_limit` = limite (pas de swap).

## Elasticsearch (requis)
Test du 2026-12-11 : avec la visibilité SQL de Temporal, le backend Postiz refuse de démarrer
(« cannot have more than 3 search attribute of type Text »). Le compose inclut donc `temporal-elasticsearch` (heap 256 Mo, limite 768 Mo).

## Retour arrière
Caddy : `cp -p <Caddyfile.bak-…> Caddyfile && docker exec supabase-caddy caddy reload --config /etc/caddy/Caddyfile`.
Postiz : arrêter/supprimer la ressource dans Coolify (les volumes restent tant qu'on ne les supprime pas explicitement).
