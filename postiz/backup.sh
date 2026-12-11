#!/usr/bin/env bash
# Sauvegarde de la base Postiz + uploads (déploiement Coolify). Cron : 0 3 * * * /chemin/postiz/backup.sh
# Retrouve les conteneurs par leur service Compose (Coolify génère les noms). Garde 14 jours.
# Ne supprime que ses propres anciennes sauvegardes.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p backups
ts=$(date +%F_%H%M)
pg=$(docker ps -q --filter label=com.docker.compose.service=postiz-postgres --filter status=running | head -1)
app=$(docker ps -q --filter label=com.docker.compose.service=postiz --filter status=running | head -1)
[ -n "$pg" ] && [ -n "$app" ] || { echo "Conteneurs Postiz introuvables"; exit 1; }
docker exec "$pg" pg_dump -U postiz-user postiz-db-local | gzip > "backups/db_$ts.sql.gz"
vol=$(docker inspect "$app" --format '{{range .Mounts}}{{if eq .Destination "/uploads"}}{{.Name}}{{end}}{{end}}')
docker run --rm -v "$vol":/u -v "$PWD/backups":/b alpine tar czf "/b/uploads_$ts.tgz" -C /u .
find backups -name 'db_*.sql.gz' -mtime +14 -delete
find backups -name 'uploads_*.tgz' -mtime +14 -delete
echo "OK backups/db_$ts.sql.gz"
