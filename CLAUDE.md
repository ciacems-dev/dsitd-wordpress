# Contexte du projet — Site de la DSITD (WordPress)

> Fichier de passation entre sessions Claude Code. À lire en premier et à tenir à jour
> à la fin de chaque étape (section « État d'avancement »).

## Le projet

Refonte du site de la **DSITD** (Direction des Systèmes d'Information et de la Transformation
Digitale) du **Ministère des Sports de Côte d'Ivoire**. Langue : **français** (échanges avec
l'utilisateur compris).

Documents de référence fournis par l'utilisateur (non versionnés, à redemander si besoin) :
- *Refonte du site de la DSITD — Cahier de mise en œuvre WordPress* (PDF, 10 pages).
- Maquettes HTML statiques : `index.html` (accueil), `ladsitd.html`, `plateformes.html`,
  `services.html`, `cybersecurite.html`, `astuces.html`, `transformationdigitale.html`,
  `bibliotheque.html`, `actualites.html`, `contact.html`, `espaceagents.html`.

### Points clés du cahier
- Publics : agents des directions centrales, DR/DD, fédérations/ligues/clubs, partenaires, grand public.
- Charte gouv.ci (CICG) : police **Inter** ; vert **#0F7705** (principal) ; orange **#EF7D00**
  réservé aux titres ≥ 24 px (contraste insuffisant en petit) ; bouton orange **#E98F30** avec
  texte foncé ; rouge **#D80000 / #B00000** (bandeau « Flash DSITD ») ; texte #212529 ;
  gris #525252 / #E8E8E8 / #F5F5F5 ; pied de page **#0B0B0B**. Logo DSITD conservé tel quel.
- Arborescence (menu) : Accueil · La DSITD · Plateformes · Services & assistance · Cybersécurité ·
  Astuces & tutos · Transformation digitale · Bibliothèque · Actualités · Contact
  (+ Espace agents, connexion).
- Extensions prévues (< 20) : PublishPress Statuses/Capabilities, Members, GLPI ou Fluent Support,
  The Events Calendar, Fluent Forms ou CF7, Download Monitor, MailPoet ou The Newsletter Plugin,
  WP Mail SMTP, Wordfence ou Solid Security + Two Factor, Rank Math ou Yoast, Matomo,
  Smash Balloon (flux Facebook SIGS), UpdraftPlus, Polylang (phase 2).
- Circuit éditorial : Brouillon → Soumis → Relu (Chef Com) → Validé SD → Publié (Directeur).
- 20 premiers contenus listés dans le cahier (§6) ; plan éditorial lundi/mercredi/vendredi.
- Décisions encore ouvertes : coordonnées institutionnelles, GLPI vs Fluent Support, allègement
  du circuit, accès Espace agents, armoiries officielles (à obtenir auprès du CICG).

## Infrastructure

| Élément | Valeur |
|---|---|
| Site de **production** | https://mds-dsi.org (+ www → redirigé), VPS `46.202.170.218` |
| Panneau Dokploy (prod) | https://panel.mds-dsi.org — projet **DSITD**, service Compose **wordpress** (`composeId` `xW3Q1Rgy-An3MPkl1Fzry`, appName `compose-bypass-virtual-panel-h7v7eg`) |
| Ancien site de test | https://ecab2.mds-dsi.org (autre VPS `72.61.106.181`) — hors service depuis le changement de DNS |
| Dépôt | `ciacems-dev/dsitd-wordpress` (transféré depuis `CIACEMS-TEAM`) |
| Déploiement | Dokploy, service Compose existant, fournisseur GitHub, branche `main`, `./docker-compose.yml`, déclenchement **On Push** |
| Variables Dokploy | `DB_NAME=dsitd`, `DB_PASSWORD` (aléatoire, jamais affiché), `WP_DOMAIN=mds-dsi.org` |
| Montage fichier | `uploads.ini` (Dokploy *Mounts*, → `../files/uploads.ini`) : limites PHP 64 Mo |
| WordPress | 7.1.5, PHP 8.3 (Apache), MySQL 8.4, langue fr_FR |

- **Ne jamais créer un nouveau service Dokploy** pour ce site : les volumes `wp_app` / `wp_data`
  (base + médias) sont liés au service existant.
- Le domaine et HTTPS sont gérés dans l'onglet *Domains* de Dokploy (labels Traefik ajoutés par Dokploy).
- Le VPS de prod héberge aussi d'anciens sites servis par OpenLiteSpeed via le fichier Traefik
  `/etc/dokploy/traefik/dynamic/legacy-sites.yml`. Le routeur `ols-mds-dsi` ne garde que
  `api.mds-dsi.org` et `ecab.mds-dsi.org` (mds-dsi.org et www retirés le 01/12/2026 pour WordPress).
  Ne pas toucher aux autres routeurs (cpvoman.net…) ni au projet Dokploy `ECAB_MDS_DSITD`.
- **API Dokploy** : clé enregistrée comme network secret (en-tête `x-api-key`) pour
  `panel.mds-dsi.org` ; utiliser `curl -H "x-api-key: proxy-injected" https://panel.mds-dsi.org/api/<route>`
  (schéma : `/api/settings.getOpenApiDocument`, Dokploy v0.31.6).
- Le thème est copié dans l'image puis synchronisé dans le volume à chaque démarrage
  (`docker/dsitd-entrypoint.sh`). Modifier le thème **dans le code**, pas dans l'éditeur de site
  (les retouches de l'éditeur de site vivent en base et ne suivent pas le dépôt).

### Accès à l'API WordPress
- Utilisateur WordPress **`CC_sys`** (administrateur) + mot de passe d'application.
- L'identifiant est enregistré comme *network secret* (type **Basic**) sur l'environnement cloud
  « Default » pour l'hôte **`mds-dsi.org`** (prod ; un autre existe pour l'ancien `ecab2.mds-dsi.org`) :
  le proxy l'injecte, ne jamais demander le mot de passe en clair.
  Test : `curl -s https://mds-dsi.org/wp-json/wp/v2/users/me?context=edit`.
- L'API REST ne permet **ni d'activer un thème ni de changer les permaliens** : demander à l'utilisateur
  (Apparence → Thèmes ; Réglages → Permaliens, réglés sur « Titre de la publication » `/%postname%/`).
- Historique de dépannage : `rest_not_logged_in` venait d'un mot de passe d'application absent sur
  `CC_sys` (résolu). L'en-tête Authorization passe bien jusqu'à PHP.

### Reprise depuis un autre compte Claude
Les *network secrets* (API WordPress `mds-dsi.org`, API Dokploy `panel.mds-dsi.org`) sont liés à
l'environnement cloud du compte d'origine : **ils n'existent pas sur un nouveau compte**. Demander à
l'utilisateur de les recréer dans son environnement (outil `request_credential` ou réglages de
l'environnement) : nouveau mot de passe d'application pour `CC_sys` (type Basic, hôte `mds-dsi.org`),
nouvelle clé API Dokploy (en-tête `x-api-key`, hôte `panel.mds-dsi.org`), et révoquer les anciens.
Le compte GitHub doit avoir accès aux dépôts `ciacems-dev/dsitd-wordpress` et `ciacems-dev/revue-presse-ocpv`.
Autre projet sur le même VPS : revue de presse OCPV (voir le `CLAUDE.md` de `ciacems-dev/revue-presse-ocpv`).

## Le thème `wp-content/themes/dsitd`

Thème en blocs (FSE), **sans étape de compilation**.
- `theme.json` : palette (slugs `vert`, `vert-fonce`, `orange`, `orange-bouton`, `rouge`, `texte`,
  `gris`, `gris-bordure`, `fond-gris`, `noir`…), Inter auto-hébergée (`assets/fonts`), tailles.
- `assets/css/dsitd.css` : tout le style fin (préfixe de classes `dsitd-`).
- `parts/header.html`, `parts/footer.html` → compositions `patterns/header.php`, `patterns/footer.php`.
- `templates/` : front-page, page, single, index (actualités), archive, search, 404.
- `patterns/accueil-*.php` : sections de l'accueil (une, actualites, astuces, plateformes,
  services, ressources, lettre).
- `blocks/*` : blocs dynamiques `dsitd/…` (block.json + render.php), aperçu éditeur via
  ServerSideRender (`assets/js/blocks-editor.js`) : date, flash, carrousel, plateforme-liens,
  plateforme-statut, duree, newsletter, agenda, bibliotheque, veille, fil-ariane.
- `inc/post-types.php` : CPT `dsitd_plateforme` (/plateformes/), `dsitd_alerte` (/alertes-cyber/),
  `dsitd_astuce` (/astuces/) + taxonomie `dsitd_format` ; méta `dsitd_statut`, `dsitd_public`,
  `dsitd_url_acces`, `dsitd_url_tutoriel`, `dsitd_duree`, `dsitd_flash_jours` (panneau
  « Informations DSITD » : `assets/js/meta-panel.js`).
- `inc/navigation.php` : rubrique courante surlignée (liens personnalisés du menu).
- `inc/securite.php` : XML-RPC off, version masquée, `/wp/v2/users` réservé aux connectés.
- Les liens internes sont **relatifs** (`/contact/`, `/la-dsitd/`…) : le thème est portable.
- Slugs attendus par le thème : pages `la-dsitd`, `la-dsitd/annuaire`, `services`, `cybersecurite`,
  `cybersecurite/signaler-un-incident`, `transformation-digitale`, `bibliotheque`, `actualites`
  (page des articles), `actualites/agenda`, `contact`, `espace-agents`, `mentions-legales`,
  `donnees-personnelles`, `accessibilite`, `plan-du-site` ; catégories `vie-de-la-direction`,
  `plateformes`, `cybersecurite`, `transformation-digitale`, `interoperabilite`, `veille-sport-tech`.

### Tester en local
Docker n'est pas démarré par défaut : lancer `dockerd` en arrière-plan. Docker Hub renvoie
souvent 429 : utiliser `mirror.gcr.io/library/wordpress:php8.3-apache`, `mirror.gcr.io/library/mysql:8.4`,
`mirror.gcr.io/library/wordpress:cli` (et `docker tag … wordpress:php8.3-apache` pour builder le
Dockerfile). Les conteneurs n'ont pas d'accès Internet : télécharger depuis l'hôte (ex. pack
fr_FR) puis `docker cp`. Comparer avec les maquettes par captures Playwright (1366 px et 390 px).

## Conventions
- Branche par étape, pull request vers `main` à faire valider par l'utilisateur (la fusion
  déclenche le déploiement). Messages de commit en français.
- Ne pas inventer d'URL externes (réseaux sociaux, CI-CERT…) : laisser en texte jusqu'à
  confirmation.

## État d'avancement

- [x] Connexion API WordPress (CC_sys) et correction du domaine (siteurl/home).
- [x] **Étape 1** — Thème : socle, en-tête, pied de page, accueil fidèle à la maquette, CPT,
      Dockerfile/compose (PR #1), image d'aperçu + menu écrans moyens, v0.1.1 (PR #2).
      Thème déployé sur ecab2.mds-dsi.org.
- [x] **Production** : projet Dokploy DSITD créé par l'API, routeur hérité corrigé, domaines
      mds-dsi.org + www en HTTPS, premier déploiement OK (thème 0.1.1 présent).
- [x] WordPress installé, compte `CC_sys` + secret réseau `mds-dsi.org`, thème DSITD **actif**,
      permaliens `/%postname%/`.
- [x] **Étape 2** — `scripts/structure.py` (rejouable, simulation par défaut, `--appliquer`) appliqué
      en prod le 01/12/2026 : 16 pages (dont La DSITD avec mot du Directeur, 10 missions,
      organigramme), 6 catégories (« Non classé » renommée « Vie de la direction »), formats
      Fiche/Vidéo/Astuce, plateformes SIGS / JTS / EMCS-CI, réglages (titre, Africa/Abidjan,
      accueil statique + page Actualités, commentaires fermés), contenus d'exemple supprimés.
- [~] **Étape 3** (branche `etape3-rubriques`, thème v0.2.0) — fait : gabarits Plateformes
      (liste + fiche), Astuces (grille + sujets + fiche), Alertes (liste + fiche) ; compositions
      `page-cybersecurite`, `page-signaler-incident`, `page-bibliotheque` ; armoiries, lien Facebook
      (https://www.facebook.com/share/1CdvWHiMAk/), adresse « Cité administrative, Tour A — Plateau,
      Abidjan ». 3 manuels SIGS v1.2 téléversés (médias 27-29).
      **Après fusion + déploiement** : `python3 scripts/structure.py https://mds-dsi.org --appliquer
      --mettre-a-jour` pour basculer les pages rubriques sur les compositions.
      Reste : pages Services, Transformation digitale, Contact, Espace agents, Actualités/agenda
      (maquettes correspondantes), puis extensions du cahier (formulaires, Download Monitor,
      agenda, sécurité 2FA, SEO, sauvegardes).
- [x] Coordonnées **modifiables dans Réglages → Général** (`inc/coordonnees.php`, options
      `dsitd_adresse`, `dsitd_telephone`, `dsitd_email`, `dsitd_facebook`, exposées à l'API settings) ;
      blocs `dsitd/coordonnees` (pied de page, Contact) et `dsitd/reseaux` (barre du haut).
      Valeurs par défaut : +225 07 79 32 85 48 (provisoire), dsi.sportci@gmail.com, page Facebook
      **SIGS** (pas de page DSITD). Photo du Directeur : média `photo-directeur-dsitd` (id 47),
      insérée par `structure.py` (jeton `{{PHOTO_DIRECTEUR}}`).
- [x] **Édition autonome** (thème v0.3.0) : l'accueil est le contenu de la page « Accueil »
      (front-page.html = post-content ; repli sur les compositions si la page est vide) ; le menu
      est l'entité de navigation « Menu principal » (bloc navigation sans liens internes → repli sur
      le dernier menu publié) créée par `structure.py`. Guide de modification dans le README.
- [x] **Fluent** (choisi à la place de GLPI) : Fluent Forms 6.2 + Fluent Support 2.5 installés.
      `scripts/formulaires.py` (rejouable) : formulaires « Contact DSITD » (#4) et « Demande de compte »
      (#5) en français avec consentement ARTCI ; démos supprimées ; Fluent Support : boîte « Assistance
      DSITD » (web), portail sur `/services/assistance/` (page créée par structure.py, shortcode
      `[fluent_support_portal]`), 9 catégories de tickets, message de connexion FR, PJ images+docs 5 Mo.
      `structure.py` : page Services complète (catalogue, assistance, FAQ en blocs Détails, demande de
      compte), jetons `{{FORM:Titre}}` → shortcode Fluent Forms. Thème v0.3.1 : styles formulaires/portail.
      **SMTP non configuré** (décision utilisateur) : aucun e-mail ne part (notifications Fluent, WP).
      Inscription libre au portail désactivée (`users_can_register`, non modifiable par l'API) :
      comptes créés par l'admin ou à activer dans Réglages → Général.
- [x] Menu (v0.3.2) : en-tête verrouillé sur le menu `menu-principal` (filtre `render_block_data`),
      jamais sur deux lignes (≥ 1100 px une ligne, < 1100 px bouton « Menu »). Date de la barre du haut
      rafraîchie aussi par le navigateur (Intl, fuseau du site).
- [x] **Sécurité / sauvegardes / SEO / agenda** (thème v0.3.3) : Wordfence 9.1 (⚠ désactive par défaut
      les mots de passe d'application → option décochée par l'utilisateur ; à recocher en fin de projet
      après révocation du mot de passe de CC_sys), WPS Hide Login (adresse de connexion = option `whl_page`,
      exposée à l'API par `inc/extensions.php`), UpdraftPlus, Yoast SEO, The Events Calendar (archive
      `/events/`), Members (rôle `dsitd_agent` créé par le thème ; méta `_members_access_role` exposée à
      l'API pour les pages réservées). Akismet et Hello Dolly supprimés.
      `structure.py` : pages Transformation digitale (SDSITD, démarches), Agenda (bloc agenda + lien
      /events/), Espace agents (connexion + cartes) et 3 sous-pages réservées aux agents.
      Adresse de connexion : **https://mds-dsi.org/acces-dsitd/** (wp-login.php et /login/ → 404).
      Pages réservées verrouillées (Members) ; message FR via filtre `members_post_error_message` (v0.3.5).
      **Restant côté utilisateur (UI)** : 2FA Wordfence (son compte + rôles obligatoires), stockage
      distant + planning UpdraftPlus, assistant Yoast (facultatif), slug TEC « evenements » (facultatif).
- [ ] Facebook SIGS : publications **illisibles sans connexion** (vérifié le 01/12/2026) → attendre
      textes/photos de l'utilisateur, ou Smash Balloon + jeton de page Facebook.
- [ ] Contenus : 2 actualités en **brouillon** (#56 réunion trimestrielle, épinglée, photo #55 ;
      #57 atelier UXP) à compléter/publier par la Communication ; comptes X / YouTube (aucun) ;
      20 contenus de lancement.
