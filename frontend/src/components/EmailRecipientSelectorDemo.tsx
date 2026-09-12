import React, { useState } from 'react';
import EmailRecipientSelector from './EmailRecipientSelector';

// Données de test pour démontrer tous les acteurs
const mockWeighingDetails = {
  client_info: {
    id: 1,
    nom: 'Client Test',
    email: 'client@test.com'
  },
  fournisseur_info: {
    id: 2,
    nom: 'Fournisseur Test',
    email: 'fournisseur@test.com'
  },
  exportateur_info: {
    id: 3,
    nom: 'Exportateur Test',
    email: 'exportateur@test.com'
  },
  chauffeur_info: {
    id: 4,
    nom: 'Dupont',
    prenom: 'Jean',
    email: 'chauffeur@test.com'
  },
  transporteur_info: {
    id: 5,
    nom: 'Transporteur Test',
    email: 'transporteur@test.com'
  },
  convoyeur_info: {
    id: 6,
    nom: 'Convoyeur Test',
    email: 'convoyeur@test.com'
  }
};

const EmailRecipientSelectorDemo: React.FC = () => {
  const [selectedActors, setSelectedActors] = useState<any[]>([]);
  const [selectedUsers, setSelectedUsers] = useState<any[]>([]);
  const [manualRecipients, setManualRecipients] = useState('');

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">Démonstration - Sélection des Acteurs de Pesée</h1>
      
      <div className="bg-white rounded-lg shadow-lg p-6">
        <EmailRecipientSelector
          weighingDetails={mockWeighingDetails}
          selectedActors={selectedActors}
          selectedUsers={selectedUsers}
          manualRecipients={manualRecipients}
          onActorsChange={setSelectedActors}
          onUsersChange={setSelectedUsers}
          onManualRecipientsChange={setManualRecipients}
        />
      </div>

      {/* Affichage des sélections */}
      <div className="mt-6 bg-gray-50 rounded-lg p-4">
        <h3 className="font-semibold mb-2">Acteurs sélectionnés :</h3>
        <div className="space-y-1">
          {selectedActors.map((actor, index) => (
            <div key={index} className="text-sm">
              • {actor.name} ({actor.type}) - {actor.email}
            </div>
          ))}
        </div>
        
        <h3 className="font-semibold mb-2 mt-4">Utilisateurs sélectionnés :</h3>
        <div className="space-y-1">
          {selectedUsers.map((user, index) => (
            <div key={index} className="text-sm">
              • {user.first_name} {user.last_name} - {user.email}
            </div>
          ))}
        </div>
        
        {manualRecipients && (
          <>
            <h3 className="font-semibold mb-2 mt-4">Destinataires manuels :</h3>
            <div className="text-sm">{manualRecipients}</div>
          </>
        )}
      </div>
    </div>
  );
};

export default EmailRecipientSelectorDemo;
