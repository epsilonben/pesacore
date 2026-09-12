import React from 'react';
import { useScaleAgent } from '@/hooks/useScaleAgent';

interface PontStatusProps {
  siteId?: string;
  pontBasculeId?: string;
  className?: string;
}

const PontStatus: React.FC<PontStatusProps> = ({ 
  siteId, 
  pontBasculeId, 
  className = '' 
}) => {
  const {
    isConnected,
    currentWeight,
    status,
    error,
    selectedPontBascule,
    getConnectionStatus,
    getFormattedWeight
  } = useScaleAgent(siteId, pontBasculeId);

  // Fonction pour obtenir le statut de calibrage
  const getCalibrationStatus = () => {
    if (isConnected && currentWeight?.stable) {
      return { label: 'OK', color: 'green', bgColor: 'bg-green-100', textColor: 'text-green-800' };
    } else if (isConnected) {
      return { label: 'Instable', color: 'yellow', bgColor: 'bg-yellow-100', textColor: 'text-yellow-800' };
    } else {
      return { label: 'Non connecté', color: 'red', bgColor: 'bg-red-100', textColor: 'text-red-800' };
    }
  };

  // Fonction pour obtenir la dernière maintenance
  const getLastMaintenance = () => {
    // Si on a des informations du pont bascule, utiliser la date de création
    if (selectedPontBascule?.createdAt) {
      const date = new Date(selectedPontBascule.createdAt);
      return date.toLocaleDateString('fr-FR');
    }
    // Fallback: utiliser une date par défaut
    return '15/07/2025';
  };

  // Fonction pour obtenir la capacité maximale
  const getMaxCapacity = () => {
    // Fallback: capacité par défaut (maxWeight n'est pas disponible dans la config scale)
    return '40,000 kg';
  };

  // Fonction pour obtenir la précision
  const getPrecision = () => {
    if (selectedPontBascule?.scaleAgentConfig?.scale?.precision) {
      const precision = selectedPontBascule.scaleAgentConfig.scale.precision;
      return `±${Math.pow(10, -precision)} kg`;
    }
    // Fallback: précision par défaut
    return '±10 kg';
  };

  // Fonction pour obtenir le nom du pont
  const getPontName = () => {
    if (selectedPontBascule?.name) {
      return selectedPontBascule.name;
    }
    return 'Pont Principal';
  };

  // Fonction pour obtenir l'état de connexion
  const getConnectionStatusInfo = () => {
    const connectionStatus = getConnectionStatus();
    switch (connectionStatus) {
      case 'connected':
        return { label: 'Connecté', color: 'green', bgColor: 'bg-green-100', textColor: 'text-green-800' };
      case 'connecting':
        return { label: 'Connexion...', color: 'blue', bgColor: 'bg-blue-100', textColor: 'text-blue-800' };
      case 'error':
        return { label: 'Erreur', color: 'red', bgColor: 'bg-red-100', textColor: 'text-red-800' };
      default:
        return { label: 'Déconnecté', color: 'gray', bgColor: 'bg-gray-100', textColor: 'text-gray-800' };
    }
  };

  const calibrationStatus = getCalibrationStatus();
  const connectionStatus = getConnectionStatusInfo();

  return (
    <div className={`bg-white rounded-xl shadow-sm p-6 ${className}`}>
      <div className="flex justify-between items-center mb-4">
        <h3 className="font-medium text-gray-900">État du pont</h3>
        <div className="flex items-center space-x-2">
          <div className={`w-2 h-2 rounded-full ${
            isConnected ? 'bg-green-500 animate-pulse' : 'bg-gray-400'
          }`}></div>
          <span className="text-xs text-gray-600">{getPontName()}</span>
        </div>
      </div>
      
      <div className="space-y-4">
        {/* État de connexion */}
        <div className="flex items-center justify-between">
          <span className="text-sm">Connexion</span>
          <span className={`text-xs px-2 py-1 ${connectionStatus.bgColor} ${connectionStatus.textColor} rounded-full`}>
            {connectionStatus.label}
          </span>
        </div>

        {/* Calibrage */}
        <div className="flex items-center justify-between">
          <span className="text-sm">Calibrage</span>
          <span className={`text-xs px-2 py-1 ${calibrationStatus.bgColor} ${calibrationStatus.textColor} rounded-full`}>
            {calibrationStatus.label}
          </span>
        </div>

                 {/* Poids actuel */}
         {isConnected && currentWeight && (currentWeight.weight !== undefined || currentWeight.gross_weight !== undefined) && (
           <div className="flex items-center justify-between">
             <span className="text-sm">Poids actuel</span>
             <span className="text-xs font-semibold text-blue-600">
               {getFormattedWeight()}
             </span>
           </div>
         )}

         {/* Stabilité */}
         {isConnected && currentWeight && (
           <div className="flex items-center justify-between">
             <span className="text-sm">Stabilité</span>
             <span className={`text-xs px-2 py-1 ${
               currentWeight.stable 
                 ? 'bg-green-100 text-green-800' 
                 : 'bg-yellow-100 text-yellow-800'
             } rounded-full`}>
               {currentWeight.stable ? 'Stable' : 'Instable'}
             </span>
           </div>
         )}

        {/* Dernière maintenance */}
        <div className="flex items-center justify-between">
          <span className="text-sm">Dernière maintenance</span>
          <span className="text-xs text-gray-600">{getLastMaintenance()}</span>
        </div>

        {/* Capacité max */}
        <div className="flex items-center justify-between">
          <span className="text-sm">Capacité max</span>
          <span className="text-xs font-semibold">{getMaxCapacity()}</span>
        </div>

        {/* Précision */}
        <div className="flex items-center justify-between">
          <span className="text-sm">Précision</span>
          <span className="text-xs font-semibold">{getPrecision()}</span>
        </div>

        {/* Latence si disponible */}
        {status.latency && (
          <div className="flex items-center justify-between">
            <span className="text-sm">Latence</span>
            <span className="text-xs text-gray-600">{status.latency}ms</span>
          </div>
        )}

        {/* Erreur si présente */}
        {error && (
          <div className="mt-3 p-2 bg-red-50 border border-red-200 rounded text-xs text-red-600">
            <i className="fas fa-exclamation-triangle mr-1"></i>
            {error}
          </div>
        )}

        {/* Informations de connexion */}
        {status.lastConnectedAt && (
          <div className="flex items-center justify-between">
            <span className="text-sm">Dernière connexion</span>
            <span className="text-xs text-gray-600">
              {new Date(status.lastConnectedAt).toLocaleTimeString('fr-FR', { 
                hour: '2-digit', 
                minute: '2-digit' 
              })}
            </span>
          </div>
        )}
      </div>
    </div>
  );
};

export default PontStatus;
