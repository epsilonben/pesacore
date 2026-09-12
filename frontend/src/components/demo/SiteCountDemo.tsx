import React, { useState } from 'react';
import SiteCountBadge from '../common/SiteCountBadge';

const SiteCountDemo: React.FC = () => {
  const [count, setCount] = useState(0);
  const [size, setSize] = useState<'sm' | 'md' | 'lg'>('md');
  const [variant, setVariant] = useState<'default' | 'info' | 'warning' | 'success'>('default');
  const [showIcon, setShowIcon] = useState(true);

  const sampleCounts = [0, 1, 5, 12, 25, 100];

  return (
    <div className="p-8 max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Démonstration du Composant SiteCountBadge</h1>
      
      {/* Contrôles interactifs */}
      <div className="bg-white p-6 rounded-lg border shadow-sm mb-8">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Contrôles</h2>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Nombre de sites
            </label>
            <input
              type="number"
              min="0"
              value={count}
              onChange={(e) => setCount(parseInt(e.target.value) || 0)}
              className="custom-form-field"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Taille
            </label>
            <select
              value={size}
              onChange={(e) => setSize(e.target.value as 'sm' | 'md' | 'lg')}
              className="custom-select"
            >
              <option value="sm">Petite (sm)</option>
              <option value="md">Moyenne (md)</option>
              <option value="lg">Grande (lg)</option>
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Variante
            </label>
            <select
              value={variant}
              onChange={(e) => setVariant(e.target.value as 'default' | 'info' | 'warning' | 'success')}
              className="custom-select"
            >
              <option value="default">Automatique</option>
              <option value="info">Information</option>
              <option value="warning">Avertissement</option>
              <option value="success">Succès</option>
            </select>
          </div>
          
          <div className="flex items-center">
            <input
              type="checkbox"
              id="showIcon"
              checked={showIcon}
              onChange={(e) => setShowIcon(e.target.checked)}
              className="mr-2"
            />
            <label htmlFor="showIcon" className="text-sm font-medium text-gray-700">
              Afficher l'icône
            </label>
          </div>
        </div>
        
        {/* Prévisualisation en temps réel */}
        <div className="mt-6 p-4 bg-gray-50 rounded-lg">
          <h3 className="font-medium text-gray-900 mb-3">Prévisualisation :</h3>
          <div className="flex items-center space-x-4">
            <SiteCountBadge
              count={count}
              size={size}
              variant={variant}
              showIcon={showIcon}
            />
          </div>
        </div>
      </div>

      {/* Exemples avec différents comptes */}
      <div className="bg-white p-6 rounded-lg border shadow-sm mb-8">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Exemples avec différents comptes</h2>
        
        <div className="space-y-4">
          {sampleCounts.map((sampleCount) => (
            <div key={sampleCount} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span className="text-sm font-medium text-gray-700">
                {sampleCount} site{sampleCount !== 1 ? 's' : ''}
              </span>
              <div className="flex items-center space-x-3">
                <SiteCountBadge count={sampleCount} size="sm" />
                <SiteCountBadge count={sampleCount} size="md" />
                <SiteCountBadge count={sampleCount} size="lg" />
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Exemples avec différentes variantes */}
      <div className="bg-white p-6 rounded-lg border shadow-sm mb-8">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Exemples avec différentes variantes</h2>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h3 className="font-medium text-gray-900 mb-3">Variante automatique (default)</h3>
            <div className="space-y-2">
              <SiteCountBadge count={0} size="md" />
              <SiteCountBadge count={5} size="md" />
            </div>
          </div>
          
          <div>
            <h3 className="font-medium text-gray-900 mb-3">Variante information (info)</h3>
            <div className="space-y-2">
              <SiteCountBadge count={0} size="md" variant="info" />
              <SiteCountBadge count={5} size="md" variant="info" />
            </div>
          </div>
          
          <div>
            <h3 className="font-medium text-gray-900 mb-3">Variante avertissement (warning)</h3>
            <div className="space-y-2">
              <SiteCountBadge count={0} size="md" variant="warning" />
              <SiteCountBadge count={5} size="md" variant="warning" />
            </div>
          </div>
          
          <div>
            <h3 className="font-medium text-gray-900 mb-3">Variante succès (success)</h3>
            <div className="space-y-2">
              <SiteCountBadge count={0} size="md" variant="success" />
              <SiteCountBadge count={5} size="md" variant="success" />
            </div>
          </div>
        </div>
      </div>

      {/* Utilisation dans différents contextes */}
      <div className="bg-white p-6 rounded-lg border shadow-sm">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Utilisation dans différents contextes</h2>
        
        <div className="space-y-6">
          {/* Contexte d'une carte tenant */}
          <div className="p-4 border border-gray-200 rounded-lg">
            <h3 className="font-medium text-gray-900 mb-3">Dans une carte tenant :</h3>
            <div className="flex items-center justify-between">
              <div>
                <h4 className="font-medium text-gray-900">Tenant ABC</h4>
                <p className="text-sm text-gray-600">Code: ABC123</p>
              </div>
              <SiteCountBadge count={8} size="sm" />
            </div>
          </div>
          
          {/* Contexte d'un tableau */}
          <div className="p-4 border border-gray-200 rounded-lg">
            <h3 className="font-medium text-gray-900 mb-3">Dans un tableau :</h3>
            <div className="overflow-x-auto">
              <table className="min-w-full">
                <thead>
                  <tr className="border-b border-gray-200">
                    <th className="text-left py-2 px-4 font-medium text-gray-700">Tenant</th>
                    <th className="text-left py-2 px-4 font-medium text-gray-700">Code</th>
                    <th className="text-left py-2 px-4 font-medium text-gray-700">Sites</th>
                    <th className="text-left py-2 px-4 font-medium text-gray-700">Statut</th>
                  </tr>
                </thead>
                <tbody>
                  <tr className="border-b border-gray-100">
                    <td className="py-2 px-4">Tenant Alpha</td>
                    <td className="py-2 px-4 font-mono">ALPHA</td>
                    <td className="py-2 px-4"><SiteCountBadge count={3} size="sm" /></td>
                    <td className="py-2 px-4"><span className="text-green-600">Actif</span></td>
                  </tr>
                  <tr className="border-b border-gray-100">
                    <td className="py-2 px-4">Tenant Beta</td>
                    <td className="py-2 px-4 font-mono">BETA</td>
                    <td className="py-2 px-4"><SiteCountBadge count={0} size="sm" /></td>
                    <td className="py-2 px-4"><span className="text-gray-600">Inactif</span></td>
                  </tr>
                  <tr>
                    <td className="py-2 px-4">Tenant Gamma</td>
                    <td className="py-2 px-4 font-mono">GAMMA</td>
                    <td className="py-2 px-4"><SiteCountBadge count={12} size="sm" /></td>
                    <td className="py-2 px-4"><span className="text-green-600">Actif</span></td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SiteCountDemo;
