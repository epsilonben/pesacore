export interface Trailer {
  id: string;
  numero: string;
  type: 'plateau' | 'benne' | 'citerne' | 'frigorifique' | 'couvert' | 'autre';
  capacite: number;
  longueur: number;
  largeur: number;
  hauteur: number;
  proprietaire: string;
  statut: 'actif' | 'maintenance' | 'hors-service';
  dateCreation?: string;
  dateModification?: string;
  notes?: string;
}

export interface TrailerFormData {
  numero: string;
  type: string;
  capacite: number;
  longueur: number;
  largeur: number;
  hauteur: number;
  proprietaire: string;
  statut: 'actif' | 'maintenance' | 'hors-service';
}

export interface TrailerStats {
  total: number;
  actif: number;
  maintenance: number;
  horsService: number;
}
