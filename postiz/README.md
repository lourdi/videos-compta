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
7. Sauvegarde : cron `0 3 * * * /chemin/postiz/backup.sh` (le dossier `backups/` est ignoré par git).

## Limites mémoire (compose)
Postiz 1,5 Go, Temporal 512 Mo, chaque Postgres 256 Mo, Redis 128 Mo (≈2,8 Go), `memswap_limit` = limite (pas de swap).

## Repli si Temporal sans Elasticsearch échoue
Symptôme : Postiz boucle sur des erreurs « search attribute » / Temporal. Ajouter au compose un service `temporal-elasticsearch`
(`elasticsearch:7.17.27`, `discovery.type=single-node`, `xpack.security.enabled=false`, `ES_JAVA_OPTS=-Xms256m -Xmx256m`, `mem_limit: 640m`)
et au service `temporal` : `ENABLE_ES=true`, `ES_SEEDS=temporal-elasticsearch`, `ES_VERSION=v7`, `depends_on` correspondant.

## Retour arrière
Caddy : `cp -p <Caddyfile.bak-…> Caddyfile && docker exec supabase-caddy caddy reload --config /etc/caddy/Caddyfile`.
Postiz : arrêter/supprimer la ressource dans Coolify (les volumes restent tant qu'on ne les supprime pas explicitement).
