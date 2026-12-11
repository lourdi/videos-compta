#!/usr/bin/env bash
# Test de l'API publique Postiz (étape 7).
# Usage : POSTIZ_URL=https://... POSTIZ_API_KEY=... ./test_api.sh [integration_id]
# Sans integration_id : upload de la vidéo + liste des canaux. Avec : crée un BROUILLON YouTube (rien n'est publié).
# La clé API se génère dans Postiz > Paramètres > Clé API. Elle va dans l'environnement, jamais dans un fichier du dépôt.
set -euo pipefail
: "${POSTIZ_URL:?}" "${POSTIZ_API_KEY:?}"
API="$POSTIZ_URL/api/public/v1"
VIDEO="https://raw.githubusercontent.com/lourdi/videos-compta/main/video1_ar.mp4"

echo "== canaux connectés"; curl -sS "$API/integrations" -H "Authorization: $POSTIZ_API_KEY"; echo
echo "== upload-from-url"
MEDIA=$(curl -sS -X POST "$API/upload-from-url" -H "Authorization: $POSTIZ_API_KEY" -H 'Content-Type: application/json' -d "{\"url\":\"$VIDEO\"}")
echo "$MEDIA"
[ -n "${1:-}" ] || exit 0
ID=$(echo "$MEDIA" | python3 -c 'import sys,json;print(json.load(sys.stdin)["id"])')
PATH_=$(echo "$MEDIA" | python3 -c 'import sys,json;print(json.load(sys.stdin)["path"])')
echo "== brouillon"
curl -sS -X POST "$API/posts" -H "Authorization: $POSTIZ_API_KEY" -H 'Content-Type: application/json' -d @- <<JSON
{"type":"draft","shortLink":false,"date":"$(date -u -d '+1 day' +%FT%T.000Z)","tags":[],
 "posts":[{"integration":{"id":"$1"},
  "value":[{"content":"Test Postiz (brouillon).","image":[{"id":"$ID","path":"$PATH_"}]}],
  "settings":{"__type":"youtube","title":"Test Postiz","type":"private"}}]}
JSON
echo
# Réglages par plateforme pour la vraie publication (vérifiés dans le code source de Postiz) :
#  youtube : {"__type":"youtube","title":"<=100 car.","type":"public|private|unlisted"}
#  tiktok  : {"__type":"tiktok","title":"..","privacy_level":"PUBLIC_TO_EVERYONE","duet":false,"stitch":false,"comment":true,
#             "autoAddMusic":"no","brand_content_toggle":false,"brand_organic_toggle":false,"video_made_with_ai":true,
#             "content_posting_method":"DIRECT_POST"}
#  instagram: {"__type":"instagram","post_type":"post","collaborators":[]}   (Reel pour une vidéo)
#  facebook: {"__type":"facebook","post_type":"post","title":"..","made_with_ai":true}   (Reel pour une vidéo)
