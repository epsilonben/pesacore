#!/usr/bin/env python3
"""
Script de test simple pour l'API des fournisseurs via Docker
"""

import requests
import json

# Configuration de l'API (via Docker)
BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/weighing/api/fournisseurs/"

def test_fournisseurs_api():
    """Test de l'API des fournisseurs"""
    print("🧪 Test de l'API des fournisseurs")
    print("=" * 50)
    
    # Test 1: Récupérer la liste des fournisseurs
    print("\n1️⃣ Test de récupération des fournisseurs...")
    try:
        response = requests.get(API_URL)
        print(f"Status: {response.status_code}")
        print(f"Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Succès! {data.get('count', 0)} fournisseurs trouvés")
            if data.get('results'):
                for fournisseur in data['results'][:3]:  # Afficher les 3 premiers
                    print(f"   - {fournisseur.get('nom', 'N/A')} ({fournisseur.get('contact', 'N/A')})")
        else:
            print(f"❌ Erreur HTTP: {response.status_code}")
            print(f"   Réponse: {response.text}")
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
    
    # Test 2: Créer un fournisseur de test
    print("\n2️⃣ Test de création d'un fournisseur...")
    test_fournisseur = {
        "nom": "Fournisseur Test Docker",
        "adresse": "123 Rue Test Docker, Ville Test",
        "contact": "Contact Test",
        "email": "test.docker@fournisseur.com",
        "coopérative": "Coopérative Test",
        "certifications": []
    }
    
    try:
        response = requests.post(API_URL, json=test_fournisseur)
        print(f"Status: {response.status_code}")
        print(f"Headers: {dict(response.headers)}")
        
        if response.status_code in [200, 201]:
            data = response.json()
            fournisseur_id = data.get('id')
            print(f"✅ Fournisseur créé avec succès! ID: {fournisseur_id}")
            print(f"   Nom: {data.get('nom')}")
            print(f"   Contact: {data.get('contact')}")
            
            # Test 3: Récupérer le fournisseur créé
            print(f"\n3️⃣ Test de récupération du fournisseur {fournisseur_id}...")
            get_response = requests.get(f"{API_URL}{fournisseur_id}/")
            if get_response.status_code == 200:
                fournisseur_data = get_response.json()
                print(f"✅ Fournisseur récupéré: {fournisseur_data.get('nom')}")
                
                # Test 4: Modifier le fournisseur
                print(f"\n4️⃣ Test de modification du fournisseur {fournisseur_id}...")
                update_data = {"nom": "Fournisseur Test Docker Modifié"}
                update_response = requests.patch(f"{API_URL}{fournisseur_id}/", json=update_data)
                if update_response.status_code == 200:
                    updated_fournisseur = update_response.json()
                    print(f"✅ Fournisseur modifié: {updated_fournisseur.get('nom')}")
                    
                    # Test 5: Supprimer le fournisseur
                    print(f"\n5️⃣ Test de suppression du fournisseur {fournisseur_id}...")
                    delete_response = requests.delete(f"{API_URL}{fournisseur_id}/")
                    if delete_response.status_code == 204:
                        print("✅ Fournisseur supprimé avec succès!")
                    else:
                        print(f"❌ Erreur lors de la suppression: {delete_response.status_code}")
                else:
                    print(f"❌ Erreur lors de la modification: {update_response.status_code}")
            else:
                print(f"❌ Erreur lors de la récupération: {get_response.status_code}")
        else:
            print(f"❌ Erreur lors de la création: {response.status_code}")
            print(f"   Réponse: {response.text}")
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
    
    print("\n🎉 Tests terminés!")

if __name__ == "__main__":
    test_fournisseurs_api()
