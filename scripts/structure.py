#!/usr/bin/env python3
"""
Structure du site DSITD via l'API REST WordPress (étape 2).

Rejouable : chaque élément est recherché par son identifiant (slug) et n'est
créé que s'il manque. Les pages existantes ne sont pas réécrites, sauf avec
--mettre-a-jour.

Utilisation :
    python3 scripts/structure.py https://mds-dsi.org            # simulation
    python3 scripts/structure.py https://mds-dsi.org --appliquer

Authentification : mot de passe d'application WordPress, lu dans les variables
WP_USER et WP_APP_PASSWORD. Sans ces variables, aucune authentification n'est
ajoutée (cas où un proxy l'injecte).
"""

import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

# --------------------------------------------------------------------------
# Contenus
# --------------------------------------------------------------------------

def para(texte, classe=None):
    attrs = f' {{"className":"{classe}"}}' if classe else ""
    cls = f' class="{classe}"' if classe else ""
    return f"<!-- wp:paragraph{attrs} -->\n<p{cls}>{texte}</p>\n<!-- /wp:paragraph -->\n\n"


def titre(texte, niveau=2, ancre=None):
    attrs = {"level": niveau} if niveau != 2 else {}
    if ancre:
        attrs["anchor"] = ancre
    a = (" " + json.dumps(attrs, ensure_ascii=False)) if attrs else ""
    idattr = f' id="{ancre}"' if ancre else ""
    return f'<!-- wp:heading{a} -->\n<h{niveau} class="wp-block-heading"{idattr}>{texte}</h{niveau}>\n<!-- /wp:heading -->\n\n'


def liste(items, ordonnee=False):
    tag = "ol" if ordonnee else "ul"
    attrs = ' {"ordered":true}' if ordonnee else ""
    lis = "".join(f"<!-- wp:list-item -->\n<li>{i}</li>\n<!-- /wp:list-item -->\n\n" for i in items)
    return f'<!-- wp:list{attrs} -->\n<{tag} class="wp-block-list">{lis.strip()}</{tag}>\n<!-- /wp:list -->\n\n'


def intro(texte):
    return para(texte, "dsitd-intro")


def composition(slug):
    """Insère une composition du thème (rendue dynamiquement tant que la page n'est pas modifiée)."""
    return f'<!-- wp:pattern {{"slug":"dsitd/{slug}"}} /-->\n'


A_COMPLETER = para("<em>[Contenu à compléter.]</em>")


def formulaire(titre_form):
    """Jeton remplacé par le shortcode du formulaire Fluent Forms portant ce titre."""
    return "{{FORM:" + titre_form + "}}"


def bouton(texte, url):
    return ('<!-- wp:buttons -->\n<div class="wp-block-buttons"><!-- wp:button -->\n'
            f'<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="{url}">{texte}</a></div>\n'
            '<!-- /wp:button --></div>\n<!-- /wp:buttons -->\n\n')


def carte_service(nom, desc, exemples, interlocuteur):
    return ('<!-- wp:group {"className":"dsitd-service","layout":{"type":"flex","orientation":"vertical"}} -->\n'
            '<div class="wp-block-group dsitd-service">' + titre(nom, 3)
            + para(desc) + para(f"<strong>Exemples :</strong> {exemples}")
            + para(f"<em>Interlocuteur : {interlocuteur}</em>") + '</div>\n<!-- /wp:group -->\n\n')


def question(q, r):
    return (f'<!-- wp:details {{"className":"dsitd-faq"}} -->\n<details class="wp-block-details dsitd-faq"><summary>{q}</summary>'
            + para(r) + '</details>\n<!-- /wp:details -->\n\n')


SERVICES = (
    intro("Ce que la DSITD fait pour votre structure, et comment nous joindre quand un outil numérique ne fonctionne pas.")
    + para('<a href="#catalogue">Catalogue de services</a> · <a href="#assistance">Demande d’assistance</a> · '
           '<a href="#faq">Questions fréquentes</a> · <a href="#compte">Demande de compte</a>', "dsitd-sommaire")
    + titre("Catalogue de services", ancre="catalogue")
    + '<!-- wp:group {"className":"dsitd-services","layout":{"type":"grid","minimumColumnWidth":"300px"}} -->\n<div class="wp-block-group dsitd-services">'
    + carte_service("Schéma directeur et gouvernance du SI", "Cadrage de vos projets numériques pour qu’ils s’inscrivent dans le schéma directeur 2026-2030 et restent cohérents avec l’existant.", "avis sur un projet, expression de besoins, choix de solution", "Service de la Gouvernance et du Schéma Directeur du SI")
    + carte_service("Solutions numériques métiers", "Conception, développement et déploiement d’applications adaptées à vos missions, ou accompagnement d’un prestataire.", "application de gestion, formulaire en ligne, plateforme sectorielle", "Service des Projets et des Solutions Numériques Métiers")
    + carte_service("Dématérialisation et pilotage", "Passage au numérique de vos procédures papier et mise en place de tableaux de bord pour suivre votre activité.", "circuit de validation en ligne, tableau de bord d’indicateurs", "Service de la Transformation Digitale")
    + carte_service("Infrastructures et hébergement", "Réseau, connexion Internet, messagerie, hébergement de vos applications et de vos données sur les serveurs du ministère.", "création de boîte e-mail, hébergement d’un site, accès réseau", "Service des Infrastructures et des Plateformes Numériques")
    + carte_service("Sécurité et protection des données", "Sensibilisation des agents, gestion des incidents et accompagnement à la conformité sur les données personnelles.", "session de sensibilisation, analyse d’un courriel suspect", "RSSI et Service de la Sécurité des SI")
    + carte_service("Support et formation", "Assistance au quotidien sur les postes, imprimantes et logiciels, et formations aux outils numériques du ministère.", "panne de poste, installation de logiciel, formation SIGS", "Service du Support Utilisateurs")
    + '</div>\n<!-- /wp:group -->\n\n'
    + titre("Demande d’assistance", ancre="assistance")
    + para("Décrivez votre problème dans l’espace d’assistance : un ticket est créé et vous pouvez suivre son traitement. "
           "Joignez une capture d’écran si possible (Windows + Maj + S).")
    + bouton("Ouvrir une demande d’assistance", "/services/assistance/")
    + para("<strong>Incident de sécurité ?</strong> Courriel suspect, virus, fuite de données : utilisez la "
           "<a href=\"/cybersecurite/signaler-un-incident/\">procédure de signalement</a>.", "dsitd-encadre-gris")
    + titre("Questions fréquentes", ancre="faq")
    + question("J’ai oublié le mot de passe de ma messagerie professionnelle.", "Faites une demande d’assistance (catégorie « Messagerie ») ou appelez le support. Pour votre sécurité, le mot de passe n’est jamais communiqué par téléphone : un mot de passe temporaire vous est remis, à changer à la première connexion.")
    + question("Comment obtenir un compte sur le SIGS ?", "Les comptes des DR/DD et des fédérations sont créés par la DSITD sur demande du responsable de la structure. Les comptes des clubs sont créés par leur fédération. Utilisez le <a href=\"#compte\">formulaire de demande de compte</a>.")
    + question("Mon ordinateur est très lent. Que faire avant d’appeler ?", "Redémarrez le poste (et non une simple mise en veille), fermez les onglets et logiciels inutiles, et vérifiez qu’il reste de l’espace sur le disque. Si le problème persiste, ouvrez un ticket en précisant depuis quand.")
    + question("J’ai reçu un courriel suspect. Dois-je le supprimer ?", "Ne cliquez sur aucun lien et n’ouvrez pas les pièces jointes. Transférez-le au RSSI via la procédure de signalement, puis supprimez-le. Si vous avez déjà cliqué, signalez-le immédiatement.")
    + question("Puis-je installer un logiciel moi-même ?", "Non. Les installations passent par le support, qui vérifie la licence et la sécurité du logiciel. Faites une demande d’assistance en indiquant le logiciel et son usage.")
    + question("Comment faire héberger le site ou l’application de ma structure ?", "Contactez le Service des Infrastructures via une demande d’assistance : la DSITD étudie le besoin et propose un hébergement sur les serveurs du ministère.")
    + titre("Demande de compte", ancre="compte")
    + para("Messagerie, SIGS, plateforme JTS, EMCS-CI : la demande doit être validée par le responsable de votre structure.")
    + formulaire("Demande de compte")
)

MOT_DU_DIRECTEUR = (
    titre("Mot du Directeur", ancre="mot-du-directeur")
    + '<!-- wp:columns {"className":"dsitd-mot-directeur"} -->\n<div class="wp-block-columns dsitd-mot-directeur">'
    + '<!-- wp:column {"width":"28%"} -->\n<div class="wp-block-column" style="flex-basis:28%">{{PHOTO_DIRECTEUR}}</div>\n<!-- /wp:column -->\n\n'
    + '<!-- wp:column {"width":"72%"} -->\n<div class="wp-block-column" style="flex-basis:72%">'
    + "<!-- wp:quote -->\n<blockquote class=\"wp-block-quote\">"
    + "<!-- wp:paragraph -->\n<p>Bienvenue sur le site de la Direction des Systèmes d'Information et de la Transformation Digitale (DSITD) du Ministère des Sports. Notre vision est de transformer la manière de gérer et de promouvoir le sport en intégrant des technologies de pointe dans un écosystème numérique cohérent. Le schéma directeur des systèmes d'information 2026-2030 et des plateformes performantes nous permettent d'optimiser la gestion des athlètes, des clubs et des fédérations, et d'assurer la traçabilité des carrières sportives.</p>\n<!-- /wp:paragraph -->\n\n"
    + "<!-- wp:paragraph -->\n<p>Au-delà des outils, la DSITD accompagne chaque structure du ministère dans sa transformation digitale : dématérialisation des procédures, sécurité des systèmes, renforcement des compétences numériques des agents. Ce site est le vôtre : vous y trouverez nos services, nos guides pratiques et l'actualité du numérique au service du sport.</p>\n<!-- /wp:paragraph -->\n\n"
    + "<!-- wp:paragraph -->\n<p>Comme le disait Nelson Mandela, « le sport a le pouvoir de changer le monde ». C'est avec cette conviction que nous avançons, ensemble, vers un sport ivoirien plus accessible, plus équitable et mieux connecté.</p>\n<!-- /wp:paragraph -->"
    + "<cite><strong>Gninhoyo COULIBALY</strong>, Directeur des Systèmes d'Information et de la Transformation Digitale</cite></blockquote>\n<!-- /wp:quote -->"
    + "</div>\n<!-- /wp:column --></div>\n<!-- /wp:columns -->\n\n"
)

PHOTO_DIRECTEUR_SLUG = "photo-directeur-dsitd"


def bloc_photo(media):
    """Bloc image de la photo du Directeur (médiathèque, identifiant photo-directeur-dsitd)."""
    if not media:
        return ""
    alt = media.get("alt_text") or "Le Directeur de la DSITD"
    return (f'<!-- wp:image {{"id":{media["id"]},"sizeSlug":"large","className":"dsitd-photo-directeur"}} -->\n'
            f'<figure class="wp-block-image size-large dsitd-photo-directeur"><img src="{media["source_url"]}" alt="{alt}" class="wp-image-{media["id"]}"/>'
            f'<figcaption class="wp-element-caption">Gninhoyo COULIBALY</figcaption></figure>\n<!-- /wp:image -->')

MISSIONS = titre("Nos dix missions", ancre="missions") + para("Article 9 du décret n°2026-515 du 05 août 2026.") + liste([
    "Définir et piloter la stratégie du système d’information, notamment le schéma directeur.",
    "Assurer la gouvernance, la cohérence et l’urbanisation du système d’information.",
    "Concevoir, développer, intégrer et déployer les solutions numériques métiers.",
    "Administrer, exploiter et maintenir les infrastructures et plateformes numériques.",
    "Garantir la sécurité des systèmes d’information et la protection des données.",
    "Piloter la dématérialisation et la digitalisation des procédures et services.",
    "Mettre en place et exploiter les outils de pilotage, de reporting et d’aide à la décision.",
    "Assurer l’assistance technique, le support aux utilisateurs et la qualité des services numériques.",
    "Encadrer les relations avec les prestataires et partenaires techniques.",
    "Contribuer au renforcement des compétences numériques et à l’accompagnement du changement.",
], ordonnee=True)

ORGANIGRAMME = titre("Organigramme", ancre="organigramme") + liste([
    "<strong>Direction</strong> — RSSI, Service de Coordination des Activités, Secrétariat de Direction, Service des Ressources Humaines, Assistant Comptable, Service Marketing et Communication, Service Courrier.",
    "<strong>Sous-direction de la Gouvernance, des Projets SI et de la Transformation Digitale</strong> — Service de la Gouvernance et du Schéma Directeur du SI ; Service des Projets et des Solutions Numériques Métiers ; Service de la Transformation Digitale, du Pilotage et de l'Accompagnement du Changement.",
    "<strong>Sous-direction de l'Exploitation, des Infrastructures et de la Sécurité du SI</strong> — Service des Infrastructures et des Plateformes Numériques ; Service de la Sécurité des SI et de la Protection des Données ; Service du Support Utilisateurs et de la Qualité des Services Numériques.",
])

ACCUEIL = "\n\n".join(composition(f"accueil-{x}") for x in
                       ["une", "actualites", "astuces", "plateformes", "services", "ressources", "lettre"])

MENU_PRINCIPAL = [
    ("Accueil", "/"), ("La DSITD", "/la-dsitd/"), ("Plateformes", "/plateformes/"),
    ("Services & assistance", "/services/"), ("Cybersécurité", "/cybersecurite/"),
    ("Astuces & tutos", "/astuces/"), ("Transformation digitale", "/transformation-digitale/"),
    ("Bibliothèque", "/bibliotheque/"), ("Actualités", "/actualites/"), ("Contact", "/contact/"),
]

def tableau(entetes, lignes):
    th = "".join(f"<th>{e}</th>" for e in entetes)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in lignes)
    return (f'<!-- wp:table {{"className":"dsitd-tableau"}} -->\n<figure class="wp-block-table dsitd-tableau"><table>'
            f'<thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></figure>\n<!-- /wp:table -->\n\n')


TRANSFORMATION = (
    intro("Où en est le passage au numérique du Ministère des Sports : le schéma directeur 2026-2030, les démarches déjà dématérialisées et les chantiers en cours.")
    + titre("Le Schéma Directeur du SI et de la Transformation Digitale 2026-2030", ancre="sdsitd")
    + para("Le SDSITD fixe, pour cinq ans, les priorités numériques du ministère et de ses structures : applications à développer, infrastructures, sécurité, données et compétences. Il garantit que chaque projet s'inscrit dans une trajectoire commune plutôt que de multiplier des outils isolés.")
    + tableau(["Étape", "Contenu", "Période", "Statut"], [
        ["État des lieux des actifs numériques", "Inventaire des applications, équipements et données des structures du ministère.", "Oct.–nov. 2026", "En cours"],
        ["Étude du schéma directeur", "Diagnostic, vision cible et portefeuille de projets.", "À préciser", "En préparation"],
        ["Validation", "Examen et adoption par les organes de gouvernance de l’étude.", "À préciser", "À venir"],
        ["Mise en œuvre", "Réalisation des projets par vagues, suivi des indicateurs et revue annuelle.", "2027–2030", "À venir"],
    ])
    + titre("Démarches dématérialisées", ancre="demarches")
    + tableau(["Démarche", "Pour qui", "Plateforme", "Statut"], [
        ["Délivrance des licences sportives", "Fédérations, clubs, athlètes", "<a href=\"/plateformes/sigs/\">SIGS</a>", "En ligne"],
        ["Rapports d’activités des fédérations", "Fédérations sportives", "<a href=\"/plateformes/sigs/\">SIGS</a>", "En ligne"],
        ["Remontées des directions régionales et départementales", "DR et DD", "<a href=\"/plateformes/sigs/\">SIGS</a>", "En ligne"],
        ["Détection des jeunes talents sportifs", "Détecteurs, DR/DD, fédérations", "<a href=\"/plateformes/plateforme-jts/\">Plateforme JTS</a>", "Phase pilote"],
        ["Suivi du contrôle interne", "EMCS-CI et points focaux", "<a href=\"/plateformes/emcs-ci/\">EMCS-CI</a>", "En ligne"],
    ])
    + para("Votre structure a une procédure papier à numériser ? <a href=\"/services/assistance/\">Faites-en la demande</a>.", "dsitd-encadre-gris")
    + titre("Interopérabilité de l'administration", ancre="interoperabilite")
    + para("La DSITD participe aux travaux nationaux sur l'échange sécurisé de données entre administrations, dont l'atelier eServices de la plateforme d'interopérabilité UXP (octobre 2026). Objectif : que les données sportives circulent sans ressaisie entre le ministère et les autres services de l'État.")
    + para("<a href=\"/category/interoperabilite/\">Lire les actualités sur l’interopérabilité</a>")
    + titre("Compétences numériques des agents", ancre="competences")
    + para("Sessions de formation aux outils du ministère, sensibilisation à la cybersécurité et accompagnement au changement pour chaque nouvel outil déployé.")
    + para("<a href=\"/actualites/agenda/\">Voir l’agenda des formations</a>")
)

AGENDA = (
    intro("Les prochaines sessions de formation, ateliers et rendez-vous de la DSITD.")
    + '<!-- wp:dsitd/agenda {"nombre":10} /-->\n\n'
    + bouton("Voir le calendrier complet", "/events/")
)


def carte_lien(nom, desc, url):
    return ('<!-- wp:group {"className":"dsitd-service","layout":{"type":"flex","orientation":"vertical"}} -->\n'
            '<div class="wp-block-group dsitd-service">' + titre(f'<a href="{url}">{nom}</a>', 3) + para(desc)
            + '</div>\n<!-- /wp:group -->\n\n')


ESPACE_AGENTS = (
    intro("Contenus réservés aux agents du Ministère des Sports : procédures internes, modèles de documents, suivi de vos demandes.")
    + titre("Connexion", ancre="connexion")
    + '<!-- wp:loginout {"displayLoginAsForm":true,"redirectToCurrent":true,"className":"dsitd-connexion"} /-->\n\n'
    + para("Vous n’avez pas encore d’accès ? <a href=\"/services/#compte\">Demander un accès</a>. "
           "La double authentification est demandée aux comptes rédacteurs et administrateurs.")
    + titre("Ce que vous trouverez une fois connecté")
    + '<!-- wp:group {"className":"dsitd-services","layout":{"type":"grid","minimumColumnWidth":"280px"}} -->\n<div class="wp-block-group dsitd-services">'
    + carte_lien("Mes demandes", "Suivi de vos tickets d’assistance et de vos demandes de compte.", "/services/assistance/")
    + carte_lien("Procédures internes", "Circuits de validation, notes de service et modes opératoires de la DSITD.", "/espace-agents/procedures-internes/")
    + carte_lien("Modèles de documents", "Courriers, notes techniques, fiches d’expression de besoin.", "/espace-agents/modeles-de-documents/")
    + carte_lien("Accès aux outils", "Liens vers EMCS-CI et les applications réservées aux agents.", "/plateformes/")
    + carte_lien("Formations", "Supports de cours et inscriptions aux prochaines sessions.", "/actualites/agenda/")
    + carte_lien("Annuaire interne", "Coordonnées détaillées des agents et des points focaux.", "/espace-agents/annuaire-interne/")
    + '</div>\n<!-- /wp:group -->\n\n'
)

# Pages réservées (extension Members) : rôles autorisés.
ROLES_AGENTS = ["administrator", "editor", "author", "contributor", "dsitd_agent"]
RESTREINTES = {"procedures-internes": ROLES_AGENTS, "modeles-de-documents": ROLES_AGENTS, "annuaire-interne": ROLES_AGENTS}

# (slug, titre, parent, contenu, ordre)
PAGES = [
    ("accueil", "Accueil", None, ACCUEIL, 0),
    ("la-dsitd", "La DSITD", None,
     intro("La Direction des Systèmes d'Information et de la Transformation Digitale est instituée par l'article 9 du décret n°2026-515 du 05 août 2026 portant organisation du Ministère des Sports. Elle remplace l'ancienne Direction des Systèmes d'Information.")
     + MOT_DU_DIRECTEUR + MISSIONS + ORGANIGRAMME, 10),
    ("annuaire", "Annuaire des services", "la-dsitd",
     intro("Responsables et coordonnées des unités de la DSITD.") + A_COMPLETER, 11),
    ("services", "Services & assistance", None, SERVICES, 20),
    ("assistance", "Espace d’assistance", "services",
     intro("Ouvrez une demande, suivez son traitement et échangez avec le support de la DSITD. "
           "Connectez-vous ou créez votre compte avec votre adresse e-mail professionnelle.")
     + "<!-- wp:shortcode -->\n[fluent_support_portal]\n<!-- /wp:shortcode -->\n\n", 21),
    ("cybersecurite", "Cybersécurité", None,
     intro("L'espace du Responsable de la Sécurité des Systèmes d'Information (RSSI) : alertes, bons réflexes et conduite à tenir en cas d'incident. La sécurité du ministère commence à chaque poste de travail.")
     + composition("page-cybersecurite"), 30),
    ("signaler-un-incident", "Signaler un incident", "cybersecurite",
     intro("Que faire en cas d'incident de sécurité : les premiers gestes et les contacts à prévenir.") + composition("page-signaler-incident"), 31),
    ("transformation-digitale", "Transformation digitale", None, TRANSFORMATION, 40),
    ("bibliotheque", "Bibliothèque", None,
     intro("Textes de référence, chartes, manuels et modèles de documents à télécharger.") + composition("page-bibliotheque"), 50),
    ("actualites", "Actualités", None, "", 60),
    ("agenda", "Agenda et formations", "actualites", AGENDA, 61),
    ("contact", "Contact", None,
     intro("Une question, une proposition de partenariat, une demande de formation ? Pour une panne ou un problème technique, utilisez plutôt la <a href=\"/services/#assistance\">demande d'assistance</a> : elle est traitée plus vite.")
     + titre("Nos coordonnées") + "<!-- wp:dsitd/coordonnees /-->\n\n"
     + titre("Écrire à la DSITD") + formulaire("Contact DSITD"), 70),
    ("espace-agents", "Espace agents", None, ESPACE_AGENTS, 80),
    ("procedures-internes", "Procédures internes", "espace-agents",
     intro("Circuits de validation, notes de service et modes opératoires de la DSITD.") + A_COMPLETER, 81),
    ("modeles-de-documents", "Modèles de documents", "espace-agents",
     intro("Courriers, notes techniques, fiches d’expression de besoin.") + A_COMPLETER, 82),
    ("annuaire-interne", "Annuaire interne", "espace-agents",
     intro("Coordonnées détaillées des agents et des points focaux.") + A_COMPLETER, 83),
    ("mentions-legales", "Mentions légales", None, A_COMPLETER, 90),
    ("donnees-personnelles", "Données personnelles", None, A_COMPLETER, 91),
    ("accessibilite", "Accessibilité", None, A_COMPLETER, 92),
    ("plan-du-site", "Plan du site", None, A_COMPLETER, 93),
]

CATEGORIES = [
    ("vie-de-la-direction", "Vie de la direction"),
    ("plateformes", "Plateformes"),
    ("cybersecurite", "Cybersécurité"),
    ("transformation-digitale", "Transformation digitale"),
    ("interoperabilite", "Interopérabilité"),
    ("veille-sport-tech", "Veille Sport Tech"),
]

FORMATS = [("fiche", "Fiche"), ("video", "Vidéo"), ("astuce", "Astuce")]

PLATEFORMES = [
    {
        "slug": "sigs", "title": "SIGS", "menu_order": 1,
        "excerpt": "Système d’information et de gestion du sport : adhérents, licences, compétitions, pour fédérations, ligues et clubs.",
        "content": para("Plateforme de gestion du mouvement sportif : adhérents, licences sportives, clubs, compétitions et rapports d'activités. Les fédérations y délivrent les licences et y déposent leurs rapports d'activités, désormais dématérialisés.")
                   + para("<strong>Prochains modules :</strong> infrastructures sportives, athlètes et acteurs, compétitions.")
                   + titre("Manuels de formation")
                   + para("Trois manuels sont disponibles dans la <a href=\"/bibliotheque/\">bibliothèque</a> : directions régionales et départementales, fédérations, clubs.")
                   + para("Assistance SIGS : <a href=\"mailto:contact@sigs.ci\">contact@sigs.ci</a>"),
        "meta": {"dsitd_statut": "En production", "dsitd_public": "Directions régionales et départementales, fédérations sportives, clubs.",
                 "dsitd_url_acces": "https://ms-sigs.org"},
    },
    {
        "slug": "plateforme-jts", "title": "Plateforme JTS", "menu_order": 2,
        "excerpt": "Outil du Programme national de détection des jeunes talents sportifs (PNDJTS).",
        "content": para("Outil du Programme National de Détection des Jeunes Talents Sportifs (PNDJTS) : enregistrement des jeunes repérés lors des regroupements de détection, évaluations et suivi de leur progression.")
                   + para("<strong>Lancement de la phase pilote :</strong> [date à confirmer]"),
        "meta": {"dsitd_statut": "Phase pilote", "dsitd_public": "Détecteurs, directions régionales et départementales, fédérations partenaires.",
                 "dsitd_url_acces": "https://jts.ms-sigs.org"},
    },
    {
        "slug": "emcs-ci", "title": "EMCS-CI", "menu_order": 3,
        "excerpt": "Suivi des travaux de l’équipe ministérielle de contrôle interne.",
        "content": para("Outil de gestion et de suivi de l'Équipe Ministérielle de Coordination et de Suivi du Contrôle Interne : cartographie des risques (échelle 5 × 5), plans d'actions et suivi de leur mise en œuvre."),
        "meta": {"dsitd_statut": "Accès réservé", "dsitd_public": "Membres de l'EMCS-CI et points focaux des structures.",
                 "dsitd_url_acces": "https://emcs-ci.mds-dsi.org"},
    },
]

REGLAGES = {
    "title": "DSITD — Ministère des Sports",
    "description": "Direction des Systèmes d'Information et de la Transformation Digitale",
    "timezone": "Africa/Abidjan",
    "date_format": "j F Y",
    "time_format": "H:i",
    "start_of_week": 1,
    "posts_per_page": 12,
    "default_comment_status": "closed",
    "default_ping_status": "closed",
}

EXEMPLES = [("posts", "bonjour-tout-le-monde"), ("pages", "page-d-exemple"), ("pages", "politique-de-confidentialite")]

# --------------------------------------------------------------------------
# Client REST
# --------------------------------------------------------------------------

class WP:
    def __init__(self, base, appliquer):
        self.base = base.rstrip("/") + "/wp-json/wp/v2/"
        self.appliquer = appliquer
        self.entetes = {"Content-Type": "application/json", "Accept": "application/json"}
        user, pw = os.environ.get("WP_USER"), os.environ.get("WP_APP_PASSWORD")
        if user and pw:
            self.entetes["Authorization"] = "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()

    def req(self, methode, chemin, donnees=None, params=None):
        racine = self.base[: -len("wp/v2/")] if chemin.startswith("/") else self.base
        url = racine + chemin.lstrip("/") + ("?" + urllib.parse.urlencode(params) if params else "")
        corps = json.dumps(donnees).encode() if donnees is not None else None
        r = urllib.request.Request(url, data=corps, method=methode, headers=self.entetes)
        try:
            with urllib.request.urlopen(r, timeout=60) as rep:
                return json.loads(rep.read() or "null")
        except urllib.error.HTTPError as e:
            sys.exit(f"ERREUR {methode} {chemin} : {e.code} {e.read().decode()[:300]}")

    def get(self, chemin, **params):
        return self.req("GET", chemin, params=params)

    def ecrire(self, methode, chemin, donnees, libelle):
        if not self.appliquer:
            print(f"  [simulation] {libelle}")
            return {"id": 0}
        res = self.req(methode, chemin, donnees)
        print(f"  ✔ {libelle}")
        return res


def trouver(wp, type_, slug, parent=None):
    params = {"slug": slug, "status": "any", "context": "edit"} if type_ in ("pages", "posts", "dsitd_plateforme") else {"slug": slug}
    if parent is not None and type_ == "pages":
        params["parent"] = parent
    res = wp.get(type_, **params)
    return res[0] if res else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("site", help="Adresse du site, ex. https://mds-dsi.org")
    ap.add_argument("--appliquer", action="store_true", help="Écrire réellement (sinon simulation)")
    ap.add_argument("--mettre-a-jour", action="store_true", help="Réécrire le contenu des pages existantes")
    ap.add_argument("--garder-exemples", action="store_true", help="Ne pas supprimer les contenus d'exemple de WordPress")
    a = ap.parse_args()
    wp = WP(a.site, a.appliquer)

    moi = wp.get("users/me", context="edit")
    print(f"Connecté : {moi.get('username')} ({', '.join(moi.get('roles', []))}) — mode {'ÉCRITURE' if a.appliquer else 'SIMULATION'}\n")

    print("Catégories")
    defaut = wp.get("categories/1") if True else None
    for slug, nom in CATEGORIES:
        if trouver(wp, "categories", slug):
            print(f"  = {nom}")
        elif slug == "vie-de-la-direction" and defaut and defaut.get("slug") in ("non-classe", "uncategorized"):
            wp.ecrire("POST", "categories/1", {"name": nom, "slug": slug}, f"« {defaut['name']} » renommée en « {nom} »")
        else:
            wp.ecrire("POST", "categories", {"name": nom, "slug": slug}, f"{nom}")

    print("\nFormats d'astuces")
    for slug, nom in FORMATS:
        if trouver(wp, "dsitd_format", slug):
            print(f"  = {nom}")
        else:
            wp.ecrire("POST", "dsitd_format", {"name": nom, "slug": slug}, nom)

    formulaires = {}
    try:
        res = wp.req("GET", "/fluentform/v1/forms", params={"per_page": 100})
        formulaires = {f["title"].split(" (#")[0]: int(f["id"]) for f in res.get("data", [])}
    except SystemExit:
        print("  ! Fluent Forms indisponible : formulaires non insérés")

    def inserer_formulaires(texte_page):
        for nom, fid in formulaires.items():
            texte_page = texte_page.replace("{{FORM:" + nom + "}}", f'<!-- wp:shortcode -->\n[fluentform id="{fid}"]\n<!-- /wp:shortcode -->\n\n')
        return re.sub(r"\{\{FORM:[^}]+\}\}", para("<em>[Formulaire à venir.]</em>"), texte_page)

    media = wp.get("media", slug=PHOTO_DIRECTEUR_SLUG)
    photo = bloc_photo(media[0] if media else None)

    print("\nPages")
    ids = {}
    for slug, titre_page, parent, contenu, ordre in PAGES:
        parent_id = ids.get(parent, 0) if parent else 0
        contenu = inserer_formulaires(contenu.replace("{{PHOTO_DIRECTEUR}}", photo))
        existante = trouver(wp, "pages", slug, parent_id if parent else None)
        donnees = {"title": titre_page, "slug": slug, "status": "publish", "parent": parent_id, "menu_order": ordre}
        if slug in RESTREINTES:
            donnees["meta"] = {"_members_access_role": RESTREINTES[slug]}
        if existante:
            ids[slug] = existante["id"]
            if a.mettre_a_jour and contenu:
                wp.ecrire("POST", f"pages/{existante['id']}", {**donnees, "content": contenu}, f"{titre_page} (mise à jour)")
            else:
                print(f"  = {titre_page}")
        else:
            res = wp.ecrire("POST", "pages", {**donnees, "content": contenu}, titre_page)
            ids[slug] = res.get("id", 0)

    print("\nMenu principal (Apparence → Éditeur → Navigation)")
    menus = wp.get("navigation", search="Menu principal", status="publish,draft", context="edit")
    contenu_menu = "\n".join(
        "<!-- wp:navigation-link " + json.dumps({"label": l, "url": u, "kind": "custom"}, ensure_ascii=False) + " /-->"
        for l, u in MENU_PRINCIPAL)
    if menus:
        print("  = Menu principal")
    else:
        wp.ecrire("POST", "navigation", {"title": "Menu principal", "status": "publish", "content": contenu_menu},
                  "Menu principal (10 liens)")

    print("\nPlateformes")
    for p in PLATEFORMES:
        existante = trouver(wp, "dsitd_plateforme", p["slug"])
        if existante and a.mettre_a_jour:
            wp.ecrire("POST", f"dsitd_plateforme/{existante['id']}", p, f"{p['title']} (mise à jour)")
        elif existante:
            print(f"  = {p['title']}")
        else:
            wp.ecrire("POST", "dsitd_plateforme", {**p, "status": "publish"}, p["title"])

    print("\nRéglages")
    reglages = dict(REGLAGES)
    if ids.get("accueil") and ids.get("actualites"):
        reglages.update({"show_on_front": "page", "page_on_front": ids["accueil"], "page_for_posts": ids["actualites"]})
    cat = trouver(wp, "categories", "vie-de-la-direction")
    if cat:
        reglages["default_category"] = cat["id"]
    wp.ecrire("POST", "settings", reglages, "titre, slogan, fuseau Africa/Abidjan, formats de date, page d'accueil statique, page Actualités, commentaires fermés")

    if not a.garder_exemples:
        print("\nContenus d'exemple")
        for type_, slug in EXEMPLES:
            ex = trouver(wp, type_, slug)
            if ex:
                wp.ecrire("DELETE", f"{type_}/{ex['id']}?force=true", None, f"supprimé : {slug}")
            else:
                print(f"  - absent : {slug}")

    print("\nTerminé." if a.appliquer else "\nSimulation terminée. Relancer avec --appliquer pour écrire.")


if __name__ == "__main__":
    main()
