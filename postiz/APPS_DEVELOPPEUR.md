# Demandes d'apps développeur (à déposer par Fettah, avec ses propres comptes)

Remplacer `https://postiz.comptable-fettah.dz` par l'URL réelle (`POSTIZ_URL`). Les redirections et permissions ci-dessous
sont celles du code de Postiz (vérifiées dans `libraries/nestjs-libraries/src/integrations/social/`). Les clés obtenues vont
dans `postiz/.env` sur le VPS, jamais dans le dépôt.

**Lancer les trois demandes en premier** : la validation Meta et Google peut dépasser un mois. Il faut pour cela un domaine
déjà en ligne en HTTPS avec les pages Politique de confidentialité et Conditions d'utilisation (voir en bas).

## 1. Meta (Facebook + Instagram) — une seule app → `FACEBOOK_APP_ID` / `FACEBOOK_APP_SECRET`
- developers.facebook.com → Créer une app → type **Business** (ou « Autre »).
- Produit **Facebook Login for Business** (ou Facebook Login) : URI de redirection OAuth valides :
  - `https://postiz.comptable-fettah.dz/integrations/social/facebook`
  - `https://postiz.comptable-fettah.dz/integrations/social/instagram`
- Le compte Instagram doit être **Professionnel** et lié à une **Page Facebook**.
- Permissions à demander (App Review, « Accès avancé ») :
  - Facebook : `pages_show_list`, `pages_manage_posts`, `pages_read_engagement`, `pages_manage_engagement`, `business_management`, `read_insights`
  - Instagram : `instagram_basic`, `instagram_content_publish`, `instagram_manage_comments`, `instagram_manage_insights`
- Tant que l'app est en mode **Développement**, seuls les comptes ajoutés comme testeurs/administrateurs de l'app
  peuvent se connecter : suffisant pour **publier sur ses propres comptes sans attendre la validation**. À tester d'abord.
- Passage en mode **Live** : Paramètres de base complets (icône, politique de confidentialité, catégorie), puis App Review.
- Texte de justification (anglais, c'est ce que lit le relecteur) :
  > We run an educational channel about accounting and taxation for small businesses in Algeria. This app is used only by
  > the owner of the channel to schedule and publish his own short vertical videos (Reels) to his own Facebook Page and
  > Instagram professional account through a self-hosted scheduling tool. No data of other users is collected or shared.
  > Each permission is used only to: list the owner's Pages (pages_show_list), publish videos (pages_manage_posts,
  > instagram_content_publish), and read basic performance (pages_read_engagement, read_insights, instagram_manage_insights).
- Vidéo de démonstration demandée : enregistrement d'écran montrant la connexion du compte depuis Postiz puis la publication d'un Reel.

## 2. TikTok — `TIKTOK_CLIENT_ID` / `TIKTOK_CLIENT_SECRET`
- developers.tiktok.com → Manage apps → Connect an app → produits **Login Kit** et **Content Posting API**.
- Redirect URI : `https://postiz.comptable-fettah.dz/integrations/social/tiktok`
- Scopes utilisés par Postiz : `user.info.basic`, `user.info.profile`, `user.info.stats`, `video.list`, `video.publish`, `video.upload`.
- Domaine/URL à déclarer : le domaine Postiz (vérification de propriété demandée par TikTok).
- **Audit TikTok** : sans audit, les posts publiés par l'API restent **privés** (visibles de soi seulement). L'audit se demande
  dans l'app (Content Posting API → Apply for audit). Mode `DIRECT_POST` pour publier ; `UPLOAD` envoie seulement dans la boîte de réception TikTok.
- Texte de justification :
  > Personal tool to schedule and publish the owner's own educational short videos (accounting/tax for small businesses)
  > to his own TikTok account. Videos are labelled as AI-generated. The tool is not offered to third parties.
- Vidéo de démonstration demandée : parcours complet connexion → publication.

## 3. Google / YouTube — `YOUTUBE_CLIENT_ID` / `YOUTUBE_CLIENT_SECRET`
- console.cloud.google.com → nouveau projet → **API et services** :
  - activer **YouTube Data API v3** (et **YouTube Analytics API** si on veut les stats)
  - **Écran de consentement OAuth** : type Externe, ajouter son propre compte en « utilisateur test » ;
  - **Identifiants** → ID client OAuth → Application Web → URI de redirection autorisé :
    `https://postiz.comptable-fettah.dz/integrations/social/youtube`
- Scopes demandés par Postiz : `userinfo.profile`, `userinfo.email`, `youtube`, `youtube.force-ssl`, `youtube.readonly`,
  `youtube.upload`, `youtubepartner`, `yt-analytics.readonly`.
- En mode **Test**, le jeton expire au bout de 7 jours (il faudra se reconnecter) : passer en **Production** et soumettre la
  validation (scopes sensibles : vidéo de démonstration + justification) pour des jetons durables.
- **Audit YouTube API** : les vidéos envoyées par une app non auditée sont forcées en **privé**. Demander l'audit via le
  formulaire « YouTube API Services – Audit and Quota Extension Form ».
- Texte de justification :
  > Owner-only tool that uploads the owner's own educational Shorts (accounting/tax for small businesses) to his own
  > channel on a schedule. No access to other users' data.

## Pages à publier avant toute demande (sur le même domaine)
- `/privacy` : politique de confidentialité (données collectées : jetons OAuth du propriétaire, stockés sur son serveur, jamais partagés).
- `/terms` : conditions d'utilisation (outil personnel).
- Une page d'accueil décrivant l'usage. (Caddy peut servir des fichiers statiques à côté du proxy ; à ajouter au Caddyfile.)

## Points à ne pas oublier
- Étiquette « contenu généré par IA » : la chaîne le déclare déjà dans le texte des posts ; TikTok (`video_made_with_ai`) et Facebook (`made_with_ai`) ont aussi un réglage dédié.
- Les validations peuvent être refusées ou demander des corrections : prévoir plusieurs allers-retours.
- Plan B tant qu'Instagram n'est pas validé : garder Buffer pour les canaux qu'il couvre déjà.
