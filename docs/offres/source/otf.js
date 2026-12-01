// Offre technique et financière CIACEMS — site web de la DSITD
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Header, Footer, AlignmentType, Table, TableRow, TableCell,
  WidthType, BorderStyle, ShadingType, PageNumber, HeadingLevel, LevelFormat, PageBreak, TabStopType,
  TableOfContents, VerticalAlign,
} = require('docx');

const DIR = __dirname;
const OUT = process.argv[2] || path.join(DIR, 'OTF.docx');
const logo = fs.readFileSync(path.join(DIR, 'logo-ciacems.png'));

const FONT = 'Arial';
const NOIR = '000000';
const GRIS = '555555';
const PAGE_W = 11906, MARGE = 1247; // A4, marges ~2,2 cm
const LARG = PAGE_W - 2 * MARGE;

// ---------- aides ----------
const t = (text, o = {}) => new TextRun({ text, font: FONT, ...o });
const p = (children, o = {}) => new Paragraph({ children: typeof children === 'string' ? [t(children)] : children, spacing: { after: 120, line: 288 }, ...o });
const pj = (text, o = {}) => p(text, { alignment: AlignmentType.JUSTIFIED, ...o });
const h1 = (text) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [t(text)] });
const h2 = (text) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [t(text)] });
const puce = (children, niveau = 0) => new Paragraph({ numbering: { reference: 'puces', level: niveau }, children: typeof children === 'string' ? [t(children)] : children, spacing: { after: 60, line: 276 } });
const vide = (n = 1) => Array.from({ length: n }, () => new Paragraph({ children: [t('')] }));
const saut = () => new Paragraph({ children: [new PageBreak()] });

const bord = { style: BorderStyle.SINGLE, size: 4, color: '000000' };
const bords = { top: bord, bottom: bord, left: bord, right: bord };

function cellule(contenu, largeur, o = {}) {
  const paras = (Array.isArray(contenu) ? contenu : [contenu]).map((c) =>
    c instanceof Paragraph ? c : new Paragraph({ alignment: o.align || AlignmentType.LEFT, spacing: { before: 40, after: 40 },
      children: [t(String(c), { bold: !!o.gras, size: o.taille || 20 })] }));
  return new TableCell({ width: { size: largeur, type: WidthType.DXA }, borders: bords, verticalAlign: VerticalAlign.CENTER,
    margins: { top: 60, bottom: 60, left: 100, right: 100 }, columnSpan: o.span,
    shading: o.fond ? { type: ShadingType.CLEAR, color: 'auto', fill: o.fond } : undefined, children: paras });
}

function tableau(entetes, lignes, largeurs, o = {}) {
  const rows = [];
  if (entetes) rows.push(new TableRow({ tableHeader: true, children: entetes.map((e, i) => cellule(e, largeurs[i], { gras: true, fond: 'E7E7E7' })) }));
  lignes.forEach((l) => rows.push(new TableRow({ children: l.map((c, i) => (c && c.__cell) ? c.cell : cellule(c, largeurs[i], { align: (o.alignDroite || []).includes(i) ? AlignmentType.RIGHT : AlignmentType.LEFT })) })));
  return new Table({ width: { size: largeurs.reduce((a, b) => a + b, 0), type: WidthType.DXA }, columnWidths: largeurs, rows });
}

// ---------- en-tête et pied de page ----------
const entete = new Header({
  children: [
    new Table({
      width: { size: LARG, type: WidthType.DXA }, columnWidths: [1500, LARG - 1500],
      borders: { top: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE }, insideVertical: { style: BorderStyle.NONE }, insideHorizontal: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.SINGLE, size: 8, color: NOIR } },
      rows: [new TableRow({ children: [
        new TableCell({ width: { size: 1500, type: WidthType.DXA }, borders: { top: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.SINGLE, size: 8, color: NOIR } }, margins: { bottom: 80 },
          children: [new Paragraph({ children: [new ImageRun({ type: 'png', data: logo, transformation: { width: 76, height: 56 } })] })] }),
        new TableCell({ width: { size: LARG - 1500, type: WidthType.DXA }, verticalAlign: VerticalAlign.CENTER, borders: { top: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.SINGLE, size: 8, color: NOIR } }, margins: { bottom: 80 },
          children: [
            new Paragraph({ alignment: AlignmentType.RIGHT, children: [t('CIACEMS SARL', { bold: true, size: 20 })] }),
            new Paragraph({ alignment: AlignmentType.RIGHT, children: [t('Cabinet d’Ingénierie Avancée et de Conception d’Environnements Multiservices Sécurisés', { size: 15, color: GRIS })] }),
            new Paragraph({ alignment: AlignmentType.RIGHT, children: [t('info@ciacems.net · +225 27 22 30 08 40 · +225 07 97 96 93 94 · ciacems.net', { size: 15, color: GRIS })] }),
          ] }),
      ] })],
    }),
  ],
});

const pied = new Footer({
  children: [
    new Paragraph({ alignment: AlignmentType.CENTER, border: { top: { style: BorderStyle.SINGLE, size: 4, color: NOIR, space: 4 } },
      children: [t('CIACEMS SARL pluripersonnelle au capital de 1 000 000 FCFA · RCCM CI-ABJ-03-2024-M-44362 · CC 2304005 U', { size: 14, color: GRIS })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, children: [t('Siège : Abidjan, Cocody, Angré 8e Tranche, Cité Ève, lot 664, îlot 43 — 09 BP 3815 Abidjan 09, Côte d’Ivoire', { size: 14, color: GRIS })] }),
    new Paragraph({ alignment: AlignmentType.RIGHT, children: [t('OTF CIACEMS / DSITD — page ', { size: 15, color: GRIS }), new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 15, color: GRIS }), t(' / ', { size: 15, color: GRIS }), new TextRun({ children: [PageNumber.TOTAL_PAGES], font: FONT, size: 15, color: GRIS })] }),
  ],
});

// ---------- contenu ----------
const REF = 'OTF/CIACEMS/DSITD/2026-12/001';
const DATE = 'Abidjan, le 1er décembre 2026';

const garde = [
  ...vide(3),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 }, children: [t('OFFRE TECHNIQUE ET FINANCIÈRE', { bold: true, size: 40 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, border: { top: bord, bottom: bord }, spacing: { before: 240, after: 240 },
    children: [t('Conception, développement, hébergement et maintenance annuelle du site web de la Direction des Systèmes d’Information et de la Transformation Digitale (DSITD)', { size: 26 })] }),
  ...vide(2),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [t('Présentée à', { size: 22, color: GRIS })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [t('Monsieur le Directeur des Systèmes d’Information et de la Transformation Digitale', { bold: true, size: 24 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [t('Ministère des Sports — République de Côte d’Ivoire', { size: 22 })] }),
  ...vide(3),
  tableau(null, [
    ['Référence', REF], ['Date', '1er décembre 2026'], ['Site concerné', 'https://mds-dsi.org'],
    ['Montant de l’offre (1re année)', '1 500 000 FCFA'], ['Validité de l’offre', '90 jours à compter de la date ci-dessus'],
  ], [3200, LARG - 3200]),
  ...vide(3),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [t('Présentée par', { size: 22, color: GRIS })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [t('CIACEMS SARL', { bold: true, size: 24 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [t('Cocody Angré 8e Tranche, Cité Ève / CNPS, Immeuble Bleuet I09, 3e étage, porte 10409', { size: 20 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [t('09 BP 3815 Abidjan 09 — info@ciacems.net — +225 27 22 30 08 40', { size: 20 })] }),
  saut(),
];

const lettre = [
  p([t(DATE)], { alignment: AlignmentType.RIGHT }),
  p([t('Réf. : ', { bold: true }), t(REF)]),
  p([t('Objet : ', { bold: true }), t('Soumission d’une offre technique et financière pour la conception, le développement, l’hébergement et la maintenance annuelle du site web de la DSITD')]),
  ...vide(1),
  p([t('À Monsieur le Directeur des Systèmes d’Information et de la Transformation Digitale', { bold: true })]),
  p('Ministère des Sports — Abidjan'),
  ...vide(1),
  p('Monsieur le Directeur,'),
  pj('Nous avons l’honneur de vous soumettre la présente offre technique et financière relative à la conception, au développement, à l’hébergement et à la maintenance annuelle du site web de la Direction des Systèmes d’Information et de la Transformation Digitale (DSITD) du Ministère des Sports, accessible à l’adresse https://mds-dsi.org.'),
  pj('Notre proposition s’appuie sur le cahier de mise en œuvre WordPress établi par la DSITD et sur les maquettes validées. Elle couvre l’ensemble du cycle : conception du thème graphique conforme à la charte du programme gouv.ci, intégration des rubriques, mise en place des outils de formulaires et d’assistance, sécurisation, mise en production, formation des administrateurs, puis hébergement et maintenance sur une période de douze (12) mois.'),
  pj('Le montant global de notre offre pour la première année s’élève à un million cinq cent mille (1 500 000) francs CFA, dont cinq cent mille (500 000) francs CFA au titre de la maintenance annuelle incluant l’hébergement. Le détail figure dans l’offre financière jointe.'),
  pj('Nous restons à votre disposition pour toute précision et vous prions d’agréer, Monsieur le Directeur, l’expression de notre haute considération.'),
  ...vide(2),
  p([t('Pour CIACEMS SARL', { bold: true })], { alignment: AlignmentType.RIGHT }),
  p('Le Gérant', { alignment: AlignmentType.RIGHT }),
  ...vide(3),
  p([t('(Signature et cachet)', { color: GRIS, size: 18 })], { alignment: AlignmentType.RIGHT }),
  saut(),
];

const PAGES = fs.existsSync(path.join(DIR, 'pages.json')) ? JSON.parse(fs.readFileSync(path.join(DIR, 'pages.json'), 'utf8')) : {};
const ENTREES = [
  ['1. Présentation de CIACEMS', 0], ['2. Compréhension du besoin', 0], ['3. Offre technique', 0],
  ['3.1 Solution proposée', 1], ['3.2 Démarche et planning', 1], ['3.3 Livrables', 1], ['3.4 Hébergement', 1], ['3.5 Maintenance annuelle', 1],
  ['4. Offre financière', 0], ['4.1 Modalités de paiement', 1], ['4.2 Conditions', 1],
];
const sommaire = [
  new Paragraph({ children: [t('SOMMAIRE', { bold: true, size: 26 })], spacing: { after: 240 } }),
  ...ENTREES.map(([titre, niv]) => new Paragraph({
    tabStops: [{ type: TabStopType.RIGHT, position: LARG, leader: 'dot' }], indent: { left: niv ? 567 : 0 }, spacing: { after: niv ? 60 : 120, before: niv ? 0 : 120 },
    children: [t(titre, { bold: !niv }), t('\t' + (PAGES[titre] || ''), { bold: !niv })] })),
  saut(),
];

const presentation = [
  h1('1. Présentation de CIACEMS'),
  pj('CIACEMS (Cabinet d’Ingénierie Avancée et de Conception d’Environnements Multiservices Sécurisés) est une société de droit ivoirien spécialisée dans l’ingénierie des systèmes d’information, la conception de solutions numériques et la sécurisation des environnements informatiques.'),
  tableau(null, [
    ['Raison sociale', 'CIACEMS — Cabinet d’Ingénierie Avancée et de Conception d’Environnements Multiservices Sécurisés'],
    ['Forme juridique', 'SARL pluripersonnelle'], ['Capital social', '1 000 000 FCFA'],
    ['RCCM', 'CI-ABJ-03-2024-M-44362'], ['Compte contribuable', '2304005 U'],
    ['Siège social', 'Abidjan, Cocody, Angré 8e Tranche, Cité Ève, lot 664, îlot 43 — 09 BP 3815 Abidjan 09'],
    ['Bureaux', 'Cocody Angré 8e Tranche, Cité Ève / CNPS, Immeuble Bleuet I09, 3e étage, porte 10409'],
    ['Téléphone', '+225 27 22 30 08 40 · +225 07 97 96 93 94 (WhatsApp)'],
    ['E-mail', 'info@ciacems.net · itciacems@gmail.com (secours)'], ['Site web', 'https://ciacems.net'],
  ], [3000, LARG - 3000]),
  ...vide(1),
];

const besoin = [
  h1('2. Compréhension du besoin'),
  pj('Instituée par l’article 9 du décret n°2026-515 portant organisation du Ministère des Sports, la DSITD souhaite disposer d’un site web qui soit la porte d’entrée numérique des structures du ministère. Le site actuel, une application JavaScript peu visible des moteurs de recherche, ne répond plus à ce besoin.'),
  p([t('Les objectifs retenus dans le cahier de mise en œuvre sont les suivants :')]),
  puce('donner accès aux plateformes, à l’assistance, aux guides et aux documents de référence ;'),
  puce('rendre visibles les dix missions de la DSITD sous forme de services concrets ;'),
  puce('fidéliser une audience par des contenus utiles publiés chaque semaine (astuces, alertes cyber, tutoriels, actualités) ;'),
  puce('permettre une mise à jour simple par les pôles Communication, RSSI et Webmaster.'),
  pj('Les publics visés sont, par ordre de priorité : les agents des directions centrales, les directions régionales et départementales, les fédérations, ligues et clubs, les partenaires techniques et prestataires, puis le grand public et les médias.'),
];

const technique = [
  h1('3. Offre technique'),
  h2('3.1 Solution proposée'),
  pj('Le site est réalisé avec WordPress, système de gestion de contenu libre et largement répandu, qui produit des pages indexables par les moteurs de recherche et permet aux équipes de la DSITD de modifier les contenus sans compétence technique.'),
  tableau(['Composant', 'Description'], [
    ['Thème graphique', 'Thème en blocs développé sur mesure, conforme à la charte du programme gouv.ci (police Inter, vert #0F7705, orange de titrage, bandeau d’alerte rouge, pied de page noir), armoiries et logo DSITD.'],
    ['Rubriques', 'Accueil, La DSITD (mot du Directeur, missions, organigramme), Plateformes (SIGS, JTS, EMCS-CI), Services & assistance, Cybersécurité, Astuces & tutos, Transformation digitale, Bibliothèque, Actualités et agenda, Contact, Espace agents.'],
    ['Contenus dynamiques', 'Bandeau « Flash DSITD » alimenté par les alertes cyber, carrousel et actualités, astuce de la semaine, fiches plateformes, bibliothèque de documents PDF, agenda des formations.'],
    ['Formulaires et assistance', 'Formulaire de contact et de demande de compte (Fluent Forms), espace d’assistance avec suivi des tickets (Fluent Support), consentement conforme à la réglementation ARTCI.'],
    ['Espace agents', 'Pages réservées aux agents du ministère, rôle « Agent du ministère », connexion dédiée.'],
    ['Sécurité', 'Pare-feu applicatif et limitation des tentatives de connexion (Wordfence), page de connexion masquée, XML-RPC désactivé, HTTPS, double authentification disponible.'],
    ['Référencement', 'Plan du site XML et métadonnées (Yoast SEO), adresses courtes et lisibles.'],
    ['Autonomie', 'Accueil, menu, coordonnées et pages modifiables depuis le tableau de bord ; guide administrateur illustré.'],
  ], [2600, LARG - 2600]),
  h2('3.2 Démarche et planning'),
  pj('La réalisation suit le planning indicatif du cahier de mise en œuvre, sur six semaines.'),
  tableau(['Période', 'Étapes', 'Livrables'], [
    ['Semaine 1', 'Validation de la maquette et de l’arborescence ; préparation du serveur', 'Arborescence validée, serveur prêt'],
    ['Semaines 2–3', 'Installation de WordPress, thème, extensions, rôles ; intégration de la page d’accueil', 'Accueil conforme à la maquette'],
    ['Semaines 3–4', 'Gabarits des rubriques, reprise des contenus existants (fiche SIGS, manuels, liens)', 'Rubriques en ligne'],
    ['Semaines 4–5', 'Formulaires, assistance, Espace agents ; formation des rédacteurs', 'Outils opérationnels, guide administrateur'],
    ['Semaine 6', 'Tests (sécurité, mobile, vitesse), validation par le Directeur, mise en production', 'Site en production, procès-verbal de réception'],
  ], [1700, 4600, LARG - 6300]),
  h2('3.3 Livrables'),
  puce('Site web en production sur https://mds-dsi.org, en HTTPS.'),
  puce('Code source du thème versionné dans un dépôt Git, avec les scripts de mise en place de la structure et des formulaires.'),
  puce('Guide administrateur illustré (PDF) et séance de formation des administrateurs et rédacteurs (une demi-journée).'),
  puce('Accès administrateur remis à la DSITD ; documentation de l’hébergement et du déploiement.'),
  h2('3.4 Hébergement'),
  puce('Serveur privé virtuel (VPS) administré, avec déploiement automatisé (Docker / Dokploy) à partir du dépôt Git.'),
  puce('Certificat HTTPS Let’s Encrypt renouvelé automatiquement.'),
  puce('Base de données et fichiers sauvegardés ; restauration testée au moins une fois par trimestre.'),
  puce('Surveillance de la disponibilité et application des correctifs de sécurité du serveur.'),
  h2('3.5 Maintenance annuelle'),
  pj('La maintenance couvre une période de douze (12) mois à compter de la mise en production. Elle comprend :'),
  puce('les mises à jour de WordPress, du thème et des extensions, d’abord vérifiées sur un environnement de test ;'),
  puce('la maintenance corrective : correction des anomalies du site et du thème ;'),
  puce('la maintenance évolutive mineure : ajustements de mise en page, nouvelle rubrique simple, nouveau formulaire ;'),
  puce('la sécurité : surveillance du pare-feu, analyse anti-malware, traitement des incidents ;'),
  puce('les sauvegardes et leur vérification ;'),
  puce('l’assistance aux administrateurs du site par téléphone, e-mail ou WhatsApp, aux heures ouvrées.'),
  tableau(['Niveau de l’incident', 'Prise en charge', 'Exemple'], [
    ['Bloquant', 'Sous 4 heures ouvrées', 'Site inaccessible, piratage'],
    ['Majeur', 'Sous 1 jour ouvré', 'Formulaire ou rubrique hors service'],
    ['Mineur ou demande d’évolution', 'Sous 3 jours ouvrés', 'Correction d’affichage, ajustement'],
  ], [3000, 2600, LARG - 5600]),
  ...vide(1),
  p([t('Ne sont pas compris : ', { bold: true }), t('la rédaction et la production des contenus éditoriaux, les licences d’extensions payantes, le service d’envoi d’e-mails institutionnel (SMTP), le renouvellement du nom de domaine et les évolutions majeures (nouvelle application, refonte), qui feront l’objet d’un devis séparé.')], { alignment: AlignmentType.JUSTIFIED }),
];

const LF = [900, 5100, 1300, LARG - 7300];
const financiere = [
  h1('4. Offre financière'),
  pj('Les prix ci-dessous sont forfaitaires et exprimés en francs CFA.'),
  tableau(['N°', 'Désignation', 'Quantité', 'Montant (FCFA)'], [
    ['1', 'Conception et développement du site web : thème sur mesure conforme à la charte gouv.ci, intégration des rubriques, formulaires et espace d’assistance, Espace agents, sécurisation, mise en production, formation et guide administrateur', '1 forfait', '1 000 000'],
    ['2', 'Maintenance annuelle incluant l’hébergement (12 mois) : serveur, HTTPS, sauvegardes, mises à jour, maintenance corrective et évolutive mineure, assistance', '1 an', '500 000'],
    [{ __cell: true, cell: cellule('TOTAL PREMIÈRE ANNÉE', LF[0] + LF[1] + LF[2], { gras: true, span: 3, fond: 'E7E7E7' }) }, { __cell: true, cell: cellule('1 500 000', LF[3], { gras: true, align: AlignmentType.RIGHT, fond: 'E7E7E7' }) }],
  ].map((l) => l.length === 2 ? l : l), LF, { alignDroite: [3] }),
  ...vide(1),
  pj('Arrêtée la présente offre à la somme de un million cinq cent mille (1 500 000) francs CFA pour la première année.'),
  pj('À partir de la deuxième année, la maintenance annuelle incluant l’hébergement est reconduite au tarif de cinq cent mille (500 000) francs CFA par an, sauf dénonciation par l’une des parties deux (2) mois avant l’échéance.'),
  h2('4.1 Modalités de paiement'),
  puce('Développement : 60 % à la commande, 40 % à la réception du site (procès-verbal de réception).'),
  puce('Maintenance et hébergement : payables annuellement, en début de période.'),
  puce('Paiement par virement bancaire ou chèque à l’ordre de CIACEMS SARL.'),
  h2('4.2 Conditions'),
  puce('Validité de l’offre : 90 jours à compter du 1er décembre 2026.'),
  puce('Délai de réalisation : six (6) semaines à compter de la commande et de la mise à disposition des contenus par la DSITD.'),
  puce('Propriété : le site, ses contenus et le nom de domaine restent la propriété du Ministère des Sports ; le code du thème développé lui est cédé à la réception.'),
  ...vide(1),
  p(DATE, { alignment: AlignmentType.RIGHT, keepNext: true }),
  p([t('Pour CIACEMS SARL', { bold: true })], { alignment: AlignmentType.RIGHT, keepNext: true }),
  p('Le Gérant', { alignment: AlignmentType.RIGHT, keepNext: true }),
  p([t('(Signature et cachet)', { color: GRIS, size: 18 })], { alignment: AlignmentType.RIGHT, spacing: { before: 720 } }),
];

const doc = new Document({
  creator: 'CIACEMS SARL',
  title: 'Offre technique et financière — Site web de la DSITD',
  description: REF,
  styles: {
    default: { document: { run: { font: FONT, size: 22, color: NOIR } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { font: FONT, size: 28, bold: true, color: NOIR }, paragraph: { spacing: { before: 360, after: 160 }, keepNext: true, outlineLevel: 0, border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: NOIR, space: 2 } } } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { font: FONT, size: 24, bold: true, color: NOIR }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [{ reference: 'puces', levels: [
    { level: 0, format: LevelFormat.BULLET, text: '–', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 567, hanging: 283 } } } },
    { level: 1, format: LevelFormat.BULLET, text: '·', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 1134, hanging: 283 } } } },
  ] }] },
  features: { updateFields: true },
  sections: [{
    properties: { page: { size: { width: PAGE_W, height: 16838 }, margin: { top: 1900, bottom: 1500, left: MARGE, right: MARGE, header: 500, footer: 450 } } },
    headers: { default: entete }, footers: { default: pied },
    children: [...garde, ...lettre, ...sommaire, ...presentation, ...besoin, saut(), ...technique, ...financiere],
  }],
});

Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(OUT, buf); console.log('écrit', OUT); });
