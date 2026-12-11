#!/usr/bin/env bash
# Sauvegarde de la base Postiz + uploads. À lancer depuis postiz/ (cron : 0 3 * * *).
# Garde 14 jours. Ne supprime que ses propres anciennes sauvegardes.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p backups
ts=$(date +%F_%H%M)
docker exec postiz-postgres pg_dump -U postiz-user postiz-db-local | gzip > "backups/db_$ts.sql.gz"
docker run --rm -v postiz_postiz-uploads:/u -v "$PWD/backups":/b alpine tar czf "/b/uploads_$ts.tgz" -C /u .
find backups -name 'db_*.sql.gz' -mtime +14 -delete
find backups -name 'uploads_*.tgz' -mtime +14 -delete
echo "OK backups/db_$ts.sql.gz"
