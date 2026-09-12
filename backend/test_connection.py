#!/usr/bin/env python
"""
Script de diagnostic automatique pour le système de connexion
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

# Utiliser le bon modèle utilisateur
from django.conf import settings
User = settings.AUTH_USER_MODEL
if isinstance(User, str):
    from django.apps import apps
    User = apps.get_model(User)

from django.contrib.auth import authenticate
from django.test import Client
from django.urls import reverse

def test_user_exists():
    """Test 1: Vérifier l'existence de l'utilisateur"""
    print("🔍 TEST 1: Vérification de l'utilisateur")
    print("=" * 50)
    
    try:
        user = User.objects.filter(username='epsilonben').first()
        if user:
            print(f"✅ Utilisateur trouvé: {user.username}")
            print(f" Email: {user.email}")
            print(f" Nom complet: {user.first_name} {user.last_name}")
            print(f"📅 Date de création: {user.date_joined}")
            print(f" Dernière connexion: {user.last_login}")
            return user
        else:
            print("❌ Utilisateur 'epsilonben' non trouvé")
            print("📋 Utilisateurs disponibles:")
            for u in User.objects.all():
                print(f"  - {u.username} ({u.email})")
            return None
    except Exception as e:
        print(f"❌ Erreur lors de la vérification: {e}")
        return None

def test_user_credentials(user):
    """Test 2: Vérifier les credentials"""
    print("\n🔐 TEST 2: Vérification des credentials")
    print("=" * 50)
    
    if not user:
        print("⚠️ Impossible de tester les credentials - utilisateur non trouvé")
        return False
    
    try:
        is_valid = user.check_password('@Adepsilon01')
        print(f"🔑 Vérification du mot de passe: {'✅ Valide' if is_valid else '❌ Invalide'}")
        
        if is_valid:
            auth_user = authenticate(username='epsilonben', password='@Adepsilon01')
            print(f"🔐 Authentification Django: {'✅ Réussie' if auth_user else '❌ Échouée'}")
            return auth_user is not None
        return False
    except Exception as e:
        print(f"❌ Erreur lors de la vérification des credentials: {e}")
        return False

def test_2fa_models():
    """Test 3: Vérifier les modèles 2FA"""
    print("\n📱 TEST 3: Vérification des modèles 2FA")
    print("=" * 50)
    
    try:
        from authentication.models import TwoFactorAuth, EmailVerificationCode, LoginAttempt
        print("✅ Modèles 2FA disponibles")
        
        # Compter les instances
        two_factor_count = TwoFactorAuth.objects.count()
        email_codes_count = EmailVerificationCode.objects.count()
        login_attempts_count = LoginAttempt.objects.count()
        
        print(f"🔐 Profils 2FA: {two_factor_count}")
        print(f"📧 Codes de vérification: {email_codes_count}")
        print(f"📝 Tentatives de connexion: {login_attempts_count}")
        
        return True
    except ImportError as e:
        print(f"❌ Erreur d'import des modèles 2FA: {e}")
        return False
    except Exception as e:
        print(f"❌ Erreur lors de la vérification des modèles: {e}")
        return False

def test_2fa_services():
    """Test 4: Vérifier les services 2FA"""
    print("\n⚙️ TEST 4: Vérification des services 2FA")
    print("=" * 50)
    
    try:
        from authentication.services import LoginSecurityService, EmailVerificationService
        print("✅ Services 2FA disponibles")
        
        # Test du service de sécurité
        user = User.objects.filter(username='epsilonben').first()
        if user:
            ip_address = '127.0.0.1'
            should_require_2fa = LoginSecurityService.should_require_2fa(user, ip_address)
            print(f"🔒 2FA requis pour {user.username}: {should_require_2fa}")
        
        return True
    except ImportError as e:
        print(f"❌ Erreur d'import des services 2FA: {e}")
        return False
    except Exception as e:
        print(f"❌ Erreur lors de la vérification des services: {e}")
        return False

def test_api_endpoint():
    """Test 5: Tester l'endpoint API de connexion"""
    print("\n TEST 5: Test de l'endpoint API")
    print("=" * 50)
    
    try:
        client = Client()
        url = '/api/v1/auth/login/'
        
        # Test avec des données valides
        data = {
            'username': 'epsilonben',
            'password': '@Adepsilon01'
        }
        
        response = client.post(url, data, content_type='application/json')
        print(f"📡 URL testée: {url}")
        print(f"📊 Statut de la réponse: {response.status_code}")
        print(f"📄 Contenu de la réponse: {response.content.decode()[:200]}...")
        
        if response.status_code == 200:
            print("✅ Endpoint API accessible et fonctionnel")
            return True
        else:
            print(f"❌ Endpoint API retourne une erreur: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur lors du test de l'API: {e}")
        return False

def test_urls_configuration():
    """Test 6: Vérifier la configuration des URLs"""
    print("\n🔗 TEST 6: Vérification de la configuration des URLs")
    print("=" * 50)
    
    try:
        from django.urls import reverse, NoReverseMatch
        
        # Test des URLs principales
        urls_to_test = [
            'authentication:login',
            'authentication:verify_two_factor',
            'authentication:user_profile',
        ]
        
        for url_name in urls_to_test:
            try:
                url = reverse(url_name)
                print(f"✅ {url_name}: {url}")
            except NoReverseMatch:
                print(f"❌ {url_name}: URL non trouvée")
        
        return True
    except Exception as e:
        print(f"❌ Erreur lors de la vérification des URLs: {e}")
        return False

# ... existing code ...

def main():
    """Fonction principale de diagnostic"""
    print(" DIAGNOSTIC AUTOMATIQUE DU SYSTÈME DE CONNEXION")
    print("=" * 60)
    
    results = {}
    
    # Exécuter tous les tests
    results['user_exists'] = test_user_exists()
    user = User.objects.filter(username='epsilonben').first()
    results['credentials'] = test_user_credentials(user)
    results['2fa_models'] = test_2fa_models()
    results['2fa_services'] = test_2fa_services()
    results['api_endpoint'] = test_api_endpoint()
    results['urls_config'] = test_urls_configuration()
    
    # Résumé des résultats
    print("\n📊 RÉSUMÉ DES TESTS")
    print("=" * 60)
    
    for test_name, result in results.items():
        # Corriger le problème de type
        if result is None:
            result = False
        status = "✅ RÉUSSI" if result else "❌ ÉCHOUÉ"
        print(f"{test_name.replace('_', ' ').title()}: {status}")
    
    # Corriger le calcul du score
    success_count = sum(1 for result in results.values() if result)
    total_count = len(results)
    
    print(f"\n🎯 SCORE GLOBAL: {success_count}/{total_count} tests réussis")
    
    if success_count == total_count:
        print("🎉 Tous les tests sont passés ! Le système de connexion fonctionne parfaitement.")
    else:
        print("⚠️ Certains tests ont échoué. Vérifiez les erreurs ci-dessus.")
    
    return results

# ... existing code ...

if __name__ == '__main__':
    main()