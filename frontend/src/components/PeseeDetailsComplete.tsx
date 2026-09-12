import React, { useState, useEffect } from 'react';
import { Pesée } from '@/types';
import weighingService from '@/services/weighing';
import qualityAnalysisService from '@/services/qualityAnalysis';
import { getWeighingProcessBadgeClass, getWeighingProcessLabel } from '@/utils/weighingProcess';

interface PeseeDetailsCompleteProps {
  currentWeighing?: Pesée;
  className?: string;
}

const PeseeDetailsComplete: React.FC<PeseeDetailsCompleteProps> = ({
  currentWeighing,
  className = ''
}) => {
  const [weighingDetails, setWeighingDetails] = useState<Pesée | null>(null);
  const [qualityAnalysis, setQualityAnalysis] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  // Charger les détails complets de la pesée
  useEffect(() => {
    if (currentWeighing?.id) {
      loadCompleteDetails();
    }
  }, [currentWeighing?.id]);

  const loadCompleteDetails = async () => {
    if (!currentWeighing?.id) return;

    setIsLoading(true);
    setError('');

    try {
      // Charger les détails de la pesée
      const weighingResponse = await weighingService.getPesée(Number(currentWeighing.id));
      
      if (weighingResponse.success && weighingResponse.data) {
        setWeighingDetails(weighingResponse.data);
        
        // Charger l'analyse qualité si elle existe
        try {
          const qualityResponse = await qualityAnalysisService.getQualityAnalyses({
            pesee__statut: currentWeighing.statut,
            page_size: 1
          });
          
          if (qualityResponse.success && qualityResponse.data.results.length > 0) {
            setQualityAnalysis(qualityResponse.data.results[0]);
          }
        } catch (qualityError) {
          console.log('Aucune analyse qualité trouvée pour cette pesée');
        }
      } else {
        setError('Erreur lors du chargement des détails de la pesée');
      }
    } catch (err) {
      setError('Erreur lors du chargement des détails');
      console.error('Erreur loadCompleteDetails:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString('fr-FR', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const formatWeight = (weight: number | string | null | undefined) => {
    if (weight === null || weight === undefined) return '--';
    return `${parseFloat(weight.toString()).toLocaleString('fr-FR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} kg`;
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'BRUT_ENREGISTRE':
        return 'bg-blue-100 text-blue-800';
      case 'analyse_enregistree':
        return 'bg-yellow-100 text-yellow-800';
      case 'net_enregistre':
        return 'bg-green-100 text-green-800';
      case 'refoulee':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getQualityDecisionColor = (decision: string) => {
    switch (decision) {
      case 'ACCEPTE':
        return 'bg-green-100 text-green-800';
      case 'ACCEPTE_RESERVE':
        return 'bg-yellow-100 text-yellow-800';
      case 'REFUSE':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  if (isLoading) {
    return (
      <div className={`bg-white rounded-xl shadow-sm p-6 ${className}`}>
        <div className="flex items-center justify-center py-12">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-signal-teal mx-auto mb-4"></div>
            <p className="text-gray-600">Chargement des détails...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className={`bg-white rounded-xl shadow-sm p-6 ${className}`}>
        <div className="text-center py-12">
          <i className="fas fa-exclamation-triangle text-red-500 text-4xl mb-4"></i>
          <p className="text-red-600">{error}</p>
          <button
            onClick={loadCompleteDetails}
            className="mt-4 px-4 py-2 bg-signal-teal text-white rounded-lg hover:bg-signal-teal-dark"
          >
            Réessayer
          </button>
        </div>
      </div>
    );
  }

  const details = weighingDetails || currentWeighing;

  return (
    <div className={`bg-white rounded-xl shadow-sm p-6 ${className}`}>
      <div className="mb-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-2">
          Détails de la Pesée
        </h3>
        <p className="text-sm text-gray-600">
          Informations complètes sur la pesée et l'analyse qualité.
        </p>
      </div>

      <div className="space-y-6">
        {/* Informations générales */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="space-y-4">
            <h4 className="font-medium text-gray-900 border-b pb-2">Informations Générales</h4>
            
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Référence:</span>
                <span className="text-sm font-medium">{details?.reference || '--'}</span>
              </div>
              
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Date/Heure:</span>
                <span className="text-sm font-medium">
                  {details?.date_heure ? formatDate(details.date_heure) : '--'}
                </span>
              </div>
              
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Statut:</span>
                <span className={`text-xs px-2 py-1 rounded-full ${getStatusColor(details?.statut || '')}`}>
                  {details?.statut_display || details?.statut || '--'}
                </span>
              </div>
              
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Type:</span>
                <span className="text-sm font-medium">{details?.type_pesee_display || '--'}</span>
              </div>

              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Parcours:</span>
                <span className={`text-xs px-2 py-1 rounded-full font-semibold ${getWeighingProcessBadgeClass(details)}`}>
                  {getWeighingProcessLabel(details)}
                </span>
              </div>
            </div>
          </div>

          <div className="space-y-4">
            <h4 className="font-medium text-gray-900 border-b pb-2">Poids</h4>
            
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Poids brut:</span>
                <span className="text-sm font-medium">{formatWeight(details?.poids_brut)}</span>
              </div>
              
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Poids tare:</span>
                <span className="text-sm font-medium">{formatWeight(details?.poids_tare)}</span>
              </div>
              
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Poids net:</span>
                <span className="text-sm font-medium text-green-600">
                  {formatWeight(details?.poids_net)}
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Informations véhicule et produit */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="space-y-4">
            <h4 className="font-medium text-gray-900 border-b pb-2">Véhicule</h4>
            
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Camion:</span>
                <span className="text-sm font-medium">{details?.camion_immatriculation || '--'}</span>
              </div>
              
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Chauffeur:</span>
                <span className="text-sm font-medium">{details?.chauffeur_nom || '--'}</span>
              </div>
            </div>
          </div>

          <div className="space-y-4">
            <h4 className="font-medium text-gray-900 border-b pb-2">Produit</h4>
            
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Produit:</span>
                <span className="text-sm font-medium">{details?.produit_nom || '--'}</span>
              </div>
              
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Fournisseur:</span>
                <span className="text-sm font-medium">{details?.fournisseur_nom || '--'}</span>
              </div>
              
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Client:</span>
                <span className="text-sm font-medium">{details?.client_nom || '--'}</span>
              </div>
            </div>
          </div>
        </div>

        {/* Analyse qualité */}
        {qualityAnalysis && (
          <div className="space-y-4">
            <h4 className="font-medium text-gray-900 border-b pb-2">Analyse Qualité</h4>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Décision:</span>
                  <span className={`text-xs px-2 py-1 rounded-full ${getQualityDecisionColor(qualityAnalysis.quality_decision)}`}>
                    {qualityAnalysis.quality_decision_display}
                  </span>
                </div>
                
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Score qualité:</span>
                  <span className="text-sm font-medium">{qualityAnalysis.quality_score || '--'}</span>
                </div>
                
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Humidité:</span>
                  <span className="text-sm font-medium">{qualityAnalysis.moisture ? `${qualityAnalysis.moisture}%` : '--'}</span>
                </div>
                
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Protéines:</span>
                  <span className="text-sm font-medium">{qualityAnalysis.proteins ? `${qualityAnalysis.proteins}%` : '--'}</span>
                </div>
              </div>
              
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Impuretés:</span>
                  <span className="text-sm font-medium">{qualityAnalysis.impurities ? `${qualityAnalysis.impurities}%` : '--'}</span>
                </div>
                
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Grains cassés:</span>
                  <span className="text-sm font-medium">{qualityAnalysis.broken_grains ? `${qualityAnalysis.broken_grains}%` : '--'}</span>
                </div>
                
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Grains germés:</span>
                  <span className="text-sm font-medium">{qualityAnalysis.germinated_grains ? `${qualityAnalysis.germinated_grains}%` : '--'}</span>
                </div>
                
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Analysé par:</span>
                  <span className="text-sm font-medium">{qualityAnalysis.analysed_by_username || '--'}</span>
                </div>
              </div>
            </div>
            
            {qualityAnalysis.observations && (
              <div className="mt-4">
                <span className="text-sm text-gray-600">Observations:</span>
                <p className="text-sm text-gray-800 mt-1 p-3 bg-gray-50 rounded-lg">
                  {qualityAnalysis.observations}
                </p>
              </div>
            )}
          </div>
        )}

        {/* Destination et stockage */}
        <div className="space-y-4">
          <h4 className="font-medium text-gray-900 border-b pb-2">Destination et Stockage</h4>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Destination:</span>
                <span className="text-sm font-medium">{details?.destination || '--'}</span>
              </div>
              
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Magasin:</span>
                <span className="text-sm font-medium">{details?.magasin || '--'}</span>
              </div>
            </div>
            
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Numéro de lot:</span>
                <span className="text-sm font-medium">{details?.numero_lot || '--'}</span>
              </div>
              
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Provenance:</span>
                <span className="text-sm font-medium">{details?.provenance || '--'}</span>
              </div>
            </div>
          </div>
          
          {details?.observations && (
            <div className="mt-4">
              <span className="text-sm text-gray-600">Observations:</span>
              <p className="text-sm text-gray-800 mt-1 p-3 bg-gray-50 rounded-lg">
                {details.observations}
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default PeseeDetailsComplete;
