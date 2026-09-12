import React, { useState, useEffect } from 'react';
import { Pesée } from '@/types';
import weighingService from '@/services/weighing';

interface PeseeDetailsFormProps {
  currentWeighing?: Pesée;
  onUpdate?: (data: any) => void;
  className?: string;
}

const PeseeDetailsForm: React.FC<PeseeDetailsFormProps> = ({
  currentWeighing,
  onUpdate,
  className = ''
}) => {
  const [formData, setFormData] = useState({
    provenance: currentWeighing?.provenance || '',
    connaissement: currentWeighing?.connaissement || '',
    numero_transfert: currentWeighing?.numero_transfert || '',
    sticker: currentWeighing?.sticker || '',
    observations: currentWeighing?.observations || ''
  });

  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [validationErrors, setValidationErrors] = useState<{[key: string]: string}>({});

  // Mettre à jour les données quand la pesée change
  useEffect(() => {
    if (currentWeighing) {
      setFormData({
        provenance: currentWeighing.provenance || '',
        connaissement: currentWeighing.connaissement || '',
        numero_transfert: currentWeighing.numero_transfert || '',
        sticker: currentWeighing.sticker || '',
        observations: currentWeighing.observations || ''
      });
    }
  }, [currentWeighing]);

  const handleInputChange = (field: string, value: string) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));

    // Effacer l'erreur de validation pour ce champ
    if (validationErrors[field]) {
      setValidationErrors(prev => {
        const newErrors = { ...prev };
        delete newErrors[field];
        return newErrors;
      });
    }
  };

  const validateForm = () => {
    const errors: {[key: string]: string} = {};
    
    // Validation des champs obligatoires
    if (!formData.provenance || formData.provenance.trim() === '') {
      errors.provenance = 'La provenance est obligatoire';
    }
    
    if (!formData.connaissement || formData.connaissement.trim() === '') {
      errors.connaissement = 'Le connaissement est obligatoire';
    }
    
    setValidationErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }
    
    setIsLoading(true);
    setError('');
    setSuccess('');

    try {
      if (currentWeighing?.id) {
        // Mettre à jour la pesée
        const response = await weighingService.updatePesée(Number(currentWeighing.id), {
          provenance: formData.provenance,
          connaissement: formData.connaissement,
          numero_transfert: formData.numero_transfert,
          sticker: formData.sticker,
          observations: formData.observations
        } as any);

        if (response.success) {
          setSuccess('Détails de la pesée mis à jour avec succès !');
          setTimeout(() => setSuccess(''), 3000);
          
          // Notifier le composant parent
          if (onUpdate) {
            onUpdate(formData);
          }
        } else {
          setError(response.message || 'Erreur lors de la mise à jour');
        }
      }
    } catch (err) {
      setError('Erreur lors de la mise à jour des détails de la pesée');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={`bg-white rounded-xl shadow-sm p-6 ${className}`}>
      <div className="mb-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-2">
          Détails de la Pesée
        </h3>
        <p className="text-sm text-gray-600">
          Complétez les informations détaillées de la pesée.
        </p>
      </div>

      {/* Messages d'erreur et de succès */}
      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg flex items-center">
          <i className="fas fa-exclamation-triangle text-red-600 mr-2"></i>
          <p className="text-sm text-red-600">{error}</p>
        </div>
      )}

      {success && (
        <div className="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg flex items-center">
          <i className="fas fa-check-circle text-green-600 mr-2"></i>
          <p className="text-sm text-green-600">{success}</p>
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Provenance */}
        <div>
          <label htmlFor="provenance" className="block text-sm font-medium text-gray-700 mb-2">
            Provenance <span className="text-red-500">*</span>
          </label>
          <input
            type="text"
            id="provenance"
            value={formData.provenance}
            onChange={(e) => handleInputChange('provenance', e.target.value)}
            className={`w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-signal-teal ${
              validationErrors.provenance ? 'border-red-300' : 'border-gray-300'
            }`}
            placeholder="Entrez la provenance"
          />
          {validationErrors.provenance && (
            <p className="mt-1 text-sm text-red-600">{validationErrors.provenance}</p>
          )}
        </div>

        {/* Connaissement */}
        <div>
          <label htmlFor="connaissement" className="block text-sm font-medium text-gray-700 mb-2">
            Connaissement <span className="text-red-500">*</span>
          </label>
          <input
            type="text"
            id="connaissement"
            value={formData.connaissement}
            onChange={(e) => handleInputChange('connaissement', e.target.value)}
            className={`w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-signal-teal ${
              validationErrors.connaissement ? 'border-red-300' : 'border-gray-300'
            }`}
            placeholder="Entrez le numéro de connaissement"
          />
          {validationErrors.connaissement && (
            <p className="mt-1 text-sm text-red-600">{validationErrors.connaissement}</p>
          )}
        </div>

        {/* Numéro de transfert */}
        <div>
          <label htmlFor="numero_transfert" className="block text-sm font-medium text-gray-700 mb-2">
            Numéro de transfert
          </label>
          <input
            type="text"
            id="numero_transfert"
            value={formData.numero_transfert}
            onChange={(e) => handleInputChange('numero_transfert', e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-signal-teal"
            placeholder="Entrez le numéro de transfert"
          />
        </div>

        {/* Sticker */}
        <div>
          <label htmlFor="sticker" className="block text-sm font-medium text-gray-700 mb-2">
            Sticker
          </label>
          <input
            type="text"
            id="sticker"
            value={formData.sticker}
            onChange={(e) => handleInputChange('sticker', e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-signal-teal"
            placeholder="Entrez le numéro de sticker"
          />
        </div>

        {/* Observations */}
        <div>
          <label htmlFor="observations" className="block text-sm font-medium text-gray-700 mb-2">
            Observations
          </label>
          <textarea
            id="observations"
            value={formData.observations}
            onChange={(e) => handleInputChange('observations', e.target.value)}
            rows={4}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-signal-teal"
            placeholder="Ajoutez des observations sur la pesée"
          />
        </div>

        {/* Bouton de sauvegarde */}
        <div className="flex justify-end pt-4">
          <button
            type="submit"
            disabled={isLoading}
            className="px-6 py-3 bg-signal-teal hover:bg-signal-teal-dark text-white rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed focus:outline-none focus:ring-2 focus:ring-signal-teal"
          >
            {isLoading ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2 inline"></div>
                Sauvegarde...
              </>
            ) : (
              <>
                <i className="fas fa-save mr-2"></i>
                Sauvegarder
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
};

export default PeseeDetailsForm;
