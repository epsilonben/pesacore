#!/usr/bin/env python
"""
Test minimal pour vérifier que Django peut démarrer.
"""
import os
import sys
import django

# Configuration minimale
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
os.environ.setdefault('PYTHONPATH', '/app/src')

# Ajouter le chemin src
sys.path.insert(0, '/app/src')

try:
    django.setup()
    print("✅ Django s'est initialisé avec succès!")
    
    # Test d'import des modèles
    from sitesmgmt.models import Tenant, Site, UserSite
    print("✅ Modèles multisite importés avec succès!")
    
    # Test d'import des vues
    from sitesmgmt.views import MySitesView, ActiveSiteView
    print("✅ Vues multisite importées avec succès!")
    
    print("\n🎉 Tous les tests sont passés! Django est prêt.")
    
except Exception as e:
    print(f"❌ Erreur lors de l'initialisation de Django: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
