#!/usr/bin/env bash
# Installe la sauvegarde quotidienne de Postiz (base + uploads) sur le VPS. Idempotent.
# Usage sur le VPS :  bash installer-sauvegarde.sh
set -euo pipefail
BRANCH="${BRANCH:-claude/friendly-davinci-344fy4}"
URL="https://raw.githubusercontent.com/lourdi/videos-compta/$BRANCH/postiz/backup.sh"
D="$HOME/postiz-backup"

mkdir -p "$D"
curl -fsSL -o "$D/backup.sh" "$URL"
chmod +x "$D/backup.sh"

echo "== Sauvegarde de test =="
"$D/backup.sh"

echo "== Tâche quotidienne à 3h (heure du serveur) =="
( crontab -l 2>/dev/null | grep -v 'postiz-backup/backup.sh' || true
  echo "0 3 * * * $D/backup.sh >> $D/backup.log 2>&1" ) | crontab -
crontab -l | grep postiz-backup

echo "== Contenu =="
ls -lh "$D/backups"
echo "OK. Retrait : crontab -l | grep -v postiz-backup/backup.sh | crontab -"
