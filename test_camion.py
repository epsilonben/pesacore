from weighing.models import Camion
from weighing.serializers import CamionSerializer

# Test avec immatriculation non-standard (comme FC001)
test_data = {
    'immatriculation': 'FC001',
    'type_vehicule': 'Vanette',
    'marque': 'Test Marque',
    'modele': '',
    'capacite': 1000,
    'proprietaire': '',
    'nombre_passages': 0,
    'tare_theorique': None
}

# Test de sérialisation
serializer = CamionSerializer(data=test_data)
if serializer.is_valid():
    camion = serializer.save()
    print('Camion créé avec succès:')
    print(f'ID: {camion.id}')
    print(f'Immatriculation: {camion.immatriculation}')
    print(f'Type: {camion.type_vehicule}')
    print(f'Modele: "{camion.modele}"')
    print(f'Proprietaire: "{camion.proprietaire}"')
    print('Données sérialisées:', CamionSerializer(camion).data)
    
    # Nettoyer
    camion.delete()
    print('Camion de test supprimé')
else:
    print('Erreurs de validation:', serializer.errors)
