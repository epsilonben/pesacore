export const PROBLEMS = [
  {
    problem: 'Suivi difficile des opérations de pesée',
    answer: 'Historisez chaque pesée et rattachez-la aux lots et opérations concernées.',
  },
  {
    problem: 'Informations dispersées entre plusieurs supports',
    answer: 'Centralisez lots, stocks, mouvements et documents dans une plateforme unique.',
  },
  {
    problem: 'Manque de visibilité sur l’évolution des lots',
    answer: 'Suivez le parcours de chaque lot, de sa création jusqu’à sa sortie.',
  },
  {
    problem: 'Stocks disponibles peu lisibles par magasin',
    answer: 'Visualisez les quantités disponibles par lot, produit et magasin.',
  },
  {
    problem: 'Transferts et mouvements complexes à suivre',
    answer: 'Enregistrez et consultez les mouvements entre vos sites et magasins.',
  },
  {
    problem: 'Documents peu centralisés',
    answer: 'Associez justificatifs et pièces aux lots et aux opérations.',
  },
  {
    problem: 'Ventes et exportations difficiles à piloter',
    answer: 'Constituez des dossiers à partir de plusieurs lots et suivez leur traçabilité.',
  },
] as const

export const DOMAINS = [
  {
    slug: 'pesees',
    title: 'Gestion des pesées',
    description: 'Capturez et historisez vos opérations de pesée, y compris tare et brut.',
  },
  {
    slug: 'lots',
    title: 'Gestion des lots',
    description: 'Identifiez chaque lot et conservez les informations de son parcours.',
  },
  {
    slug: 'tracabilite',
    title: 'Traçabilité opérationnelle',
    description: 'Suivez les étapes métier via des parcours configurables multi-étapes.',
  },
  {
    slug: 'stocks',
    title: 'Stocks et magasins',
    description: 'Pilotez les quantités disponibles par magasin et par produit.',
  },
  {
    slug: 'transferts',
    title: 'Transferts et mouvements',
    description: 'Suivez les affectations et déplacements entre vos sites.',
  },
  {
    slug: 'ventes',
    title: 'Ventes et exportations',
    description: 'Préparez vos dossiers commerciaux et conservez la traçabilité des sorties.',
  },
  {
    slug: 'documents',
    title: 'Gestion documentaire',
    description: 'Retrouvez les documents associés aux lots et aux opérations.',
  },
  {
    slug: 'pilotage',
    title: 'Pilotage et tableaux de bord',
    description: 'Disposez d’une vision consolidée de vos activités opérationnelles.',
  },
] as const

export const PROCESS_STEPS = [
  'Création et identification des lots',
  'Pesée et suivi des différentes étapes',
  'Validation des opérations',
  'Mise en magasin et gestion des stocks',
  'Transfert et affectation des produits',
  'Vente ou préparation d’une exportation',
  'Confirmation et traçabilité des sorties',
] as const

export const FEATURES_ZOOM = [
  {
    title: 'Gestion des pesées',
    body: 'Suivez vos opérations de pesée, conservez leur historique et rattachez-les aux lots concernés.',
  },
  {
    title: 'Gestion des lots',
    body: 'Identifiez chaque lot et retrouvez les informations associées à son parcours opérationnel.',
  },
  {
    title: 'Gestion des stocks',
    body: 'Visualisez les quantités disponibles par lot, produit et magasin.',
  },
  {
    title: 'Transferts',
    body: 'Suivez les mouvements de produits entre vos différents magasins et sites.',
  },
  {
    title: 'Ventes et exportations',
    body: 'Constituez vos dossiers à partir de plusieurs lots, suivez les opérations et centralisez les justificatifs.',
  },
  {
    title: 'Gestion documentaire',
    body: 'Retrouvez les documents associés aux lots et aux opérations.',
  },
  {
    title: 'Pilotage',
    body: 'Disposez d’une vision consolidée de vos activités grâce aux indicateurs disponibles.',
  },
] as const

export const ORG_CAPABILITIES = [
  'Organisation par entreprise',
  'Gestion multi-sites',
  'Gestion des magasins',
  'Configuration des parcours opérationnels',
  'Gestion des utilisateurs et des permissions',
  'Adaptation des processus aux besoins de l’organisation',
] as const

export const SECTORS = [
  {
    title: 'Filière agricole',
    body: 'Structurer la collecte, la pesée et le suivi des lots issus de la production agricole.',
  },
  {
    title: 'Collecte et commercialisation',
    body: 'Centraliser les opérations de réception, stockage et préparation à la vente.',
  },
  {
    title: 'Cacao & anacarde',
    body: 'Suivre les lots, les stocks et les mouvements dans des filières à forte exigence de traçabilité.',
  },
  {
    title: 'Négoce de matières premières',
    body: 'Piloter les stocks, les transferts et les dossiers de vente ou d’exportation.',
  },
  {
    title: 'Entrepôts et magasins',
    body: 'Gérer les quantités disponibles et les mouvements entre sites de stockage.',
  },
] as const

export const BENEFITS = [
  'Centralisation des informations',
  'Traçabilité des lots',
  'Historique des opérations',
  'Meilleure visibilité sur les stocks',
  'Suivi des opérations',
  'Centralisation documentaire',
  'Pilotage des activités',
  'Structuration des processus métier',
] as const

export const FAQ_ITEMS = [
  {
    q: 'Qu’est-ce que PESACORE ?',
    a: 'PESACORE est une plateforme professionnelle de gestion et de traçabilité des opérations de pesée, des lots, des stocks, des mouvements et des opérations de vente et d’exportation.',
  },
  {
    q: 'À quels types d’entreprises s’adresse la plateforme ?',
    a: 'Elle s’adresse aux organisations qui réalisent des opérations de pesée, de stockage, de transfert, de commercialisation ou d’exportation de produits, notamment dans les filières agricoles et le négoce.',
  },
  {
    q: 'Peut-on gérer plusieurs sites ?',
    a: 'Oui. PESACORE prend en charge une organisation multi-sites avec une gestion des magasins et des mouvements entre eux.',
  },
  {
    q: 'Peut-on configurer ses propres parcours de pesée ?',
    a: 'Oui. Vous pouvez définir des parcours opérationnels multi-étapes adaptés à vos processus.',
  },
  {
    q: 'Peut-on suivre plusieurs lots dans un même dossier d’exportation ?',
    a: 'Oui. Les dossiers de vente ou d’exportation peuvent être constitués à partir de plusieurs lots.',
  },
  {
    q: 'Peut-on gérer plusieurs magasins ?',
    a: 'Oui. Les stocks sont suivis par magasin, avec une vision des quantités disponibles.',
  },
  {
    q: 'Comment demander un accès ?',
    a: 'Soumettez une demande via le formulaire « Demander un accès ». Notre équipe étudie votre besoin et vous recontacte. Aucun compte n’est créé automatiquement.',
  },
  {
    q: 'Comment se déroule la mise en service ?',
    a: 'Après étude de votre demande, l’équipe vous accompagne pour configurer l’organisation, les sites, les utilisateurs et les parcours adaptés à votre activité.',
  },
  {
    q: 'Peut-on adapter la plateforme aux processus de notre organisation ?',
    a: 'Oui. PESACORE s’adapte via la configuration des parcours, des sites, des magasins et des permissions utilisateurs.',
  },
] as const

export const REQUEST_TYPES = [
  { value: 'PRESENTATION', label: 'Demander une présentation' },
  { value: 'ACCESS', label: 'Demander un accès à la plateforme' },
  { value: 'DIGITALIZATION', label: 'Étudier un projet de digitalisation' },
  { value: 'COMMERCIAL', label: 'Obtenir des informations commerciales' },
  { value: 'CONTACT', label: 'Contact' },
] as const

export const ACTIVITY_OPTIONS = [
  { value: 'WEIGHING', label: 'Pesée' },
  { value: 'LOTS', label: 'Gestion des lots' },
  { value: 'STOCKS', label: 'Gestion des stocks' },
  { value: 'TRANSFERS', label: 'Transferts' },
  { value: 'SALES', label: 'Vente' },
  { value: 'EXPORT', label: 'Exportation' },
  { value: 'OTHER', label: 'Autre' },
] as const
