import React, { useState } from 'react';
import { X, User, Phone, MapPin, ChevronDownIcon, ChevronUpIcon } from 'lucide-react';

interface AddConvoyeurModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSave: (data: any) => void;
}

const AddConvoyeurModal: React.FC<AddConvoyeurModalProps> = ({ isOpen, onClose, onSave }) => {
  const [formData, setFormData] = useState({
    prenom: '',
    nom: '',
    telephone: '',
    email: '',
    adresse: '',
    zone: '',
    notes: ''
  });

  const [errors, setErrors] = useState<Record<string, string>>({});
  const [showAdvancedFields, setShowAdvancedFields] = useState(false);

  const handleInputChange = (field: string, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    // Effacer l'erreur quand l'utilisateur commence à taper
    if (errors[field]) {
      setErrors(prev => ({ ...prev, [field]: '' }));
    }
  };

  const validateForm = () => {
    const newErrors: Record<string, string> = {};

    // Seul le nom est obligatoire
    if (!formData.nom.trim()) {
      newErrors.nom = 'Le nom est requis';
    }

    // Validation du format du téléphone uniquement s'il est fourni (optionnel)
    if (formData.telephone.trim() && !/^[0-9+\-\s()]+$/.test(formData.telephone.trim())) {
      newErrors.telephone = 'Format de téléphone invalide';
    }

    // Validation du format de l'email uniquement s'il est fourni (optionnel)
    if (formData.email.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email.trim())) {
      newErrors.email = 'Format d\'email invalide';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    
    if (validateForm()) {
      onSave(formData);
      // Réinitialiser le formulaire
      setFormData({
        prenom: '',
        nom: '',
        telephone: '',
        email: '',
        adresse: '',
        zone: '',
        notes: ''
      });
      setErrors({});
    }
  };

  const handleClose = () => {
    setFormData({
      prenom: '',
      nom: '',
      telephone: '',
      email: '',
      adresse: '',
      zone: '',
      notes: ''
    });
    setErrors({});
    setShowAdvancedFields(false);
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-[10000]">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-md mx-4 max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div className="flex items-center space-x-2">
            <User className="h-5 w-5 text-signal-teal" />
            <h2 className="text-lg font-semibold text-gray-900">Ajouter un Convoyeur</h2>
          </div>
          <button
            onClick={handleClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <X className="h-6 w-6" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          <div className="grid grid-cols-2 gap-4">
            

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Nom *
              </label>
              <input
                type="text"
                value={formData.nom}
                onChange={(e) => handleInputChange('nom', e.target.value)}
                className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-signal-teal ${
                  errors.nom ? 'border-red-500' : 'border-gray-300'
                }`}
                placeholder="Nom du convoyeur"
              />
              {errors.nom && (
                <p className="text-red-500 text-xs mt-1">{errors.nom}</p>
              )}
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Prénom
              </label>
              <input
                type="text"
                value={formData.prenom}
                onChange={(e) => handleInputChange('prenom', e.target.value)}
                className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-signal-teal ${
                  errors.prenom ? 'border-red-500' : 'border-gray-300'
                }`}
                placeholder="Prénom du convoyeur"
              />
              {errors.prenom && (
                <p className="text-red-500 text-xs mt-1">{errors.prenom}</p>
              )}
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              <Phone className="inline h-4 w-4 mr-1" />
              Téléphone
            </label>
            <input
              type="tel"
              value={formData.telephone}
              onChange={(e) => handleInputChange('telephone', e.target.value)}
              className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-signal-teal ${
                errors.telephone ? 'border-red-500' : 'border-gray-300'
              }`}
              placeholder="Numéro de téléphone"
            />
            {errors.telephone && (
              <p className="text-red-500 text-xs mt-1">{errors.telephone}</p>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Email
            </label>
            <input
              type="email"
              value={formData.email}
              onChange={(e) => handleInputChange('email', e.target.value)}
              className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-signal-teal ${
                errors.email ? 'border-red-500' : 'border-gray-300'
              }`}
              placeholder="Email (optionnel)"
            />
            {errors.email && (
              <p className="text-red-500 text-xs mt-1">{errors.email}</p>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              <MapPin className="inline h-4 w-4 mr-1" />
              Adresse
            </label>
            <input
              type="text"
              value={formData.adresse}
              onChange={(e) => handleInputChange('adresse', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-signal-teal"
              placeholder="Adresse (optionnel)"
            />
          </div>

          {/* Bouton pour afficher/masquer les champs avancés */}
          <div className="flex justify-center">
            <button
              type="button"
              onClick={() => setShowAdvancedFields(!showAdvancedFields)}
              className="flex items-center space-x-2 px-4 py-2 text-sm font-medium text-signal-teal hover:text-signal-teal-dark border border-orange-300 rounded-md hover:bg-teal-50 transition-colors"
            >
              <span>Plus d'informations</span>
              {showAdvancedFields ? (
                <ChevronUpIcon className="h-4 w-4" />
              ) : (
                <ChevronDownIcon className="h-4 w-4" />
              )}
            </button>
          </div>

          {/* Champs avancés - masqués par défaut */}
          {showAdvancedFields && (
            <div className="space-y-4 border-t border-gray-200 pt-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Zone
                </label>
                <input
                  type="text"
                  value={formData.zone}
                  onChange={(e) => handleInputChange('zone', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-signal-teal"
                  placeholder="Zone d'activité (optionnel)"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Notes
                </label>
                <textarea
                  value={formData.notes}
                  onChange={(e) => handleInputChange('notes', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-signal-teal"
                  placeholder="Notes supplémentaires (optionnel)"
                  rows={3}
                />
              </div>
            </div>
          )}

          <div className="flex justify-end space-x-3 pt-4">
            <button
              type="button"
              onClick={handleClose}
              className="px-4 py-2 text-sm font-medium text-gray-700 bg-gray-100 border border-gray-300 rounded-md hover:bg-gray-200 focus:outline-none focus:ring-2 focus:ring-gray-500"
            >
              Annuler
            </button>
            <button
              type="submit"
              className="px-4 py-2 text-sm font-medium text-white bg-signal-teal border border-transparent rounded-md hover:bg-signal-teal-dark focus:outline-none focus:ring-2 focus:ring-signal-teal"
            >
              Ajouter le Convoyeur
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default AddConvoyeurModal;
