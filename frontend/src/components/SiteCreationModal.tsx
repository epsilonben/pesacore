import React, { useState } from 'react';
import { XMarkIcon, BuildingOfficeIcon } from '@heroicons/react/24/outline';
import sitesService from '../services/sites';

interface SiteCreateRequest {
  name: string;
  code: string;
  site_type: string;
  timezone: string;
  address: string;
  contact_phone: string;
  contact_email: string;
  params_pont: Record<string, any>;
  params_reseau: Record<string, any>;
  tenant_code: string;
}

interface SiteCreationModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSiteCreated: (site: any) => void;
}

const SiteCreationModal: React.FC<SiteCreationModalProps> = ({
  isOpen,
  onClose,
  onSiteCreated
}) => {
  const [formData, setFormData] = useState<SiteCreateRequest>({
    name: '',
    code: '',
    site_type: 'STANDARD',
    timezone: 'Africa/Abidjan',
    address: '',
    contact_phone: '',
    contact_email: '',
    params_pont: {},
    params_reseau: {},
    tenant_code: 'PESACORE' // Par défaut
  });

  const [loading, setLoading] = useState(false);
  const [errors, setErrors] = useState<Record<string, string>>({});

  const siteTypes = [
    { value: 'STANDARD', label: 'Site standard' },
    { value: 'INDUSTRIAL', label: 'Site industriel' },
    { value: 'MOBILE', label: 'Site mobile' },
    { value: 'WAREHOUSE', label: 'Entrepôt' }
  ];

  const timezones = [
    { value: 'Africa/Abidjan', label: 'GMT+0 (Abidjan)' },
    { value: 'Africa/Lagos', label: 'GMT+1 (Lagos)' },
    { value: 'Africa/Cairo', label: 'GMT+2 (Le Caire)' }
  ];

  const handleInputChange = (field: keyof SiteCreateRequest, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    
    // Effacer l'erreur pour ce champ
    if (errors[field]) {
      setErrors(prev => ({ ...prev, [field]: '' }));
    }
  };

  const validateForm = (): boolean => {
    const newErrors: Record<string, string> = {};

    if (!formData.name.trim()) {
      newErrors.name = 'Le nom du site est requis';
    }

    if (!formData.code.trim()) {
      newErrors.code = 'Le code du site est requis';
    } else if (formData.code.length < 2 || formData.code.length > 10) {
      newErrors.code = 'Le code doit contenir entre 2 et 10 caractères';
    }

    if (!formData.tenant_code.trim()) {
      newErrors.tenant_code = 'Le code du tenant est requis';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    try {
      setLoading(true);
      const newSite = await sitesService.createSite(formData);
      
      onSiteCreated(newSite);
      onClose();
      
      // Réinitialiser le formulaire
      setFormData({
        name: '',
        code: '',
        site_type: 'STANDARD',
        timezone: 'Africa/Abidjan',
        address: '',
        contact_phone: '',
        contact_email: '',
        params_pont: {},
        params_reseau: {},
        tenant_code: 'PESACORE'
      });
      
    } catch (error: any) {
      console.error('Erreur lors de la création du site:', error);
      
      // Gérer les erreurs spécifiques
      if (error.response?.data?.code === 'SITE_CODE_EXISTS') {
        setErrors({ code: 'Ce code de site existe déjà' });
      } else if (error.response?.data?.code === 'TENANT_NOT_FOUND') {
        setErrors({ tenant_code: 'Tenant introuvable' });
      } else {
        setErrors({ general: 'Erreur lors de la création du site' });
      }
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-[10000]">
      <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div className="flex items-center space-x-3">
            <BuildingOfficeIcon className="w-6 h-6 text-signal-teal" />
            <h2 className="text-xl font-semibold text-gray-900">
              Créer un nouveau site
            </h2>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <XMarkIcon className="w-6 h-6" />
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="p-6 space-y-6">
          {errors.general && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <p className="text-red-800 text-sm">{errors.general}</p>
            </div>
          )}

          {/* Informations générales */}
          <div className="space-y-4">
            <h3 className="text-lg font-medium text-gray-900 border-b border-gray-200 pb-2">
              Informations générales
            </h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Nom du site *
                </label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => handleInputChange('name', e.target.value)}
                  className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent ${
                    errors.name ? 'border-red-300' : 'border-gray-300'
                  }`}
                  placeholder="Ex: Site de Daloa"
                />
                {errors.name && (
                  <p className="mt-1 text-sm text-red-600">{errors.name}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Code du site *
                </label>
                <input
                  type="text"
                  value={formData.code}
                  onChange={(e) => handleInputChange('code', e.target.value.toUpperCase())}
                  className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent ${
                    errors.code ? 'border-red-300' : 'border-gray-300'
                  }`}
                  placeholder="Ex: DALOA"
                  maxLength={10}
                />
                {errors.code && (
                  <p className="mt-1 text-sm text-red-600">{errors.code}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Type de site
                </label>
                <select
                  value={formData.site_type}
                  onChange={(e) => handleInputChange('site_type', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                >
                  {siteTypes.map(type => (
                    <option key={type.value} value={type.value}>
                      {type.label}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Fuseau horaire
                </label>
                <select
                  value={formData.timezone}
                  onChange={(e) => handleInputChange('timezone', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                >
                  {timezones.map(tz => (
                    <option key={tz.value} value={tz.value}>
                      {tz.label}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          {/* Localisation */}
          <div className="space-y-4">
            <h3 className="text-lg font-medium text-gray-900 border-b border-gray-200 pb-2">
              Localisation
            </h3>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Adresse
              </label>
              <textarea
                value={formData.address}
                onChange={(e) => handleInputChange('address', e.target.value)}
                rows={3}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                placeholder="Adresse complète du site"
              />
            </div>
          </div>

          {/* Contact */}
          <div className="space-y-4">
            <h3 className="text-lg font-medium text-gray-900 border-b border-gray-200 pb-2">
              Contact
            </h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Téléphone
                </label>
                <input
                  type="tel"
                  value={formData.contact_phone}
                  onChange={(e) => handleInputChange('contact_phone', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                  placeholder="+225 XX XX XX XX XX"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Email
                </label>
                <input
                  type="email"
                  value={formData.contact_email}
                  onChange={(e) => handleInputChange('contact_email', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                  placeholder="contact@site.com"
                />
              </div>
            </div>
          </div>

          {/* Tenant */}
          <div className="space-y-4">
            <h3 className="text-lg font-medium text-gray-900 border-b border-gray-200 pb-2">
              Tenant
            </h3>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Code du tenant *
              </label>
              <input
                type="text"
                value={formData.tenant_code}
                onChange={(e) => handleInputChange('tenant_code', e.target.value.toUpperCase())}
                className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent ${
                  errors.tenant_code ? 'border-red-300' : 'border-gray-300'
                }`}
                placeholder="Ex: PESACORE"
              />
              {errors.tenant_code && (
                <p className="mt-1 text-sm text-red-600">{errors.tenant_code}</p>
              )}
            </div>
          </div>

          {/* Actions */}
          <div className="flex items-center justify-end space-x-3 pt-6 border-t border-gray-200">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-gray-700 bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors"
            >
              Annuler
            </button>
            <button
              type="submit"
              disabled={loading}
              className={`
                px-6 py-2 bg-signal-teal text-white rounded-lg hover:bg-signal-teal-dark 
                transition-colors disabled:opacity-50 disabled:cursor-not-allowed
                flex items-center space-x-2
              `}
            >
              {loading ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  <span>Création...</span>
                </>
              ) : (
                <span>Créer le site</span>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default SiteCreationModal;
