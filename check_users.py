#!/usr/bin/env python3
"""
Script pour vérifier les utilisateurs disponibles
"""
import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model

def check_users():
    User = get_user_model()
    
    print('🔍 Utilisateurs disponibles:')
    users = User.objects.all()[:10]
    
    if not users:
        print('  ⚠️ Aucun utilisateur trouvé')
        return
    
    for user in users:
        print(f'  - {user.username} (ID: {user.id}, Actif: {user.is_active})')
        
    # Vérifier s'il y a un superutilisateur
    superusers = User.objects.filter(is_superuser=True)
    if superusers:
        print(f'\n👑 Superutilisateurs: {superusers.count()}')
        for su in superusers:
            print(f'  - {su.username}')

if __name__ == "__main__":
    check_users()
