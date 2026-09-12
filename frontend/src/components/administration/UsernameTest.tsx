import React, { useState } from 'react';
import { Lightbulb } from 'lucide-react';

const UsernameTest: React.FC = () => {
  const [prenom, setPrenom] = useState('');
  const [nom, setNom] = useState('');
  const [generatedUsername, setGeneratedUsername] = useState('');

  // Fonction pour générer un nom d'utilisateur basé sur le prénom et le nom
  const generateUsername = (prenom: string, nom: string) => {
    if (!prenom || !nom || prenom.trim().length < 2 || nom.trim().length < 2) return '';
    
    // Nettoyer et traiter le prénom (prendre le dernier s'il y en a plusieurs)
    const prenoms = prenom.trim().split(/\s+/).filter(p => p.length > 0);
    const dernierPrenom = prenoms[prenoms.length - 1] || '';
    const prenomClean = dernierPrenom.toLowerCase().replace(/[^a-zA-Z0-9]/g, '');
    
    // Nettoyer le nom de famille
    const nomClean = nom.trim().toLowerCase().replace(/[^a-zA-Z0-9]/g, '');
    
    if (prenomClean && nomClean) {
      return `${prenomClean}.${nomClean}`;
    }
    
    return '';
  };

  const handleGenerate = () => {
    const username = generateUsername(prenom, nom);
    setGeneratedUsername(username);
  };

  const testCases = [
    { prenom: 'Jean', nom: 'Dupont' },
    { prenom: 'Marie-Claire', nom: 'Martin' },
    { prenom: 'Pierre', nom: 'Jean Durand' },
    { prenom: 'Sophie', nom: 'Anne-Marie Leroy' },
    { prenom: 'Li', nom: 'Wang' },
    { prenom: 'Jean-Pierre', nom: 'Dupont-Martin' },
    { prenom: 'Jean Pierre', nom: 'Dupont' },
    { prenom: 'Marie Claire Anne', nom: 'Martin' },
    { prenom: 'A', nom: 'B' },
    { prenom: 'Jean', nom: '' }
  ];

  return (
    <div className="max-w-4xl mx-auto p-6 space-y-6">
      <div className="bg-white rounded-2xl border shadow-sm p-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">Test de Génération des Noms d'Utilisateur</h2>
        
        {/* Test manuel */}
        <div className="space-y-4 mb-8">
          <h3 className="text-lg font-semibold text-gray-800">Test Manuel</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-3">
            <input
              type="text"
              value={prenom}
              onChange={(e) => setPrenom(e.target.value)}
              placeholder="Prénom (ex: Jean)"
              className="rounded-lg border px-3 py-2 focus:ring-2 focus:ring-blue-500/40 focus:border-blue-500"
            />
            <input
              type="text"
              value={nom}
              onChange={(e) => setNom(e.target.value)}
              placeholder="Nom de famille (ex: Dupont)"
              className="rounded-lg border px-3 py-2 focus:ring-2 focus:ring-blue-500/40 focus:border-blue-500"
            />
          </div>
          <div className="flex justify-center">
            <button
              onClick={handleGenerate}
              className="inline-flex items-center gap-2 rounded-lg px-4 py-2 font-medium bg-blue-100 text-blue-700 hover:bg-blue-200 border border-blue-300 transition-colors"
            >
              <Lightbulb className="h-4 w-4" />
              Générer le nom d'utilisateur
            </button>
          </div>
          
          {generatedUsername && (
            <div className="p-3 bg-green-50 border border-green-200 rounded-lg">
              <p className="text-sm text-green-800">
                <strong>Nom d'utilisateur généré :</strong> 
                <code className="ml-2 bg-green-100 px-2 py-1 rounded font-mono">{generatedUsername}</code>
              </p>
            </div>
          )}
        </div>

        {/* Cas de test */}
        <div className="space-y-4">
          <h3 className="text-lg font-semibold text-gray-800">Cas de Test Automatiques</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {testCases.map((testCase, index) => (
              <div key={index} className="p-4 border rounded-lg bg-gray-50">
                <div className="grid grid-cols-2 gap-2 mb-2">
                  <div>
                    <span className="text-sm font-medium text-gray-700">Prénom :</span>
                    <span className="text-sm text-gray-600 ml-2">{testCase.prenom || '-'}</span>
                  </div>
                  <div>
                    <span className="text-sm font-medium text-gray-700">Nom :</span>
                    <span className="text-sm text-gray-600 ml-2">{testCase.nom || '-'}</span>
                  </div>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-700">Username :</span>
                  <code className="text-sm bg-white px-2 py-1 rounded border font-mono">
                    {generateUsername(testCase.prenom, testCase.nom) || 'Invalide'}
                  </code>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Règles de validation */}
        <div className="mt-8 p-4 bg-blue-50 border border-blue-200 rounded-lg">
          <h3 className="text-lg font-semibold text-blue-800 mb-3">Règles de Validation</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
            <div>
              <h4 className="font-medium text-blue-700 mb-2">✅ Caractères autorisés :</h4>
              <ul className="text-blue-600 space-y-1">
                <li>• Lettres : a-z, A-Z</li>
                <li>• Chiffres : 0-9</li>
                <li>• Points : . (pour séparer)</li>
              </ul>
            </div>
            <div>
              <h4 className="font-medium text-blue-700 mb-2">❌ Caractères interdits :</h4>
              <ul className="text-blue-600 space-y-1">
                <li>• Espaces</li>
                <li>• Tirets (-)</li>
                <li>• Caractères spéciaux</li>
                <li>• Accents</li>
              </ul>
            </div>
          </div>
          <div className="mt-3 text-blue-600">
            <strong>Longueur :</strong> Minimum 5 caractères, maximum 50 caractères
          </div>
        </div>
      </div>
    </div>
  );
};

export default UsernameTest;
