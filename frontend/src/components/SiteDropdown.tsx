import React, { useState, useRef, useEffect } from 'react';
import { useTenant } from '@/contexts/TenantContext';
import type { Site } from '@/services/sites';
import { ChevronDownIcon, MapPinIcon } from '@heroicons/react/24/outline';

interface SiteDropdownProps {
  className?: string;
}

const SiteDropdown: React.FC<SiteDropdownProps> = ({ className = '' }) => {
  const { activeTenant, activeSite, availableSites, switchSite, isLoading, error } = useTenant();
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  // Fermer le dropdown quand on clique à l'extérieur
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, []);

  const handleSiteSelect = (siteCode: string) => {
    switchSite(siteCode);
    setIsOpen(false);
  };

  if (isLoading) {
    return (
      <div className={`animate-pulse bg-gray-200 h-10 w-32 rounded ${className}`}></div>
    );
  }

  if (error) {
    return (
      <div className={`text-red-600 text-sm ${className}`}>
        <span className="font-semibold">Erreur:</span> {error}
      </div>
    );
  }

  if (!activeTenant || !activeSite || availableSites.length === 0) {
    return (
      <div className={`text-gray-500 text-sm ${className}`}>
        Aucun site disponible
      </div>
    );
  }

  return (
    <div className={`relative ${className}`} ref={dropdownRef}>
      {/* Bouton dropdown */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center space-x-2 px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition-colors"
      >
        <MapPinIcon className="h-4 w-4 text-gray-400" />
        <span className="text-sm font-medium text-gray-700 truncate max-w-32">
          {activeSite.name}
        </span>
        <ChevronDownIcon className={`h-4 w-4 text-gray-400 transition-transform ${isOpen ? 'rotate-180' : ''}`} />
      </button>

      {/* Dropdown menu */}
      {isOpen && (
        <div className="absolute top-full left-0 mt-1 w-full bg-white border border-gray-300 rounded-md shadow-lg z-50 max-h-60 overflow-y-auto">
          <div className="py-1">
            {/* Header avec info tenant */}
            <div className="px-3 py-2 bg-gray-50 border-b border-gray-200">
              <div className="text-xs font-medium text-gray-500">Tenant</div>
              <div className="text-sm font-semibold text-gray-900">{activeTenant.name}</div>
              <div className="text-xs text-gray-500">({activeTenant.code})</div>
            </div>
            
            {/* Liste des sites */}
            {availableSites.map((site: Site) => (
              <button
                key={site.code}
                onClick={() => handleSiteSelect(site.code)}
                className={`w-full text-left px-3 py-2 text-sm hover:bg-gray-100 transition-colors ${
                  site.code === activeSite.code 
                    ? 'bg-indigo-50 text-indigo-700 font-medium' 
                    : 'text-gray-700'
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <div className={`w-2 h-2 rounded-full ${site.is_active ? 'bg-green-500' : 'bg-red-500'}`}></div>
                    <span className="truncate">{site.name}</span>
                  </div>
                  <span className="text-xs text-gray-500 ml-2">({site.code})</span>
                </div>
                {site.is_default && (
                  <div className="text-xs text-indigo-600 mt-1">Site par défaut</div>
                )}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default SiteDropdown;
