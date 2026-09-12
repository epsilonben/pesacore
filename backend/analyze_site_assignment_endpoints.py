#!/usr/bin/env python3
"""
Script pour analyser tous les endpoints d'assignation de sites et identifier les doublons.
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.urls import get_resolver
from django.urls.resolvers import URLPattern, URLResolver

def analyze_urls():
    """Analyser tous les URLs et identifier les endpoints d'assignation de sites"""
    print("🔍 Analyse des endpoints d'assignation de sites...")
    print("=" * 60)
    
    # Récupérer le resolver principal
    resolver = get_resolver()
    
    # Endpoints trouvés
    site_assignment_endpoints = []
    
    def extract_urls(url_patterns, prefix=""):
        """Extraire récursivement tous les URLs"""
        for pattern in url_patterns:
            if hasattr(pattern, 'url_patterns'):
                # C'est un URLResolver (include)
                new_prefix = prefix + str(pattern.pattern)
                extract_urls(pattern.url_patterns, new_prefix)
            elif hasattr(pattern, 'pattern'):
                # C'est un URLPattern
                full_url = prefix + str(pattern.pattern)
                name = pattern.name if hasattr(pattern, 'name') else 'N/A'
                callback = pattern.callback if hasattr(pattern, 'callback') else 'N/A'
                
                # Vérifier si c'est un endpoint d'assignation de sites
                if any(keyword in full_url.lower() for keyword in ['assign', 'site', 'user']):
                    site_assignment_endpoints.append({
                        'url': full_url,
                        'name': name,
                        'callback': str(callback),
                        'prefix': prefix
                    })
    
    # Extraire tous les URLs
    extract_urls(resolver.url_patterns)
    
    # Grouper par fonctionnalité
    print("📊 Endpoints d'assignation de sites trouvés :")
    print("-" * 60)
    
    # Assignation d'utilisateurs à des sites
    print("\n🏷️  ASSIGNATION UTILISATEUR → SITE :")
    assign_endpoints = [ep for ep in site_assignment_endpoints if 'assign' in ep['url'].lower()]
    for ep in assign_endpoints:
        print(f"   • {ep['url']}")
        print(f"     - Nom: {ep['name']}")
        print(f"     - Callback: {ep['callback']}")
        print(f"     - Préfixe: {ep['prefix']}")
        print()
    
    # Suppression d'assignations
    print("\n🗑️  SUPPRESSION D'ASSIGNATIONS :")
    remove_endpoints = [ep for ep in site_assignment_endpoints if 'remove' in ep['url'].lower()]
    for ep in remove_endpoints:
        print(f"   • {ep['url']}")
        print(f"     - Nom: {ep['name']}")
        print(f"     - Callback: {ep['callback']}")
        print(f"     - Préfixe: {ep['prefix']}")
        print()
    
    # Gestion des sites par défaut
    print("\n⭐ SITE PAR DÉFAUT :")
    default_endpoints = [ep for ep in site_assignment_endpoints if 'default' in ep['url'].lower()]
    for ep in default_endpoints:
        print(f"   • {ep['url']}")
        print(f"     - Nom: {ep['name']}")
        print(f"     - Callback: {ep['callback']}")
        print(f"     - Préfixe: {ep['prefix']}")
        print()
    
    # Listage des assignations
    print("\n📋 LISTAGE DES ASSIGNATIONS :")
    list_endpoints = [ep for ep in site_assignment_endpoints if any(keyword in ep['url'].lower() for keyword in ['list', 'detail', 'sites'])]
    for ep in list_endpoints:
        print(f"   • {ep['url']}")
        print(f"     - Nom: {ep['name']}")
        print(f"     - Callback: {ep['callback']}")
        print(f"     - Préfixe: {ep['prefix']}")
        print()
    
    # Analyse des doublons
    print("\n🚨 ANALYSE DES DOUBLONS ET INCOHÉRENCES :")
    print("-" * 60)
    
    # Vérifier les doublons de noms
    names = [ep['name'] for ep in site_assignment_endpoints if ep['name'] != 'N/A']
    duplicate_names = [name for name in set(names) if names.count(name) > 1]
    
    if duplicate_names:
        print("❌ Noms d'endpoints dupliqués :")
        for name in duplicate_names:
            duplicates = [ep for ep in site_assignment_endpoints if ep['name'] == name]
            print(f"   • {name}:")
            for dup in duplicates:
                print(f"     - {dup['url']} (Préfixe: {dup['prefix']})")
    else:
        print("✅ Aucun nom d'endpoint dupliqué")
    
    # Vérifier les patterns similaires
    print("\n🔍 Patterns d'URLs similaires :")
    url_patterns = [ep['url'] for ep in site_assignment_endpoints]
    
    # Grouper par pattern similaire
    similar_patterns = {}
    for url in url_patterns:
        # Normaliser l'URL pour la comparaison
        normalized = url.replace('<int:', '<id:').replace('<str:', '<id:').replace('<slug:', '<id:')
        if normalized not in similar_patterns:
            similar_patterns[normalized] = []
        similar_patterns[normalized].append(url)
    
    for pattern, urls in similar_patterns.items():
        if len(urls) > 1:
            print(f"   • Pattern: {pattern}")
            for url in urls:
                print(f"     - {url}")
    
    # Recommandations
    print("\n💡 RECOMMANDATIONS POUR L'UNIFORMISATION :")
    print("-" * 60)
    
    print("1. 🎯 Standardiser la structure des URLs :")
    print("   • /api/v1/users/{user_id}/assignments/ (CRUD complet)")
    print("   • /api/v1/users/{user_id}/assignments/{assignment_id}/")
    print("   • /api/v1/users/{user_id}/assignments/{assignment_id}/set-default/")
    
    print("\n2. 🔄 Éliminer les endpoints redondants :")
    print("   • Garder seulement les endpoints dans administration/urls.py")
    print("   • Supprimer les endpoints dans sitesmgmt/urls.py")
    
    print("\n3. 📝 Uniformiser les noms :")
    print("   • user-site-assignment (pour les assignations)")
    print("   • user-site-session (pour les sessions)")
    print("   • user-site-default (pour le site par défaut)")
    
    print("\n4. 🏗️  Restructurer l'architecture :")
    print("   • Centraliser dans l'app 'administration'")
    print("   • Utiliser des ViewSets cohérents")
    print("   • Standardiser les sérialiseurs")
    
    return site_assignment_endpoints

if __name__ == '__main__':
    endpoints = analyze_urls()
    print(f"\n🎯 Total d'endpoints d'assignation de sites analysés : {len(endpoints)}")
