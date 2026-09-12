/**
 * Types pour le ticket de refoulement
 */

export interface RefoulementTicketData {
  // Informations du refoulement
  numero_refoulement: string;
  date_refoulement: string;
  agent_refoulement: string;
  agent_refoulement_nom?: string;
  agent_refoulement_username?: string;
  observations?: string;
  
  // Motifs de refoulement
  motifs: Array<{
    libelle: string;
    nom?: string;
    description: string;
    categorie: string;
    criticite: 'Critique' | 'Haute' | 'Moyenne' | 'Faible' | string;
    code?: string;
  }>;
  
  // Informations de la pesée refoulée
  pesee: {
    reference: string;
    code?: string;
    grossWeight: number;
    tareWeight: number;
    netWeight: number;
    vehicle: string;
    driver: string;
    product: string;
    site: string;
    tenant?: string;
    grossAt: string;
    tareAt: string;
    grossUser?: string;
    tareUser?: string;
    analysisUser?: string;
    
    // Informations supplémentaires
    provenance?: string;
    destination?: string;
    transporterName?: string;
    trailerRegistration?: string;
    supplierIdentity?: string;
    supplierCode?: string;
    clientCode?: string;
    clientCodeValue?: string;
    exporterCode?: string;
    chauffeurCode?: string;
    productNature?: string;
    productOrigin?: string;
    bushLotNumber?: string;
    transferSheetNumber?: string;
    stickerNumber?: string;
    
    // Poids et sacherie
    bagWeight?: number;
    sacsCount?: {
      nb_sacs_declares?: number;
      nb_sacs_sains?: number;
      nb_sacs_recond?: number;
      nb_sacs_humides?: number;
      nb_sacs_dechires?: number;
      nb_sacs_rejetes?: number;
      nb_sacs_acceptes?: number;
    };
    
    // Analyse qualité
    analyse_qualite?: {
      grainnage?: string;
      humidite?: number;
      quality?: number;
      quality_level?: string;
      quality_decision?: string;
      observations?: string;
    };
  };
  
  // Métadonnées
  generated_at?: string;
  campaignYear?: string;
}
