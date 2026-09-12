#!/usr/bin/env python3
"""
Script pour corriger les noms d'URL dans les fichiers de test.
"""
import os
import re

def fix_url_names():
    """Corrige les noms d'URL dans les fichiers de test."""
    
    # Fichiers à corriger
    test_files = [
        'src/weighing/tests/test_endpoints.py',
        'src/weighing/tests/test_frontend_integration.py',
    ]
    
    for file_path in test_files:
        if os.path.exists(file_path):
            print(f"Correction de {file_path}...")
            
            # Lire le fichier
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Corrections spécifiques pour les noms d'URL
            corrections = [
                # Corriger les noms d'URL pour Pesée
                (r'weighing:pesee-list', 'weighing:pesees-list'),
                (r'weighing:pesee-detail', 'weighing:pesees-detail'),
                (r'weighing:pesee-marquer-completee', 'weighing:pesee-marquer-completee'),
                (r'weighing:pesee-ajouter-observation', 'weighing:pesee-ajouter-observation'),
                (r'weighing:pesee-refuser', 'weighing:pesee-refuser'),
                (r'weighing:pesees-en-attente-tare', 'weighing:pesees-en-attente-tare'),
                (r'weighing:pesees-statistiques', 'weighing:pesees-statistiques'),
            ]
            
            # Appliquer les corrections
            original_content = content
            for old_pattern, new_pattern in corrections:
                content = re.sub(old_pattern, new_pattern, content)
            
            # Écrire le fichier corrigé
            if content != original_content:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"  ✅ {file_path} corrigé")
            else:
                print(f"  ⚠️  {file_path} déjà correct")
        else:
            print(f"  ❌ {file_path} non trouvé")

if __name__ == "__main__":
    fix_url_names()
    print("Correction terminée !")
