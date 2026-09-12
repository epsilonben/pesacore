#!/usr/bin/env python
"""
Serveur WSGI simple pour Django.
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
os.environ.setdefault('PYTHONPATH', '/app/src')

# Ajouter le chemin src
sys.path.insert(0, '/app/src')

# Initialiser Django
django.setup()

# Importer l'application WSGI
from core.wsgi import application

if __name__ == '__main__':
    from wsgiref.simple_server import make_server
    
    # Créer le serveur
    httpd = make_server('0.0.0.0', 8000, application)
    print("🚀 Serveur WSGI démarré sur http://0.0.0.0:8000/")
    print("📁 Interface d'administration: http://localhost:8000/admin/")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du serveur...")
        httpd.shutdown()
