#!/usr/bin/env bash
# Ajoute le bloc postiz.comptable-fettah.dz au Caddyfile de supabase-caddy.
# Sûr : copie datée, idempotent, validation avant rechargement, retour arrière automatique.
# À lancer sur le VPS APRÈS que Postiz tourne dans Coolify :  bash ajouter-bloc-caddy.sh
set -euo pipefail
DIR=/home/ubuntu/supabase-project/volumes/proxy/caddy
F="$DIR/Caddyfile"
C=supabase-caddy
DOMAINE=postiz.comptable-fettah.dz

[ -f "$F" ] || { echo "Caddyfile introuvable : $F"; exit 1; }
if grep -q "^$DOMAINE" "$F"; then echo "Bloc déjà présent, rien à faire."; exit 0; fi

BAK="$F.bak-$(date +%Y%m%d-%H%M%S)"
cp -p "$F" "$BAK"
echo "Sauvegarde : $BAK"

cat >> "$F" <<EOF

# Postiz (publication réseaux sociaux), conteneur Coolify, alias postiz-app sur supabase_default.
$DOMAINE {
    reverse_proxy postiz-app:5000
    header -server
}
EOF

rollback() { echo "ÉCHEC : retour à la sauvegarde"; cp -p "$BAK" "$F"; docker exec "$C" caddy reload --config /etc/caddy/Caddyfile || true; exit 1; }
docker exec "$C" caddy validate --config /etc/caddy/Caddyfile || rollback
docker exec "$C" caddy reload --config /etc/caddy/Caddyfile || rollback
echo "OK : Caddy rechargé. Annuler : cp -p $BAK $F && docker exec $C caddy reload --config /etc/caddy/Caddyfile"
