import React, { useState, useEffect } from 'react';
import { useToast, ToastContainer } from '../common/Toast';

const DevNotification: React.FC = () => {
  const { toasts, showSuccess, showWarning } = useToast();
  const [showNotification, setShowNotification] = useState(false);
  const [notificationType, setNotificationType] = useState<'info' | 'warning' | 'error'>('info');

  useEffect(() => {
    // Vérifier si la simulation est activée
    const useSimulation = localStorage.getItem('dev_use_simulation') === 'true';
    
    if (useSimulation) {
      setNotificationType('info');
      setShowNotification(true);
    } else {
      // Vérifier si l'API est accessible
      checkApiStatus();
    }
  }, []);

  const checkApiStatus = async () => {
    try {
      const response = await fetch('https://api.local.ci/api/v1/sites/', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        }
      });
      
      if (response.ok) {
        setNotificationType('info');
        setShowNotification(true);
      } else {
        setNotificationType('warning');
        setShowNotification(true);
      }
    } catch (error) {
      setNotificationType('error');
      setShowNotification(true);
    }
  };

  const getNotificationContent = () => {
    const useSimulation = localStorage.getItem('dev_use_simulation') === 'true';
    
    if (useSimulation) {
      return {
        title: '🎭 Mode Simulation Activé',
        message: 'L\'assignation de sites fonctionne en mode simulation. Les données ne sont pas persistées.',
        action: 'Désactiver la simulation',
        actionType: 'warning' as const
      };
    } else if (notificationType === 'warning') {
      return {
        title: '⚠️ API Partiellement Disponible',
        message: 'L\'API est accessible mais certains endpoints d\'assignation peuvent ne pas être implémentés.',
        action: 'Activer la simulation',
        actionType: 'info' as const
      };
    } else if (notificationType === 'error') {
      return {
        title: '❌ API Non Accessible',
        message: 'L\'API n\'est pas accessible. L\'assignation de sites ne fonctionnera pas.',
        action: 'Activer la simulation',
        actionType: 'info' as const
      };
    } else {
      return {
        title: 'ℹ️ Système Prêt',
        message: 'L\'API est accessible et la simulation est désactivée.',
        action: 'Activer la simulation',
        actionType: 'info' as const
      };
    }
  };

  const handleAction = () => {
    const useSimulation = localStorage.getItem('dev_use_simulation') === 'true';
    const newValue = !useSimulation;
    
    localStorage.setItem('dev_use_simulation', JSON.stringify(newValue));
    
    if (newValue) {
      showSuccess('Simulation activée', 'L\'assignation de sites utilisera maintenant la simulation');
    } else {
      showWarning('Simulation désactivée', 'L\'assignation de sites tentera d\'utiliser l\'API réelle');
    }
    
    // Recharger la page pour appliquer les changements
    setTimeout(() => window.location.reload(), 1000);
  };

  const dismissNotification = () => {
    setShowNotification(false);
  };

  if (!showNotification) return null;

  const content = getNotificationContent();

  return (
    <div className="fixed top-4 right-4 z-50 max-w-md">
      <div className={`rounded-lg shadow-lg p-4 border-l-4 ${
        notificationType === 'info' ? 'bg-blue-50 border-blue-400' :
        notificationType === 'warning' ? 'bg-yellow-50 border-yellow-400' :
        'bg-red-50 border-red-400'
      }`}>
        <div className="flex items-start">
          <div className="flex-shrink-0">
            {notificationType === 'info' && <span className="text-blue-400">ℹ️</span>}
            {notificationType === 'warning' && <span className="text-yellow-400">⚠️</span>}
            {notificationType === 'error' && <span className="text-red-400">❌</span>}
          </div>
          
          <div className="ml-3 flex-1">
            <h3 className={`text-sm font-medium ${
              notificationType === 'info' ? 'text-blue-800' :
              notificationType === 'warning' ? 'text-yellow-800' :
              'text-red-800'
            }`}>
              {content.title}
            </h3>
            
            <p className={`mt-1 text-sm ${
              notificationType === 'info' ? 'text-blue-700' :
              notificationType === 'warning' ? 'text-yellow-700' :
              'text-red-700'
            }`}>
              {content.message}
            </p>
            
            <div className="mt-3 flex space-x-2">
              <button
                onClick={handleAction}
                className={`inline-flex items-center px-3 py-2 text-xs font-medium rounded-md ${
                  content.actionType === 'warning' 
                    ? 'bg-yellow-100 text-yellow-800 hover:bg-yellow-200' 
                    : 'bg-blue-100 text-blue-800 hover:bg-blue-200'
                } transition-colors`}
              >
                {content.action}
              </button>
              
              <button
                onClick={dismissNotification}
                className="inline-flex items-center px-3 py-2 text-xs font-medium rounded-md bg-gray-100 text-gray-800 hover:bg-gray-200 transition-colors"
              >
                Ignorer
              </button>
            </div>
          </div>
          
          <button
            onClick={dismissNotification}
            className="ml-4 flex-shrink-0 text-gray-400 hover:text-gray-600"
          >
            <span className="sr-only">Fermer</span>
            <svg className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
              <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
            </svg>
          </button>
        </div>
      </div>

      {/* Container des toasts */}
      <ToastContainer toasts={toasts} position="top-right" />
    </div>
  );
};

export default DevNotification;
