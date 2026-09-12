import React, { useState } from 'react';
import Modal from '../Modal';
import { Fournisseur } from '../../types/weighing';

interface AddSupplierModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSave: (supplier: Partial<Fournisseur>) => void;
}

const AddSupplierModal: React.FC<AddSupplierModalProps> = ({ isOpen, onClose, onSave }) => {
  const [formData, setFormData] = useState<Partial<Fournisseur>>({
    code_supplier: '',
    nom: '',
    adresse: '',
    contact: '',
    email: '',
    cooperative: '',
    certifications: []
  });

  const [errors, setErrors] = useState<Partial<Fournisseur>>({});

  const handleInputChange = (field: keyof Fournisseur, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    if (errors[field]) {
      setErrors(prev => ({ ...prev, [field]: undefined }));
    }
  };

  const validateForm = (): boolean => {
    const newErrors: Partial<Fournisseur> = {};

    if (!formData.code_supplier?.trim()) {
      newErrors.code_supplier = 'Le code fournisseur est requis';
    } else if (!/^[A-Z0-9\-_]+$/.test(formData.code_supplier)) {
      newErrors.code_supplier = 'Le code fournisseur ne peut contenir que des lettres, chiffres, tirets (-) et underscores (_)';
    } else if (formData.code_supplier.length < 2) {
      newErrors.code_supplier = 'Le code fournisseur doit contenir au moins 2 caractères';
    }
    if (!formData.nom?.trim()) {
      newErrors.nom = 'Le nom est requis';
    }
    // Les champs adresse, contact et cooperative sont maintenant optionnels

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    
    if (validateForm()) {
      onSave(formData);
      onClose();
      setFormData({
        code_supplier: '',
        nom: '',
        adresse: '',
        contact: '',
        email: '',
        cooperative: '',
        certifications: []
      });
      setErrors({});
    }
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Ajouter un nouveau fournisseur" size="lg">
      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Code Fournisseur */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Code Fournisseur <span className="text-red-500">*</span>
          </label>
          <input
            type="text"
            value={formData.code_supplier || ''}
            onChange={(e) => handleInputChange('code_supplier', e.target.value.toUpperCase())}
            className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent ${
              errors.code_supplier ? 'border-red-300' : 'border-gray-300'
            }`}
            placeholder="SUP-001 ou SUP_001"
          />
          {errors.code_supplier && (
            <p className="mt-1 text-sm text-red-600">{errors.code_supplier}</p>
          )}
        </div>

        {/* Nom et Contact */}
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Nom <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              value={formData.nom || ''}
              onChange={(e) => handleInputChange('nom', e.target.value)}
              className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent ${
                errors.nom ? 'border-red-300' : 'border-gray-300'
              }`}
              placeholder="Nom du fournisseur"
            />
            {errors.nom && (
              <p className="mt-1 text-sm text-red-600">{errors.nom}</p>
            )}
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Contact
            </label>
            <input
              type="text"
              value={formData.contact || ''}
              onChange={(e) => handleInputChange('contact', e.target.value)}
              className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent ${
                errors.contact ? 'border-red-300' : 'border-gray-300'
              }`}
              placeholder="Nom du contact principal"
            />
            {errors.contact && (
              <p className="mt-1 text-sm text-red-600">{errors.contact}</p>
            )}
          </div>
        </div>

        {/* Coopérative */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Coopérative
          </label>
          <input
            type="text"
            value={formData.cooperative || ''}
            onChange={(e) => handleInputChange('cooperative', e.target.value)}
            className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent ${
              errors.cooperative ? 'border-red-300' : 'border-gray-300'
            }`}
            placeholder="Nom de la cooperative"
          />
          {errors.cooperative && (
            <p className="mt-1 text-sm text-red-600">{errors.cooperative}</p>
          )}
        </div>

        {/* Adresse */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Adresse
          </label>
          <textarea
            value={formData.adresse}
            onChange={(e) => handleInputChange('adresse', e.target.value)}
            rows={3}
            className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent ${
              errors.adresse ? 'border-red-300' : 'border-gray-300'
            }`}
            placeholder="Adresse complète du fournisseur"
          />
          {errors.adresse && (
            <p className="mt-1 text-sm text-red-600">{errors.adresse}</p>
          )}
        </div>

        {/* Email */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Email
          </label>
          <input
            type="email"
            value={formData.email || ''}
            onChange={(e) => handleInputChange('email', e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent"
            placeholder="fournisseur@email.com"
          />
        </div>

        {/* Boutons d'action */}
        <div className="flex justify-end space-x-3 pt-4 border-t border-gray-200">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 text-gray-700 bg-gray-100 rounded-lg hover:bg-gray-200 transition-colors"
          >
            Annuler
          </button>
          <button
            type="submit"
            className="px-4 py-2 bg-signal-teal text-white rounded-lg hover:bg-signal-teal-dark transition-colors"
          >
            Ajouter le fournisseur
          </button>
        </div>
      </form>
    </Modal>
  );
};

export default AddSupplierModal;
