import React, { useState } from 'react';
import LogoUpload from '../common/LogoUpload';
import LogoDisplay from '../common/LogoDisplay';

const LogoDemo: React.FC = () => {
  const [currentLogo, setCurrentLogo] = useState<string | null>(null);
  const [logoFile, setLogoFile] = useState<File | null>(null);

  const handleLogoChange = (file: File | null, logoUrl?: string) => {
    setLogoFile(file);
    setCurrentLogo(logoUrl || null);
  };

  return (
    <div className="p-8 max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Démonstration des Composants Logo</h1>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Section LogoUpload */}
        <div className="bg-white p-6 rounded-lg border shadow-sm">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">LogoUpload</h2>
          <p className="text-gray-600 mb-4">
            Composant pour uploader et prévisualiser des logos avec drag & drop.
          </p>
          
          <LogoUpload
            currentLogo={currentLogo}
            onLogoChange={handleLogoChange}
            size="lg"
          />
          
          <div className="mt-4 p-3 bg-gray-50 rounded-md">
            <h3 className="font-medium text-gray-900 mb-2">État actuel :</h3>
            <p className="text-sm text-gray-600">
              <strong>Fichier :</strong> {logoFile ? logoFile.name : 'Aucun fichier sélectionné'}
            </p>
            <p className="text-sm text-gray-600">
              <strong>URL :</strong> {currentLogo ? 'Prévisualisation active' : 'Aucune prévisualisation'}
            </p>
          </div>
        </div>

        {/* Section LogoDisplay */}
        <div className="bg-white p-6 rounded-lg border shadow-sm">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">LogoDisplay</h2>
          <p className="text-gray-600 mb-4">
            Composant pour afficher des logos avec différentes tailles et options.
          </p>
          
          <div className="space-y-4">
            <div>
              <h3 className="font-medium text-gray-900 mb-2">Taille XS</h3>
              <LogoDisplay
                logoUrl={currentLogo}
                alt="Logo démo XS"
                size="xs"
                bordered
              />
            </div>
            
            <div>
              <h3 className="font-medium text-gray-900 mb-2">Taille SM</h3>
              <LogoDisplay
                logoUrl={currentLogo}
                alt="Logo démo SM"
                size="sm"
                bordered
              />
            </div>
            
            <div>
              <h3 className="font-medium text-gray-900 mb-2">Taille MD</h3>
              <LogoDisplay
                logoUrl={currentLogo}
                alt="Logo démo MD"
                size="md"
                bordered
              />
            </div>
            
            <div>
              <h3 className="font-medium text-gray-900 mb-2">Taille LG</h3>
              <LogoDisplay
                logoUrl={currentLogo}
                alt="Logo démo LG"
                size="lg"
                bordered
              />
            </div>
            
            <div>
              <h3 className="font-medium text-gray-900 mb-2">Taille XL</h3>
              <LogoDisplay
                logoUrl={currentLogo}
                alt="Logo démo XL"
                size="xl"
                bordered
              />
            </div>
          </div>
          
          <div className="mt-4 p-3 bg-gray-50 rounded-md">
            <h3 className="font-medium text-gray-900 mb-2">Options disponibles :</h3>
            <ul className="text-sm text-gray-600 space-y-1">
              <li>• <code>size</code> : xs, sm, md, lg, xl</li>
              <li>• <code>bordered</code> : true/false</li>
              <li>• <code>rounded</code> : true/false</li>
              <li>• <code>fallbackIcon</code> : true/false</li>
            </ul>
          </div>
        </div>
      </div>

      {/* Section d'utilisation */}
      <div className="mt-8 bg-blue-50 p-6 rounded-lg border border-blue-200">
        <h2 className="text-xl font-semibold text-blue-900 mb-4">Comment utiliser</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h3 className="font-medium text-blue-900 mb-2">LogoUpload</h3>
            <pre className="text-sm text-blue-800 bg-blue-100 p-3 rounded overflow-x-auto">
{`<LogoUpload
  currentLogo={logoUrl}
  onLogoChange={handleLogoChange}
  size="md"
  className="max-w-xs"
/>`}
            </pre>
          </div>
          
          <div>
            <h3 className="font-medium text-blue-900 mb-2">LogoDisplay</h3>
            <pre className="text-sm text-blue-800 bg-blue-100 p-3 rounded overflow-x-auto">
{`<LogoDisplay
  logoUrl={logoUrl}
  alt="Description du logo"
  size="md"
  bordered
  rounded
/>`}
            </pre>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LogoDemo;
