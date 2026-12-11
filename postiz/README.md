# Postiz sur le VPS Oracle

Ordre conseillé (voir `../POSTIZ_MIGRATION.md`) :
1. Vérifier la machine : `uname -m && free -h && df -h / && docker compose version`. Il faut 2 Go de RAM minimum (ARM Ampere : tester les images).
2. DNS : enregistrement A du sous-domaine vers l'IP du VPS. Ouvrir 80 et 443 dans la liste de sécurité Oracle **et** dans le pare-feu de la VM.
3. Caddy : `apt install caddy`, copier `Caddyfile` vers `/etc/caddy/Caddyfile` (nom de domaine réel), `systemctl reload caddy`.
   Pages légales (exigées par Meta/TikTok/Google) : dans `site/privacy.html` et `site/terms.html`, remplacer `__NOM__`, `__EMAIL__`, `__DATE__`, puis
   `sudo mkdir -p /var/www/postiz-legal && sudo cp site/*.html /var/www/postiz-legal/`. Elles seront sur `/privacy` et `/terms`.
4. `cp .env.example .env`, remplir (`openssl rand -hex 32` pour les secrets), `chmod 600 .env`, puis `docker compose up -d`. Premier démarrage : plusieurs minutes.
5. Ouvrir l'URL, créer le compte admin, puis mettre `DISABLE_REGISTRATION=true` et `docker compose up -d`.
6. Déposer les apps développeur : `APPS_DEVELOPPEUR.md`. Renseigner les clés dans `.env`, `docker compose up -d`.
7. Connecter les canaux, tester un brouillon par plateforme, puis `test_api.sh`.
8. Sauvegarde : `crontab -e` → `0 3 * * * /chemin/postiz/backup.sh`.

Le dossier `backups/` et `.env` sont ignorés par git.
