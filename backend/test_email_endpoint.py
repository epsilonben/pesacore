#!/usr/bin/env python3
"""
Script de test pour vérifier l'endpoint d'envoi d'email
"""
import os
import sys
import django
import requests
import json

# Ajouter le répertoire src au path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.base')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import AccessToken

User = get_user_model()

def test_email_endpoint():
    print("Test de l'endpoint d'envoi d'email...")
    print("=" * 50)
    
    try:
        # Créer un client de test
        client = Client()
        
        # Obtenir un utilisateur pour le token
        user = User.objects.first()
        if not user:
            print("Aucun utilisateur trouvé dans la base de données")
            return
            
        # Créer un token JWT
        token = AccessToken.for_user(user)
        
        # Headers avec authentification
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        # Données de test pour l'email
        test_data = {
            'weighing_id': 1,  # ID d'une pesée existante
            'recipients': ['test@example.com'],
            'cc': [],
            'bcc': [],
            'subject': 'Test Email - Pont Bascule',
            'message': 'Ceci est un email de test.',
            'pdf_content': 'dGVzdCBwZGYgY29udGVudA==',  # Base64 pour "test pdf content"
            'pdf_filename': 'test_ticket.html'
        }
        
        # URL de l'endpoint
        url = '/api/v1/weighing/api/emails/send_email/'
        
        print(f"URL testée: {url}")
        print(f"Utilisateur: {user.username}")
        print(f"Token: {str(token)[:20]}...")
        print()
        
        # Test de l'endpoint
        response = client.post(
            url,
            data=json.dumps(test_data),
            content_type='application/json',
            headers=headers
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.content.decode()}")
        
        if response.status_code == 200 or response.status_code == 201:
            print("✅ Endpoint accessible !")
        elif response.status_code == 404:
            print("❌ Endpoint non trouvé (404)")
        elif response.status_code == 405:
            print("❌ Méthode non autorisée (405)")
        else:
            print(f"⚠️ Réponse inattendue: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        print(f"Type: {type(e).__name__}")

if __name__ == "__main__":
    test_email_endpoint()
