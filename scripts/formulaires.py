#!/usr/bin/env python3
"""
Formulaires Fluent Forms et espace d'assistance Fluent Support (étape 3).

Rejouable : les formulaires sont retrouvés par leur titre et mis à jour ;
l'espace d'assistance n'est configuré qu'une fois.

    python3 scripts/formulaires.py https://mds-dsi.org            # simulation
    python3 scripts/formulaires.py https://mds-dsi.org --appliquer

Authentification : comme scripts/structure.py (WP_USER / WP_APP_PASSWORD, ou proxy).
"""

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

OBLIGATOIRE = "Ce champ est obligatoire."
CONSENTEMENT = (
    "J’accepte que la DSITD utilise ces informations uniquement pour traiter ma demande. "
    "Elles ne sont ni cédées ni utilisées à d’autres fins, conformément à la réglementation "
    "ivoirienne sur les données personnelles (ARTCI). Voir la page "
    "<a href=\"/donnees-personnelles/\">Données personnelles</a>."
)


def regle(requis):
    return {"required": {"value": requis, "message": OBLIGATOIRE, "global": False}}


def texte(nom, libelle, requis=False, aide="", type_="text", cle=""):
    return {
        "element": "input_text", "attributes": {"type": type_, "name": nom, "value": "", "class": "", "placeholder": ""},
        "settings": {"container_class": "", "label": libelle, "label_placement": "", "admin_field_label": libelle,
                     "help_message": aide, "validation_rules": regle(requis), "conditional_logics": []},
        "editor_options": {"title": "Simple Text", "icon_class": "ff-edit-text", "template": "inputText"},
        "uniqElKey": "el_" + (cle or nom),
    }


def courriel(nom="email", libelle="Adresse e-mail"):
    r = regle(True)
    r["email"] = {"value": True, "message": "Adresse e-mail invalide.", "global": False}
    return {
        "element": "input_email", "attributes": {"type": "email", "name": nom, "value": "", "class": "", "placeholder": ""},
        "settings": {"container_class": "", "label": libelle, "label_placement": "", "admin_field_label": libelle,
                     "help_message": "", "validation_rules": r, "conditional_logics": []},
        "editor_options": {"title": "Email Address", "icon_class": "ff-edit-email", "template": "inputText"},
        "uniqElKey": "el_" + nom,
    }


def liste(nom, libelle, options, requis=True):
    return {
        "element": "select", "attributes": {"name": nom, "value": "", "id": "", "class": ""},
        "settings": {"label": libelle, "admin_field_label": libelle, "help_message": "", "container_class": "",
                     "label_placement": "", "placeholder": "— Choisir —",
                     "advanced_options": [{"label": o, "value": o, "calc_value": ""} for o in options],
                     "calc_value_status": False, "enable_image_input": False, "values_visible": False,
                     "enable_select_2": "no", "validation_rules": regle(requis), "conditional_logics": [],
                     "randomize_options": "no"},
        "editor_options": {"title": "Dropdown", "icon_class": "ff-edit-dropdown", "element": "select", "template": "select"},
        "uniqElKey": "el_" + nom,
    }


def zone(nom, libelle, requis=True, aide=""):
    return {
        "element": "textarea", "attributes": {"name": nom, "value": "", "id": "", "class": "", "placeholder": "", "rows": 5, "cols": 2},
        "settings": {"container_class": "", "label": libelle, "admin_field_label": libelle, "label_placement": "",
                     "help_message": aide, "validation_rules": regle(requis), "conditional_logics": []},
        "editor_options": {"title": "Text Area", "icon_class": "ff-edit-textarea", "template": "inputTextarea"},
        "uniqElKey": "el_" + nom,
    }


def consentement():
    return {
        "element": "gdpr_agreement", "attributes": {"type": "checkbox", "name": "consentement", "value": False, "class": "ff_gdpr_field"},
        "settings": {"label": "Données personnelles", "tnc_html": CONSENTEMENT, "admin_field_label": "Consentement",
                     "has_checkbox": True, "container_class": "", "validation_rules": regle(True),
                     "required_field_message": "", "conditional_logics": []},
        "editor_options": {"title": "GDPR Agreement", "icon_class": "ff-edit-gdpr", "template": "termsCheckbox"},
        "uniqElKey": "el_consentement",
    }


def bouton(texte_bouton):
    return {
        "uniqElKey": "el_envoyer", "element": "button", "attributes": {"type": "submit", "class": ""},
        "settings": {"align": "left", "button_style": "", "container_class": "", "help_message": "",
                     "background_color": "#0F7705", "button_size": "md", "color": "#ffffff",
                     "button_ui": {"type": "default", "text": texte_bouton, "img_url": ""}},
        "editor_options": {"title": "Submit Button"},
    }


FORMULAIRES = {
    "Contact DSITD": {
        "fields": [
            texte("nom", "Nom et prénoms", True),
            courriel(),
            texte("structure", "Structure ou organisme", False, "Direction, fédération, club, entreprise…"),
            liste("objet", "Objet", ["Question générale", "Partenariat", "Demande de formation",
                                     "Presse / communication", "Proposition d’astuce ou de tutoriel", "Autre"]),
            zone("message", "Votre message", True,
                 "Pour une panne ou un problème technique, utilisez plutôt la demande d’assistance."),
            consentement(),
        ],
        "submitButton": bouton("Envoyer le message"),
        "confirmation": "Merci, votre message a bien été envoyé. La DSITD vous répondra dans les meilleurs délais.",
    },
    "Demande de compte": {
        "fields": [
            liste("plateforme", "Plateforme concernée", ["SIGS", "Plateforme JTS", "EMCS-CI", "Autre"]),
            texte("nom", "Nom et prénoms", True),
            texte("fonction", "Fonction", True),
            texte("structure", "Structure", True, "Ex. Direction régionale de …, Fédération ivoirienne de …"),
            courriel("email", "Adresse e-mail professionnelle"),
            texte("telephone", "Téléphone", False, type_="tel"),
            zone("justification", "Pourquoi avez-vous besoin de ce compte ?", True),
            consentement(),
        ],
        "submitButton": bouton("Envoyer la demande"),
        "confirmation": "Votre demande de compte a bien été enregistrée. Le service support de la DSITD reviendra vers vous après vérification.",
    },
}

FORMULAIRES_DEMO = ("Contact Form Demo", "Subscription Form")

CATEGORIES_TICKETS = ["Poste de travail / imprimante", "Messagerie", "Réseau / Internet", "SIGS", "Plateforme JTS",
                      "EMCS-CI", "Autre application", "Demande d'équipement", "Sécurité (incident)"]

MESSAGE_CONNEXION = ("<p>Connectez-vous pour ouvrir une demande d’assistance et suivre vos tickets. "
                     "Vous n’avez pas encore de compte ? Utilisez le <a href=\"/services/#compte\">formulaire de demande de compte</a>.</p> "
                     "[fluent_support_auth]")

PORTAIL = {
    "mailbox": {"name": "Assistance DSITD", "email": "dsi.sportci@gmail.com", "box_type": "web"},
    "slug_page": "assistance",
}

# --------------------------------------------------------------------------


class API:
    def __init__(self, site, appliquer):
        self.site = site.rstrip("/") + "/wp-json/"
        self.appliquer = appliquer
        self.entetes = {"Content-Type": "application/json", "Accept": "application/json"}
        user, pw = os.environ.get("WP_USER"), os.environ.get("WP_APP_PASSWORD")
        if user and pw:
            self.entetes["Authorization"] = "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()

    def req(self, methode, chemin, donnees=None, params=None, tolerer=False):
        url = self.site + chemin + ("?" + urllib.parse.urlencode(params) if params else "")
        corps = json.dumps(donnees).encode() if donnees is not None else None
        r = urllib.request.Request(url, data=corps, method=methode, headers=self.entetes)
        try:
            with urllib.request.urlopen(r, timeout=60) as rep:
                return json.loads(rep.read() or "null")
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if tolerer:
                return {"_erreur": e.code, "_message": msg}
            sys.exit(f"ERREUR {methode} {chemin} : {e.code} {msg}")

    def ecrire(self, methode, chemin, donnees, libelle, params=None):
        if not self.appliquer:
            print(f"  [simulation] {libelle}")
            return {}
        res = self.req(methode, chemin, donnees, params)
        print(f"  ✔ {libelle}")
        return res


def lister_formulaires(api):
    """Liste (titre sans « (#id) », id) de tous les formulaires."""
    res = api.req("GET", "fluentform/v1/forms", params={"per_page": 100})
    data = res.get("data", res) if isinstance(res, dict) else res
    return [(f["title"].split(" (#")[0], int(f["id"])) for f in data]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("site")
    ap.add_argument("--appliquer", action="store_true")
    a = ap.parse_args()
    api = API(a.site, a.appliquer)

    print("Formulaires Fluent Forms")
    tous = lister_formulaires(api)
    for titre, fid in tous:
        if titre in FORMULAIRES_DEMO:
            api.ecrire("DELETE", f"fluentform/v1/forms/{fid}", None, f"supprimé (démo) : {titre} (#{fid})")
    existants = {t: i for t, i in tous if t not in FORMULAIRES_DEMO}

    for titre, f in FORMULAIRES.items():
        fid = existants.get(titre)
        if not fid:
            if a.appliquer:
                fid = api.req("POST", "fluentform/v1/forms", {"title": titre, "predefined": "blank_form", "type": "form"})["formId"]
                print(f"  ✔ créé : {titre} (#{fid})")
            else:
                print(f"  [simulation] création : {titre}")
                continue
        champs = {"fields": [dict(c, index=i) for i, c in enumerate(f["fields"])], "submitButton": f["submitButton"]}
        api.ecrire("POST", f"fluentform/v1/forms/{fid}",
                   {"title": f"{titre} (#{fid})", "status": "published", "formFields": json.dumps(champs, ensure_ascii=False)},
                   f"champs : {titre} ({len(f['fields'])} champs)")
        reglages = api.req("GET", f"fluentform/v1/settings/{fid}/general", tolerer=True)
        conf = (reglages or {}).get("generalSettings") if isinstance(reglages, dict) else None
        if conf:
            conf.setdefault("confirmation", {})
            conf["confirmation"].update({"redirectTo": "samePage", "messageToShow": f"<p>{f['confirmation']}</p>",
                                         "samePageFormBehavior": "hide_form"})
            api.ecrire("POST", f"fluentform/v1/settings/{fid}/general",
                       {"formSettings": json.dumps(conf), "advancedValidationSettings": json.dumps(reglages.get("advancedValidationSettings", {}))},
                       f"message de confirmation : {titre}")

    print("\nEspace d'assistance Fluent Support")
    boites = api.req("GET", "fluent-support/v2/mailboxes").get("mailboxes", [])
    if boites:
        print(f"  = déjà configuré ({boites[0].get('name')})")
    else:
        pages = api.req("GET", "wp/v2/pages", params={"slug": PORTAIL["slug_page"]})
        if not pages:
            print(f"  ! page « {PORTAIL['slug_page']} » absente : lancer d'abord scripts/structure.py")
        else:
            api.ecrire("POST", "fluent-support/v2/settings/setup",
                       {"mailbox": PORTAIL["mailbox"], "global_settings": {"create_portal_page": "no", "portal_page_id": pages[0]["id"]}},
                       f"boîte « {PORTAIL['mailbox']['name']} » + portail sur /services/{PORTAIL['slug_page']}/")

    print("\nCatégories de tickets")
    res = api.req("GET", "fluent-support/v2/products", params={"per_page": 100})
    deja = {p["title"] for p in res.get("products", {}).get("data", [])}
    for t in CATEGORIES_TICKETS:
        if t in deja:
            print(f"  = {t}")
        else:
            api.ecrire("POST", "fluent-support/v2/products", {"title": t}, t)

    print("\nRéglages du portail")
    reg = api.req("GET", "fluent-support/v2/settings", params={"settings_key": "global_business_settings"}).get("settings", {})
    if reg:
        reg.update({"login_message": MESSAGE_CONNEXION, "accepted_file_types": ["images", "documents"], "max_file_size": 5})
        api.ecrire("POST", "fluent-support/v2/settings", {"settings_key": "global_business_settings", "settings": reg},
                   "message de connexion en français, pièces jointes (images, PDF/Docs, 5 Mo)")

    print("\nTerminé." if a.appliquer else "\nSimulation terminée. Relancer avec --appliquer pour écrire.")


if __name__ == "__main__":
    main()
