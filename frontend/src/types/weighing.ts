export interface Pesée {
  id: string;
  reference: string;
  sequence_generale?: number | null;
  sequence_annuelle?: number | null;
  sequence_mensuelle?: number | null;
  sequence_journaliere?: number | null;
  poids_brut: number | string; // Peut être string depuis l'API
  poids_tare?: number | string;
  poids_net?: number | string;
  statut: 'EN_COURS' | 'EN_ATTENTE_TARE' | 'BRUT_ENREGISTRE' | 'TARE_ENREGISTREE' | 'COMPLETEE' | 'ANNULEE' | 'REFOULEE' | 'ACHEVEE';
  observations?: string;
  observations_finales?: string;
  created_at: string;
  updated_at: string;
  date_heure?: string;
  statut_display?: string;
  type_pesee?: string;
  type_pesee_display?: string;
  processus?: 'standard' | 'inverted';
  processus_display?: string;
  provenance?: string;
  connaissement?: string;
  destination?: string;
  magasin?: number;
  numero_lot?: string;
  numero_transfert?: string;
  sticker?: string;
  campagne?: number | null;
  campagne_code?: string | null;
  campagne_nom?: string | null;
  
  // Champs d'horaires
  heure_entree?: string;
  heure_sortie?: string;
  date_heure_premiere_pesee?: string;
  date_heure_deuxieme_pesee?: string;
  duree_totale?: string;
  
  // Champs pour l'analyse qualité
  nb_sacs_declares?: number;
  poids_declares?: number;
  nb_sacs_sains?: number;
  nb_sacs_recond?: number;
  nb_sacs_humides?: number;
  nb_sacs_dechires?: number;
  nb_sacs_rejetes?: number;
  nb_sacs_acceptes?: number;
  poids_acceptes?: number;
  
  // Relations (IDs)
  camion?: string;
  chauffeur?: string;
  produit?: string;
  fournisseur?: string;
  agent?: string;
  pont_bascule?: string;
  remorque?: string;
  transporteur?: string;
  client?: string;
  exportateur?: string;
  convoyeur?: string;
  conditionnement?: string;
  fiche?: string;
  
  // Agents
  agent_premiere_pesee?: string;
  agent_analyse_qualite?: string;
  agent_deuxieme_pesee?: string;
  
  // Champs de compatibilité (noms simples)
  camion_immatriculation?: string;
  chauffeur_nom?: string;
  produit_nom?: string;
  fournisseur_nom?: string;
  agent_nom?: string;
  pont_bascule_numéro?: string;
  remorque_numero?: string;
  transporteur_nom?: string;
  client_nom?: string;
  exportateur_nom?: string;
  convoyeur_nom?: string;
  magasin_nom?: string;
  conditionnement_nom?: string;
  
  // Noms des agents
  agent_premiere_pesee_nom?: string;
  agent_analyse_qualite_nom?: string;
  agent_deuxieme_pesee_nom?: string;
  
  // Objets complets des relations
  camion_info?: Camion;
  chauffeur_info?: Chauffeur;
  produit_info?: Produit;
  fournisseur_info?: Fournisseur;
  client_info?: Client;
  exportateur_info?: Exportateur;
  transporteur_info?: Transporteur;
  remorque_info?: Remorque;
  convoyeur_info?: Convoyeur;
  magasin_info?: Magasin;
  conditionnement_info?: Conditionnement;
  fiche_info?: Fiche;
  
  // Relation avec l'analyse qualité
  analyse_qualite?: AnalyseQualite;
  
  targetStep?: number; // Étape cible pour la continuation
}

export interface WeighingFormData {
  typePesee: 'reception' | 'expedition' | 'transfert';
  produit: string;
  conditionnement: string;
  vehicule: string;
  remorque: string;
  transporteur: string;
  chauffeur: string;
  convoyeur?: string;
  provenance: string;
  connaissement: string;
  destination: string;
  magasin: string;
  numeroLot: string;
  lotId?: string;
  client: string;
  fournisseur: string;
  exportateur: string;
  numeroTransfert: string;
  sticker: string;
  poidsBrut: number;
  poidsTare: number;
  
  // Champs pour l'analyse qualité
  nbSacsDeclares: number;
  poidsDeclares: number;
  nbSacsSains: number;
  nbSacsRecond: number;
  nbSacsHumides: number;
  nbSacsDechires: number;
  nbSacsRejetes: number;
  nbSacsAcceptes: number;
  poidsAcceptes: number;
  
  // Champs d'horaires
  heureEntree?: string;
  heureSortie?: string;
  dureeTotale?: string;
  
  // Observations
  observations: string;
  observationsFinales?: string;
  
  // Agents
  agentPremierePesee?: string;
  agentAnalyseQualite?: string;
  agentDeuxiemePesee?: string;
  
  // Relations supplémentaires
  pontBascule?: string;
  fiche?: string;
}

// Types pour WeighingForm
export interface Camion {
  id: number;
  immatriculation: string;
  type_vehicule?: string;
  marque?: string;
  modele?: string;
  capacite?: number;
  proprietaire?: string;
  tare_theorique?: number;
  derniere_pesee?: string;
  nombre_passages?: number;
  poids_tare_moyen?: number;
  remorques_associees?: Remorque[] | null;
  created_at?: string;
  updated_at?: string;
}

export interface Chauffeur {
  id: number;
  nom: string;
  prenom: string;
  permis?: string;
  telephone?: string;
  email?: string;
  nombre_livraisons?: number;
  camions?: number[]; // IDs des camions associés
  camions_info?: {
    id: number;
    immatriculation: string;
    marque?: string;
    modele?: string;
  }[]; // Informations détaillées des camions
  camions_count?: number; // Nombre de camions (pour la liste)
  created_at?: string;
  updated_at?: string;
}

export interface Conditionnement {
  id: number;
  nom: string;
  type?: string;
  type_display?: string;
  capacite?: number;
  unite?: string;
  unite_display: string;
  dimensions?: string;
  poids_tare?: number;
  statut?: string;
  statut_display?: string;
  volume_calcule?: number;
  created_at?: string;
  updated_at?: string;
}

export interface Produit {
  id: number;
  code: string;
  nom: string;
  type?: string;
  type_display?: string;
  unite?: string;
  qualite_requise?: boolean; // Contrôle si l'analyse qualité est requise
  description?: string;
  categorie?: string;
  prix_unitaire?: number | string;
  poids_moyen?: number | string;
  conditionnement?: number | null;
  conditionnement_info?: Conditionnement;
  statut?: string;
  statut_display?: string;
  created_at?: string;
  updated_at?: string;
}

export interface Fournisseur {
  id: number;
  code_supplier: string;
  nom: string;
  adresse?: string;
  contact?: string;
  email?: string;
  cooperative?: string;
  certifications?: string[];
  created_at: string;
  updated_at: string;
}

export interface FournisseurCreate {
  code_supplier: string;
  nom: string;
  adresse?: string;
  contact?: string;
  email?: string;
  cooperative?: string;
  certifications?: string[];
}

export interface PontBascule {
  id: number;
  numero: string;
  statut_display: string;
}

export interface PeséeCreate {
  reference?: string;
  type_pesee?: string;
  poids_brut: number;
  observations?: string;
  observations_finales?: string;
  camion?: number;
  vehicule?: number; // Alias pour camion
  chauffeur?: number;
  convoyeur?: number;
  produit: number;
  fournisseur?: number;
  pont_bascule?: number;
  remorque?: number;
  transporteur?: number;
  client?: number;
  exportateur?: number;
  provenance?: string;
  connaissement?: string;
  destination?: string;
  magasin?: number; // ID du magasin
  numero_lot?: string;
  numero_transfert?: string;
  sticker?: string;
  statut?: string;
  fiche?: number;
  
  // Champs pour les agents
  agent_premiere_pesee?: number;
  agent_analyse_qualite?: number;
  agent_deuxieme_pesee?: number;
  
  // Champs pour l'analyse qualité
  nb_sacs_declares?: number;
  nb_sacs_sains?: number;
  nb_sacs_recond?: number;
  nb_sacs_humides?: number;
  nb_sacs_dechires?: number;
  nb_sacs_rejetes?: number;
  nb_sacs_acceptes?: number;
  poids_declares?: number;
  poids_acceptes?: number;
  
  // Champs d'horaires
  heure_entree?: string;
  heure_sortie?: string;
  date_heure_premiere_pesee?: string;
  date_heure_deuxieme_pesee?: string;
  duree_totale?: string;
}

// Nouveaux types pour les modèles ajoutés
export interface Remorque {
  id: number;
  immatriculation?: string;
  marque?: string;
  modele?: string;
  capacite?: number;
  proprietaire?: string;
  longueur?: number;
  largeur?: number;
  hauteur?: number;
  tare_theorique?: number;
  volume?: number;
  statut: string;
  notes?: string;
  camion_associe?: number | null;
  camion_associe_info?: {
    id: number;
    immatriculation: string;
    marque: string;
    modele: string;
  } | null;
  created_at: string;
  updated_at: string;
}

export interface Client {
  id: number;
  code_client: string;
  nom: string;
  type?: string;
  type_display?: string;
  adresse?: string;
  telephone?: string;
  email?: string;
  secteur?: string;
  secteur_display?: string;
  statut: string;
  statut_display?: string;
  created_at?: string;
  updated_at?: string;
}

export interface ClientCreate {
  code_client: string;
  nom: string;
  type: string;
  adresse?: string;
  telephone?: string;
  email?: string;
  secteur?: string;
  statut?: string;
}

export interface Exportateur {
  id: number;
  nom: string;
  type?: string;
  type_display?: string;
  adresse?: string;
  telephone?: string;
  email?: string;
  pays?: string;
  zone?: string;
  zone_display?: string;
  statut: string;
  statut_display?: string;
  created_at: string;
  updated_at: string;
}

export interface Transporteur {
  id: number;
  nom: string;
  adresse?: string;
  telephone?: string;
  email?: string;
  zone? : string;
  statut? : string;
  statut_display? : string;
  created_at?: string;
  updated_at?: string;
}

export interface TransporteurCreate {
  nom: string;
  adresse?: string;
  telephone?: string;
  email?: string;
  zone?: string;
  statut?: string;
}

export interface Convoyeur {
  id: number;
  nom: string;
  prenom: string;
  nom_complet?: string;
  nom_complet_display?: string;
  numero_identification: string;
  type_identification: string;
  type_identification_display?: string;
  telephone: string;
  telephone_secondaire?: string;
  email?: string;
  adresse?: string;
  ville?: string;
  entreprise?: string;
  fonction?: string;
  numero_badge?: string;
  statut: string;
  statut_display?: string;
  est_autorise: boolean;
  est_disponible?: boolean;
  camion_attache?: number;
  camion_attache_info?: {
    id: number;
    immatriculation: string;
    marque: string;
    modele: string;
  };
  niveau_acces?: string;
  niveau_acces_display?: string;
  zones_autorisees?: string[];
  certifications?: string[];
  formations?: string[];
  date_derniere_formation?: string;
  nombre_accompagnements?: number;
  date_dernier_accompagnement?: string;
  notes?: string;
  observations_securite?: string;
  created_at: string;
  updated_at: string;
}

export interface Magasin {
  id: number;
  nom: string;
  code: string;
  type_magasin: string;
  type_magasin_display?: string;
  adresse: string;
  ville: string;
  region: string;
  pays: string;
  code_postal?: string;
  adresse_complete?: string;
  latitude?: number;
  longitude?: number;
  coordonnees_gps?: string;
  capacite_maximale?: number;
  surface?: number;
  hauteur?: number;
  equipements?: string[];
  installations?: string[];
  responsable_nom?: string;
  responsable_telephone?: string;
  responsable_email?: string;
  statut: string;
  statut_display?: string;
  est_operational: boolean;
  horaires_ouverture?: string;
  site?: number;
  site_nom?: string;
  produits_acceptes?: number[];
  produits_acceptes_noms?: string[];
  notes?: string;
  created_at: string;
  updated_at: string;
}

export interface Fiche {
  id: number;
  numero: string;
  type_fichier: string;
  taille_fichier: number;
  description?: string;
  fichier: string;
  created_at: string;
  updated_at: string;
}

// Types manquants pour le service
export interface Ticket {
  id: number;
  reference: string;
  contenu: string;
  created_at: string;
}

export interface CamionCreate {
  immatriculation: string;
  type_vehicule?: string;
  marque?: string;
  modele?: string;
  capacite?: number;
  proprietaire?: string;
  nombre_passages?: number;
  tare_theorique?: number;
  // La relation remorque a été déplacée vers le modèle Remorque
}

export interface ChauffeurCreate {
  nom: string;
  prenom: string;
  permis?: string;
  telephone?: string;
  email?: string;
  camions?: number[]; // IDs des camions à associer
}

export interface ProduitCreate {
  code?: string;
  nom: string;
  type?: string;
  unite?: string;
  qualite_requise?: boolean; // Contrôle si l'analyse qualité est requise
  description?: string;
  categorie?: string;
  prix_unitaire?: number;
  poids_moyen?: number;
  conditionnement?: number | null;
  statut?: string;
}


export interface RemorqueCreate {
  immatriculation?: string;
  marque?: string;
  modele?: string;
  capacite?: number;
  proprietaire?: string;
  longueur?: number;
  largeur?: number;
  hauteur?: number;
  tare_theorique?: number;
  statut?: string;
  notes?: string;
  camion_associe?: number | null;
}

export interface ChauffeurCreate {
  nom: string;
  prenom: string;
  permis?: string;
  telephone?: string;
  email?: string;
  nombre_livraisons?: number;
}

export interface PontBasculeCreate {
  numero: string;
  capacite?: number;
  localisation?: string;
}

export interface TicketCreate {
  reference: string;
  contenu: string;
  pesee: number;
}

export interface PeséeUpdate {
  poids_tare?: number | null;
  poids_net?: number | null;
  observations?: string;
  observations_finales?: string;
  statut?: string;
  poids_brut?: number | null;
  type_pesee?: string;
  processus?: 'standard' | 'inverted';
  provenance?: string;
  connaissement?: string;
  destination?: string;
  magasin?: number;
  numero_lot?: string;
  numero_transfert?: string;
  sticker?: string;
  remorque?: number;
  transporteur?: number;
  client?: number;
  exportateur?: number;
  fiche?: number;
  
  // Champs pour les agents
  agent_premiere_pesee?: number;
  agent_analyse_qualite?: number;
  agent_deuxieme_pesee?: number;
  
  // Champs pour l'analyse qualité
  nb_sacs_declares?: number;
  nb_sacs_sains?: number;
  nb_sacs_recond?: number;
  nb_sacs_humides?: number;
  nb_sacs_dechires?: number;
  nb_sacs_rejetes?: number;
  nb_sacs_acceptes?: number;
  poids_declares?: number;
  poids_acceptes?: number;
  
  // Champs d'horaires
  heure_entree?: string;
  heure_sortie?: string;
  date_heure_premiere_pesee?: string;
  date_heure_deuxieme_pesee?: string;
  duree_totale?: string;
}

export interface ObservationRequest {
  observation: string;
}

export interface RefusRequest {
  motif: string;
}

export interface PeseeStatistiques {
  total_pesees: number;
  pesees_en_cours: number;
  pesees_completees: number;
  pesees_refoulees: number;
  pesees_en_attente: number;
}

export interface TicketStatistiques {
  total: number;
  imprimes: number;
  envoyes: number;
}

export interface EnumChoice {
  value: string;
  display_name: string;
}

export interface AnalyseQualite {
  id: number;
  pesee: number;
  pesee_reference?: string;
  grainnage?: string; // Nouveau champ pour le grainnage (N/kg)
  humidite?: number; // Taux d'humidité en %
  quality?: number; // Qualité numérique
  quality_level?: string; // Niveau de qualité (EXCELLENT, BON, MOYEN, FAIBLE, TRES_FAIBLE)
  quality_decision: 'ACCEPTE' | 'ACCEPTE_RESERVE' | 'REFUSE';
  quality_decision_display?: string;
  quality_score?: number;
  observations?: string;
  analysed_by?: number;
  analysed_by_username?: string;
  analysed_at?: string;
  created_at: string;
  updated_at: string;
  // Anciens champs (optionnels pour compatibilité)
  moisture?: number;
  proteins?: number;
  quality_numbers?: string;
  refraction_hum?: number;
  refraction_qlt?: number;
  hectoliter_weight?: number;
  impurities?: number;
  broken_grains?: number;
  germinated_grains?: number;
}

export interface AnalyseQualiteCreate {
  grainnage?: string; // Nouveau champ pour le grainnage (N/kg)
  humidite?: number; // Taux d'humidité en %
  quality?: number; // Qualité numérique
  quality_level?: string; // Niveau de qualité (EXCELLENT, BON, MOYEN, FAIBLE, TRES_FAIBLE)
  quality_decision: 'ACCEPTE' | 'ACCEPTE_RESERVE' | 'REFUSE';
  observations?: string;
  // Anciens champs (optionnels pour compatibilité)
  moisture?: number;
  proteins?: number;
  quality_numbers?: string;
  refraction_hum?: number;
  refraction_qlt?: number;
  hectoliter_weight?: number;
  impurities?: number;
  broken_grains?: number;
  germinated_grains?: number;
}

export type StatutCampagne =
  | 'BROUILLON'
  | 'PLANIFIEE'
  | 'OUVERTE'
  | 'SUSPENDUE'
  | 'CLOTUREE'
  | 'ARCHIVEE';

export interface CampagneEvenement {
  id: number;
  type_evenement: string;
  type_evenement_display: string;
  message: string;
  metadata?: Record<string, unknown>;
  auteur?: number | null;
  auteur_nom?: string | null;
  created_at: string;
}

export interface CampagneStats {
  total: number;
  completees: number;
  en_cours: number;
  refoulees: number;
  poids_net_total: number;
  poids_brut_total: number;
  tonnage_objectif_kg?: number | null;
  taux_objectif_pct?: number | null;
  accepte_operations: boolean;
  est_active: boolean;
}

export interface Campagne {
  id: number;
  code: string;
  nom: string;
  description?: string | null;
  statut: StatutCampagne;
  statut_display: string;
  date_debut_prevue: string;
  date_fin_prevue: string;
  date_ouverture_reelle?: string | null;
  date_cloture_reelle?: string | null;
  tonnage_objectif_kg?: number | string | null;
  motif_cloture?: string | null;
  notes?: string | null;
  tenant?: number | null;
  tous_les_sites?: boolean;
  sites_ids?: number[];
  sites_noms?: string[];
  sites_detail?: Array<{ id: number; code: string; name: string }>;
  perimetre?: string;
  produits_ids?: number[];
  produits_detail?: Produit[];
  produits_count?: number;
  pesees_count?: number;
  est_active: boolean;
  accepte_operations: boolean;
  evenements?: CampagneEvenement[];
  stats?: CampagneStats;
  created_by?: number | null;
  created_by_nom?: string | null;
  created_at: string;
  updated_at: string;
}

export interface CampagneCreate {
  code: string;
  nom: string;
  description?: string;
  date_debut_prevue: string;
  date_fin_prevue: string;
  tonnage_objectif_kg?: number | null;
  notes?: string;
  produits_ids?: number[];
  multi_sites?: boolean;
  tous_les_sites?: boolean;
  sites_ids?: number[];
  tenant_id_write?: number | null;
}

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  message?: string;
  error?: string;
}

export interface PaginatedResponse<T> {
  count: number;
  next?: string;
  previous?: string;
  results: T[];
}
