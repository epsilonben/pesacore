import React from 'react';
import { Pesée } from '@/types';

interface WeighingInfoCardProps {
  weighing: Pesée | null;
  isLoading?: boolean;
  className?: string;
}

const WeighingInfoCard: React.FC<WeighingInfoCardProps> = ({
  weighing,
  isLoading = false,
  className = ''
}) => {
  if (isLoading) {
    return (
      <div className={`bg-white rounded-xl shadow-sm p-6 ${className}`}>
        <div className="animate-pulse">
          <div className="h-6 bg-gray-200 rounded mb-4"></div>
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <div className="h-4 bg-gray-200 rounded"></div>
              <div className="h-4 bg-gray-200 rounded"></div>
              <div className="h-4 bg-gray-200 rounded"></div>
              <div className="h-4 bg-gray-200 rounded"></div>
            </div>
            <div className="space-y-2">
              <div className="h-4 bg-gray-200 rounded"></div>
              <div className="h-4 bg-gray-200 rounded"></div>
              <div className="h-4 bg-gray-200 rounded"></div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (!weighing) {
    return (
      <div className={`bg-white rounded-xl shadow-sm p-6 ${className}`}>
        <h3 className="text-lg font-semibold text-gray-900 mb-4">
          Informations de la pesée
        </h3>
        <p className="text-gray-500">Aucune information disponible</p>
      </div>
    );
  }

  // Formater la date
  const formatDate = (dateString: string) => {
    try {
      const date = new Date(dateString);
      return date.toLocaleDateString('fr-FR', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric'
      });
    } catch {
      return dateString;
    }
  };

  return (
    <div className={`bg-white rounded-xl shadow-sm p-6 ${className}`}>
      <h3 className="text-lg font-semibold text-gray-900 mb-4">
        Informations de la pesée
      </h3>
      
      <div className="grid grid-cols-2 gap-4">
        {/* Première ligne */}
        <div className="space-y-3">
          <div>
            <span className="text-sm font-medium text-gray-600">Produit:</span>
            <span className="ml-2 text-sm text-gray-900">
              {weighing.produit_nom || weighing.produit_info?.nom || 'Non spécifié'}
            </span>
          </div>
          
          <div>
            <span className="text-sm font-medium text-gray-600">Véhicule:</span>
            <span className="ml-2 text-sm text-gray-900">
              {weighing.camion_immatriculation || weighing.camion_info?.immatriculation || 'Non spécifié'}
            </span>
          </div>
          
          <div>
            <span className="text-sm font-medium text-gray-600">Poids brut:</span>
            <span className="ml-2 text-sm text-gray-900">
              {weighing.poids_brut ? `${parseFloat(weighing.poids_brut.toString()).toLocaleString()} kg` : 'Non pesé'}
            </span>
          </div>
          
          <div>
            <span className="text-sm font-medium text-gray-600">Date pesée:</span>
            <span className="ml-2 text-sm text-gray-900">
              {weighing.date_heure ? formatDate(weighing.date_heure) : 'Non spécifiée'}
            </span>
          </div>
        </div>

        {/* Deuxième ligne */}
        <div className="space-y-3">
          <div>
            <span className="text-sm font-medium text-gray-600">Chauffeur:</span>
            <span className="ml-2 text-sm text-gray-900">
              {weighing.chauffeur_nom || (weighing.chauffeur_info ? `${weighing.chauffeur_info.nom} ${weighing.chauffeur_info.prenom}` : 'Non spécifié')}
            </span>
          </div>
          
          <div>
            <span className="text-sm font-medium text-gray-600">Fournisseur:</span>
            <span className="ml-2 text-sm text-gray-900">
              {weighing.fournisseur_nom || weighing.fournisseur_info?.nom || 'Non spécifié'}
            </span>
          </div>
          
          <div>
            <span className="text-sm font-medium text-gray-600">Client:</span>
            <span className="ml-2 text-sm text-gray-900">
              {weighing.client_nom || weighing.client_info?.nom || 'Non spécifié'}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default WeighingInfoCard;
